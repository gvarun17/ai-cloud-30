# Day 10 — Database indexes: B-tree vs LSM-tree · Read replicas and replication lag

> [← Day 09](day-09.md) · [Day 10 plan](../daily-plan/day-10.md) · [Day 11 →](day-11.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Database indexes: B-tree vs LSM-tree

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d10-1-database-indexes-b-tree-vs-lsm-tree.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d10-1-database-indexes-b-tree-vs-lsm-tree.html)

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

## 2. Read replicas and replication lag

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d10-2-read-replicas-and-replication-lag.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d10-2-read-replicas-and-replication-lag.html)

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
