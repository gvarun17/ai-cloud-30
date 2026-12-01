# Day 14 — Event-driven architecture · Delivery semantics

> [← Day 13](day-13.md) · [Day 14 plan](../daily-plan/day-14.md) · [Day 15 →](day-15.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Event-driven architecture

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-1-event-driven-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-1-event-driven-architecture.html)

**The problem.** In a request/response design, the checkout calls payments, then inventory, then email, then loyalty — synchronously. The chain is slow, a failure anywhere fails the checkout, and every new feature edits the checkout code.

**How it works**
1. Services publish **events**: facts about something that already happened (`OrderPlaced`, `PaymentCaptured`). Events are named in the past tense.
2. Other services **subscribe** and react on their own: event → handler → maybe a new event.
3. Kinds of events:
   - **Notification:** small, "order 42 placed" (consumers call back for details).
   - **Event-carried state transfer:** includes the data consumers need (no callback).
4. Two coordination styles:
   - **Choreography:** each service reacts to events; no central controller.
   - **Orchestration:** a workflow engine tells each service what to do (Day 16 saga).
5. Use synchronous calls only where the user needs the answer now (for example "is the card valid?").

**Worked example.** Checkout returns after it saves the order and publishes `OrderPlaced` (~80 ms instead of ~900 ms). Then: payments captures and emits `PaymentCaptured`; inventory reserves stock; email sends a confirmation after `PaymentCaptured`; analytics records everything. Email being down delays emails but no checkout fails.

**On AWS / Azure**
- EventBridge (event bus, rules, archive and replay), SNS/SQS, Kinesis/MSK, Lambda/ECS consumers, Step Functions for orchestration.
- Azure Event Grid, Service Bus, Event Hubs, Durable Functions.

**Trade-offs and common mistakes**
- **Eventual consistency:** the order exists before it is paid — the UI must show states ("payment pending").
- Harder debugging: use correlation IDs and tracing across events.
- Mistake: "events" that are really commands to one service (`SendEmail`) — then a queue or a direct call is clearer.
- Mistake: long, hidden event chains that nobody can describe — document flows, or use orchestration for critical business processes.

**Interview Q&A**
- *Q: Choreography or orchestration?* A: Choreography for loosely related reactions (analytics, notifications). Orchestration for a critical multi-step business process that needs clear state, timeouts and compensation.
- *Q: How does the user learn the final result?* A: The UI polls the order status, or the backend pushes updates through WebSockets/SSE when the final event arrives.

## 2. Delivery semantics

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-2-delivery-semantics.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-2-delivery-semantics.html)

**The problem.** A message broker and a consumer can fail at any moment. You must know what guarantee you get: can a message be lost? Can it arrive twice?

**How it works**
1. **At-most-once:** acknowledge before processing. If the consumer crashes after the ack, the message is lost. Rarely acceptable.
2. **At-least-once:** process, then acknowledge. If the crash happens after processing but before the ack, the broker delivers it again → **duplicates**. This is the default for SQS, Kafka (commit after processing), EventBridge, SNS.
3. **Exactly-once:** each message has its effect once. Across systems this is not possible in general; in practice you build **effectively-once** = at-least-once delivery + **idempotent processing**:
   - Deduplicate by message ID in a processed-IDs table (with a TTL), in the same transaction as the business change; or
   - Make the operation naturally idempotent (an upsert keyed by order ID, "set status = PAID").
4. Kafka transactions give exactly-once **within Kafka** (read-process-write between topics); external side effects still need idempotency.

**Worked example.** A consumer adds loyalty points for `PaymentCaptured` (order 77, +50 points).
- At-least-once without dedup: a crash before the ack → redelivery → +100 points. Bug.
- With dedup: `INSERT INTO processed(message_id)` and `UPDATE points` in one transaction; the redelivery fails the unique constraint and is skipped → +50.

**On AWS / Azure**
- SQS: visibility timeout + delete after success; DLQ after maxReceiveCount; FIFO has 5-minute deduplication.
- Lambda event source mappings: partial batch failure reporting to avoid reprocessing a whole batch.
- Azure Service Bus: peek-lock + complete; duplicate detection window.

**Trade-offs and common mistakes**
- Dedup storage and a transaction per message add cost.
- Mistake: a visibility timeout shorter than the processing time → the message is delivered to a second worker while the first is still working.
- Mistake: trusting "exactly-once" marketing for side effects such as emails or payments.

**Interview Q&A**
- *Q: Can you guarantee exactly-once delivery?* A: Not end to end over unreliable networks. I use at-least-once delivery and make consumers idempotent, so the effect happens once.
- *Q: How do you handle a poison message?* A: Limit the retries, move it to a DLQ with the error, alert, fix, and replay from the DLQ.
