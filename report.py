from __future__ import annotations

from analyzer import AnalysisResult


def build_report(result: AnalysisResult, observations: list[str]) -> str:
    lines: list[str] = []

    lines.append("# SheetSignal Report")
    lines.append("")
    lines.append("## Dataset Overview")
    lines.append(f"- Rows: {result.row_count:,}")
    lines.append(f"- Columns: {result.column_count}")
    lines.append(f"- Numeric columns: {len(result.numeric_columns)}")
    lines.append(f"- Categorical columns: {len(result.categorical_columns)}")
    lines.append(f"- Datetime-like columns: {len(result.datetime_columns)}")
    lines.append(f"- Duplicate rows: {result.duplicate_count:,}")
    lines.append("")
    lines.append("## Key Observations")

    for item in observations:
        lines.append(f"- {item}")

    lines.append("")
    lines.append("## Missing Data Summary")
    for _, row in result.missing_summary.head(10).iterrows():
        lines.append(
            f"- {row['column']}: {row['missing_count']} missing values ({row['missing_pct']}%)"
        )
    
    lines.append("")
    lines.append("## Recommended Next Steps")

    if result.duplicate_count > 0:
        lines.append("- Introduce automated duplicate detection before reporting.")

    if result.missing_summary["missing_pct"].max() > 20:
        lines.append("- Implement validation rules to reduce missing data in critical fields.")

    lines.append("- Automate weekly reporting to eliminate manual spreadsheet processing.")
    lines.append("- Standardise key fields (e.g. status, source) to improve consistency.")

    return "\n".join(lines)