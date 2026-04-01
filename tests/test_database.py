from pathlib import Path

from src.database import DatabaseClient


def test_database_client_round_trip(tmp_path: Path) -> None:
    db_path = tmp_path / "test.duckdb"
    client = DatabaseClient(db_path)
    client.execute_script(
        """
        CREATE TABLE metrics (value INTEGER);
        INSERT INTO metrics VALUES (1), (2), (3);
        """
    )

    result = client.execute_query("SELECT SUM(value) AS total FROM metrics")
    assert result.iloc[0]["total"] == 6
