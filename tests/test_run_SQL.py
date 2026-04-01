from src.config import get_settings
from src.database import DatabaseClient

settings = get_settings()
db = DatabaseClient(settings.db_path)

df = db.execute_query("""
SELECT
  v.venue_name,
  COUNT(DISTINCT p.paper_id) AS paper_count
FROM papers p
JOIN venues v ON p.venue_id = v.venue_id
WHERE p.topic_main = 'quantum computing'
  AND p.publication_year > 2020
GROUP BY v.venue_name
ORDER BY paper_count DESC
LIMIT 10;
""")

print(df.head())

