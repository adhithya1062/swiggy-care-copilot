# Swiggy Care Copilot - API Test Log

## Server Configuration

Server startup command:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

Base URL: `http://127.0.0.1:8000`

## API Test Results

### Test 1: /health

- Method: GET
- Test type: Valid
- Status code: 200
- Response time: 8.92 ms

**Request:**

```json
null
```

**Response:**

```json
{
    "status": "healthy",
    "model_version": "model_v2"
}
```

### Test 2: /triage

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 36.4 ms

**Request:**

```json
{
    "text": "My order has not arrived and it is very late"
}
```

**Response:**

```json
{
    "text": "My order has not arrived and it is very late",
    "category": "late_delivery",
    "confidence": 1.0
}
```

### Test 3: /triage

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 42.2 ms

**Request:**

```json
{
    "text": "I received the wrong item in my order"
}
```

**Response:**

```json
{
    "text": "I received the wrong item in my order",
    "category": "wrong_or_missing_item",
    "confidence": 0.9999
}
```

### Test 4: /triage

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 32.75 ms

**Request:**

```json
{
    "text": "My payment was deducted but the order failed"
}
```

**Response:**

```json
{
    "text": "My payment was deducted but the order failed",
    "category": "payment_failure",
    "confidence": 0.9999
}
```

### Test 5: /triage

- Method: POST
- Test type: Invalid
- Status code: 422
- Response time: 4.22 ms

**Request:**

```json
{
    "text": ""
}
```

**Response:**

```json
{
    "detail": [
        {
            "type": "string_too_short",
            "loc": [
                "body",
                "text"
            ],
            "msg": "String should have at least 1 character",
            "input": "",
            "ctx": {
                "min_length": 1
            }
        }
    ]
}
```

### Test 6: /predict-risk

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 221.82 ms

**Request:**

```json
{
    "order_id": "ORD001627",
    "customer_id": "C0878",
    "order_date": "2026-03-16",
    "order_hour": 22,
    "city": "Mumbai",
    "city_tier": "Metro",
    "cuisine_category": "Biryani",
    "membership_level": "Silver",
    "payment_mode": "UPI",
    "weather": "Clear",
    "items_count": 4,
    "order_value_inr": 864,
    "delivery_distance_km": 3.0,
    "promised_eta_min": 33,
    "actual_delivery_min": 57,
    "restaurant_rating": 3.4,
    "customer_age": 29.0,
    "customer_tenure_days": 654,
    "orders_last_90d": 4,
    "avg_order_value_inr": 766,
    "refund_requested": 0,
    "is_high_value_order": true
}
```

**Response:**

```json
{
    "customer_id": "C0878",
    "refund_probability": 0.6329264516729182,
    "risk_prediction": "High Risk",
    "risk_threshold": 0.4,
    "at_or_above_risk_threshold": true,
    "model_version": "model_v2"
}
```

### Test 7: /predict-risk

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 211.16 ms

**Request:**

```json
{
    "order_id": "ORD001259",
    "customer_id": "C0788",
    "order_date": "2026-06-17",
    "order_hour": 14,
    "city": "Jaipur",
    "city_tier": "Tier-2",
    "cuisine_category": "North Indian",
    "membership_level": "Gold",
    "payment_mode": "UPI",
    "weather": "Clear",
    "items_count": 4,
    "order_value_inr": 276,
    "delivery_distance_km": 6.5,
    "promised_eta_min": 44,
    "actual_delivery_min": 55,
    "restaurant_rating": 4.1,
    "customer_age": 21.0,
    "customer_tenure_days": 633,
    "orders_last_90d": 21,
    "avg_order_value_inr": 337,
    "refund_requested": 0,
    "is_high_value_order": false
}
```

**Response:**

```json
{
    "customer_id": "C0788",
    "refund_probability": 0.2581084055354552,
    "risk_prediction": "Low Risk",
    "risk_threshold": 0.4,
    "at_or_above_risk_threshold": false,
    "model_version": "model_v2"
}
```

### Test 8: /predict-risk

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 207.04 ms

**Request:**

```json
{
    "order_id": "ORD003630",
    "customer_id": "C0361",
    "order_date": "2026-02-27",
    "order_hour": 23,
    "city": "Delhi",
    "city_tier": "Metro",
    "cuisine_category": "Fast Food",
    "membership_level": "Gold",
    "payment_mode": "UPI",
    "weather": "Clear",
    "items_count": 3,
    "order_value_inr": 241,
    "delivery_distance_km": 3.4,
    "promised_eta_min": 25,
    "actual_delivery_min": 25,
    "restaurant_rating": 4.1,
    "customer_age": 35.0,
    "customer_tenure_days": 555,
    "orders_last_90d": 15,
    "avg_order_value_inr": 290,
    "refund_requested": 0,
    "is_high_value_order": false
}
```

**Response:**

```json
{
    "customer_id": "C0361",
    "refund_probability": 0.21356973603585763,
    "risk_prediction": "Low Risk",
    "risk_threshold": 0.4,
    "at_or_above_risk_threshold": false,
    "model_version": "model_v2"
}
```

### Test 9: /predict-risk

- Method: POST
- Test type: Invalid
- Status code: 422
- Response time: 6.39 ms

**Request:**

```json
{
    "customer_id": "C0878"
}
```

**Response:**

```json
{
    "detail": [
        {
            "type": "missing",
            "loc": [
                "body",
                "order_date"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "order_hour"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "items_count"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "order_value_inr"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "delivery_distance_km"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "promised_eta_min"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "actual_delivery_min"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "restaurant_rating"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "customer_age"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "customer_tenure_days"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "orders_last_90d"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "avg_order_value_inr"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "is_high_value_order"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "city_tier"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "cuisine_category"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "payment_mode"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "weather"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        },
        {
            "type": "missing",
            "loc": [
                "body",
                "membership_level"
            ],
            "msg": "Field required",
            "input": {
                "customer_id": "C0878"
            }
        }
    ]
}
```

### Test 10: /ask

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 144.62 ms

**Request:**

```json
{
    "message": "ORD000266 was delivered so late, what do I get?",
    "session_id": "api_log_session_1"
}
```

**Response:**

```json
{
    "session_id": "api_log_session_1",
    "answer": "Order ORD000266 was delayed by 104 minutes. Under policy P01, you are eligible for INR 100 wallet compensation.",
    "trace": [
        {
            "thought": "Identify the customer's message, possible order ID and ticket category.",
            "action": "perceive",
            "action_input": "ORD000266 was delivered so late, what do I get?",
            "observation": {
                "raw_text": "ORD000266 was delivered so late, what do I get?",
                "order_id": "ORD000266",
                "ticket_category": "wrong_or_missing_item"
            }
        },
        {
            "thought": "Look up the supplied valid-format order ID.",
            "action": "get_order_details",
            "action_input": "ORD000266",
            "observation": {
                "order_id": "ORD000266",
                "city": "Bengaluru",
                "payment_mode": "UPI",
                "promised_eta_min": 30.0,
                "actual_delivery_min": 134.0,
                "delay_min": 104.0,
                "order_value_inr": 406.0,
                "membership_level": "Gold"
            }
        },
        {
            "thought": "Apply the exact P01 late-delivery compensation rules.",
            "action": "check_delay_compensation",
            "action_input": "ORD000266",
            "observation": {
                "order_id": "ORD000266",
                "delay_min": 104.0,
                "compensation_inr": 100,
                "policy_id": "P01"
            }
        },
        {
            "thought": "Combine tool observations and memory to generate the final response.",
            "action": "observe",
            "action_input": {
                "key_facts": {
                    "last_order_id": "ORD000266"
                },
                "buffer_view": {
                    "messages": [
                        {
                            "role": "user",
                            "text": "ORD000266 was delivered so late, what do I get?"
                        }
                    ],
                    "token_count": 9,
                    "older_turns_dropped": false
                },
                "recalled_turns": []
            },
            "observation": "Order ORD000266 was delayed by 104 minutes. Under policy P01, you are eligible for INR 100 wallet compensation."
        }
    ],
    "tools_called": [
        "get_order_details",
        "check_delay_compensation"
    ]
}
```

### Test 11: /ask

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 109.56 ms

**Request:**

```json
{
    "message": "ORD000047 arrived late",
    "session_id": "api_log_session_2"
}
```

**Response:**

```json
{
    "session_id": "api_log_session_2",
    "answer": "Order ORD000047 was delayed by 58 minutes. Under policy P01, you are eligible for INR 50 wallet compensation.",
    "trace": [
        {
            "thought": "Identify the customer's message, possible order ID and ticket category.",
            "action": "perceive",
            "action_input": "ORD000047 arrived late",
            "observation": {
                "raw_text": "ORD000047 arrived late",
                "order_id": "ORD000047",
                "ticket_category": "late_delivery"
            }
        },
        {
            "thought": "Look up the supplied valid-format order ID.",
            "action": "get_order_details",
            "action_input": "ORD000047",
            "observation": {
                "order_id": "ORD000047",
                "city": "Bengaluru",
                "payment_mode": "UPI",
                "promised_eta_min": 41.0,
                "actual_delivery_min": 99.0,
                "delay_min": 58.0,
                "order_value_inr": 751.0,
                "membership_level": "Silver"
            }
        },
        {
            "thought": "Apply the exact P01 late-delivery compensation rules.",
            "action": "check_delay_compensation",
            "action_input": "ORD000047",
            "observation": {
                "order_id": "ORD000047",
                "delay_min": 58.0,
                "compensation_inr": 50,
                "policy_id": "P01"
            }
        },
        {
            "thought": "Combine tool observations and memory to generate the final response.",
            "action": "observe",
            "action_input": {
                "key_facts": {
                    "last_order_id": "ORD000047"
                },
                "buffer_view": {
                    "messages": [
                        {
                            "role": "user",
                            "text": "ORD000047 arrived late"
                        }
                    ],
                    "token_count": 3,
                    "older_turns_dropped": false
                },
                "recalled_turns": []
            },
            "observation": "Order ORD000047 was delayed by 58 minutes. Under policy P01, you are eligible for INR 50 wallet compensation."
        }
    ],
    "tools_called": [
        "get_order_details",
        "check_delay_compensation"
    ]
}
```

### Test 12: /ask

- Method: POST
- Test type: Valid
- Status code: 200
- Response time: 106.78 ms

**Request:**

```json
{
    "message": "ORD000009 was delayed, am I eligible for compensation?",
    "session_id": "api_log_session_3"
}
```

**Response:**

```json
{
    "session_id": "api_log_session_3",
    "answer": "Order ORD000009 was delayed by 30 minutes. Under policy P01, you are eligible for INR 50 wallet compensation.",
    "trace": [
        {
            "thought": "Identify the customer's message, possible order ID and ticket category.",
            "action": "perceive",
            "action_input": "ORD000009 was delayed, am I eligible for compensation?",
            "observation": {
                "raw_text": "ORD000009 was delayed, am I eligible for compensation?",
                "order_id": "ORD000009",
                "ticket_category": "refund_status"
            }
        },
        {
            "thought": "Look up the supplied valid-format order ID.",
            "action": "get_order_details",
            "action_input": "ORD000009",
            "observation": {
                "order_id": "ORD000009",
                "city": "Coimbatore",
                "payment_mode": "Card",
                "promised_eta_min": 37.0,
                "actual_delivery_min": 67.0,
                "delay_min": 30.0,
                "order_value_inr": 204.0,
                "membership_level": "Gold"
            }
        },
        {
            "thought": "Apply the exact P01 late-delivery compensation rules.",
            "action": "check_delay_compensation",
            "action_input": "ORD000009",
            "observation": {
                "order_id": "ORD000009",
                "delay_min": 30.0,
                "compensation_inr": 50,
                "policy_id": "P01"
            }
        },
        {
            "thought": "Combine tool observations and memory to generate the final response.",
            "action": "observe",
            "action_input": {
                "key_facts": {
                    "last_order_id": "ORD000009"
                },
                "buffer_view": {
                    "messages": [
                        {
                            "role": "user",
                            "text": "ORD000009 was delayed, am I eligible for compensation?"
                        }
                    ],
                    "token_count": 8,
                    "older_turns_dropped": false
                },
                "recalled_turns": []
            },
            "observation": "Order ORD000009 was delayed by 30 minutes. Under policy P01, you are eligible for INR 50 wallet compensation."
        }
    ],
    "tools_called": [
        "get_order_details",
        "check_delay_compensation"
    ]
}
```

### Test 13: /ask

- Method: POST
- Test type: Invalid
- Status code: 422
- Response time: 3.97 ms

**Request:**

```json
{
    "message": "",
    "session_id": "invalid_session"
}
```

**Response:**

```json
{
    "detail": [
        {
            "type": "string_too_short",
            "loc": [
                "body",
                "message"
            ],
            "msg": "String should have at least 1 character",
            "input": "",
            "ctx": {
                "min_length": 1
            }
        }
    ]
}
```

## Summary

- Total API tests: 13
- Successful valid tests: 10
- Invalid request tests: 3
- Invalid requests are expected to return HTTP 422.


## Batch vs Real-Time Prediction

### Performance Benchmark

The following benchmark was conducted using the synthetic order dataset.

| Prediction Mode | Orders Processed | Total Time | Throughput / Average |
|---|---:|---:|---:|
| Batch prediction | 4,000 | 0.3434 seconds | 11,647.99 orders/second |
| Individual prediction | 100 | 20.7757 seconds | 0.2078 seconds/order |

### Prediction Consistency

Individual and batch predictions were compared on 20 orders.

- Maximum absolute difference: 2.220446049250313e-16
- Allowed tolerance: 1e-9
- Result: PASS

### When to Use Each Mode

Real-time prediction using `predict_one` is suitable when a customer contacts support and an immediate refund-risk estimate is required for a single order.

Batch prediction using `predict_batch` is suitable for processing large datasets, periodic risk assessments, and proactive identification of potentially high-risk orders.

Batch prediction is faster in this benchmark because it loads the model and segmentation components once and processes multiple orders together. Individual prediction reloads these components for each call, so the measured times include additional loading overhead.

These measurements were obtained in the Colab environment and may vary across hardware and execution environments.
