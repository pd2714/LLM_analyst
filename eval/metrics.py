"""Metrics and answer-comparison helpers for evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass
class ComparisonResult:
    """Comparison result for generated vs gold answers."""

    match: bool
    reason: str


def normalize_dataframe(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Normalize DataFrame values for robust comparison."""
    normalized = dataframe.copy()
    normalized.columns = [str(column).strip().lower() for column in normalized.columns]

    for column in normalized.columns:
        if pd.api.types.is_numeric_dtype(normalized[column]):
            normalized[column] = normalized[column].astype(float).round(6)
        else:
            normalized[column] = normalized[column].fillna("").astype(str).str.strip()

    ordered_columns = sorted(normalized.columns)
    normalized = normalized[ordered_columns]
    if normalized.empty:
        return normalized.reset_index(drop=True)
    normalized = normalized.sort_values(by=ordered_columns, kind="mergesort").reset_index(drop=True)
    return normalized


def compare_dataframes(generated_df: pd.DataFrame, gold_df: pd.DataFrame) -> ComparisonResult:
    """Compare query outputs while ignoring row ordering when possible."""
    generated = normalize_dataframe(generated_df)
    gold = normalize_dataframe(gold_df)

    if list(generated.columns) != list(gold.columns):
        return ComparisonResult(
            match=False,
            reason=f"Column mismatch: generated={list(generated.columns)} gold={list(gold.columns)}",
        )

    if generated.shape != gold.shape:
        return ComparisonResult(
            match=False,
            reason=f"Shape mismatch: generated={generated.shape} gold={gold.shape}",
        )

    if generated.equals(gold):
        return ComparisonResult(match=True, reason="Exact match after normalization.")

    return ComparisonResult(match=False, reason="Normalized dataframe values did not match.")


def summarize_eval_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate overall and category-level evaluation metrics."""
    total = len(records)
    valid_sql = sum(1 for record in records if record.get("valid_sql"))
    execution_success = sum(1 for record in records if record.get("execution_success"))
    answer_match = sum(1 for record in records if record.get("answer_match"))

    category_metrics: dict[str, dict[str, float]] = {}
    failure_breakdown: dict[str, int] = {}
    for record in records:
        category = record["category"]
        category_metrics.setdefault(
            category,
            {"count": 0, "valid_sql": 0, "execution_success": 0, "answer_match": 0},
        )
        category_metrics[category]["count"] += 1
        category_metrics[category]["valid_sql"] += int(bool(record.get("valid_sql")))
        category_metrics[category]["execution_success"] += int(bool(record.get("execution_success")))
        category_metrics[category]["answer_match"] += int(bool(record.get("answer_match")))

        if not record.get("answer_match"):
            reason = record.get("failure_reason", "unknown")
            failure_breakdown[reason] = failure_breakdown.get(reason, 0) + 1

    for metrics in category_metrics.values():
        count = metrics["count"]
        metrics["valid_sql_rate"] = round(metrics["valid_sql"] / count, 3)
        metrics["execution_success_rate"] = round(metrics["execution_success"] / count, 3)
        metrics["answer_match_rate"] = round(metrics["answer_match"] / count, 3)

    return {
        "total_questions": total,
        "valid_sql_rate": round(valid_sql / total, 3) if total else 0.0,
        "execution_success_rate": round(execution_success / total, 3) if total else 0.0,
        "answer_match_rate": round(answer_match / total, 3) if total else 0.0,
        "category_metrics": category_metrics,
        "failure_breakdown": failure_breakdown,
    }
