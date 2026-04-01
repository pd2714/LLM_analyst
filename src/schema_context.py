"""Build prompt context from schema documentation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.utils import load_yaml


@dataclass
class SchemaContextBuilder:
    """Loads schema and semantic metadata from YAML files."""

    schema_docs_dir: Path

    def build_prompt_context(self) -> str:
        """Render a compact schema context string for the LLM."""
        schema = load_yaml(self.schema_docs_dir / "schema.yaml")
        business = load_yaml(self.schema_docs_dir / "business_definitions.yaml")
        examples = load_yaml(self.schema_docs_dir / "example_queries.yaml")

        lines: list[str] = []
        lines.append("Database dialect: DuckDB")
        lines.append("Available tables and columns:")

        for table_name, details in schema.get("tables", {}).items():
            lines.append(f"- {table_name}: {details.get('description', '')}")
            columns = details.get("columns", {})
            for column_name, description in columns.items():
                lines.append(f"  - {table_name}.{column_name}: {description}")

            primary_key = details.get("primary_key")
            if primary_key:
                lines.append(f"  - primary_key: {primary_key}")

            for fk_column, fk_target in (details.get("foreign_keys") or {}).items():
                lines.append(f"  - foreign_key: {fk_column} -> {fk_target}")

        lines.append("Business definitions:")
        for metric_name, metric_details in business.get("metrics", {}).items():
            lines.append(f"- {metric_name}: {metric_details.get('definition', '')}")

        lines.append("Business rules:")
        for rule in business.get("business_rules", []):
            lines.append(f"- {rule}")

        lines.append("Example question and SQL pairs:")
        for example in examples.get("examples", [])[:4]:
            lines.append(f"- Question: {example.get('question')}")
            lines.append(f"  SQL: {example.get('sql', '').strip()}")

        return "\n".join(lines)
