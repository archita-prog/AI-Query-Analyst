
import pandas as pd


def profile_data(df: pd.DataFrame) -> dict:
    """Analyze a DataFrame and return a data-quality report."""

    missing_values = df.isnull().sum()
    duplicate_rows = int(df.duplicated().sum())

    column_report = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": missing_values.values,
        "Missing (%)": (
            missing_values.values / max(len(df), 1) * 100
        ).round(2),
        "Unique Values": df.nunique().values
    })

    # Statistical analysis for numeric columns
    numeric_columns = df.select_dtypes(
        include="number"
    )

    if not numeric_columns.empty:
        statistics = numeric_columns.describe().T.reset_index()
        statistics = statistics.rename(
            columns={"index": "Column"}
        )
        statistics = statistics.round(2)
    else:
        statistics = pd.DataFrame(
            columns=[
                "Column", "count", "mean", "std",
                "min", "25%", "50%", "75%", "max"
            ]
        )

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "duplicate_rows": duplicate_rows,
        "missing_cells": int(missing_values.sum()),
        "column_report": column_report,
        "statistics": statistics
    }
