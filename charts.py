from __future__ import annotations
import matplotlib.pyplot as plt
import pandas as pd


def build_numeric_histogram(df: pd.DataFrame, column: str):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    df[column].dropna().plot(kind="hist", bins=20, ax=ax)
    ax.set_title(f"Distribution of {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Frequency")
    fig.tight_layout()
    return fig


def build_top_categories_bar(df: pd.DataFrame, column: str):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    counts = df[column].value_counts(dropna=True).head(10)
    counts.plot(kind="bar", ax=ax)
    ax.set_title(f"Top Categories in {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Count")
    fig.tight_layout()
    return fig


def build_missing_values_bar(missing_summary: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    top_missing = missing_summary.head(10).sort_values(by="missing_pct", ascending=True)
    ax.barh(top_missing["column"], top_missing["missing_pct"])
    ax.set_title("Columns with Highest Missing Data")
    ax.set_xlabel("Missing %")
    fig.tight_layout()
    return fig