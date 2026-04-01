"""Natural-language result summarization."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.llm import LLMClientProtocol


@dataclass
class SummaryOutput:
    """Combined answer and interpretation for the user."""

    direct_answer: str
    interpretation: str

    @property
    def combined(self) -> str:
        return f"{self.direct_answer}\n\n{self.interpretation}".strip()


class ResultSummarizer:
    """Summarize result tables with an LLM when available and a safe fallback otherwise."""

    def __init__(self, llm_client: LLMClientProtocol | None = None) -> None:
        self.llm_client = llm_client

    def summarize(
        self,
        *,
        question: str,
        dataframe: pd.DataFrame,
        assumptions: list[str] | None = None,
    ) -> SummaryOutput:
        """Summarize a result dataframe without making unsupported claims."""
        assumptions = assumptions or []
        if dataframe.empty:
            return SummaryOutput(
                direct_answer="No rows matched the question.",
                interpretation="The query ran successfully, but the current dataset does not contain records for that filter.",
            )

        if self.llm_client is None:
            return self._fallback_summary(dataframe)

        preview = dataframe.head(8).to_dict(orient="records")
        system_prompt = """
You summarize analytics results for a research publications dashboard.
Keep the answer factual, concise, and grounded in the provided rows only.
Do not infer anything not directly supported by the result table.
Return two short paragraphs:
1. A direct answer.
2. A concise interpretation.
""".strip()

        user_prompt = f"""
Question:
{question}

Result columns:
{list(dataframe.columns)}

Result preview:
{preview}

Row count:
{len(dataframe)}

Assumptions:
{assumptions}
""".strip()

        text = self.llm_client.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.1,
            max_output_tokens=350,
        )
        parts = [part.strip() for part in text.split("\n\n") if part.strip()]
        if len(parts) >= 2:
            return SummaryOutput(direct_answer=parts[0], interpretation=parts[1])
        return SummaryOutput(direct_answer=text.strip(), interpretation="The summary is based only on the returned rows.")

    @staticmethod
    def _fallback_summary(dataframe: pd.DataFrame) -> SummaryOutput:
        """Rule-based summarization that keeps smoke tests API-free."""
        if dataframe.shape == (1, 1):
            value = dataframe.iloc[0, 0]
            return SummaryOutput(
                direct_answer=f"The result is {value}.",
                interpretation="This is a single aggregated value returned by the query.",
            )

        first_row = dataframe.iloc[0].to_dict()
        return SummaryOutput(
            direct_answer=f"The query returned {len(dataframe)} rows across {len(dataframe.columns)} columns.",
            interpretation=f"The top row is {first_row}.",
        )
