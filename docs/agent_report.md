
# Part E - Agent and Memory Report

## 1. Agent Architecture

The Swiggy Care Copilot uses a single customer-care agent that follows a
Perceive, Reason, Act and Observe workflow.

### Perceive
- Validates that the customer message is not empty.
- Extracts order IDs from the message.
- Classifies the ticket using the Part C ticket classifier.
- Recognises greetings without calling customer-care tools.

### Reason
- Checks whether an order ID follows the required ORD followed by
  six digits format.
- Identifies whether the customer needs order details, late-delivery
  compensation, refund-risk prediction or policy information.
- Uses conversation memory to resolve references to previously
  mentioned orders.
- Selects the appropriate tool based on the message.

### Act
The agent has access to four tools:

| Tool | Purpose |
|---|---|
| get_order_details | Retrieves order information using an order ID. |
| check_delay_compensation | Calculates late-delivery compensation using P01. |
| predict_refund_risk | Predicts refund risk using the Part B champion model. |
| search_policy | Retrieves relevant policy sections using the Part D RAG system. |

### Observe
- Combines tool results and retrieved policy information.
- Produces a customer-facing answer.
- Records the action, input and observation in a structured trace.
- Updates conversation memory with the assistant response.

## 2. Tool Selection Rules

| Customer request or condition | Agent behaviour |
|---|---|
| Empty message | Returns a validation response without calling tools. |
| Greeting | Responds directly without calling tools. |
| Malformed order ID | Rejects the ID without calling tools. |
| Valid-format order ID | Calls get_order_details. |
| Unknown order ID | Returns a refusal after one order lookup. |
| Valid order ID | Also checks compensation using check_delay_compensation. |
| Compensation question without an order ID | Uses the remembered order ID, if available. |
| Refund-risk question with an order ID | Calls predict_refund_risk. |
| Policy-related question | Calls search_policy and uses the retrieved policy when the score is at least 0.40. |
| Memory-related question | Uses stored key facts or vector-based conversation recall. |

## 3. Scenario Evaluation

All eight assignment scenarios were executed successfully.

| Scenario | Expected behaviour | Actual result |
|---|---|---|
| 1 | ORD000266, 104-minute delay, INR 100 | Passed |
| 2 | ORD000047, 58-minute delay, INR 50 | Passed |
| 3 | ORD000009, 30-minute delay, INR 50 | Passed |
| 4 | ORD000001, 29-minute delay, INR 0 | Passed |
| 5 | ORD000002, 8-minute delay, INR 0 | Passed |
| 6 | Unknown order; only order lookup | Passed |
| 7 | Malformed ID; no tool call | Passed |
| 8 | Card refund timeline retrieved from P02 | Passed |

All scenario execution traces contained the required fields:
thought, action, action_input and observation.

## 4. Conversation Memory

The agent uses a Memory class with three components:

1. **Buffer memory:** Stores user and assistant messages in conversation order.
2. **Key-fact memory:** Extracts and stores useful information such as
   the customer's name, city and most recently mentioned order ID.
3. **Vector memory:** Stores embeddings of user messages and retrieves
   relevant previous turns using cosine similarity.

The prompt history uses a maximum budget of 150 whitespace-separated
units as an approximation of token count. Older messages are excluded
when the budget is exceeded, while the underlying conversation memory
retains the stored turns for retrieval.

### Memory Evaluation

The 12-turn scripted conversation was executed.

| Requirement | Observed result |
|---|---|
| Greeting and name extraction | Aarav correctly identified |
| City extraction | Pune correctly identified |
| Order ID extraction | ORD000266 correctly identified |
| Order recall | Correctly recalled in turn 11 |
| Mobile-number question recall | Correctly recalled in turn 12 |
| Relevant recalled turn | Turn 6 |
| Similarity score for turn 6 | 0.5552 |
| Maximum buffer budget | 150 |
| Maximum observed buffer count | 150 |
| Older turns dropped | Yes, beginning at turn 5 |

In turn 11, the agent correctly answered that the customer's name
was Aarav and the order was ORD000266.

In turn 12, the agent correctly recalled:
"How do I change my registered mobile number?"

The retrieved message was from turn 6, with a cosine similarity
score of 0.5552.

## 5. Single-Agent vs Multi-Agent Design

A single-agent architecture is appropriate for this project because
the workflow has a limited number of clearly defined customer-care
tasks. One agent can classify requests, select tools, retrieve policies
and maintain conversation memory.

A multi-agent architecture could divide the work into specialised
agents, such as an order-support agent, a refund-risk agent, a policy
retrieval agent and a memory manager.

However, multiple agents would introduce additional communication,
coordination and debugging overhead. They could also increase response
latency and make execution traces more difficult to maintain.

For this synthetic customer-care project, a single agent with
specialised tools is simpler, easier to evaluate and sufficient for
the required tasks.

## 6. Limitations

- The system uses synthetic order and ticket data.
- Ticket classification is limited to the categories represented in
  the training dataset.
- Policy retrieval depends on the quality and coverage of the policy
  document.
- The memory buffer uses whitespace-separated units as an approximate
  token budget rather than a model-specific tokenizer.
- The agent uses predefined routing rules and is not a fully
  autonomous production customer-support system.
- Real customer deployment would require additional privacy,
  security, monitoring and human-escalation controls.
