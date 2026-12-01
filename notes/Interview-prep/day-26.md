# Day 26 — AI system design 2: a customer-support agent

> [← Day 25](day-25.md) · [Day 26 plan](../daily-plan/day-26.md) · [Day 27 →](day-27.md) · [Interview prep index](README.md)

### Practice (45 minutes, aloud)

**Requirements to state**
- Chat and email support for an e-commerce company; 50,000 conversations a day.
- The agent can: look up orders, track shipments, start returns, and answer policy questions.
- Refunds over a set amount need a human. Hand off to a human agent when the user asks or when confidence is low.
- Cost target: under a fixed amount per conversation. CSAT must not drop.

**Design to cover**
1. **Channels → conversation service** (session state in DynamoDB/Redis).
2. **Router:** classify intent; simple FAQs go to RAG only (cheap); actions go to the agent.
3. **Agent:** tools `get_order`, `track_shipment`, `create_return`, `refund` (with an approval step), `search_policy` (RAG). Tool schemas validated; user identity passed from auth, **never** from the model.
4. **Guardrails:** PII masking, denied topics, prompt-attack filter, grounding check for policy answers.
5. **Human handoff:** a queue to human agents with the conversation summary; the agent stops acting.
6. **Monitoring:** traces; resolution rate, handoff rate, CSAT, cost per conversation, guardrail hits; alerts on spikes.
7. **Evals:** scripted conversations for each intent; tool-call accuracy; policy correctness; red-team tests.
8. **Cost:** small model for routing and FAQs, larger model for complex cases; cap steps and tokens per conversation.

### Deep dive: designing an agent that is safe enough for customers

A customer-support agent is a classic design question because it combines LLMs, tools, safety and business metrics.

**Identity first.** The user's identity comes from the authenticated session and is passed **to the tools by your code**. The model never decides whose order to read. Tools take the user ID from the server context, not from model arguments.

**Tool design.** Small, specific tools with strict schemas: `get_order(order_id)` (checks that the order belongs to the session user), `track_shipment(order_id)`, `create_return(order_id, reason)`, `issue_refund(order_id, amount)` with a policy check in code (amount limits, refund windows) and **human approval** above a threshold.

**Conversation flow.** A router classifies intent: FAQs → RAG answer (cheap, fast); account actions → the agent with tools; complaints or high-risk topics → human handoff. The agent has a step limit and a token budget per conversation.

**Safety layers.** Guardrails on input and output (prompt attacks, PII masking, denied topics like legal/medical advice), grounding checks on policy answers, refusal templates, rate limits per user, and a "talk to a human" option at any time.

**Human handoff.** Triggered by the user, by low confidence, by repeated failures, by sensitive topics, or by risky actions. The human agent receives a summary, the conversation and the proposed action.

**Measuring success.** Containment/resolution rate, CSAT, handoff rate, time to resolution, cost per conversation, guardrail intervention rate, and an **offline eval set** of scripted conversations per intent (tool-call accuracy, policy correctness). Launch to 5% of traffic, compare with human-only support, then expand.

### Questions to answer aloud

1. How does the agent know which customer it is talking to? Why must this not come from the model?
2. When and how does the agent hand off to a human?
3. How do you measure whether the agent is good enough to launch?
4. What is the cost per conversation, and how do you lower it?
