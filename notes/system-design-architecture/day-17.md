# Day 17 — CQRS · Event sourcing

> [← Day 16](day-16.md) · [Day 17 plan](../daily-plan/day-17.md) · [Day 18 →](day-18.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. CQRS

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-1-cqrs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-1-cqrs.html)

**The problem.** One data model must serve two very different jobs: writes that enforce business rules (normalized, transactional) and reads that need fast, flexible queries (search, filters, dashboards, denormalized views). One model does both badly.

**How it works**
1. **Command side (write model):** handles commands (`PlaceOrder`, `CancelOrder`), validates rules, writes to a store optimized for consistency (for example Postgres, normalized).
2. **Changes flow out** as events or CDC.
3. **Projectors** update one or more **read models**, each built for a query: an OpenSearch index for search, a DynamoDB table keyed for "orders by customer", a materialized view for dashboards.
4. **Query side** reads only from read models.
5. Read models are **eventually consistent** with the write side (usually ms–seconds behind) and can be **rebuilt** from the source.

**Worked example.** An order system.
- Writes: 200/s into normalized Postgres tables (orders, order_items, payments) with constraints.
- Reads: 20,000/s for "my orders" pages and full-text search for support agents.
- Projections: DynamoDB `PK=customer_id, SK=created_at` with a ready-to-render order summary (one query per page), and an OpenSearch index for support search. The write DB load from reads falls to ~0.

**On AWS / Azure**
- Aurora/RDS + DynamoDB Streams/Debezium → Lambda projectors → DynamoDB/OpenSearch; EventBridge Pipes.
- Azure SQL/Cosmos DB + change feed → Functions → Cognitive Search/Cosmos containers.

**Trade-offs and common mistakes**
- More moving parts and eventual consistency: after a write, the read model may not show it yet (show the command result directly, or wait for the projection version).
- Mistake: CQRS everywhere — for simple CRUD it is overkill.
- Mistake: projectors that are not idempotent or cannot be replayed from the start.

**Interview Q&A**
- *Q: When do you use CQRS?* A: When read and write workloads differ a lot in shape or scale (heavy search/reporting over a transactional core), or several read views are needed.
- *Q: How do you handle "I just saved it but I can't see it"?* A: Return the new state from the command, use read-your-writes (query the write side for that user briefly), or wait until the projection reaches the write's version.

## 2. Event sourcing

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-2-event-sourcing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-2-event-sourcing.html)

**The problem.** A normal table stores only the current state: balance = 120. You cannot tell how it got there, audit every change, or answer "what was the balance on 3 March?" without separate audit tables that may drift.

**How it works**
1. Store every change as an **immutable event** in an append-only **event store**: `AccountOpened`, `Deposited(100)`, `Withdrew(30)`, `Deposited(50)`.
2. **Current state = replay** of the events for that entity (fold them in order): 0 + 100 − 30 + 50 = 120.
3. To change state, load the events, apply the business rule, and **append** new events (with optimistic concurrency: expected version = 3).
4. **Snapshots** every N events speed up loading: start from the snapshot, replay only later events.
5. Events feed **projections** (CQRS read models) and other services.

**Worked example.** A wallet. A dispute arrives: "I never withdrew 30."
- With event sourcing you show the exact `Withdrew(30)` event: time, device, request ID, and the balance before and after.
- A bug in the interest calculation was found? Fix the code and **rebuild** the projections from the events — the source data was never overwritten.

**On AWS / Azure**
- DynamoDB as an event store (`PK=account_id`, `SK=version`, conditional put on version), Streams → projections; Kinesis/MSK for event distribution; EventStoreDB on EKS.
- Azure Cosmos DB (change feed) for event stores.

**Trade-offs and common mistakes**
- Changing event schemas is hard (events are forever): use versioned events and upcasters.
- Queries need projections; you cannot simply "SELECT current state" without them.
- GDPR deletion is tricky (crypto-shredding: encrypt personal data per user and delete the key).
- Mistake: using it for simple CRUD domains. It fits ledgers, orders, audit-heavy and collaborative domains.

**Interview Q&A**
- *Q: Event sourcing vs an audit log table?* A: In event sourcing the events **are** the source of truth and state is derived; an audit table is a side copy that can drift from the real data.
- *Q: How do you avoid two writers corrupting a stream?* A: Optimistic concurrency: append only if the stream's current version equals the expected version; otherwise reload and retry.
