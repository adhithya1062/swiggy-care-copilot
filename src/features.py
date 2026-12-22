
import pandas as pd
import os


def build_features(df):

    df = df.copy()

    # Date-based features
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek
    df["is_weekend"] = (df["order_dayofweek"] >= 5).astype(int)

    # Delivery-related features
    df["delay_min"] = (
        df["actual_delivery_min"] - df["promised_eta_min"]
    )

    df["delay_ratio"] = (
        df["delay_min"] / df["promised_eta_min"]
    )

    # Order value per item
    df["value_per_item"] = (
        df["order_value_inr"] / df["items_count"]
    )

    # Delivery distance categories
    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=[0, 2, 5, 10, 15],
        labels=["Short", "Medium", "Long", "Very Long"],
        include_lowest=True
    )

    # Membership encoding
    membership_map = {
        "Basic": 0,
        "Silver": 1,
        "Gold": 2
    }

    df["membership_level_code"] = (
        df["membership_level"].map(membership_map)
    )

    # One-hot encoding
    categorical_columns = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    df = pd.get_dummies(
        df,
        columns=categorical_columns,
        dtype=int
    )

    return df


if __name__ == "__main__":

    os.makedirs("data/processed", exist_ok=True)

    orders = pd.read_csv(
        "data/processed/orders_clean.csv",
        parse_dates=["order_date"]
    )

    features = build_features(orders)

    features.to_csv(
        "data/processed/orders_features.csv",
        index=False
    )

    print("Original cleaned shape:", orders.shape)
    print("Feature dataset shape:", features.shape)
    print("Missing values:", features.isnull().sum().sum())
    print("\nNew features:")
    print([
        "order_month",
        "order_dayofweek",
        "is_weekend",
        "delay_min",
        "delay_ratio",
        "value_per_item",
        "distance_band",
        "membership_level_code"
    ])

    print("\nDistance band distribution:")
    print(features["distance_band"].value_counts())

    print("\nFeature dataset saved successfully.")
