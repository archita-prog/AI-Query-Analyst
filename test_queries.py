from sql_executor import execute_query


query = """
SELECT
    p.product_name,
    SUM(o.quantity * p.price) AS revenue
FROM orders o
JOIN products p
    ON o.product_id = p.product_id
GROUP BY p.product_name
ORDER BY revenue DESC;
"""


result = execute_query(query)

print("\n--- Query Result ---")
print(result)