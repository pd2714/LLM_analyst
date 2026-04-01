"""Schema-aware text-to-SQL generation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.llm import LLMClientProtocol


@dataclass
class SQLGenerationOutput:
    """Structured output from the text-to-SQL step."""

    sql: str
    chart_type: str
    assumptions: list[str]


class SQLGenerator:
    """Turn natural-language analytics questions into DuckDB SQL."""

    def __init__(self, llm_client: LLMClientProtocol) -> None:
        self.llm_client = llm_client

    def generate(self, *, question: str, schema_context: str) -> SQLGenerationOutput:
        """Generate SQL plus lightweight visualization metadata."""
        system_prompt = """
You are a senior analytics engineer generating SQL for DuckDB.
Return valid JSON only.
Rules:
- Use only the tables and columns listed in the schema context.
- Generate a single read-only SQL query.
- Only SELECT or WITH ... SELECT queries are allowed.
- Never use INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, COPY, EXPORT, PRAGMA, or multiple statements.
- Think carefully about join paths.
- Use COUNT(DISTINCT ...) when joins could duplicate papers.
- Use DuckDB-compatible SQL.
- When the question asks for ranking, add ORDER BY and a reasonable LIMIT.
- Choose chart_type from: none, bar, line.
- Include short assumptions only when absolutely necessary.
""".strip()

        user_prompt = f"""
Schema context:
{schema_context}

Question:
{question}

Respond with JSON containing:
- sql
- chart_type
- assumptions
""".strip()

        json_schema: dict[str, Any] = {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "sql": {"type": "string"},
                "chart_type": {"type": "string", "enum": ["none", "bar", "line"]},
                "assumptions": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": ["sql", "chart_type", "assumptions"],
        }

        payload = self.llm_client.generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            schema_name="sql_generation_response",
            temperature=0.0,
            max_output_tokens=1200,
        )

        return SQLGenerationOutput(
            sql=payload["sql"].strip(),
            chart_type=payload.get("chart_type", "none"),
            assumptions=payload.get("assumptions", []),
        )
