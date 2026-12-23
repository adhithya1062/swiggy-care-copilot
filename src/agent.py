
import re

from src.memory import Memory
from src.text import classify_ticket
from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)


def run_agent(message, session):
    """
    Run the customer-care agent through Perceive, Reason, Act and Observe.
    Returns an answer and a structured execution trace.
    """

    trace = []
    tools_called = []

    def record(thought, action, action_input, observation):
        trace.append({
            "thought": thought,
            "action": action,
            "action_input": action_input,
            "observation": observation
        })

    # -------------------------------------------------
    # 1. PERCEIVE - INPUT VALIDATION
    # -------------------------------------------------

    if not isinstance(message, str) or not message.strip():
        return {
            "answer": "Please enter a message so I can help you.",
            "trace": trace,
            "tools_called": tools_called
        }

    message = message.strip()

    order_matches = re.findall(
        r"\bORD\d+\b",
        message,
        re.IGNORECASE
    )

    order_id = order_matches[0].upper() if order_matches else None

    # -------------------------------------------------
    # 2. HANDLE GREETINGS
    # -------------------------------------------------

    greeting_pattern = (
        r"^(hi|hello|hey|good morning|good evening)\b"
    )

    if re.search(greeting_pattern, message, re.IGNORECASE):

        session.add_turn("user", message)

        answer = (
            f"Hello {session.key_facts.get('name', 'there')}! "
            "Welcome to Swiggy Care. How can I help you today?"
        )

        record(
            "Recognise a greeting and respond without using tools.",
            "respond_to_greeting",
            message,
            answer
        )

        session.add_turn("AI", answer)

        return {
            "answer": answer,
            "trace": trace,
            "tools_called": tools_called
        }

    # -------------------------------------------------
    # 3. TICKET CLASSIFICATION
    # -------------------------------------------------

    try:
        category_result = classify_ticket(message)
        category = category_result["category"]

    except Exception:
        category = "unknown"

    perception = {
        "raw_text": message,
        "order_id": order_id,
        "ticket_category": category
    }

    record(
        "Identify the customer's message, possible order ID and ticket category.",
        "perceive",
        message,
        perception
    )

    # -------------------------------------------------
    # 4. REASON - ORDER ID VALIDATION
    # -------------------------------------------------

    if order_id and not re.fullmatch(r"ORD\d{6}", order_id):

        answer = (
            "I'm sorry, but that order ID appears invalid. "
            "Please provide an ID in the format ORD followed by six digits."
        )

        record(
            "The supplied order ID is malformed. Do not call tools.",
            "refuse_invalid_order",
            order_id,
            "Malformed order ID."
        )

        session.add_turn("user", message)
        session.add_turn("AI", answer)

        return {
            "answer": answer,
            "trace": trace,
            "tools_called": tools_called
        }

    # -------------------------------------------------
    # 5. MEMORY CONTEXT
    # -------------------------------------------------

    recalled = session.recall(message, k=2)

    session.add_turn("user", message)

    key_facts = session.key_facts.copy()

    remembered_order = key_facts.get("last_order_id")

    buffer_view = session.history_for_prompt()

    # -------------------------------------------------
    # 6. REASON - TOOL SELECTION
    # -------------------------------------------------

    active_order = order_id

    # IMPORTANT:
    # If an order ID is supplied, always check its delay
    # and calculate compensation using policy P01.

    asks_compensation = (
        order_id is not None
        or category == "late_delivery"
        or any(
            word in message.lower()
            for word in [
                "compensation",
                "wallet credit",
                "late delivery",
                "very late",
                "delayed",
                "long wait",
                "bit late",
                "arrived late"
            ]
        )
    )

    if not active_order and asks_compensation:
        active_order = remembered_order

    policy_keywords = [
        "refund timeline",
        "refund take",
        "upi",
        "promo code",
        "promo codes",
        "gold",
        "free delivery",
        "free deliveries",
        "mobile number",
        "change my number",
        "app freezes",
        "app freeze",
        "cart page",
        "cancellation fee",
        "cancel my order",
        "cash on delivery",
        "cod",
        "policy",
        "how long"
    ]

    asks_policy = any(
        keyword in message.lower()
        for keyword in policy_keywords
    )

    asks_risk = any(
        word in message.lower()
        for word in [
            "risk prediction",
            "refund risk",
            "risk score"
        ]
    )

    # -------------------------------------------------
    # 7. ACT - ORDER LOOKUP
    # -------------------------------------------------

    order_result = None

    if order_id:

        order_result = get_order_details(order_id)

        tools_called.append("get_order_details")

        record(
            "Look up the supplied valid-format order ID.",
            "get_order_details",
            order_id,
            order_result
        )

        # Unknown order: exactly one tool call, then refuse.
        if "error" in order_result:

            answer = (
                "I'm sorry, but I couldn't find that order. "
                "Please check the order ID and try again."
            )

            session.add_turn("AI", answer)

            return {
                "answer": answer,
                "trace": trace,
                "tools_called": tools_called
            }

    # -------------------------------------------------
    # 8. ACT - COMPENSATION CHECK
    # -------------------------------------------------

    compensation_result = None

    if active_order and asks_compensation:

        if not order_id:

            order_result = get_order_details(active_order)

            tools_called.append("get_order_details")

            record(
                "Retrieve the previously remembered order.",
                "get_order_details",
                active_order,
                order_result
            )

        if order_result and "error" not in order_result:

            compensation_result = check_delay_compensation(
                active_order
            )

            tools_called.append("check_delay_compensation")

            record(
                "Apply the exact P01 late-delivery compensation rules.",
                "check_delay_compensation",
                active_order,
                compensation_result
            )

    # -------------------------------------------------
    # 9. ACT - REFUND RISK PREDICTION
    # -------------------------------------------------

    risk_result = None

    if order_id and asks_risk:

        risk_result = predict_refund_risk(order_id)

        tools_called.append("predict_refund_risk")

        record(
            "Calculate refund risk using the champion model.",
            "predict_refund_risk",
            order_id,
            risk_result
        )

    # -------------------------------------------------
    # 10. ACT - POLICY RETRIEVAL
    # -------------------------------------------------

    policy_results = []

    if asks_policy:

        policy_results = search_policy(message)

        tools_called.append("search_policy")

        record(
            "Retrieve relevant policy sections.",
            "search_policy",
            message,
            policy_results
        )

    # -------------------------------------------------
    # 11. OBSERVE - BUILD ANSWER
    # -------------------------------------------------

    answer_parts = []

    if compensation_result:

        amount = compensation_result["compensation_inr"]
        delay = compensation_result["delay_min"]

        answer_parts.append(
            f"Order {active_order} was delayed by {delay:.0f} minutes. "
            f"Under policy P01, you are eligible for INR {amount} "
            f"wallet compensation."
        )

    if risk_result:

        answer_parts.append(
            f"The refund-risk probability is "
            f"{risk_result['refund_probability']:.2%}. "
            f"Prediction: "
            f"{'High Risk' if risk_result['at_or_above_risk_threshold'] else 'Low Risk'}."
        )

    if policy_results:

        best = policy_results[0]

        if best["score"] >= 0.40:

            policy_id = best["policy_id"]
            policy_text = best["text"]

            answer_parts.append(
                f"According to {policy_id}: "
                f"{policy_text} [{policy_id}]"
            )

        else:

            answer_parts.append(
                "No policy found for this question."
            )

    # Memory-based responses.
    if not answer_parts:

        if any(
            x in message.lower()
            for x in ["my name", "which order", "remind me"]
        ):

            answer_parts.append(
                f"Your name is {key_facts.get('name', 'not available')}, "
                f"and the order you mentioned was "
                f"{key_facts.get('last_order_id', 'not available')}."
            )

        elif (
            "what did i ask" in message.lower()
            or "earlier" in message.lower()
        ):

            if recalled:

                best_memory = recalled[0]

                answer_parts.append(
                    f"You previously asked: "
                    f"'{best_memory['text']}' "
                    f"This was turn {best_memory['turn_number']} "
                    f"with similarity score "
                    f"{best_memory['similarity']:.4f}."
                )

    if not answer_parts:

        answer_parts.append(
            "I'm sorry, but I couldn't find enough information "
            "to answer that. Could you provide more details?"
        )

    final_answer = " ".join(answer_parts)

    # -------------------------------------------------
    # 12. OBSERVE - EXECUTION TRACE
    # -------------------------------------------------

    memory_context = {
        "key_facts": session.key_facts.copy(),
        "buffer_view": buffer_view,
        "recalled_turns": recalled
    }

    record(
        "Combine tool observations and memory to generate the final response.",
        "observe",
        memory_context,
        final_answer
    )

    session.add_turn("AI", final_answer)

    return {
        "answer": final_answer,
        "trace": trace,
        "tools_called": tools_called
    }
