"""Matplotlib-based chart generation for compatible query outputs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_numeric_dtype

from src.utils import slugify


@dataclass
class ChartBuilder:
    """Create bar or line charts from simple analytics outputs."""

    output_dir: Path

    def build_chart(
        self,
        *,
        dataframe: pd.DataFrame,
        question: str,
        requested_chart_type: str,
    ) -> str | None:
        """Save a chart to disk when the dataframe shape is compatible."""
        if dataframe.empty or dataframe.shape[1] < 2:
            return None

        chart_type = self._resolve_chart_type(dataframe, requested_chart_type)
        if chart_type == "none":
            return None

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / f"{slugify(question)}-{chart_type}.png"

        x_col = dataframe.columns[0]
        y_col = dataframe.columns[1]

        plt.style.use("seaborn-v0_8-whitegrid")
        fig, ax = plt.subplots(figsize=(9, 5))

        if chart_type == "line":
            ax.plot(dataframe[x_col], dataframe[y_col], marker="o", color="#0b6e4f", linewidth=2.2)
        else:
            ax.bar(dataframe[x_col].astype(str), dataframe[y_col], color="#1f77b4")
            ax.tick_params(axis="x", rotation=45)

        ax.set_title(question, fontsize=12, pad=12)
        ax.set_xlabel(str(x_col))
        ax.set_ylabel(str(y_col))
        fig.tight_layout()
        fig.savefig(output_path, dpi=160)
        plt.close(fig)
        return str(output_path)

    @staticmethod
    def _resolve_chart_type(dataframe: pd.DataFrame, requested_chart_type: str) -> str:
        x_col = dataframe.columns[0]
        y_col = dataframe.columns[1]
        if not is_numeric_dtype(dataframe[y_col]):
            return "none"

        if requested_chart_type == "line":
            return "line"
        if requested_chart_type == "bar":
            return "bar"

        if "year" in str(x_col).lower():
            return "line"
        if dataframe.shape[0] <= 20:
            return "bar"
        return "none"
