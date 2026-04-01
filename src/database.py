"""Database client helpers for DuckDB."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import duckdb
import pandas as pd


@dataclass
class DatabaseClient:
    """Simple DuckDB wrapper that returns pandas DataFrames."""

    db_path: Path

    def connect(self, *, read_only: bool = True) -> duckdb.DuckDBPyConnection:
        """Open a DuckDB connection."""
        return duckdb.connect(str(self.db_path), read_only=read_only)

    def execute_query(self, sql: str) -> pd.DataFrame:
        """Execute a read query and return a DataFrame."""
        with self.connect(read_only=True) as connection:
            return connection.execute(sql).fetch_df()

    def execute_script(self, sql: str) -> None:
        """Execute DDL or maintenance SQL."""
        with self.connect(read_only=False) as connection:
            connection.execute(sql)

    def load_table(self, table_name: str, dataframe: pd.DataFrame) -> None:
        """Replace table contents with a DataFrame."""
        with self.connect(read_only=False) as connection:
            connection.register("staging_df", dataframe)
            connection.execute(f"DELETE FROM {table_name}")
            connection.execute(f"INSERT INTO {table_name} SELECT * FROM staging_df")

    def fetch_scalar(self, sql: str):
        """Execute a scalar query."""
        with self.connect(read_only=True) as connection:
            return connection.execute(sql).fetchone()[0]

    def table_counts(self, table_names: Iterable[str]) -> dict[str, int]:
        """Fetch row counts for a list of tables."""
        counts: dict[str, int] = {}
        with self.connect(read_only=True) as connection:
            for table_name in table_names:
                counts[table_name] = connection.execute(
                    f"SELECT COUNT(*) FROM {table_name}"
                ).fetchone()[0]
        return counts
