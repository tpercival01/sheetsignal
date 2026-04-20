from __future__ import annotations

import pandas as pd

from analyzer import AnalysisResult


def generate_observations(result: AnalysisResult) -> list[str]:
    df = result.df
    observations: list[str] = []

    observations.append(
        f"The dataset contains {result.row_count:,} rows and {result.column_count} columns."
    )

    if result.duplicate_count > 0:
        observations.append(
            f"There are {result.duplicate_count:,} duplicate rows that may need review."
        )

    high_missing = result.missing_summary[result.missing_summary["missing_pct"] > 20]
    if not high_missing.empty:
        top_missing = high_missing.iloc[0]
        observations.append(
            f"The column '{top_missing['column']}' has {top_missing['missing_pct']}% missing values, which may affect reporting quality."
        )

    if result.numeric_columns:
        numeric_means = df[result.numeric_columns].mean(numeric_only=True).sort_values(ascending=False)
        top_metric = numeric_means.index[0]
        observations.append(
            f"Among numeric fields, '{top_metric}' has the highest average value at {numeric_means.iloc[0]:,.2f}."
        )

    if "recruiter" in df.columns:
        vc = df["recruiter"].value_counts()
        if not vc.empty:
            top_share = vc.iloc[0] / len(df)
            if top_share > 0.4:
                observations.append(
                    f"One recruiter is responsible for {top_share:.0%} of records, which may indicate workload imbalance."
                )

    if result.categorical_columns:
        best_cat = None
        best_unique = 0

        for col in result.categorical_columns:
            unique_count = df[col].nunique(dropna=True)
            if 1 < unique_count <= 20 and unique_count > best_unique:
                best_cat = col
                best_unique = unique_count

        if best_cat:
            vc = df[best_cat].value_counts(dropna=True)
            top_value = vc.idxmax()
            top_share = vc.max() / len(df)

            if top_share > 0.3:
                observations.append(
                    f"The dataset is heavily weighted towards '{top_value}' in '{best_cat}', which may indicate imbalance in the pipeline."
                )

    if result.missing_summary["missing_pct"].max() > 20:
        observations.append(
            "Significant missing data may reduce the reliability of reports. Cleaning or validation rules would improve accuracy."
        )

    if result.duplicate_count > 0:
        observations.append(
            "Duplicate records suggest repeated manual entry. Automating data ingestion could eliminate this issue."
        )

    if result.categorical_columns:
        for col in result.categorical_columns:
            vc = df[col].value_counts(dropna=True)
            if not vc.empty:
                top_share = vc.iloc[0] / len(df)
                if top_share > 0.4:
                    observations.append(
                        f"The column '{col}' is heavily concentrated in a single value, which may indicate imbalance or reliance on a single category."
                    )
                    break

    return observations