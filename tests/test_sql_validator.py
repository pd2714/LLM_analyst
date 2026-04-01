from src.sql_validator import SQLValidator


def test_allows_select_queries() -> None:
    validator = SQLValidator(max_rows=50)
    result = validator.validate("SELECT * FROM papers LIMIT 5")
    assert result.is_valid
    assert result.normalized_sql == "SELECT * FROM papers LIMIT 5"


def test_allows_multiline_select_queries() -> None:
    validator = SQLValidator(max_rows=50)
    result = validator.validate(
        """
        SELECT
            venue_name
        FROM venues
        LIMIT 5;
        """
    )
    assert result.is_valid
    assert result.normalized_sql == "SELECT\n            venue_name\n        FROM venues\n        LIMIT 5"


def test_allows_multiline_with_queries() -> None:
    validator = SQLValidator(max_rows=50)
    result = validator.validate(
        """
        WITH venue_counts AS (
            SELECT venue_id, COUNT(*) AS paper_count
            FROM papers
            GROUP BY venue_id
        )
        SELECT venue_id, paper_count
        FROM venue_counts
        ORDER BY paper_count DESC
        LIMIT 5;
        """
    )
    assert result.is_valid
    assert result.normalized_sql.startswith("WITH venue_counts AS (")


def test_rejects_insert() -> None:
    validator = SQLValidator()
    result = validator.validate("INSERT INTO papers VALUES (1)")
    assert not result.is_valid
    assert any("Forbidden SQL keyword" in error for error in result.errors)


def test_rejects_multiple_statements() -> None:
    validator = SQLValidator()
    result = validator.validate("SELECT * FROM papers; SELECT * FROM venues;")
    assert not result.is_valid
    assert "Multiple SQL statements are not allowed." in result.errors


def test_applies_limit_to_non_aggregated_queries() -> None:
    validator = SQLValidator(max_rows=25)
    result = validator.validate("SELECT title FROM papers")
    assert result.is_valid
    assert result.limit_applied
    assert result.normalized_sql.endswith("LIMIT 25")
