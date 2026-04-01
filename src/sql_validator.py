"""Validation layer that enforces read-only SQL safety rules."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


FORBIDDEN_SQL_PATTERNS = [
    r"\binsert\b",
    r"\bupdate\b",
    r"\bdelete\b",
    r"\bdrop\b",
    r"\balter\b",
    r"\bcreate\b",
    r"\btruncate\b",
    r"\bcopy\b",
    r"\bexport\b",
    r"\battach\b",
    r"\bdetach\b",
    r"\binstall\b",
    r"\bload\b",
    r"\bcall\b",
    r"\bmerge\b",
    r"\bvacuum\b",
    r"\bpragma\b",
    r"\btransaction\b",
    r"\bcommit\b",
    r"\brollback\b",
]

AGGREGATION_HINTS = [
    " group by ",
    " count(",
    " avg(",
    " sum(",
    " min(",
    " max(",
    " having ",
    " distinct ",
]


@dataclass
class SQLValidationResult:
    """Outcome of SQL validation."""

    is_valid: bool
    normalized_sql: str | None = None
    errors: list[str] = field(default_factory=list)
    limit_applied: bool = False


class SQLValidator:
    """Validate and lightly rewrite read-only SQL queries."""

    def __init__(self, max_rows: int = 200) -> None:
        self.max_rows = max_rows

    def validate(self, sql: str) -> SQLValidationResult:
        """Validate SQL and optionally append a safety LIMIT."""
        cleaned_sql = self._normalize_sql(sql)
        errors: list[str] = []

        if not cleaned_sql:
            return SQLValidationResult(is_valid=False, errors=["Generated SQL was empty."])

        if self._has_multiple_statements(cleaned_sql):
            errors.append("Multiple SQL statements are not allowed.")

        lowercase_sql = cleaned_sql.lower()
        if not re.match(r"^\s*(select|with)\b", lowercase_sql):
            errors.append("Only SELECT queries or WITH ... SELECT queries are allowed.")

        for pattern in FORBIDDEN_SQL_PATTERNS:
            if re.search(pattern, lowercase_sql):
                label = pattern.replace("\\b", "").strip()
                errors.append(f"Forbidden SQL keyword detected: {label}")

        if errors:
            return SQLValidationResult(is_valid=False, errors=errors)

        limit_applied = False
        if " limit " not in f" {lowercase_sql} " and not self._is_aggregated(lowercase_sql):
            cleaned_sql = f"{cleaned_sql}\nLIMIT {self.max_rows}"
            limit_applied = True

        return SQLValidationResult(
            is_valid=True,
            normalized_sql=cleaned_sql,
            errors=[],
            limit_applied=limit_applied,
        )

    @staticmethod
    def _normalize_sql(sql: str) -> str:
        cleaned = sql.strip().rstrip(";").strip()
        cleaned = re.sub(r"--.*?$", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.DOTALL)
        return cleaned.strip()

    @staticmethod
    def _has_multiple_statements(sql: str) -> bool:
        fragments = [fragment.strip() for fragment in sql.split(";") if fragment.strip()]
        return len(fragments) > 1

    @staticmethod
    def _is_aggregated(sql: str) -> bool:
        padded_sql = f" {sql} "
        return any(hint in padded_sql for hint in AGGREGATION_HINTS)
