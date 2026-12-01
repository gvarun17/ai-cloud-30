# Day 16 — Saga pattern · Transactional outbox

> [← Day 15](day-15.md) · [Day 16 plan](../daily-plan/day-16.md) · [Day 17 →](day-17.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Saga pattern

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-1-saga-pattern.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-1-saga-pattern.html)

**The problem.** Placing an order touches three services, each with its own database: orders, payments, inventory. You cannot use one database transaction across them, and two-phase commit (2PC) is slow, blocks on failures and is often unsupported. How do you keep the business process consistent?

**How it works**
1. Split the process into **local transactions**, one per service: T1 create order, T2 charge payment, T3 reserve stock.
2. For each step, define a **compensating transaction** that semantically undoes it: C1 cancel order, C2 refund payment, C3 release stock.
3. Run the steps in order. If step k fails, run the compensations for steps k−1 … 1 in reverse.
4. Two styles:
   - **Orchestration:** a coordinator (Step Functions, Temporal, Durable Functions) calls each step and handles failures. Clear state and timeouts.
   - **Choreography:** each service reacts to events (`PaymentCaptured` → inventory reserves). No coordinator, but the flow is spread out.
5. Each step and compensation must be **idempotent** (they can be retried).

**Worked example.** Order 42: T1 order = PENDING ✓ → T2 charge ₹2,000 ✓ → T3 reserve stock ✕ (out of stock).
- Compensate: C2 refund ₹2,000 → C1 order = CANCELLED; notify the customer.
- The data is never "half done" for long, and every state is visible (PENDING, PAID, CANCELLED).

**On AWS / Azure**
- AWS Step Functions (Standard workflows, Retry/Catch per state, `.waitForTaskToken` for callbacks); EventBridge for choreography.
- Azure Durable Functions, Logic Apps; Temporal on Kubernetes.

**Trade-offs and common mistakes**
- Not isolated like ACID: other users can see intermediate states. Design the UI and business rules for them ("pending").
- Some actions cannot be undone (an email was sent). Order steps so that irreversible ones come last, or use "pivot" steps.
- Mistake: compensations that can fail with no retry or alert.

**Interview Q&A**
- *Q: How do you handle a transaction across microservices?* A: A saga: local transactions with compensations, orchestrated by Step Functions (or choreographed with events), with idempotent steps and visible states.
- *Q: When orchestration over choreography?* A: When the process is business-critical, has many steps, timeouts or human approvals — the orchestrator gives one place to see and fix state.

## 2. Transactional outbox

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-2-transactional-outbox.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-2-transactional-outbox.html)

**The problem.** The orders service saves an order in its DB and then publishes `OrderPlaced` to Kafka. If the process crashes between the two, the order exists but no event is sent (downstream never ships it). If you publish first and the DB write fails, you announce an order that does not exist. This is the **dual-write problem**.

**How it works**
1. In the **same DB transaction** as the business change, insert a row into an **outbox** table: `{id, aggregate_id, type, payload, created_at, sent_at NULL}`.
2. The transaction commits both or neither — atomic.
3. A **relay** publishes outbox rows to the broker:
   - **Polling:** every second, select unsent rows, publish, mark `sent_at`.
   - **CDC (change data capture):** read the DB log (Debezium, DynamoDB Streams) and publish new outbox rows — lower latency, no polling load.
4. The relay can crash after publishing but before marking — so delivery is **at-least-once**; consumers dedupe by event ID (Day 14).
5. The reverse pattern is the **inbox**: consumers store processed event IDs to stay idempotent.

**Worked example.** `BEGIN; INSERT orders(42 …); INSERT outbox(evt-9, 'OrderPlaced', {...}); COMMIT;`
- The relay reads evt-9, publishes it, crashes before marking. On restart it publishes evt-9 again. The shipping service sees evt-9 twice, finds it in its inbox table, and ignores the second copy. Net result: correct, exactly one shipment.

**On AWS / Azure**
- RDS/Aurora + a polling relay on ECS/Lambda; or Debezium on MSK Connect for CDC.
- DynamoDB: write the item and an event item in one `TransactWriteItems`, then use **DynamoDB Streams** → Lambda/EventBridge Pipes as the relay.
- Azure: Cosmos DB change feed; SQL + outbox + Functions.

**Trade-offs and common mistakes**
- Extra table, relay process, and some delay (ms to seconds).
- Mistake: deleting outbox rows before they are confirmed published.
- Mistake: assuming order across aggregates — keep per-aggregate order by partition key.

**Interview Q&A**
- *Q: How do you reliably publish an event when you update a DB?* A: Transactional outbox: write the event in the same transaction, then a relay or CDC publishes it; consumers are idempotent.
- *Q: Why not use a distributed transaction between the DB and Kafka?* A: Most brokers and DBs do not support XA together, and 2PC is slow and fragile. The outbox gives the same guarantee with simple parts.
