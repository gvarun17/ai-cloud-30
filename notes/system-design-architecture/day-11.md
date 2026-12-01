# Day 11 — Sharding (partitioning) · Consistent hashing

> [← Day 10](day-10.md) · [Day 11 plan](../daily-plan/day-11.md) · [Day 12 →](day-12.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Sharding (partitioning)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d11-1-sharding-partitioning.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d11-1-sharding-partitioning.html)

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

## 2. Consistent hashing

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d11-2-consistent-hashing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d11-2-consistent-hashing.html)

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
