
import pandas as pd

from csv_query_engine import execute_csv_query

sample_data = pd.DataFrame({
    "Product": ["Laptop", "Headphones", "Shoes"],
    "Category": ["Electronics", "Electronics", "Fashion"],
    "Price": [65000, 3000, 4500]
})

query = """
SELECT Product, Price
FROM uploaded_data
ORDER BY Price DESC
LIMIT 5
"""

result = execute_csv_query(sample_data, query)

if result["success"]:
    print("Query executed successfully!")
    print("\nSQL:")
    print(result["sql"])
    print("\nResults:")
    print(result["data"])
else:
    print("Query failed:", result["error"])
