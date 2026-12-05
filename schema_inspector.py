from sqlalchemy import create_engine, inspect

DATABASE_URL = "postgresql://postgres:pink20@localhost:5432/ai_sql_analyst"

engine = create_engine(DATABASE_URL)


def get_schema():
    inspector = inspect(engine)

    schema = {}

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)

        schema[table_name] = [
            {
                "column": column["name"],
                "type": str(column["type"])
            }
            for column in columns
        ]

    return schema


if __name__ == "__main__":
    database_schema = get_schema()

    for table, columns in database_schema.items():
        print(f"\n--- {table} ---")

        for column in columns:
            print(f"{column['column']} : {column['type']}")