import re


ALLOWED_STATEMENTS = {"SELECT", "WITH"}

BLOCKED_KEYWORDS = {
    "DROP",
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
}


def validate_sql(query):
    """
    Validate SQL before execution.

    Returns:
        (True, "SQL is valid")
        or
        (False, "Reason for rejection")
    """

    query = query.strip()

    if not query:
        return False, "Query is empty."

    # Remove trailing semicolon
    cleaned_query = query.rstrip(";").strip()

    # Get first SQL keyword
    match = re.match(r"^\s*(\w+)", cleaned_query)

    if not match:
        return False, "Unable to identify SQL statement."

    first_keyword = match.group(1).upper()

    # Only allow SELECT or WITH queries
    if first_keyword not in ALLOWED_STATEMENTS:
        return False, f"Only SELECT queries are allowed. Found: {first_keyword}"

    # Block dangerous operations
    upper_query = cleaned_query.upper()

    for keyword in BLOCKED_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_query):
            return False, f"Blocked SQL keyword detected: {keyword}"

    # Prevent multiple statements
    if ";" in cleaned_query:
        return False, "Multiple SQL statements are not allowed."

    return True, "SQL is valid."