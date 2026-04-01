"""CLI entry point for the Natural-Language Research Analytics Assistant."""

from __future__ import annotations

import argparse
import sys

import pandas as pd

from src.config import get_settings
from src.executor import ResearchAnalyticsAssistant
from src.llm import LLMNotConfiguredError, OpenAILLMClient


def _print_result_preview(dataframe: pd.DataFrame, max_rows: int = 10) -> None:
    if dataframe.empty:
        print("Result preview: no rows returned.")
        return
    print("Result preview:")
    print(dataframe.head(max_rows).to_string(index=False))


def run_once(question: str, no_chart: bool) -> int:
    settings = get_settings()
    try:
        assistant = ResearchAnalyticsAssistant(
            settings=settings,
            llm_client=OpenAILLMClient(settings),
        )
    except LLMNotConfiguredError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    result = assistant.answer_question(question, generate_chart=not no_chart)
    print("\nGenerated SQL:")
    print(result.generated_sql or "<none>")

    if result.executed_sql and result.executed_sql != result.generated_sql:
        print("\nExecuted SQL after validation/repair:")
        print(result.executed_sql)

    if result.validation_errors:
        print("\nValidation errors:")
        for error in result.validation_errors:
            print(f"- {error}")

    if result.execution_error:
        print(f"\nExecution error:\n{result.execution_error}")
        return 1

    print()
    _print_result_preview(result.dataframe)

    print("\nSummary:")
    print(result.summary)

    if result.chart_path:
        print(f"\nChart saved to: {result.chart_path}")

    if result.assumptions:
        print("\nAssumptions:")
        for assumption in result.assumptions:
            print(f"- {assumption}")

    if result.repaired and result.repair_note:
        print(f"\nRepair note: {result.repair_note}")

    return 0


def interactive_loop(no_chart: bool) -> int:
    print("Natural-Language Research Analytics Assistant")
    print("Type a question or 'exit' to quit.\n")
    while True:
        question = input("Question> ").strip()
        if question.lower() in {"exit", "quit"}:
            return 0
        if not question:
            continue
        status = run_once(question, no_chart=no_chart)
        if status != 0:
            return status
        print("\n" + "=" * 88 + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", type=str, help="Natural-language analytics question.")
    parser.add_argument("--no-chart", action="store_true", help="Disable chart generation.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.question:
        return run_once(args.question, no_chart=args.no_chart)
    return interactive_loop(no_chart=args.no_chart)


if __name__ == "__main__":
    raise SystemExit(main())
