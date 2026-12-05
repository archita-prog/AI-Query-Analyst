import matplotlib.pyplot as plt


def create_visualization(df, title="Query Result"):

    if df.empty:
        print("No data available for visualization.")
        return

    # We need at least one numeric column
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if not numeric_columns:
        print("No numeric columns found. Visualization skipped.")
        return

    # If there is a categorical column, use it for the X-axis
    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    value_column = numeric_columns[-1]

    if categorical_columns:

        category_column = categorical_columns[0]

        plt.figure(figsize=(8, 5))

        plt.bar(
            df[category_column].astype(str),
            df[value_column]
        )

        plt.xlabel(category_column)
        plt.ylabel(value_column)
        plt.title(title)

        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.show()

    else:

        plt.figure(figsize=(8, 5))

        plt.plot(df[value_column])

        plt.xlabel("Index")
        plt.ylabel(value_column)
        plt.title(title)

        plt.tight_layout()

        plt.show()


if __name__ == "__main__":

    # Simple test
    import pandas as pd

    test_data = pd.DataFrame({
        "product_name": [
            "Laptop",
            "Headphones",
            "Shoes"
        ],
        "revenue": [
            65000,
            6000,
            4500
        ]
    })

    create_visualization(
        test_data,
        "Revenue by Product"
    )