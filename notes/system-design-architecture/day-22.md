# Day 22 — Back-of-envelope estimation · Data modeling from access patterns

> [← Day 21](day-21.md) · [Day 22 plan](../daily-plan/day-22.md) · [Day 23 →](day-23.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Back-of-envelope estimation

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-1-back-of-envelope-estimation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-1-back-of-envelope-estimation.html)

**The problem.** In a design interview you must size the system before you choose parts: how many servers, how much storage, can one database handle it? Interviewers expect quick, rounded estimates, not exact math.

**How it works — the method**
1. **Users → requests:** DAU × actions per user per day = requests/day.
2. **Requests/day → per second:** divide by ~100,000 (1 day = 86,400 s). Peak = 2–3× average (more for spiky products).
3. **Read/write split:** for example 10:1.
4. **Storage:** new items/day × size × retention (+ replication factor, + indexes ~30%).
5. **Bandwidth:** RPS × payload size.
6. **Servers:** peak RPS / RPS per server (measured or assumed), + headroom for one AZ failure.
7. **Memory for cache:** hot fraction of the data (often 20%) × item size.

**Useful numbers:** 1M/day ≈ 12/s · 100M/day ≈ 1,200/s · 1 KB × 1M = 1 GB · 1 year ≈ 3.2 × 10⁷ s.

**Worked example — a photo-sharing app.** 10M DAU; each user views 50 photos and uploads 0.2 a day; photo = 500 KB, thumbnail = 20 KB.
- Reads: 500M/day ≈ 6,000/s average, ~15,000/s peak. Writes: 2M uploads/day ≈ 23/s.
- Storage: 2M × 520 KB ≈ 1 TB/day ≈ 365 TB/year (S3 with lifecycle tiers, not a DB).
- Egress: 15,000/s × 20 KB (mostly thumbnails) ≈ 300 MB/s at peak → a CDN is required.
- Metadata DB: 2M rows/day, ~1 KB each = 2 GB/day — fine for one DB with read replicas or DynamoDB.

**On AWS / Azure**
- Translate the estimates into choices: S3/Blob for large objects, CloudFront/Front Door for egress, DynamoDB/Cosmos DB for very high key-value rates, Aurora/Azure SQL for relational data.
- Check service limits (for example Lambda concurrency, API Gateway RPS quotas) against your peaks.

**Trade-offs and common mistakes**
- Mistake: spending 10 minutes on precise math. Round to powers of 10 and move on.
- Mistake: forgetting peaks, replication (×3), or indexes.
- Mistake: not using the estimate — say what it implies ("1 TB/day means object storage, not a database").

**Interview Q&A**
- *Q: 50M DAU, each sending 20 messages a day. Writes per second?* A: 1B/day ≈ 12,000/s average, ~30,000/s peak — too much for one SQL primary, so partition (for example by conversation ID) or use a store built for high write rates.
- *Q: Why estimate at all?* A: The numbers decide the architecture: one box vs sharding, DB vs object storage, whether a CDN or cache is needed.

## 2. Data modeling from access patterns

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-2-data-modeling-from-access-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-2-data-modeling-from-access-patterns.html)

**The problem.** Teams pick a database first ("we use Postgres" or "we use DynamoDB") and fit the data later. The right model comes from **how the data is read and written**.

**How it works**
1. **List the access patterns** with their rates and latency needs. Example: get order by ID (high), list a customer's orders newest first (high), list orders by status for ops (low), monthly revenue report (rare).
2. **Relational (SQL) model:** normalize into tables, add indexes for the patterns, use joins and transactions. Best when patterns change often or ad-hoc queries are needed.
3. **NoSQL key-value/document model (DynamoDB):** design **keys** for each pattern; denormalize; often a **single-table design**:
   - `PK = CUSTOMER#42`, `SK = ORDER#2026-11-30#9001` → one query returns a customer's orders sorted by date.
   - `PK = ORDER#9001`, `SK = ITEM#1..n` → an order with its items.
   - A **GSI** on `status` for the ops pattern.
4. Send rare analytics to a warehouse (Redshift/Athena/Synapse), not the OLTP store.

**Worked example.** An orders system with 30,000 reads/s for "my orders" and 2,000 writes/s.
- SQL: `orders(customer_id, created_at)` index; read replicas for the read load; joins with items. Works well up to large scale; flexible.
- DynamoDB: the key design above; each page is one `Query` with predictable single-digit ms latency at any scale, no connection limits; but a new pattern ("orders by product") needs a new GSI or a stream to another store.

**On AWS / Azure**
- RDS/Aurora, DynamoDB (on-demand or provisioned, GSIs, Streams), DocumentDB; Azure SQL, Cosmos DB (choose the partition key carefully), Table Storage.
- Use DynamoDB Streams / CDC to feed search and analytics stores.

**Trade-offs and common mistakes**
- SQL: flexible and familiar; scaling writes needs work.
- NoSQL: massive scale and predictable latency; rigid for new queries; data duplication.
- Mistake: designing DynamoDB tables like SQL tables (one per entity, then "joins" in code).
- Mistake: a low-cardinality partition key (`status`) → hot partitions.

**Interview Q&A**
- *Q: SQL or NoSQL for this design?* A: I list the access patterns first. If they are known, simple and at very high scale, DynamoDB with keys per pattern; if they are relational, changing, or need transactions across entities, SQL.
- *Q: What is a single-table design?* A: Several entity types in one DynamoDB table, with generic PK/SK attributes shaped so that each access pattern is one Query, avoiding joins.
