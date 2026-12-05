
import pandas as pd
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://postgres:pink20@localhost:5432/ai_sql_analyst"

engine = create_engine(DATABASE_URL)


def execute_query(query):
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))

            df = pd.DataFrame(
                result.fetchall(),
                columns=result.keys()
            )

        return {
            "success": True,
            "data": df,
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "error": str(e)
        }


if __name__ == "__main__":
    test_query = "SELECT * FROM products LIMIT 3;"
    output = execute_query(test_query)

    if output["success"]:
        print(output["data"])
    else:
        print("Database error:", output["error"])
