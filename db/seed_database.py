"""Create and seed the DuckDB database from generated CSV files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data.synthetic_data_generator import GeneratorConfig, generate_synthetic_publication_data, save_dataset
from src.config import get_settings
from src.database import DatabaseClient


TABLE_LOAD_ORDER = [
    "researchers",
    "venues",
    "topics",
    "papers",
    "paper_authors",
    "paper_topics",
]


def ensure_csv_inputs(force_generate: bool, researchers: int, papers: int, seed: int) -> None:
    """Generate CSV inputs when missing or explicitly requested."""
    settings = get_settings()
    required_files = [settings.data_raw_dir / f"{table}.csv" for table in TABLE_LOAD_ORDER]
    if force_generate or not all(path.exists() for path in required_files):
        dataset = generate_synthetic_publication_data(
            GeneratorConfig(num_researchers=researchers, total_papers=papers, seed=seed)
        )
        save_dataset(dataset, settings.data_raw_dir)


def recreate_database() -> None:
    """Delete the existing DuckDB file so seeding is deterministic."""
    settings = get_settings()
    if settings.db_path.exists():
        settings.db_path.unlink()


def load_dataframe(path: Path) -> pd.DataFrame:
    """Read a CSV from disk."""
    return pd.read_csv(path)


def seed_database() -> dict[str, int]:
    """Create schema and load all generated CSVs."""
    settings = get_settings()
    recreate_database()

    schema_sql = (settings.project_root / "db" / "schema.sql").read_text(encoding="utf-8")
    database_client = DatabaseClient(settings.db_path)
    database_client.execute_script(schema_sql)

    for table_name in TABLE_LOAD_ORDER:
        dataframe = load_dataframe(settings.data_raw_dir / f"{table_name}.csv")
        database_client.load_table(table_name, dataframe)

    return database_client.table_counts(TABLE_LOAD_ORDER)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true", help="Force regeneration of CSV inputs before loading.")
    parser.add_argument("--researchers", type=int, default=1800, help="Number of researchers to generate.")
    parser.add_argument("--papers", type=int, default=9200, help="Number of papers to generate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ensure_csv_inputs(
        force_generate=args.generate,
        researchers=args.researchers,
        papers=args.papers,
        seed=args.seed,
    )
    row_counts = seed_database()

    print(f"Seeded DuckDB database at {get_settings().db_path}")
    for table_name, row_count in row_counts.items():
        print(f"- {table_name}: {row_count:,} rows")


if __name__ == "__main__":
    main()
