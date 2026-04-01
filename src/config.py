"""Configuration helpers for the research analytics assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


def _resolve_path(project_root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate
    return (project_root / candidate).resolve()


@dataclass(frozen=True)
class Settings:
    """Runtime configuration resolved from environment variables."""

    project_root: Path
    db_path: Path
    data_raw_dir: Path
    data_processed_dir: Path
    charts_dir: Path
    schema_docs_dir: Path
    openai_api_key: str | None
    openai_model: str
    default_row_limit: int

    def ensure_directories(self) -> None:
        """Create runtime directories used by the project."""
        self.data_raw_dir.mkdir(parents=True, exist_ok=True)
        self.data_processed_dir.mkdir(parents=True, exist_ok=True)
        self.charts_dir.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load project settings once per process."""
    project_root = Path(__file__).resolve().parents[1]
    load_dotenv(project_root / ".env")

    db_path = _resolve_path(project_root, os.getenv("DUCKDB_PATH", "db/analytics.duckdb"))
    charts_dir = _resolve_path(project_root, os.getenv("CHART_OUTPUT_DIR", "data/processed/charts"))

    settings = Settings(
        project_root=project_root,
        db_path=db_path,
        data_raw_dir=(project_root / "data" / "raw").resolve(),
        data_processed_dir=(project_root / "data" / "processed").resolve(),
        charts_dir=charts_dir,
        schema_docs_dir=(project_root / "schema_docs").resolve(),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        default_row_limit=int(os.getenv("DEFAULT_ROW_LIMIT", "200")),
    )
    settings.ensure_directories()
    return settings
