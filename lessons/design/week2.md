=== d08-1 ===
**The problem.** In a design interview you must judge quickly whether a design can meet a latency target. You need rough numbers for how long things take.

**The numbers (order of magnitude)**

| Operation | Time |
| --- | --- |
| CPU L1 cache read | ~1 ns |
| Main memory read | ~100 ns |
| Read 1 MB from memory | ~10–50 µs |
| SSD random read | ~100 µs |
| Network round trip, same AZ | ~0.2–0.5 ms |
| Round trip between AZs | ~1–2 ms |
| Redis GET (network included) | ~0.5–1 ms |
| Indexed DB query | ~1–10 ms |
| HDD seek | ~5–10 ms |
| Round trip Mumbai ↔ US East | ~180–250 ms |
| LLM time to first token | ~0.3–2 s |

**How to use them**
1. Write the request path as a list of steps.
2. Put a time on each step from the table.
3. Add them (sequential steps) or take the max (parallel steps).
4. Compare with the target (for example p95 < 200 ms) and find the biggest term.

**Worked example.** A product page: gateway (1 ms) → product service → 3 DB queries in sequence (3 × 5 ms) → a call to the pricing service in another region (200 ms) → render (10 ms) ≈ 226 ms. The cross-region call is 88% of the time. Fix: put a regional cache or a replica of the pricing data in the same region → about 30 ms.

**On AWS / Azure**
- Keep chatty services in the same region (and ideally the same AZ for hot paths); use cross-AZ for resilience, knowing it costs ~1 ms and data-transfer fees.
- Use CloudWatch/X-Ray (or Application Insights) traces to get the real numbers instead of guessing.

**Trade-offs and common mistakes**
- Mistake: N+1 queries — 100 sequential 5 ms queries is 500 ms. Batch them.
- Mistake: optimizing CPU code (ns) while the request makes 3 cross-region calls (ms).
- Averages hide tails: if one call has p99 = 1 s, a page that makes 10 such calls hits it often.

**Interview Q&A**
- *Q: Can we serve 50 ms p95 from a single region to users in India and the US?* A: No: the round trip to the far region alone is about 200 ms. You need a CDN/edge for static parts and regional deployments (or read replicas) for dynamic data.
- *Q: Why do microservices often get slower than the monolith?* A: Each in-memory call (~ns) becomes a network call (~ms) with serialization and retries; long synchronous chains add up.

=== d08-2 ===
**The problem.** How many servers, threads or DB connections do you need? Throughput (requests per second) and latency (time per request) are linked, and Little's law gives the link.

**How it works**
- **Little's law:** L = λ × W
  - L = average number of requests **in the system** (in flight)
  - λ = arrival rate (requests per second)
  - W = average time each request spends in the system (seconds)
- It holds for any stable system: a thread pool, a queue, a whole service.
- Use it to size **concurrency**: threads, connections, Lambda concurrency, pods.

**Worked example 1 — thread pool.** λ = 200 req/s, W = 0.5 s → L = 100 requests in flight. With 4 instances you need about 25 concurrent workers per instance, plus headroom (say 40).

**Worked example 2 — latency spike.** The DB slows and W becomes 2 s at the same λ. L = 400. The pools (4 × 40 = 160) are exhausted, new requests queue, W rises further → a spiral. This is why you need **timeouts** (cap W) and **backpressure** (cap λ).

**Worked example 3 — Lambda.** 1,000 req/s, 300 ms each → 300 concurrent executions. Check the account's concurrency limit and the DB's connection limit (use RDS Proxy).

**On AWS / Azure**
- Lambda concurrency = λ × duration; RDS max connections; ALB target capacity; Azure Functions scale limits.
- Watch: in-flight requests, pool usage, and queue wait time.

**Trade-offs and common mistakes**
- Higher throughput often means larger batches and more waiting (higher latency) — choose per use case.
- Mistake: sizing on average latency only; size on p95/p99 W for headroom.
- Mistake: more threads than the dependency can handle — you just move the queue to the DB.

**Interview Q&A**
- *Q: Our service handles 300 RPS at 100 ms. How many DB connections?* A: In-flight ≈ 300 × 0.1 = 30 (if every request holds a connection for the whole time). With headroom, 40–50 across all instances — and use a pooler so that instances share them.
- *Q: Why did latency explode when traffic rose only 20%?* A: Near full utilization, queueing time grows very fast (it approaches infinity as utilization → 100%). Keep utilization of critical resources around 60–70%.

=== d09-1 ===
**The problem.** Networks fail. A client sends "charge ₹500", the server charges the card, but the response is lost. The client cannot tell whether it worked. If it retries, the customer may pay twice. If it does not, the order may be lost.

**How it works**
1. An operation is **idempotent** if doing it once or many times has the same effect. `GET`, `PUT x=5` and `DELETE id=7` are naturally idempotent; `POST /charge` and `x = x + 1` are not.
2. Make writes idempotent with an **idempotency key**:
   - The client makes a unique key per logical operation (a UUID) and sends it in a header (`Idempotency-Key: 7c1e…`).
   - The server stores `key → status/result` in a table (with a unique constraint) **in the same transaction** as the change, or before doing it with a "processing" status.
   - On a repeat with the same key: return the stored result and do nothing else. If the first attempt is still processing: return 409 or wait.
3. Keep keys for a limited time (24 h–7 days) with a TTL.

**Worked example.** The client sends `POST /charge` with key K1 → the server inserts K1 (processing) → charges → stores `K1 → charge ch_9, 200` → the response is lost. The client retries with K1 → the server finds K1 = done → returns `200 ch_9`. One charge.

**On AWS / Azure**
- DynamoDB conditional writes (`attribute_not_exists(pk)`) for the key table; Powertools for AWS Lambda has an idempotency utility.
- SQS FIFO deduplication IDs (5-minute window); Step Functions execution names are unique.
- Payment APIs (Stripe and others) use the same idempotency-key pattern.

**Trade-offs and common mistakes**
- Extra storage and a lookup per write.
- Mistake: the client makes a **new** key for each retry — then nothing is deduplicated.
- Mistake: checking the key and doing the work in separate steps without a lock → two parallel retries both run. Use a conditional insert.
- Mistake: forgetting that queue consumers also see duplicates (Day 14).

**Interview Q&A**
- *Q: How do you make a payment API safe to retry?* A: A client-generated idempotency key, stored with a unique constraint together with the result; replays return the stored response.
- *Q: Is PUT always idempotent?* A: A PUT that sets a full value is. A "PUT" that appends or increments is not — the HTTP verb does not make it idempotent; the semantics do.

=== d09-2 ===
**The problem.** Many failures are short: a timeout, a throttle, a pod restart. Retrying helps. But bad retries make outages worse: if 10,000 clients all retry at once, the struggling service gets a spike just as it tries to recover.

**How it works**
1. Retry only errors that are **transient** (timeouts, 429, 503, connection reset) and only **idempotent** operations (or ones with an idempotency key).
2. **Exponential backoff:** wait base × 2^attempt: 100 ms, 200 ms, 400 ms, 800 ms…
3. **Cap** the wait (for example 10 s) and the number of attempts (for example 3–5).
4. **Jitter:** add randomness. "Full jitter": sleep = random(0, min(cap, base × 2^attempt)). This spreads the retries out.
5. **Retry budget:** retries may be at most ~10% of total requests; if the budget is used up, fail fast.
6. Retry at **one layer** only. If the client, the gateway and the service each retry 3 times, one user call can become 27 backend calls.

**Worked example.** A service fails for 2 s; 1,000 clients each send one request.
- No backoff, no jitter: 1,000 retries hit at exactly t = 100 ms, 200 ms, 300 ms… — repeated spikes; the service never recovers.
- Exponential + full jitter: retries spread over 0–1.6 s; the load is smooth, and most succeed once the service is back.

**On AWS / Azure**
- AWS SDKs have built-in retries with backoff + jitter (standard / adaptive modes); tune `max_attempts`.
- API Gateway and Lambda async invocations have their own retries — know them to avoid multiplying.
- Step Functions `Retry` with `BackoffRate` and `JitterStrategy`; Polly in .NET on Azure.

**Trade-offs and common mistakes**
- Retries raise latency for that request and add load; timeouts must fit the total retry time.
- Mistake: retrying non-idempotent writes → duplicates.
- Mistake: retrying 4xx validation errors — they will never succeed.

**Interview Q&A**
- *Q: Why add jitter?* A: Without it, clients that failed together retry together, creating synchronized spikes (a thundering herd). Jitter decorrelates them.
- *Q: Where should retries live?* A: Usually at the edge closest to the user, with a budget; inner layers fail fast. Combine with circuit breakers (Day 18).

=== d10-1 ===
**The problem.** A table has 50 million rows. `SELECT * FROM users WHERE email = ?` reads every row (a full scan) and takes seconds. Indexes let the database find rows without scanning everything.

**How it works**
1. **B-tree index** (Postgres, MySQL, most SQL databases):
   - A balanced tree of sorted keys; each node holds hundreds of keys, so even 50M rows need only 3–4 levels.
   - Lookup = O(log n) page reads; also supports **range** queries (`created_at > …`) and ordering.
   - On each write, the DB must update every index on the table.
2. **Composite indexes** `(customer_id, created_at)` serve queries that filter by customer and sort/filter by date — column order matters (left-most prefix rule).
3. **Covering index:** includes all columns that the query needs, so the table is not read at all.
4. **LSM-tree** (Cassandra, RocksDB, ScyllaDB; similar ideas in DynamoDB/Bigtable):
   - Writes go to an in-memory table + a write-ahead log, then are flushed as sorted files (SSTables).
   - Background **compaction** merges files. Reads may check several files (Bloom filters help skip them).
   - Very high write throughput; reads can be slower and less predictable.

**Worked example.** Orders table, 50M rows; query: orders for customer 42 in the last 30 days, newest first.
- No index: a full scan of 50M rows ≈ several seconds.
- Index on `(customer_id, created_at DESC)`: walk to customer 42's range and read about 20 rows ≈ 1–2 ms.
- `EXPLAIN ANALYZE` should change from `Seq Scan` to `Index Scan`.

**On AWS / Azure**
- RDS/Aurora (B-tree, GIN, BRIN, HNSW in Postgres); Performance Insights to find slow queries.
- DynamoDB: the partition + sort key is the primary index; GSIs/LSIs for other access patterns.
- Azure SQL / Cosmos DB indexing policies.

**Trade-offs and common mistakes**
- Each index slows writes and uses storage and memory.
- Mistake: an index on a low-selectivity column (`status` with 3 values) alone — rarely helps.
- Mistake: a function on the column (`WHERE lower(email) = …`) without a matching expression index.
- Mistake: composite index in the wrong column order.

**Interview Q&A**
- *Q: Why is my query slow even with an index?* A: Check `EXPLAIN`: the index may not match the filter order, a function may block it, statistics may be stale, or the query returns so many rows that a scan is cheaper.
- *Q: B-tree vs LSM?* A: B-tree for read-heavy, range and transactional workloads; LSM for write-heavy workloads such as logs, events and time series.

=== d10-2 ===
**The problem.** One database server handles all reads and writes. Reads are 90% of the load and the CPU is full. You can add **read replicas**: copies that serve reads.

**How it works**
1. The **leader** (primary) takes all writes and records them in its log (WAL/binlog).
2. **Replicas** receive the log and apply it. This is usually **asynchronous**: the leader confirms a write before the replicas have it.
3. The app sends writes to the leader endpoint and most reads to a reader endpoint (load-balanced across replicas).
4. **Replication lag** = how far behind a replica is (milliseconds normally; seconds or more under heavy load).
5. **Synchronous** replication (for example a Multi-AZ standby) waits for the copy before confirming: no data loss on failover, but slower writes. That standby is for **availability**, not for read scaling.

**Worked example.** 10,000 queries/s: 9,000 reads, 1,000 writes. The leader alone is at 95% CPU.
- Add 3 replicas: each takes ~3,000 reads/s; the leader handles 1,000 writes + replication → about 25% CPU.
- Problem: a user updates their address and the next page (served by a replica 300 ms behind) shows the old one.
- Fixes: **read-your-writes** routing (send that user's reads to the leader for a few seconds after a write, or until the replica's log position ≥ the write's position); or read from the leader for critical pages.

**On AWS / Azure**
- RDS read replicas (async, up to 15 for Aurora with typically <100 ms lag), Aurora reader endpoint, Multi-AZ (sync standby for HA).
- Azure SQL readable secondaries; Azure Database for PostgreSQL read replicas.
- Monitor `ReplicaLag` / `AuroraReplicaLag`.

**Trade-offs and common mistakes**
- Replicas scale reads, not writes. For writes: a bigger leader, caching, queueing, or sharding.
- Mistake: reading your own write from a replica (stale data bugs).
- Mistake: promoting an async replica during failover and losing the last seconds of writes without knowing (know your RPO).

**Interview Q&A**
- *Q: Multi-AZ vs read replica?* A: Multi-AZ = a synchronous standby for failover (HA), usually not readable. A read replica = an asynchronous copy for read scaling; it can lag.
- *Q: How do you handle replication lag in the app?* A: Read-your-writes routing for the writer, monotonic reads by pinning a user to one replica, and showing data that may be a little stale only where that is acceptable.

=== d11-1 ===
**The problem.** One database cannot hold the data or take the write rate (for example 2 TB and 50,000 writes/s). Replicas do not help with writes. You split the data across many databases: **sharding** (horizontal partitioning).

**How it works**
1. Choose a **shard key** (for example `customer_id`). Every row is in exactly one shard.
2. Map key → shard:
   - **Hash:** shard = hash(key) mod N (or consistent hashing, next concept). Spreads load evenly; range queries need all shards.
   - **Range:** A–H → shard 0, I–P → shard 1. Good for range queries; risks hot spots (all new IDs or dates go to the last shard).
   - **Directory/lookup:** a table maps each key (or tenant) to a shard. Flexible; the lookup is an extra hop to cache.
3. A **router** (app library, proxy such as Vitess/Citus, or the database itself) sends each query to the right shard.
4. Queries that include the shard key hit one shard (fast). Queries without it must **scatter-gather** across all shards (slow).

**Worked example.** 100M customers, 4 shards, key = `customer_id`, hash-based.
- "Get customer 42's orders" → hash → shard 2 → one query.
- "Total revenue yesterday" → query 4 shards in parallel → sum → acceptable for reports, bad for hot paths (put it in an analytics store instead).
- A huge customer (30% of all orders) makes shard 2 hot → split that tenant to its own shard (directory-based) or add a sub-key.

**On AWS / Azure**
- DynamoDB and Cosmos DB shard automatically by partition key — you still must choose a good key.
- Aurora Limitless Database, Citus (Azure Cosmos DB for PostgreSQL), Vitess for MySQL; OpenSearch/Kafka shards/partitions use the same idea.

**Trade-offs and common mistakes**
- Cross-shard joins and transactions are hard (avoid them, or use sagas — Day 16).
- **Resharding** (moving data when you add shards) is costly — plan the key and the count, or use many logical shards mapped to fewer physical ones.
- Mistake: a monotonically increasing key (timestamp) with range sharding → every write hits one shard.

**Interview Q&A**
- *Q: How do you choose a shard key?* A: From the main access pattern: high cardinality, even distribution, and present in most queries (for example `tenant_id` or `user_id`). Check for hot keys.
- *Q: When should you shard?* A: Last: after indexing, caching, read replicas and a bigger instance. Sharding adds lasting complexity.

=== d11-2 ===
**The problem.** You have 4 cache servers and use `server = hash(key) % 4`. You add a 5th server, and now `hash(key) % 5` sends almost **every** key to a different server. The cache hit rate drops to ~0% and the database is overloaded.

**How it works**
1. Picture a **ring** of hash values (0 … 2³²−1).
2. Hash each **server** to one or more points on the ring.
3. Hash each **key** to a point; the key belongs to the **first server clockwise** from it.
4. **Add a server:** it takes over only the keys between it and the previous server — about 1/N of all keys. Other keys stay where they are.
5. **Remove a server:** only its keys move to the next server.
6. **Virtual nodes:** each server gets many points (for example 100–200) on the ring. This evens out the load and lets bigger servers own more points.

**Worked example.** 1 million keys on 4 servers.
- Modulo: going from 4 to 5 servers moves about 80% of the keys (800,000 cache misses).
- Consistent hashing: about 1/5 = 20% move (200,000), and only to the new server.

**On AWS / Azure**
- Used inside DynamoDB, Cassandra, Riak, ElastiCache client libraries (ketama), Envoy/NGINX "ring hash" and "maglev" load balancing.
- Redis Cluster uses a related idea: 16,384 fixed hash slots assigned to nodes; moving slots moves only those keys.

**Trade-offs and common mistakes**
- A single hot key is still one server's problem — consistent hashing balances keys, not load per key. Replicate hot keys or add a local cache.
- Too few virtual nodes → uneven load.
- Mistake: forgetting replication — store each key on the next K servers on the ring for availability.

**Interview Q&A**
- *Q: Why not just hash mod N?* A: Changing N remaps almost all keys. Consistent hashing remaps only ~1/N, which keeps caches warm and data movement small.
- *Q: What are virtual nodes for?* A: Even distribution, smoother rebalancing when a node leaves (its load spreads over many nodes), and weighting by node size.

=== d12-1 ===
**The problem.** Data is copied across nodes or regions. The network between them can fail (a **partition**). During that time, a node cannot know the latest value from the other side. It must choose: refuse the request (stay consistent) or answer with possibly old data (stay available).

**How it works**
- **CAP:** in a distributed system with a network **P**artition, you can have **C**onsistency (every read sees the latest write) **or** **A**vailability (every request gets a non-error answer), not both. Partitions will happen, so the real choice is C or A *during a partition*.
- **CP systems** refuse or block some requests during a partition (etcd, ZooKeeper, a single-leader SQL DB that will not accept writes on the minority side).
- **AP systems** keep answering and reconcile later (DynamoDB with eventual reads, Cassandra with low consistency levels, DNS).
- **PACELC** adds the normal case: **E**lse (no partition) you trade **L**atency vs **C**onsistency. Waiting for replicas to confirm is slower.

**Worked example.** Two regions, a bank balance and a "likes" counter. The link between regions fails for 2 minutes.
- Balance (CP): the minority region rejects withdrawals (503) to avoid overdrafts. Some users see errors; no money is lost.
- Likes (AP): both regions accept likes; when the link returns, the counts are merged (sum). Users never see errors; counts are briefly different.

**On AWS / Azure**
- DynamoDB: eventually consistent reads (default, AP-leaning) or strongly consistent reads (single region); global tables are multi-region, last-writer-wins.
- Aurora Global Database: one writer region (consistency) with replicas.
- Cosmos DB: five consistency levels (strong, bounded staleness, session, consistent prefix, eventual) — a clear PACELC example.

**Trade-offs and common mistakes**
- Mistake: "we choose CA" — not possible across a network that can partition.
- Mistake: one choice for the whole system. Choose per data type and per operation.
- Strong consistency across regions costs ~100 ms+ per write.

**Interview Q&A**
- *Q: Is your design CP or AP?* A: Per data: payments and inventory reservations are CP; feeds, counters, recommendations are AP. I explain what users see during a partition for each.
- *Q: What does PACELC add?* A: Even with no failure, stronger consistency costs latency. So it is a trade-off every day, not only during outages.

=== d12-2 ===
**The problem.** "Consistent" means different things. Choosing the right model gives correct behavior where it matters and speed elsewhere. Interviewers want to see that you can name the model a feature needs.

**The models (strong → weak)**
1. **Linearizable (strong):** every read returns the latest completed write, as if there were one copy. Expensive across replicas.
2. **Sequential / consistent prefix:** everyone sees writes in the same order, but possibly behind.
3. **Causal:** if A causes B (a reply to a post), everyone sees A before B.
4. **Session guarantees** (per user):
   - **Read-your-writes:** you always see your own changes.
   - **Monotonic reads:** you never see data go "back in time".
5. **Eventual:** if writes stop, all replicas become the same eventually. No ordering promise in between.

**How to choose — worked example: a social app**
- Profile edits → read-your-writes: route the editor's reads to the leader for a few seconds.
- Comment threads → causal: a reply must not appear before the comment it replies to (use ordered streams per thread).
- Like counts → eventual: being off by a few for a second is fine.
- Username uniqueness → linearizable: use a conditional write on a single key in one strongly consistent store.
- Account balance → linearizable/serializable transactions.

**On AWS / Azure**
- DynamoDB: `ConsistentRead=true` for strong reads in one region; conditional writes and transactions for uniqueness and invariants.
- S3: strong read-after-write consistency for all operations.
- Cosmos DB's levels map almost directly to this list; "session" is its default.

**Trade-offs and common mistakes**
- Stronger = more latency, lower availability during failures, higher cost.
- Mistake: building uniqueness checks as "read, then write" on an eventually consistent store — race conditions. Use conditional writes.
- Mistake: assuming caches are consistent with the DB.

**Interview Q&A**
- *Q: What consistency does a shopping cart need?* A: Session (read-your-writes) for the user; eventual is fine across devices for a few seconds. Checkout and inventory reservation need strong guarantees.
- *Q: How do you guarantee unique usernames in DynamoDB?* A: A separate item keyed by the username, created with `attribute_not_exists`, inside a transaction with the user item.

=== d13-1 ===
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

=== d13-2 ===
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

=== d14-1 ===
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

=== d14-2 ===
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
