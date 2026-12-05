from pathlib import Path

import pandas as pd

base_dir = Path(__file__).resolve().parent
folders_to_check = [
    Path(r"C:\Users\Archita Shrivastava\Downloads"),
    base_dir / "data",
]

expected_files = [
    "Customers_.csv",
    "Products.csv",
    "Orders.csv",
]

loaded_data = {}

for folder in folders_to_check:
    for name in expected_files:
        csv_path = folder / name
        if csv_path.exists():
            key = name.replace(".csv", "")
            try:
                loaded_data[key] = pd.read_csv(csv_path)
                print(f"\n=== {key} ===")
                print(loaded_data[key].head())
                print(loaded_data[key].shape)
            except pd.errors.EmptyDataError:
                print(f"The file '{csv_path.name}' is empty. Add data to it before running this script again.")

Customers_ = loaded_data.get("Customers_")
Products = loaded_data.get("Products")
Orders = loaded_data.get("Orders")

if not loaded_data:
    print("No CSV files were found in the project folder or Downloads folder.")
    raise SystemExit

print("\n--- Missing Values ---")

for name, df in {"Customers": Customers_, "Products": Products, "Orders": Orders}.items():
    if df is None:
        print(f"{name}: file not found")
    else:
        print(f"{name}:")
        print(df.isnull().sum())

print("\n--- Duplicate Rows ---")

for name, df in {"Customers": Customers_, "Products": Products, "Orders": Orders}.items():
    if df is None:
        print(f"{name}: file not found")
    else:
        print(f"{name}: {df.duplicated().sum()}")

print("\n--- Data Types ---")

for name, df in {"Customers": Customers_, "Products": Products, "Orders": Orders}.items():
    if df is None:
        print(f"{name}: file not found")
    else:
        print(f"\n{name}:")
        print(df.dtypes)
