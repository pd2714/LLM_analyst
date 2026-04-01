CREATE TABLE IF NOT EXISTS researchers (
    researcher_id INTEGER PRIMARY KEY,
    full_name VARCHAR NOT NULL,
    institution VARCHAR NOT NULL,
    country VARCHAR NOT NULL,
    primary_field VARCHAR NOT NULL,
    career_start_year INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS venues (
    venue_id INTEGER PRIMARY KEY,
    venue_name VARCHAR NOT NULL,
    venue_type VARCHAR NOT NULL,
    publisher VARCHAR NOT NULL,
    field VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS papers (
    paper_id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    publication_year INTEGER NOT NULL,
    venue_id INTEGER NOT NULL,
    paper_type VARCHAR NOT NULL,
    citation_count INTEGER NOT NULL,
    doi VARCHAR NOT NULL,
    abstract VARCHAR NOT NULL,
    topic_main VARCHAR NOT NULL,
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

CREATE TABLE IF NOT EXISTS paper_authors (
    paper_id INTEGER NOT NULL,
    researcher_id INTEGER NOT NULL,
    author_position INTEGER NOT NULL,
    is_corresponding BOOLEAN NOT NULL,
    PRIMARY KEY (paper_id, researcher_id),
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id),
    FOREIGN KEY (researcher_id) REFERENCES researchers(researcher_id)
);

CREATE TABLE IF NOT EXISTS topics (
    topic_id INTEGER PRIMARY KEY,
    topic_name VARCHAR NOT NULL,
    topic_category VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS paper_topics (
    paper_id INTEGER NOT NULL,
    topic_id INTEGER NOT NULL,
    relevance_score DOUBLE NOT NULL,
    PRIMARY KEY (paper_id, topic_id),
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id),
    FOREIGN KEY (topic_id) REFERENCES topics(topic_id)
);
