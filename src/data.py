
import pandas as pd
import os


def read_orders(path="data/raw/orders.csv"):
    return pd.read_csv(path)


def read_tickets(path="data/raw/tickets.csv"):
    return pd.read_csv(path)


def audit_orders(df):
    audit = {
        "shape": df.shape,
        "data_types": df.dtypes.astype(str),
        "missing_values": df.isnull().sum(),
        "duplicate_rows": df.duplicated().sum(),
        "numeric_summary": df.describe()
    }
    return audit


def clean_orders(df):

    # Work on a copy to preserve the original dataset
    df = df.copy()

    # 1. Remove exact duplicate rows
    df = df.drop_duplicates(keep="first")

    # 2. Convert order_date into datetime
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        format="%d-%m-%Y",
        errors="raise"
    )

    # 3. Fill missing restaurant ratings with median
    rating_median = df["restaurant_rating"].median()
    df["restaurant_rating"] = df["restaurant_rating"].fillna(rating_median)

    # 4. Fill missing customer ages with median
    age_median = df["customer_age"].median()
    df["customer_age"] = df["customer_age"].fillna(age_median)

    # 5. Identify high-value orders using the IQR method
    Q1 = df["order_value_inr"].quantile(0.25)
    Q3 = df["order_value_inr"].quantile(0.75)
    IQR = Q3 - Q1

    upper_bound = Q3 + 1.5 * IQR

    df["is_high_value_order"] = df["order_value_inr"] > upper_bound

    return df


if __name__ == "__main__":

    orders = read_orders()
    cleaned = clean_orders(orders)

    os.makedirs("data/processed", exist_ok=True)

    cleaned.to_csv(
        "data/processed/orders_clean.csv",
        index=False
    )

    print("Original shape:", orders.shape)
    print("Cleaned shape:", cleaned.shape)
    print("Remaining duplicates:", cleaned.duplicated().sum())
    print("Missing values:", cleaned.isnull().sum().sum())
    print("Duplicate order IDs:", cleaned["order_id"].duplicated().sum())
    print("High-value orders:", cleaned["is_high_value_order"].sum())
    print("Date data type:", cleaned["order_date"].dtype)

    print("\nCleaned dataset saved successfully.")
