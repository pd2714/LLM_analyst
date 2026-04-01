"""End-to-end analytics pipeline orchestration."""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.charting import ChartBuilder
from src.config import Settings
from src.database import DatabaseClient
from src.llm import LLMClientProtocol
from src.schema_context import SchemaContextBuilder
from src.sql_generator import SQLGenerationOutput, SQLGenerator
from src.sql_repair import SQLRepair
from src.sql_validator import SQLValidationResult, SQLValidator
from src.summarizer import ResultSummarizer


@dataclass
class PipelineResult:
    """User-facing output from the assistant pipeline."""

    question: str
    generated_sql: str | None = None
    executed_sql: str | None = None
    chart_type: str = "none"
    assumptions: list[str] = field(default_factory=list)
    validation_errors: list[str] = field(default_factory=list)
    execution_error: str | None = None
    repaired: bool = False
    repair_note: str | None = None
    dataframe: pd.DataFrame = field(default_factory=pd.DataFrame)
    summary: str = ""
    chart_path: str | None = None

    @property
    def success(self) -> bool:
        return self.execution_error is None and not self.dataframe.empty or (
            self.execution_error is None and self.generated_sql is not None
        )


class ResearchAnalyticsAssistant:
    """Main application service used by the CLI, app, and evaluation harness."""

    def __init__(
        self,
        *,
        settings: Settings,
        llm_client: LLMClientProtocol,
        database_client: DatabaseClient | None = None,
    ) -> None:
        self.settings = settings
        self.database_client = database_client or DatabaseClient(settings.db_path)
        self.schema_context_builder = SchemaContextBuilder(settings.schema_docs_dir)
        self.sql_generator = SQLGenerator(llm_client)
        self.sql_validator = SQLValidator(settings.default_row_limit)
        self.sql_repair = SQLRepair(llm_client)
        self.summarizer = ResultSummarizer(llm_client)
        self.chart_builder = ChartBuilder(settings.charts_dir)

    def answer_question(self, question: str, *, generate_chart: bool = True) -> PipelineResult:
        """Run the full text-to-SQL workflow."""
        schema_context = self.schema_context_builder.build_prompt_context()
        generation = self.sql_generator.generate(question=question, schema_context=schema_context)

        result = PipelineResult(
            question=question,
            generated_sql=generation.sql,
            chart_type=generation.chart_type,
            assumptions=generation.assumptions,
        )

        validation = self.sql_validator.validate(generation.sql)
        if not validation.is_valid:
            result.validation_errors = validation.errors
            result.execution_error = "SQL validation failed."
            return result

        try:
            dataframe = self.database_client.execute_query(validation.normalized_sql or generation.sql)
            result.executed_sql = validation.normalized_sql or generation.sql
            result.dataframe = dataframe
        except Exception as exc:
            try:
                repaired = self.sql_repair.repair(
                    question=question,
                    failed_sql=validation.normalized_sql or generation.sql,
                    error_message=str(exc),
                    schema_context=schema_context,
                )
                repair_validation = self.sql_validator.validate(repaired.sql)
                if not repair_validation.is_valid:
                    result.validation_errors = repair_validation.errors
                    result.execution_error = f"SQL repair failed validation after database error: {exc}"
                    return result

                dataframe = self.database_client.execute_query(repair_validation.normalized_sql or repaired.sql)
                result.executed_sql = repair_validation.normalized_sql or repaired.sql
                result.dataframe = dataframe
                result.repaired = True
                result.repair_note = repaired.explanation
            except Exception as repair_exc:
                result.execution_error = f"{exc} | Repair attempt failed: {repair_exc}"
                return result

        summary_output = self.summarizer.summarize(
            question=question,
            dataframe=result.dataframe,
            assumptions=result.assumptions,
        )
        result.summary = summary_output.combined

        if generate_chart:
            result.chart_path = self.chart_builder.build_chart(
                dataframe=result.dataframe,
                question=question,
                requested_chart_type=result.chart_type,
            )

        return result
