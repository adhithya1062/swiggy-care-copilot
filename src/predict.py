
import os
import sys
import joblib
import pandas as pd
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from features import build_features


MODEL_DIR = "models"
DATA_DIR = "data/processed"

registry = joblib.load(
    os.path.join(MODEL_DIR, "model_registry.pkl")
)

FEATURE_COLUMNS = registry["feature_columns"]

with open(os.path.join(MODEL_DIR, "risk_threshold.txt")) as f:
    RISK_THRESHOLD = float(f.read().strip())


def load_model(version="model_v2"):

    if version not in ["model_v1", "model_v2"]:
        raise ValueError("Use model_v1 or model_v2.")

    return joblib.load(
        os.path.join(MODEL_DIR, version + ".pkl")
    )


def load_segmenter():

    return joblib.load(
        os.path.join(MODEL_DIR, "segmenter.pkl")
    )


def prepare_features(df, segmenter, segment_map):

    df = df.copy()

    df["order_date"] = pd.to_datetime(df["order_date"])

    raw_categories = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    if all(col in df.columns for col in raw_categories):
        df = build_features(df)

    # Reuse saved customer segments
    df["customer_id"] = df["customer_id"].astype(str)

    df["segment"] = df["customer_id"].map(segment_map)

    # Handle customers not present in the saved mapping
    unknown = df["segment"].isna()

    if unknown.any():

        segment_features = segmenter["features"]

        customer_data = df.loc[
            unknown, segment_features
        ].copy()

        customer_scaled = segmenter["scaler"].transform(
            customer_data
        )

        predicted_segments = segmenter["model"].predict(
            customer_scaled
        )

        df.loc[unknown, "segment"] = predicted_segments

    df["segment"] = df["segment"].astype(int)

    # One-hot encode segment
    for i in range(3):
        df[f"segment_{i}"] = (
            df["segment"] == i
        ).astype(int)

    # Match training feature columns
    for column in FEATURE_COLUMNS:

        if column not in df.columns:
            df[column] = 0

    X = df[FEATURE_COLUMNS].copy()

    X = X.apply(pd.to_numeric, errors="coerce")
    X = X.fillna(0)

    return X


def load_segment_mapping():

    mapping = pd.read_csv(
        os.path.join(DATA_DIR, "customer_segments.csv")
    )

    mapping["customer_id"] = mapping["customer_id"].astype(str)

    return dict(
        zip(mapping["customer_id"], mapping["segment"])
    )


def predict_one(order_dict, version="model_v2"):

    model = load_model(version)
    segmenter = load_segmenter()
    segment_map = load_segment_mapping()

    order_df = pd.DataFrame([order_dict])

    X = prepare_features(
        order_df,
        segmenter,
        segment_map
    )

    probability = float(
        model.predict_proba(X)[0, 1]
    )

    risk = (
        "High Risk"
        if probability >= RISK_THRESHOLD
        else "Low Risk"
    )

    return {
        "refund_probability": probability,
        "risk_prediction": risk,
        "risk_threshold": RISK_THRESHOLD,
        "model_version": version
    }


def predict_batch(input_csv, output_csv):

    print("Loading orders...")

    df = pd.read_csv(input_csv)

    print("Orders loaded:", len(df))

    # Load models only once
    model = load_model("model_v2")
    segmenter = load_segmenter()
    segment_map = load_segment_mapping()

    print("Preparing features...")

    X = prepare_features(
        df,
        segmenter,
        segment_map
    )

    print("Predicting refund probabilities...")

    probabilities = model.predict_proba(X)[:, 1]

    results = df.copy()

    results["refund_probability"] = probabilities

    results["risk_prediction"] = np.where(
        probabilities >= RISK_THRESHOLD,
        "High Risk",
        "Low Risk"
    )

    results["risk_threshold"] = RISK_THRESHOLD
    results["model_version"] = "model_v2"

    os.makedirs(
        os.path.dirname(output_csv) or ".",
        exist_ok=True
    )

    results.to_csv(output_csv, index=False)

    print("\nBatch prediction completed.")
    print("Orders processed:", len(results))
    print("High-risk orders:", (probabilities >= RISK_THRESHOLD).sum())
    print("Output saved to:", output_csv)

    return results


if __name__ == "__main__":

    print("Refund Risk Prediction Module")
    print("Champion model:", registry["model_v2"])
    print("Risk threshold:", RISK_THRESHOLD)
