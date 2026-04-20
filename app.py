from __future__ import annotations
import streamlit as st

from analyzer import analyse_dataframe, load_dataframe, is_identifier_like
from charts import build_missing_values_bar, build_numeric_histogram, build_top_categories_bar
from insights import generate_observations
from report import build_report

st.set_page_config(
    page_title="SheetSignal",
    page_icon="📊",
    layout="wide",
)

st.title("📊 SheetSignal")
st.subheader("Upload a spreadsheet and get instant business insights")

st.write(
    "Analyse CSV or Excel files to uncover data quality issues, trends, and useful observations in seconds."
)

uploaded_file = st.file_uploader("Upload a CSV or XLSX file", type=["csv", "xlsx"])

if uploaded_file is not None:
    try:
        df = load_dataframe(uploaded_file)
        result = analyse_dataframe(df)
        observations = generate_observations(result)
        report_text = build_report(result, observations)

        # --- TOP STRIP ---
        st.markdown("## Overview")

        col1, col2, col3, col4, col5, col6 = st.columns([1,1,1,1,1,1.5])

        col1.metric("Rows", f"{result.row_count:,}")
        col2.metric("Columns", f"{result.column_count}")
        col3.metric("Duplicates", f"{result.duplicate_count:,}")
        col4.metric("Missing", f"{result.total_missing_cells:,}")
        col5.metric("Score", f"{result.quality_score}/100")

        with col6:
            st.download_button(
                label="Download Report",
                data=report_text,
                file_name="sheetsignal_report.md",
                mime="text/markdown",
            )

        # verdict
        if result.quality_score >= 85:
            st.success("Strong dataset with minor issues.")
        elif result.quality_score >= 65:
            st.warning("Moderate data quality. Some issues may impact reporting.")
        else:
            st.error("Low data quality. Significant issues detected.")

        # --- CORE CONTENT ---
        left, right = st.columns([1,1.2])

        # LEFT = insight + action
        with left:
            st.markdown("### Key Insights")

            if result.missing_summary["missing_pct"].max() > 20:
                st.write("• High missing data in a key column")

            if result.duplicate_count > 0:
                st.write("• Duplicate records may distort reporting")

            if result.categorical_columns:
                st.write("• Pipeline distribution patterns detected")

            st.markdown("### Suggested Actions")

            st.write("• Automate spreadsheet processing")
            st.write("• Standardise key fields")

            if result.duplicate_count > 0:
                st.write("• Add duplicate detection")

            if result.missing_summary["missing_pct"].max() > 20:
                st.write("• Reduce missing data in key fields")

        # RIGHT = charts (this is the visual hook)
        with right:
            if result.numeric_columns:
                st.pyplot(build_numeric_histogram(df, result.numeric_columns[0]))

            if result.categorical_columns:
                priority_keywords = ["stage", "status", "source", "recruiter", "client", "region"]
                suitable_cat = None

                for col in result.categorical_columns:
                    if is_identifier_like(df[col]):
                        continue

                    unique_count = df[col].nunique(dropna=True)

                    if 2 <= unique_count <= 15:
                        suitable_cat = col

                        for keyword in priority_keywords:
                            if keyword in col.lower():
                                suitable_cat = col
                                break

                        break

                if suitable_cat:
                    st.pyplot(build_top_categories_bar(df, suitable_cat))

        # --- COLLAPSIBLE DETAILS ---
        with st.expander("Detailed Observations"):
            for item in observations:
                st.write(f"• {item}")

        with st.expander("Data Quality Breakdown"):
            st.dataframe(result.missing_summary, use_container_width=True)

        with st.expander("Raw Data Preview"):
            st.dataframe(df.head(20), use_container_width=True)

    except Exception as exc:
        st.error(f"Something went wrong while analysing the file: {exc}")