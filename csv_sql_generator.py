
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"


def generate_csv_sql(
    question: str,
    df,
    validation_error: str | None = None
) -> str:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY was not found. Check your .env file."
        )

    client = Groq(api_key=api_key)

    schema = "\n".join(
        f"- {column}: {dtype}"
        for column, dtype in df.dtypes.items()
    )

    prompt = f"""
Convert the user's question into one SQLite SELECT query.

The uploaded CSV is available as a table named uploaded_data.

Columns and data types:
{schema}

User question:
{question}

Rules:
- Return only SQL, without explanations or Markdown fences.
- Use only the uploaded_data table and listed columns.
- Generate SQLite-compatible SQL.
- Use SELECT queries only.
- Do not generate INSERT, UPDATE, DELETE, DROP, or other write operations.
- Do not assume columns that are not listed.
- Use LIMIT 100 when the question does not specify a limit and the query returns individual rows.
- For aggregate queries, use appropriate GROUP BY and ORDER BY clauses.
"""

    if validation_error:
        prompt += f"""

The previous SQL query failed.

Error:
{validation_error}

Correct the SQL query using only the available columns.
Return only the corrected SQLite SELECT query.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You generate accurate, read-only SQLite queries "
                    "for CSV data analysis."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    sql = response.choices[0].message.content

    if not sql:
        raise ValueError("The AI did not generate a SQL query.")

    return sql.strip()
