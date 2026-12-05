from sql_validator import validate_sql


queries = [
    """
    SELECT *
    FROM products;
    """,

    """
    SELECT
        p.product_name,
        SUM(o.quantity * p.price) AS revenue
    FROM orders o
    JOIN products p
        ON o.product_id = p.product_id
    GROUP BY p.product_name
    ORDER BY revenue DESC;
    """,

    """
    DROP TABLE products;
    """,

    """
    DELETE FROM orders;
    """
]


for query in queries:

    valid, message = validate_sql(query)

    print("\nQuery:")
    print(query.strip())

    print("Valid:", valid)
    print("Message:", message)