
import re
import sqlite3
import pandas as pd


def dataframe_to_sqlite(df: pd.DataFrame, table_name: str = "uploaded_data"):
    """Load a DataFrame into an in-memory SQLite database."""

    connection = sqlite3.connect(":memory:")

    # Use a fixed table name rather than accepting arbitrary SQL identifiers.
    df.to_sql(table_name, connection, index=False, if_exists="replace")

    return connection


def validate_read_only_sql(query: str) -> tuple[bool, str]:
    """Allow a single read-only SELECT query."""

    query = query.strip()

    # Remove optional SQL code fences returned by an LLM.
    query = re.sub(r"^```(?:sql)?\s*", "", query, flags=re.IGNORECASE)
    query = re.sub(r"\s*```$", "", query)

    if not query:
        return False, "The SQL query is empty."

    # Permit one optional trailing semicolon, but no multiple statements.
    normalized = query.rstrip()
    if normalized.endswith(";"):
        normalized = normalized[:-1].rstrip()

    if ";" in normalized:
        return False, "Multiple SQL statements are not allowed."

    if not re.match(r"^SELECT\b", normalized, flags=re.IGNORECASE):
        return False, "Only SELECT queries are allowed."

    # Block write operations and common SQLite administrative features.
    forbidden = re.compile(
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|"
        r"ATTACH|DETACH|PRAGMA|VACUUM|REINDEX|"
        r"BEGIN|COMMIT|ROLLBACK|SAVEPOINT|RELEASE)\b"
        r"|--|/\*|\*/",
        flags=re.IGNORECASE
    )

    if forbidden.search(normalized):
        return False, "The query contains a prohibited SQL operation."

    return True, normalized


def execute_csv_query(
    df: pd.DataFrame,
    query: str,
    table_name: str = "uploaded_data"
) -> dict:
    """Validate and execute a read-only query against a CSV DataFrame."""

    is_valid, message = validate_read_only_sql(query)

    if not is_valid:
        return {
            "success": False,
            "sql": query,
            "data": None,
            "error": message
        }

    connection = None

    try:
        connection = dataframe_to_sqlite(df, table_name)

        # SQLite authorizer: allow read-only SELECT operations only.
        def authorize(action, arg1, arg2, database, trigger):
            allowed_actions = {
                sqlite3.SQLITE_SELECT,
                sqlite3.SQLITE_READ,
                sqlite3.SQLITE_FUNCTION,
                sqlite3.SQLITE_RECURSIVE
            }

            if action in allowed_actions:
                return sqlite3.SQLITE_OK

            return sqlite3.SQLITE_DENY

        connection.set_authorizer(authorize)

        result = pd.read_sql_query(message, connection)

        return {
            "success": True,
            "sql": message,
            "data": result,
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "sql": query,
            "data": None,
            "error": str(e)
        }

    finally:
        if connection is not None:
            connection.close()
