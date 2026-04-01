"""One-step SQL repair after database execution errors."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.llm import LLMClientProtocol


@dataclass
class SQLRepairOutput:
    """Output from the SQL repair step."""

    sql: str
    explanation: str


class SQLRepair:
    """Repair a failing SQL query using schema-aware feedback."""

    def __init__(self, llm_client: LLMClientProtocol) -> None:
        self.llm_client = llm_client

    def repair(
        self,
        *,
        question: str,
        failed_sql: str,
        error_message: str,
        schema_context: str,
    ) -> SQLRepairOutput:
        """Repair SQL using the database error as additional context."""
        system_prompt = """
You repair DuckDB SQL for an analytics assistant.
Return valid JSON only.
Rules:
- Output one read-only SQL query.
- Use only the schema provided.
- Do not change the user intent.
- Do not use DDL or DML.
""".strip()

        user_prompt = f"""
Schema context:
{schema_context}

Original question:
{question}

Failed SQL:
{failed_sql}

Database error:
{error_message}

Return JSON with:
- sql
- explanation
""".strip()

        json_schema: dict[str, Any] = {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "sql": {"type": "string"},
                "explanation": {"type": "string"},
            },
            "required": ["sql", "explanation"],
        }

        payload = self.llm_client.generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            schema_name="sql_repair_response",
            temperature=0.0,
            max_output_tokens=900,
        )

        return SQLRepairOutput(
            sql=payload["sql"].strip(),
            explanation=payload["explanation"].strip(),
        )
