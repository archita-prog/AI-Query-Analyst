from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DOWNLOADS_DIR = Path.home() / "Downloads"
DATABASE_URL = "postgresql://postgres:pink20@localhost:5432/ai_sql_analyst"

EXPECTED_FILES = [
    "Customers_.csv",
    "Products.csv",
    "Orders.csv",
]

engine = create_engine(DATABASE_URL)


def find_csv_files():
    found = []

    for folder in [DATA_DIR, DOWNLOADS_DIR]:
        if not folder.exists():
            continue

        for filename in EXPECTED_FILES:
            path = folder / filename
            if path.exists():
                found.append(path)

        if not found:
            for csv_path in sorted(folder.glob("*.csv")):
                name = csv_path.stem.lower()
                if any(target in name for target in ("customers", "products", "orders", "ecommerce")):
                    found.append(csv_path)

    seen = set()
    unique_files = []
    for path in found:
        if path not in seen:
            seen.add(path)
            unique_files.append(path)

    return unique_files


def load_csv_tables():
    csv_files = find_csv_files()
    if not csv_files:
        raise FileNotFoundError(
            f"No matching CSV files were found in {DATA_DIR} or {DOWNLOADS_DIR}. "
            "Expected files: Customers_.csv, Products.csv, Orders.csv"
        )

    loaded_tables = []

    for csv_path in csv_files:
        table_name = csv_path.stem.lower().replace(" ", "_")

        try:
            df = pd.read_csv(csv_path)
        except pd.errors.EmptyDataError:
            print(f"Skipping {csv_path.name}: the file is empty.")
            continue

        if df.empty:
            print(f"Skipping {csv_path.name}: it contains no rows.")
            continue

        df.to_sql(table_name, engine, if_exists="replace", index=False)
        loaded_tables.append((table_name, len(df)))

    if not loaded_tables:
        raise ValueError("No non-empty CSV files were found to load into PostgreSQL.")

    return loaded_tables


if __name__ == "__main__":
    try:
        tables = load_csv_tables()
    except (FileNotFoundError, ValueError) as exc:
        print(exc)
        raise SystemExit(1)

    for table_name, row_count in tables:
        print(f"{table_name} table loaded: {row_count}")

    print("All available data loaded successfully!")