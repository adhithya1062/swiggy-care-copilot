
import pandas as pd

from src.tools import get_order_details, check_delay_compensation
from src.text import classify_ticket
from src.rag import retrieve
from src.predict import predict_one


def test_order_details():
    result = get_order_details("ORD000266")

    assert result["order_id"] == "ORD000266"
    assert result["delay_min"] == 104.0
    assert result["city"] == "Bengaluru"


def test_delay_compensation():
    result = check_delay_compensation("ORD000266")

    assert result["compensation_inr"] == 100
    assert result["policy_id"] == "P01"


def test_ticket_classification():
    result = classify_ticket(
        "My order has not arrived and it is late"
    )

    assert result["category"] == "late_delivery"
    assert 0 <= result["confidence"] <= 1


def test_policy_retrieval():
    results = retrieve(
        "How long does a UPI refund take?",
        k=1
    )

    assert len(results) == 1
    assert results[0]["policy_id"] == "P02"


def test_refund_risk_prediction():
    orders = pd.read_csv("data/processed/orders_clean.csv")
    order = orders.iloc[0].to_dict()

    result = predict_one(order, version="model_v2")

    assert "refund_probability" in result
    assert 0 <= result["refund_probability"] <= 1
