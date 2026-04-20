from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Any

import pandas as pd


@dataclass
class AnalysisResult:
    df: pd.DataFrame
    row_count: int
    column_count: int
    numeric_columns: list[str]
    categorical_columns: list[str]
    datetime_columns: list[str]
    missing_summary: pd.DataFrame
    duplicate_count: int
    total_missing_cells: int
    quality_score: int


def load_dataframe(uploaded_file: Any) -> pd.DataFrame:
    name = uploaded_file.name.lower()

    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif name.endswith(".xlsx"):
        file_bytes = uploaded_file.read()
        df = pd.read_excel(BytesIO(file_bytes))
    else:
        raise ValueError("Unsupported file type. Please upload a CSV or XLSX file.")

    df.columns = [str(col).strip() for col in df.columns]
    return df


def detect_datetime_columns(df: pd.DataFrame) -> list[str]:
    datetime_cols: list[str] = []

    for col in df.columns:
        if df[col].dtype == "object":
            parsed = pd.to_datetime(df[col], errors="coerce")
            success_rate = parsed.notna().mean()
            non_null = df[col].dropna()
            if len(non_null) > 0:
                success_rate = pd.to_datetime(non_null, errors="coerce").notna().mean()
                if success_rate > 0.5:
                    datetime_cols.append(col)

    return datetime_cols

def is_identifier_like(series: pd.Series) -> bool:
    non_null = series.dropna()
    if len(non_null) == 0:
        return False

    unique_ratio = non_null.nunique() / len(non_null)

    return unique_ratio > 0.8


def analyse_dataframe(df: pd.DataFrame) -> AnalysisResult:
    numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_columns = df.select_dtypes(include=["object", "category"]).columns.tolist()
    datetime_columns = detect_datetime_columns(df)

    missing_summary = pd.DataFrame({
        "column": df.columns,
        "missing_count": df.isna().sum().values,
        "missing_pct": (df.isna().mean().values * 100).round(2),
    }).sort_values(by="missing_pct", ascending=False)

    duplicate_count = int(df.duplicated().sum())

    total_missing_cells = int(df.isna().sum().sum())
    missing_ratio = total_missing_cells / (len(df) * len(df.columns))

    score = 100

    score -= int(missing_ratio * 60)

    duplicate_ratio = duplicate_count / len(df) if len(df) else 0
    score -= int(duplicate_ratio * 25)

    if (missing_summary["missing_pct"] > 20).any():
        score -= 10

    score = max(0, min(100, score))

    return AnalysisResult(
        df=df,
        row_count=len(df),
        column_count=len(df.columns),
        numeric_columns=numeric_columns,
        categorical_columns=categorical_columns,
        datetime_columns=datetime_columns,
        missing_summary=missing_summary,
        duplicate_count=duplicate_count,
        total_missing_cells=total_missing_cells,
        quality_score=score
    )