# Natural-Language Research Analytics Assistant

A portfolio-quality Python project for schema-aware natural-language analytics over scholarly publication data. The repository combines synthetic academic data generation, DuckDB modeling, a safe text-to-SQL pipeline powered by the OpenAI Python SDK, natural-language summarization, chart generation, and a benchmark-driven evaluation harness.

## Why This Project

This project is designed to demonstrate a complete analytics assistant rather than a single demo script. It showcases:

- relational schema design for publication analytics
- realistic synthetic data generation with temporal and topical structure
- schema-aware text-to-SQL prompting for DuckDB
- SQL safety validation and one-step repair
- result summarization and lightweight charting
- evaluation discipline with benchmark questions and answer matching

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── .env.example
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic_data_generator.py
├── db/
│   ├── schema.sql
│   ├── seed_database.py
│   └── analytics.duckdb
├── schema_docs/
│   ├── schema.yaml
│   ├── business_definitions.yaml
│   └── example_queries.yaml
├── src/
│   ├── main.py
│   ├── config.py
│   ├── llm.py
│   ├── database.py
│   ├── schema_context.py
│   ├── sql_generator.py
│   ├── sql_validator.py
│   ├── sql_repair.py
│   ├── executor.py
│   ├── summarizer.py
│   ├── charting.py
│   └── utils.py
├── eval/
│   ├── benchmark_questions.json
│   ├── run_eval.py
│   ├── metrics.py
│   └── eval_results/
├── tests/
│   ├── test_sql_validator.py
│   ├── test_database.py
│   └── test_pipeline_smoke.py
└── app/
    └── streamlit_app.py
```

## Architecture Overview

The application pipeline is:

1. A user asks a plain-English analytics question.
2. The assistant loads schema documentation and business definitions from YAML.
3. The SQL generator prompts an LLM to produce DuckDB SQL plus chart metadata.
4. The SQL validator enforces read-only rules and adds a row limit to non-aggregated queries when needed.
5. DuckDB executes the validated SQL and returns a pandas DataFrame.
6. If execution fails, the system attempts one repair pass with the database error message.
7. The summarizer produces a direct answer plus a short interpretation.
8. The charting layer saves a line or bar chart when the output shape is compatible.

## Schema Overview

The relational model focuses on scholarly publication analytics:

- `researchers`: researcher profile, institution, country, primary field, career start year
- `venues`: journals, conferences, and workshops
- `papers`: publication metadata, venue, year, citation count, main topic
- `paper_authors`: authorship bridge with author position and corresponding-author flag
- `topics`: controlled topic vocabulary
- `paper_topics`: paper-topic bridge with relevance score

Detailed table and column descriptions live in `schema_docs/schema.yaml`.

## Synthetic Data Design

The synthetic dataset is intentionally structured, not purely random. The generator creates:

- roughly 1,800 researchers
- roughly 9,200 papers
- dozens of venues across journals, conferences, and workshops
- 24 tagged topics spanning quantum materials, theory, materials, and methods
- heavy-tailed citation counts
- multi-author papers with field-aware collaboration clusters
- strong topic growth after 2018 and 2020 for fast-rising areas like machine learning for science, quantum error correction, and foundation models for science
- venue prestige differences that affect citation patterns
- institution and country biases across research fields

Raw CSVs are saved into `data/raw/` so they can be inspected before loading into DuckDB.

## Setup

Create a virtual environment, install dependencies, and configure environment variables:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env` and add your `OPENAI_API_KEY`.

## Generate Data and Seed DuckDB

Generate CSV inputs and seed the database:

```bash
python data/synthetic_data_generator.py
python db/seed_database.py
```

Or do both from the seed step with forced regeneration:

```bash
python db/seed_database.py --generate
```

The seeded database will be written to `db/analytics.duckdb`.

## Run the CLI

Run a single question:

```bash
python -m src.main --question "Which venues published the most papers since 2020?"
```

Or start the interactive CLI:

```bash
python -m src.main
```

The CLI prints the generated SQL, a result preview, a natural-language summary, and a chart path when applicable.

## Run the Streamlit App

```bash
streamlit run app/streamlit_app.py
```

The app provides:

- a natural-language input box
- generated SQL inspection
- result DataFrame rendering
- a summary panel
- inline chart display when a chart is produced

## Run Evaluation

The evaluation harness includes 36 benchmark questions across descriptive, author, venue, topic, citation, and collaboration analytics.

```bash
python eval/run_eval.py
```

Optional:

```bash
python eval/run_eval.py --limit 10
```

Evaluation tracks:

- valid SQL rate
- execution success rate
- answer match rate
- category-wise performance
- failure reason breakdown

Results are written into `eval/eval_results/`.

## Run Tests

```bash
pytest
```

The test suite includes:

- SQL validator safety tests
- DuckDB connectivity tests
- an end-to-end smoke test with a fake LLM client

## Example Questions

- How has machine learning for science output changed over time?
- Which researchers have the most corresponding-author papers?
- Which topics grew the most after 2020?
- Which publishers have accumulated the most citations?
- How many papers include authors from more than one country?

## Implementation Notes

- The LLM integration uses the OpenAI Python SDK through a thin wrapper in `src/llm.py`.
- The SQL prompts are explicitly schema-aware and DuckDB-specific.
- The validator rejects DDL, DML, PRAGMA, multi-statement SQL, and other unsafe patterns.
- The assistant only executes validated read-only SQL.
- Summarization falls back to a deterministic summary when an LLM is not available in tests.

## Known Limitations

- The benchmark compares result tables, but semantically equivalent answers can still fail if the generated SQL uses different columns or aggregation scopes.
- SQL validation is intentionally conservative and regex-based rather than full SQL parsing.
- The synthetic data is realistic enough for analytics demos, but it is not a substitute for a real bibliometrics dataset.
- Streamlit and CLI flows require an OpenAI API key for live text-to-SQL generation.

## Future Improvements

- add richer chart selection and multi-series plots
- add SQL AST parsing for stronger safety checks
- add cached traces and prompt/response logging
- add richer semantic metrics and benchmark coverage
- add a retrieval layer for schema snippets and query exemplars

## OpenAI SDK Note

The repository uses the current `OpenAI()` client pattern and a Responses-first structured-output approach, with a fallback path to Chat Completions for compatibility. Official docs:

- https://platform.openai.com/docs/guides/responses-vs-chat-completions
- https://platform.openai.com/docs/guides/structured-outputs
