
import os

import pandas as pd
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"


def generate_dataset_summary(df: pd.DataFrame, report: dict) -> str:
    """Generate a natural-language summary of a dataset."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY was not found. Check your .env file."
        )

    client = Groq(api_key=api_key)

    # Send a limited sample and profiling results, not the full dataset.
    sample = df.head(10).to_csv(index=False)
    column_report = report["column_report"].to_string(index=False)
    statistics = report["statistics"].to_string(index=False)

    prompt = f"""
You are a data analyst. Analyze the following dataset profile.

Dataset dimensions:
- Rows: {report['rows']}
- Columns: {report['columns']}
- Missing cells: {report['missing_cells']}
- Duplicate rows: {report['duplicate_rows']}

Column quality report:
{column_report}

Numeric statistics:
{statistics}

Sample of up to 10 rows:
{sample}

Write a concise report with these sections:
1. Dataset Overview
2. Key Observations
3. Data Quality Issues
4. Recommended Next Analyses

Only state findings supported by the provided information.
Do not invent trends, causes, or business conclusions.
Mention when the sample is too small to support a conclusion.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful data analyst. "
                    "Base conclusions only on the supplied data."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content or (
        "The AI did not return a summary."
    )
