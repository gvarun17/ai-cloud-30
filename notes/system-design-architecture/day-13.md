# Day 13 — Queues vs streams · Pub/sub and fan-out

> [← Day 12](day-12.md) · [Day 13 plan](../daily-plan/day-13.md) · [Day 14 →](day-14.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Queues vs streams

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d13-1-queues-vs-streams.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d13-1-queues-vs-streams.html)

**The problem.** Services need to pass work or events to each other without calling directly. Two main tools exist, and they behave differently: **queues** and **streams**.

**How it works**

| | Queue (SQS, RabbitMQ, Azure Service Bus queue) | Stream / log (Kafka, Kinesis, Event Hubs) |
| --- | --- | --- |
| Delivery | Each message to **one** consumer | Each event to **every consumer group** |
| After processing | Message is deleted | Event stays for the retention period |
| Replay | No | Yes — reset the offset |
| Ordering | None (standard) or per group (FIFO) | Per partition |
| Scaling consumers | Add workers freely | Up to the number of partitions per group |
| Typical use | Background jobs, task distribution | Event history, multiple readers, analytics, CDC |

**Worked example.** An e-commerce site.
- "Resize this uploaded image" → **SQS**: 20 workers compete; each image is resized once; failures go to a DLQ after 3 tries.
- "OrderPlaced" → **Kafka/Kinesis** topic with 12 partitions keyed by `order_id`: billing, shipping, analytics and fraud each read all events at their own pace. Next month a new loyalty service starts from offset 0 and builds its data from 30 days of history.

**On AWS / Azure**
- Queues: SQS (standard / FIFO), Amazon MQ; Azure Service Bus, Storage Queues.
- Streams: Kinesis Data Streams, Amazon MSK (Kafka); Azure Event Hubs (Kafka-compatible).
- Pub/sub on top: SNS → SQS fan-out, EventBridge (next concept).

**Trade-offs and common mistakes**
- Streams need partition-key design (hot partitions) and consumer offset management; queues are simpler.
- Mistake: using a queue when several teams need the same events — you end up copying messages into many queues by hand.
- Mistake: assuming global ordering in Kafka — only within a partition.
- Mistake: no DLQ — poison messages block or loop forever.

**Interview Q&A**
- *Q: SQS or Kafka for order events?* A: If only one consumer needs a work item, SQS. If many services need the event, or we need replay and history, Kafka/Kinesis.
- *Q: How do you keep events for one order in order?* A: Use `order_id` as the partition key (or the FIFO message group ID), so they go to one partition and one consumer processes them in sequence.

## 2. Pub/sub and fan-out

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d13-2-pub-sub-and-fan-out.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d13-2-pub-sub-and-fan-out.html)

**The problem.** The orders service must tell email, inventory and analytics that an order was placed. If it calls all three directly, it slows down, it fails when any of them is down, and it must change each time a new consumer is added.

**How it works**
1. The **publisher** sends one message to a **topic**. It does not know who listens.
2. Each **subscriber** gets its own copy.
3. Best practice on AWS: **SNS topic → one SQS queue per subscriber** (fan-out). Each queue buffers for its consumer, has its own retries and DLQ, and scales separately.
4. **Filtering:** subscribers can receive only the messages they care about (SNS filter policies, EventBridge rules on event fields).
5. **EventBridge** adds content-based routing, schema registry, archive/replay, and many targets (Lambda, Step Functions, API destinations).

**Worked example.** `OrderPlaced` is published once.
- `email-queue` (all orders), `inventory-queue` (all orders), `fraud-queue` (filter: `amount > 50000`), `analytics-firehose`.
- Inventory is down for 10 minutes: its queue grows to 3,000 messages; email and fraud are not affected; inventory catches up when it returns.
- A new loyalty team adds a subscription. The orders team changes nothing.

**On AWS / Azure**
- SNS + SQS, EventBridge (buses, rules, pipes), Kinesis/MSK for high-throughput streams.
- Azure Service Bus topics + subscriptions (with filters), Event Grid (reactive events), Event Hubs.

**Trade-offs and common mistakes**
- Loose coupling makes flows harder to follow — invest in tracing and an event catalog.
- Event schemas become contracts: version them, add fields, do not remove or rename.
- Mistake: one shared queue for several consumers (they steal each other's messages).
- Mistake: large payloads in events — send an ID plus essential fields, or a link to S3 (the claim-check pattern).

**Interview Q&A**
- *Q: Why SNS → SQS instead of SNS → Lambda directly?* A: The queue buffers bursts and outages, gives per-consumer retries and a DLQ, and lets you control consumer concurrency.
- *Q: How do you evolve an event schema?* A: Additive changes only, a version field, consumers that ignore unknown fields, and a schema registry with compatibility checks.
