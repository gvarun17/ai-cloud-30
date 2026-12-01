# Day 30 — Bloom filter · Write-ahead log (WAL)

> [← Day 29](day-29.md) · [Day 30 plan](../daily-plan/day-30.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Bloom filter

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-1-bloom-filter.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-1-bloom-filter.html)

**The problem.** A service checks "does this key exist?" millions of times a second (for example a username, a malicious URL, or whether an SSTable has a key). Most answers are "no", but each check costs a DB or disk read. A Bloom filter answers most "no" cases from a small amount of memory.

**How it works**
1. A **bit array** of m bits, all 0, and **k hash functions**.
2. **Add** an item: compute its k hashes, set those k bits to 1.
3. **Check** an item: compute the k hashes.
   - If **any** of those bits is 0 → the item is **definitely not** in the set.
   - If **all** are 1 → the item is **probably** in the set (it may be a **false positive**, because other items set those bits).
4. No false negatives. You cannot delete items from a basic filter (a counting Bloom filter can).
5. Size: for n items and a false-positive rate p, m ≈ −n·ln(p)/(ln 2)² bits, k ≈ (m/n)·ln 2. Rule of thumb: ~10 bits per item gives ~1% false positives.

**Worked example.** 100 million known-bad URLs; the browser must check each visit.
- Store all URLs: several GB. Bloom filter at 1%: 100M × ~10 bits ≈ 120 MB, with k = 7 hashes.
- 99% of safe URLs get "definitely not" from memory in microseconds; ~1% of safe URLs are "maybe" and need a server check. Bad URLs are always "maybe" → checked → blocked.

**Where it is used**
- LSM databases (Cassandra, RocksDB, HBase) keep a Bloom filter per SSTable to skip files that cannot contain a key.
- Caches and CDNs (avoid caching one-hit wonders), duplicate detection in streams, and "username taken?" pre-checks.

**On AWS / Azure**
- Redis/Valkey Bloom filter support (Redis Stack / Valkey bloom module where available), DynamoDB and other databases use them internally; OpenSearch/Lucene and Parquet files use Bloom filters for fast lookups.

**Trade-offs and common mistakes**
- Mistake: using it when false positives are not acceptable without a backing check.
- Mistake: filling it beyond its planned n — the false-positive rate rises quickly. Rebuild or use scalable Bloom filters.

**Interview Q&A**
- *Q: How do you check if a username is taken among 500M users quickly?* A: A Bloom filter in memory answers most "available" cases instantly; on "maybe", check the DB (with a unique constraint as the real guarantee).
- *Q: Why can't a Bloom filter have false negatives?* A: Adding an item sets all its bits; bits are never cleared, so a member always finds all its bits set.

## 2. Write-ahead log (WAL)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-2-write-ahead-log-wal.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-2-write-ahead-log-wal.html)

**The problem.** A database changes data pages in memory and writes them to disk later. If the server crashes in between, committed changes would be lost or pages would be half-written. Durability needs a cheaper, safer way to record changes first.

**How it works**
1. Before a change is applied to the data files, the database **appends a record** describing it to the **write-ahead log (WAL)**: a sequential, append-only file. Each record has a **log sequence number (LSN)**.
2. On commit, the WAL is **flushed to disk (fsync)**. Sequential appends are fast. Then the client gets "committed".
3. Changed data pages stay in memory and are written later in batches; a **checkpoint** records that all changes up to some LSN are in the data files.
4. **Crash recovery:** on restart, the database replays the WAL from the last checkpoint and redoes the committed changes. Nothing committed is lost.
5. **Replication:** replicas receive the WAL stream and apply it (Postgres streaming replication). Replication lag = how far the replica's applied LSN is behind the leader's.
6. **Point-in-time recovery (PITR):** base backup + archived WAL → restore to any second.

**Worked example.** `UPDATE accounts SET balance = 70 WHERE id = 7` commits at LSN 1042. Power fails 2 s later, before the page was written.
- On restart: the last checkpoint is at LSN 1000; replay 1001–1042; account 7 has balance 70. Durable.
- Replica: applied LSN 1040 at the crash → if promoted, it lacks 2 records (≈ the RPO of async replication).

**Where else it appears**
- Kafka's commit log, etcd/Raft logs, LSM-tree databases (WAL + memtable), file systems with journaling, and the event store in event sourcing — all "log first, then apply".

**On AWS / Azure**
- RDS/Aurora PITR (WAL/redo logs to S3), Aurora's storage layer is log-based ("the log is the database"); DynamoDB PITR; Azure SQL / PostgreSQL PITR.
- CDC tools (DMS, Debezium) read the WAL/binlog to stream changes to other systems.

**Trade-offs and common mistakes**
- Every commit waits for an fsync — group commit batches them; `synchronous_commit=off` trades durability for speed.
- Mistake: running out of disk because WAL is retained for a stuck replication slot or a dead CDC consumer.

**Interview Q&A**
- *Q: How does a database guarantee durability?* A: Write-ahead logging: the change is appended to the WAL and flushed before commit returns; data files are updated later; recovery replays the WAL.
- *Q: How does CDC work?* A: It reads the database's log (WAL/binlog) and turns each change into an event — no polling and no changes to app code.
