import os
from dotenv import load_dotenv
from groq import Groq

from sql_validator import validate_sql
from sql_executor import execute_query
from visualizer import create_visualization
from insight_generator import generate_insight

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


MODEL_NAME = "openai/gpt-oss-120b"


def generate_sql(
    question,
    schema,
    validation_error=None,
    dialect="postgresql",
    table_name=None
):
    """
    Generate a read-only SQL query using Groq.

    Supports:
    - PostgreSQL for the existing database workflow
    - SQLite for uploaded CSV data
    """

    table_instruction = ""

    if table_name:
        table_instruction = f"""
The table name you must query is: {table_name}
Use this exact table name in your SQL query.
"""

    system_prompt = f"""
You are an expert SQL query generator for an AI Data Analyst.

Database dialect: {dialect}

Available database schema:
{schema}

{table_instruction}

Rules:
1. Generate exactly one SQL query.
2. Only generate read-only SELECT queries.
3. Use only tables and columns present in the schema.
4. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, or other data-modifying statements.
5. Do not invent table names or column names.
6. Return only the SQL query.
7. Do not include explanations or Markdown code fences.
8. Use syntax compatible with the specified database dialect.
"""

    if validation_error:
        system_prompt += f"""

The previous query failed validation or execution.

Error:
{validation_error}

Generate a corrected query that fixes the error while
following all the original rules.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0
    )

    sql = response.choices[0].message.content.strip()

    # Remove Markdown code fences if the model includes them.
    if sql.startswith("```"):
        lines = sql.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        sql = "\n".join(lines).strip()

    return sql
