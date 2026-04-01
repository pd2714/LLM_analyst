from pathlib import Path

from src.config import Settings
from src.database import DatabaseClient
from src.executor import ResearchAnalyticsAssistant


class FakeLLMClient:
    def generate_json(self, **kwargs):
        schema_name = kwargs["schema_name"]
        if schema_name == "sql_generation_response":
            return {
                "sql": """
SELECT
    COUNT(*) AS paper_count
FROM papers;
""",
                "chart_type": "none",
                "assumptions": [],
            }
        if schema_name == "sql_repair_response":
            return {
                "sql": "SELECT COUNT(*) AS paper_count FROM papers",
                "explanation": "Recovered with a simple aggregate query.",
            }
        raise ValueError(schema_name)

    def generate_text(self, **kwargs):
        return "The result is 1.\n\nThis reflects the single paper loaded for the smoke test."


def make_settings(tmp_path: Path) -> Settings:
    project_root = Path(__file__).resolve().parents[1]
    return Settings(
        project_root=project_root,
        db_path=tmp_path / "smoke.duckdb",
        data_raw_dir=tmp_path / "raw",
        data_processed_dir=tmp_path / "processed",
        charts_dir=tmp_path / "charts",
        schema_docs_dir=project_root / "schema_docs",
        openai_api_key=None,
        openai_model="test-model",
        default_row_limit=50,
    )


def test_pipeline_smoke(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    settings.ensure_directories()

    schema_sql = (settings.project_root / "db" / "schema.sql").read_text(encoding="utf-8")
    client = DatabaseClient(settings.db_path)
    client.execute_script(schema_sql)
    client.execute_script(
        """
        INSERT INTO researchers VALUES (1, 'Test Researcher', 'Test Lab', 'USA', 'quantum computing', 2018);
        INSERT INTO venues VALUES (1, 'Test Venue', 'journal', 'Test Publisher', 'quantum computing');
        INSERT INTO papers VALUES (1, 'Test Paper', 2024, 1, 'research article', 12, '10.1/test', 'Abstract', 'quantum computing');
        INSERT INTO paper_authors VALUES (1, 1, 1, TRUE);
        INSERT INTO topics VALUES (1, 'quantum computing', 'quantum information');
        INSERT INTO paper_topics VALUES (1, 1, 0.95);
        """
    )

    assistant = ResearchAnalyticsAssistant(
        settings=settings,
        llm_client=FakeLLMClient(),
        database_client=client,
    )
    result = assistant.answer_question("How many papers are in the database?", generate_chart=False)

    assert result.execution_error is None
    assert result.dataframe.iloc[0]["paper_count"] == 1
    assert "The result is 1." in result.summary
    assert result.executed_sql == "SELECT\n    COUNT(*) AS paper_count\nFROM papers"
