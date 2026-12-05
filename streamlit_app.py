
import streamlit as st
import pandas as pd

from graph import graph
from data_profiler import profile_data
from dataset_summary import generate_dataset_summary


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI SQL Analyst",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# APPLICATION HEADER
# ==================================================

st.title("📊 AI SQL Analyst")

st.write(
    "An AI-powered data analysis platform for natural-language "
    "SQL queries, CSV profiling, visualizations, and AI insights."
)

st.divider()


# ==================================================
# SECTION 1: AI SQL ANALYST
# ==================================================

st.header("🤖 AI SQL Analyst")

st.write(
    "Ask a question about the data available in your PostgreSQL database."
)

question = st.text_input(
    "Ask a business question",
    placeholder="Which product generated the highest revenue?",
    key="sql_question"
)

if st.button("Analyze with AI", type="primary"):

    if not question.strip():
        st.warning("Please enter a business question.")

    else:
        with st.spinner("Generating and executing SQL..."):

            try:
                result = graph.invoke({
                    "question": question.strip(),
                    "retry_count": 0,
                    "execution_success": False,
                    "execution_error": "",
                    "validation_message": ""
                })

                st.subheader("🧠 Generated SQL")

                sql_query = result.get("sql")

                if sql_query:
                    st.code(sql_query, language="sql")
                else:
                    st.warning("No SQL query was generated.")

                if result.get("execution_success", False):

                    data = result.get("result")

                    st.subheader("📋 Query Results")

                    if data is not None and not data.empty:

                        st.dataframe(
                            data,
                            use_container_width=True,
                            hide_index=True
                        )

                        st.caption(
                            f"{len(data)} rows × {len(data.columns)} columns"
                        )

                        numeric_columns = data.select_dtypes(
                            include="number"
                        ).columns.tolist()

                        if numeric_columns:
                            st.subheader("📈 Query Visualization")

                            chart_data = data.copy()
                            first_column = chart_data.columns[0]

                            if (
                                len(chart_data.columns) > 1
                                and first_column not in numeric_columns
                            ):
                                chart_data = chart_data.set_index(
                                    first_column
                                )

                            st.bar_chart(
                                chart_data[numeric_columns],
                                use_container_width=True
                            )

                    else:
                        st.info("The query returned no rows.")

                    st.subheader("💡 Business Insight")

                    insight = result.get("insight")

                    if insight:
                        st.success(insight)
                    else:
                        st.info("No business insight was generated.")

                else:
                    st.error("The SQL workflow did not complete.")

                    st.write(
                        result.get("execution_error")
                        or result.get("validation_message")
                        or "Please try another question."
                    )

            except Exception as e:
                st.error("An error occurred during SQL analysis.")
                st.exception(e)


st.divider()


# ==================================================
# SECTION 2: CSV UPLOAD AND DATA PROFILING
# ==================================================

st.header("📂 CSV Data Profiler")

st.write(
    "Upload a CSV file to inspect its structure, identify data-quality "
    "issues, calculate statistics, and explore visualizations."
)

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"],
    key="csv_upload"
)


if uploaded_file is not None:

    try:
        # Read CSV independently of PostgreSQL
        df = pd.read_csv(uploaded_file)

        if df.empty or len(df.columns) == 0:
            st.warning("The uploaded CSV contains no data.")
        else:

            # ------------------------------------------
            # DATASET PREVIEW
            # ------------------------------------------

            st.subheader("👀 Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True,
                hide_index=True
            )

            # ------------------------------------------
            # NATURAL-LANGUAGE CSV QUERY
            # ------------------------------------------

            st.subheader("Ask Questions About Your CSV")
            st.write("Ask a question in plain English and get SQL results.")

            csv_question = st.text_input(
                "Your question",
                placeholder="e.g. Which product has the highest price?",
                key="csv_question"
            )

            if st.button("Analyze CSV", key="analyze_csv"):
                if not csv_question.strip():
                    st.warning("Please enter a question first.")
                else:
                    with st.spinner("Generating and executing SQL..."):
                        try:
                            result = graph.invoke({
                                "question": csv_question.strip(),
                                "source": "csv",
                                "dataframe": df,
                                "retry_count": 0,
                                "execution_success": False,
                                "execution_error": "",
                                "validation_message": ""
                            })

                            st.subheader("Generated SQL")
                            st.code(result.get("sql", ""), language="sql")

                            if result.get("execution_success", False):
                                st.subheader("Query Results")
                                query_result = result.get("result")

                                if query_result is not None:
                                    st.dataframe(
                                        query_result,
                                        use_container_width=True
                                    )

                                    if not query_result.empty:
                                        numeric_results = (
                                            query_result.select_dtypes(
                                                include="number"
                                            )
                                        )
                                        if not numeric_results.empty:
                                            st.subheader("Visualization")
                                            st.bar_chart(numeric_results)

                                st.subheader("Business Insight")
                                st.write(
                                    result.get(
                                        "insight",
                                        "No insight generated."
                                    )
                                )
                            else:
                                st.error(
                                    result.get("execution_error")
                                    or result.get("validation_message")
                                    or "The query could not be completed."
                                )

                        except Exception as e:
                            st.error(f"Analysis failed: {e}")

            # ------------------------------------------
            # DATA PROFILE
            # ------------------------------------------

            report = profile_data(df)

            st.subheader("📊 Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Rows",
                f"{report['rows']:,}"
            )

            col2.metric(
                "Total Columns",
                f"{report['columns']:,}"
            )

            col3.metric(
                "Missing Cells",
                f"{report['missing_cells']:,}"
            )

            col4.metric(
                "Duplicate Rows",
                f"{report['duplicate_rows']:,}"
            )

            # ------------------------------------------
            # DATA QUALITY REPORT
            # ------------------------------------------

            st.subheader("🔍 Data Quality Report")

            st.dataframe(
                report["column_report"],
                use_container_width=True,
                hide_index=True
            )

            quality_csv = report["column_report"].to_csv(
                index=False
            )

            st.download_button(
                label="⬇️ Download Data Quality Report",
                data=quality_csv,
                file_name="data_quality_report.csv",
                mime="text/csv",
                key="download_quality_report"
            )

            # ------------------------------------------
            # STATISTICAL ANALYSIS
            # ------------------------------------------

            st.subheader("📐 Statistical Analysis")

            statistics = report["statistics"]

            if not statistics.empty:

                st.dataframe(
                    statistics,
                    use_container_width=True,
                    hide_index=True
                )

                statistics_csv = statistics.to_csv(index=False)

                st.download_button(
                    label="⬇️ Download Statistical Report",
                    data=statistics_csv,
                    file_name="statistical_report.csv",
                    mime="text/csv",
                    key="download_statistics"
                )

            else:
                st.info(
                    "No numeric columns were found for statistical analysis."
                )

            # ------------------------------------------
            # INTERACTIVE VISUALIZATIONS
            # ------------------------------------------

            st.subheader("📈 Interactive Data Visualization")

            chart_type = st.selectbox(
                "Choose a visualization",
                [
                    "Numeric Distribution",
                    "Category Distribution",
                    "Compare Numeric Columns"
                ],
                key="csv_chart_type"
            )

            numeric_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            categorical_columns = df.select_dtypes(
                include=["object", "category", "bool"]
            ).columns.tolist()

            if chart_type == "Numeric Distribution":

                if numeric_columns:

                    selected_column = st.selectbox(
                        "Select a numeric column",
                        numeric_columns,
                        key="numeric_chart_column"
                    )

                    values = df[selected_column].dropna()

                    if not values.empty:
                        st.bar_chart(
                            values.reset_index(drop=True),
                            use_container_width=True
                        )
                    else:
                        st.info(
                            "The selected column has no numeric values."
                        )

                else:
                    st.info("No numeric columns are available.")

            elif chart_type == "Category Distribution":

                if categorical_columns:

                    selected_column = st.selectbox(
                        "Select a category column",
                        categorical_columns,
                        key="category_chart_column"
                    )

                    category_counts = (
                        df[selected_column]
                        .fillna("Missing")
                        .astype(str)
                        .value_counts()
                        .head(15)
                    )

                    if not category_counts.empty:
                        st.bar_chart(
                            category_counts,
                            use_container_width=True
                        )
                    else:
                        st.info("No category values are available.")

                else:
                    st.info("No categorical columns are available.")

            elif chart_type == "Compare Numeric Columns":

                if len(numeric_columns) >= 2:

                    selected_columns = st.multiselect(
                        "Select numeric columns",
                        numeric_columns,
                        default=numeric_columns[:2],
                        key="comparison_columns"
                    )

                    if selected_columns:
                        st.line_chart(
                            df[selected_columns],
                            use_container_width=True
                        )
                    else:
                        st.info("Select at least one numeric column.")

                else:
                    st.info(
                        "At least two numeric columns are required "
                        "for comparison."
                    )

            # ------------------------------------------
            # AI-GENERATED DATASET SUMMARY
            # ------------------------------------------

            st.subheader("🧠 AI Dataset Summary")

            st.write(
                "Generate an AI-written overview of the dataset, "
                "observations, data-quality issues, and suggested analyses."
            )

            if st.button(
                "Generate AI Summary",
                type="primary",
                key="generate_dataset_summary"
            ):

                try:
                    with st.spinner(
                        "Groq AI is analyzing the dataset profile..."
                    ):

                        summary = generate_dataset_summary(
                            df,
                            report
                        )

                    st.markdown(summary)

                except Exception as e:
                    st.error(
                        "Could not generate the AI dataset summary."
                    )
                    st.exception(e)

    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV file is empty.")

    except UnicodeDecodeError:
        st.error(
            "The file encoding could not be read. "
            "Try saving the file as UTF-8 CSV."
        )

    except Exception as e:
        st.error("Could not process the uploaded CSV.")
        st.exception(e)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "AI SQL Analyst | Python • Pandas • PostgreSQL • Groq • "
    "LangGraph • Streamlit"
)
