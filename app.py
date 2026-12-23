
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict
from datetime import datetime

from src.predict import predict_one
from src.ticket_inference import classify_ticket
from src.agent import run_agent
from src.memory import Memory


# --------------------------------------------------
# INITIALISE APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Swiggy Care Copilot API",
    description="Refund risk prediction, ticket triage and policy-based customer care.",
    version="1.0.0"
)

# Maintain separate conversation memory for each session.
sessions: Dict[str, Memory] = {}


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class RiskRequest(BaseModel):

    customer_id: str

    order_date: str

    order_hour: int
    items_count: int

    order_value_inr: float
    delivery_distance_km: float

    promised_eta_min: float
    actual_delivery_min: float

    restaurant_rating: float
    customer_age: int

    customer_tenure_days: int
    orders_last_90d: int

    avg_order_value_inr: float
    is_high_value_order: int

    city_tier: str
    cuisine_category: str
    payment_mode: str
    weather: str

    membership_level: str


class TriageRequest(BaseModel):

    text: str = Field(min_length=1)


class AskRequest(BaseModel):

    message: str = Field(min_length=1)
    session_id: str = Field(min_length=1)


# --------------------------------------------------
# HEALTH ENDPOINT
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_version": "model_v2"
    }


# --------------------------------------------------
# REFUND RISK PREDICTION
# --------------------------------------------------

@app.post("/predict-risk")
def predict_risk(request: RiskRequest):

    try:

        order_data = request.model_dump()

        prediction = predict_one(
            order_data,
            version="model_v2"
        )

        return {
            "customer_id": request.customer_id,
            "refund_probability": prediction["refund_probability"],
            "risk_prediction": prediction["risk_prediction"],
            "risk_threshold": prediction["risk_threshold"],
            "at_or_above_risk_threshold": (
                prediction["refund_probability"]
                >= prediction["risk_threshold"]
            ),
            "model_version": prediction["model_version"]
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# --------------------------------------------------
# TICKET TRIAGE
# --------------------------------------------------

@app.post("/triage")
def triage(request: TriageRequest):

    try:

        result = classify_ticket(request.text)

        return {
            "text": request.text,
            "category": result["category"],
            "confidence": float(result["confidence"])
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# --------------------------------------------------
# CUSTOMER CARE AGENT
# --------------------------------------------------

@app.post("/ask")
def ask(request: AskRequest):

    try:

        session_id = request.session_id

        # Create memory for a new session.
        if session_id not in sessions:

            sessions[session_id] = Memory()

        session = sessions[session_id]

        result = run_agent(
            request.message,
            session
        )

        return {
            "session_id": session_id,
            "answer": result["answer"],
            "trace": result["trace"],
            "tools_called": result["tools_called"]
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
