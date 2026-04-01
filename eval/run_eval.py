"""Run benchmark evaluation for the text-to-SQL pipeline."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from eval.metrics import compare_dataframes, summarize_eval_records
from src.config import get_settings
from src.database import DatabaseClient
from src.executor import ResearchAnalyticsAssistant
from src.llm import LLMNotConfiguredError, OpenAILLMClient
from src.utils import load_json, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on benchmark questions.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = get_settings()

    try:
        assistant = ResearchAnalyticsAssistant(
            settings=settings,
            llm_client=OpenAILLMClient(settings),
        )
    except LLMNotConfiguredError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    database_client = DatabaseClient(settings.db_path)
    benchmark_path = settings.project_root / "eval" / "benchmark_questions.json"
    benchmarks = load_json(benchmark_path)
    if args.limit is not None:
        benchmarks = benchmarks[: args.limit]

    records = []
    for item in benchmarks:
        result = assistant.answer_question(item["question"], generate_chart=False)

        valid_sql = bool(result.generated_sql) and not result.validation_errors
        execution_success = result.execution_error is None
        answer_match = False
        failure_reason = ""
        gold_df = database_client.execute_query(item["gold_sql"])

        if execution_success:
            comparison = compare_dataframes(result.dataframe, gold_df)
            answer_match = comparison.match
            failure_reason = "" if comparison.match else comparison.reason
        else:
            failure_reason = result.execution_error or "execution_failed"

        records.append(
            {
                "id": item["id"],
                "question": item["question"],
                "category": item["category"],
                "difficulty": item["difficulty"],
                "generated_sql": result.generated_sql,
                "executed_sql": result.executed_sql,
                "gold_sql": item["gold_sql"],
                "valid_sql": valid_sql,
                "execution_success": execution_success,
                "answer_match": answer_match,
                "failure_reason": failure_reason,
                "validation_errors": result.validation_errors,
                "repaired": result.repaired,
                "repair_note": result.repair_note,
                "generated_row_count": len(result.dataframe),
                "gold_row_count": len(gold_df),
            }
        )

    summary = summarize_eval_records(records)
    payload = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "model": settings.openai_model,
        "summary": summary,
        "records": records,
    }
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    output_path = settings.project_root / "eval" / "eval_results" / f"eval_{timestamp}.json"
    write_json(output_path, payload)

    print(f"Saved evaluation results to {output_path}")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
