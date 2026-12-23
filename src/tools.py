
import re
import pandas as pd

from pathlib import Path
from src.predict import predict_one
from src.rag import retrieve

ROOT = Path(__file__).resolve().parents[1]
ORDERS_PATH = ROOT / "data" / "processed" / "orders_clean.csv"


def get_order_details(order_id):
    """Return required details for a valid order ID."""

    if not isinstance(order_id, str) or not re.fullmatch(
        r"ORD\d{6}", order_id.strip()
    ):
        return {"error": "Invalid order ID. Expected ORD followed by six digits."}

    orders = pd.read_csv(ORDERS_PATH)

    match = orders[orders["order_id"] == order_id.strip()]

    if match.empty:
        return {"error": f"Order {order_id} was not found."}

    order = match.iloc[0]

    delay = (
        float(order["actual_delivery_min"])
        - float(order["promised_eta_min"])
    )

    return {
        "order_id": order["order_id"],
        "city": order["city"],
        "payment_mode": order["payment_mode"],
        "promised_eta_min": float(order["promised_eta_min"]),
        "actual_delivery_min": float(order["actual_delivery_min"]),
        "delay_min": max(0, delay),
        "order_value_inr": float(order["order_value_inr"]),
        "membership_level": order["membership_level"]
    }


def check_delay_compensation(order_id):
    """Apply P01 late-delivery compensation thresholds."""

    details = get_order_details(order_id)

    if "error" in details:
        return details

    delay = details["delay_min"]

    if delay >= 60:
        compensation = 100
    elif delay >= 30:
        compensation = 50
    else:
        compensation = 0

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": compensation,
        "policy_id": "P01"
    }


def predict_refund_risk(order_id):
    """Predict refund risk using the Part B champion model."""

    details = get_order_details(order_id)

    if "error" in details:
        return details

    orders = pd.read_csv(ORDERS_PATH)
    match = orders[orders["order_id"] == order_id]

    order = match.iloc[0].to_dict()

    prediction = predict_one(order, version="model_v2")

    probability = prediction["refund_probability"]
    threshold = prediction["risk_threshold"]

    return {
        "order_id": order_id,
        "refund_probability": probability,
        "at_or_above_risk_threshold": probability >= threshold,
        "risk_threshold": threshold
    }


def search_policy(query):
    """Return the top three relevant policy retrieval results."""

    if not isinstance(query, str) or not query.strip():
        return []

    return retrieve(query, k=3, chunk_type="section")
