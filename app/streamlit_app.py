"""Streamlit front end for the research analytics assistant."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import get_settings
from src.database import DatabaseClient
from src.executor import ResearchAnalyticsAssistant
from src.llm import LLMNotConfiguredError, OpenAILLMClient


EXAMPLE_QUESTIONS = [
    "How has machine learning for science output changed over time?",
    "Which researchers have the most corresponding-author papers?",
    "Which venues published the most papers since 2020?",
    "Which tagged topics grew the most after 2020?",
]


@st.cache_resource(show_spinner=False)
def build_assistant() -> ResearchAnalyticsAssistant:
    settings = get_settings()
    return ResearchAnalyticsAssistant(
        settings=settings,
        llm_client=OpenAILLMClient(settings),
    )


@st.cache_data(show_spinner=False)
def load_db_stats() -> dict[str, int]:
    settings = get_settings()
    client = DatabaseClient(settings.db_path)
    return client.table_counts(["researchers", "venues", "papers", "paper_authors", "topics", "paper_topics"])


def main() -> None:
    st.set_page_config(
        page_title="Natural-Language Research Analytics Assistant",
        page_icon="📚",
        layout="wide",
    )

    st.markdown(
        """
        <style>
        .hero-card {
            padding: 1.1rem 1.2rem;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(11,110,79,0.12), rgba(31,119,180,0.10));
            border: 1px solid rgba(11,110,79,0.16);
            margin-bottom: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2 style="margin-bottom: 0.3rem;">Natural-Language Research Analytics Assistant</h2>
            <p style="margin-bottom: 0;">Ask publication analytics questions in plain English, inspect the generated DuckDB SQL, and review the result table, summary, and chart in one place.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.subheader("Example Questions")
        for question in EXAMPLE_QUESTIONS:
            st.caption(question)
        st.divider()
        try:
            stats = load_db_stats()
            st.subheader("Database Snapshot")
            for key, value in stats.items():
                st.metric(key.replace("_", " ").title(), f"{value:,}")
        except Exception as exc:
            st.warning(f"Database stats unavailable: {exc}")

    default_question = EXAMPLE_QUESTIONS[0]
    question = st.text_input("Ask an analytics question", value=default_question)
    run_query = st.button("Run analysis", type="primary")

    if run_query:
        try:
            assistant = build_assistant()
        except LLMNotConfiguredError as exc:
            st.error(str(exc))
            return

        with st.spinner("Generating SQL, running DuckDB, and preparing the answer..."):
            result = assistant.answer_question(question, generate_chart=True)

        left, right = st.columns([1.15, 1.0], gap="large")
        with left:
            st.subheader("Generated SQL")
            st.code(result.generated_sql or "-- no SQL generated --", language="sql")

            if result.executed_sql and result.executed_sql != result.generated_sql:
                st.caption("Executed SQL after validation or repair")
                st.code(result.executed_sql, language="sql")

            if result.validation_errors:
                st.error("\n".join(result.validation_errors))
            elif result.execution_error:
                st.error(result.execution_error)
            else:
                st.subheader("Result Table")
                st.dataframe(result.dataframe, use_container_width=True, hide_index=True)

        with right:
            st.subheader("Summary")
            st.write(result.summary or "No summary generated.")

            if result.assumptions:
                st.subheader("Assumptions")
                for assumption in result.assumptions:
                    st.write(f"- {assumption}")

            if result.chart_path:
                st.subheader("Chart")
                st.image(result.chart_path, use_container_width=True)

            if result.repaired and result.repair_note:
                st.info(f"Repair note: {result.repair_note}")


if __name__ == "__main__":
    main()
