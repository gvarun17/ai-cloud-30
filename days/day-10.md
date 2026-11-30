# Day 10 — Wed 9 Dec — Embeddings and vector DBs · AIF-C01 final review · P1 /ask endpoint

> Week 2: LLMs + RAG · AIF-C01 exam TOMORROW · Milestone: P1 RAG works end to end

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIF-C01 final review |
| 10:00–12:30 | Interview prep: embeddings and vector databases |
| 13:30–15:30 | Project: P1 /ask endpoint |
| 16:00–17:00 | Light review only |
| 22:00 | Sleep |

---

## 1. Interview prep — embeddings and vector databases

### What to know

**Embeddings**
- An embedding model maps text to a fixed-length vector (for example 1,024 numbers). Similar meaning → nearby vectors.
- **Similarity measures:** cosine similarity (angle; the most common), dot product (same as cosine when vectors are normalized), Euclidean (L2) distance.
- **Dimensions:** more dimensions can hold more detail, but use more storage and compute. Some models let you choose a smaller size (Matryoshka-style embeddings).
- Use the **same model** for documents and queries. If you change the model, re-embed everything.

**Nearest-neighbor search**
- Exact (flat) search compares the query with every vector. It is correct but slow at scale.
- **Approximate nearest neighbor (ANN)** trades a little recall for big speed:
  - **HNSW:** a multi-layer graph. Fast and accurate, uses more memory. Parameters: `m` (links per node), `ef_construction` (build quality), `ef_search` (query quality vs speed).
  - **IVF:** clusters vectors; searches only the closest clusters (`lists`, `probes`).
  - **Quantization (PQ, scalar, binary):** compresses vectors to save memory.

**Vector store options**

| Option | When |
| --- | --- |
| pgvector (RDS / Aurora Postgres) | You already run Postgres; you need SQL filters and joins; moderate scale |
| OpenSearch (Serverless or managed) | Hybrid keyword + vector search at scale; Bedrock Knowledge Bases default |
| Pinecone, Weaviate, Qdrant, Milvus | Dedicated vector DB, managed or self-hosted, very large scale |
| S3 Vectors | Low-cost storage of large vector sets with less frequent queries |
| In-memory (FAISS) | Prototypes, small static sets |

**Metadata filters**
- Store metadata with each chunk: source, date, team, access level.
- Filter at query time (`WHERE team = 'payments'`) for relevance **and** for access control.
- Pre-filtering with ANN can lower recall. Test it.

<!-- deep:interview:start -->
### Deep dive: how vector search finds "similar" text, and how to tune it

**Embeddings capture meaning.** An embedding model maps "How do I reset my password?" and "I forgot my login credentials" to vectors that point in similar directions, even though they share few words. Search = embed the query, find the vectors with the highest **cosine similarity** (the cosine of the angle between them; with normalized vectors, this equals the dot product).

**Why exact search does not scale.** Comparing the query with 10M vectors of 1,024 dimensions = 10 billion multiplications per query. ANN indexes avoid that.

**HNSW in plain words.** Picture several layers of a "small-world" graph: the top layer has few nodes with long links; lower layers are denser. Search enters at the top, greedily moves to the neighbour closest to the query, then drops a layer and repeats, until the bottom layer gives a short list of close candidates. Parameters: `m` (links per node — more links = better recall, more memory), `ef_construction` (build quality), and `ef_search` (how many candidates to explore per query — the main knob for recall vs latency at query time).

**Tuning with your eval set.** Recall@10 vs exact search on 200 real queries: `ef_search = 10` → 0.86 recall, 2 ms; `ef_search = 40` → 0.96, 4 ms; `ef_search = 100` → 0.99, 8 ms. Pick the cheapest setting that meets your retrieval target.

**Metadata filters.** Real RAG needs filters: tenant, team, document type, date, and **permissions**. In pgvector you can combine `WHERE tenant_id = $1` with `ORDER BY embedding <=> $2 LIMIT 10`; watch the plan — a very selective filter can make the ANN index return too few rows (increase `ef_search`, use iterative index scans, or partition by tenant).

**Choosing the store.** Already on Postgres with ≤ a few million vectors and SQL filters → **pgvector**. Hybrid keyword + vector search at large scale, or Bedrock Knowledge Bases' default → **OpenSearch**. Very large, multi-tenant, or a managed vector-only service → Pinecone/Weaviate/Qdrant. Cheap storage for huge, rarely queried sets → **S3 Vectors**.

**Model changes.** Vectors from two different embedding models are not comparable. Changing the model means re-embedding everything into a new index, then switching over.
<!-- deep:interview:end -->

### Questions to answer aloud

1. What is an embedding, and why does cosine similarity work for search?
2. HNSW vs IVF: trade-offs?
3. When would you choose pgvector over OpenSearch or Pinecone?
4. You change the embedding model. What must you do?
5. How do you make sure a user only retrieves documents they are allowed to see?

### Mini-lab (30 minutes)

In `psql`, run the same query with `SET hnsw.ef_search = 10;` and then `= 100;`. Compare the latency (`EXPLAIN ANALYZE`) and whether the top 5 results change.

---

## 2. Certification — AIF-C01 final review

<!-- deep:cert:start -->
### Deep dive: exam technique and your one-page summary for tomorrow

**Before the exam (tonight).** Write a one-page summary from memory, then check it: the 5 domains and weights (20/24/28/14/14); the service maps (Day 9); Bedrock features (Day 8); the customization order (prompt → RAG → fine-tune → continued pre-training); training vs inference options; metrics (precision, recall, F1, accuracy trap; ROUGE/BLEU/BERTScore for text); responsible-AI tools (Clarify, A2I, Guardrails, Model Cards); governance tools (CloudTrail, Config, Audit Manager, Artifact, Macie, PrivateLink, KMS).

**During the exam.**
1. **Read the last sentence first:** what is asked — "MOST cost-effective", "LEAST operational overhead", "MOST secure"? This word picks between two plausible answers.
2. **Underline the constraints:** "no ML expertise", "must cite sources", "real time", "data must not leave the VPC", "consistent output".
3. **Eliminate:** usually two options are clearly wrong (wrong service category). Choose between the remaining two by the constraint word.
4. **Prefer managed** when the question stresses effort/time; prefer **custom** only when it stresses control or a special requirement.
5. **Flag and move on** after ~90 seconds. Return at the end. Never leave a blank — there is no penalty for guessing.
6. "Multiple response" questions say how many to pick — check the count.

**Time plan.** 65 questions in 90 minutes ≈ 80 seconds each. At 45 minutes you should be past question 32. Keep 10 minutes for flagged questions.

**Online exam checklist (OnVUE).** Run the system test today; clear desk; ID ready; quiet room; no second monitor; phone away (it may be used for check-in photos only); stable network; join 30 minutes early.
<!-- deep:cert:end -->

### Steps

1. Read every row of `weak-answers.md` for AIF-C01. Say the right answer aloud.
2. Re-read the scenario-pattern tables from Days 7, 8 and 9.
3. Memorize the AI service table from Day 1 (which service for which need).
4. Do 20 practice questions only from your weakest domain.
5. **Stop studying by 17:00.** Prepare your ID and test the online exam system check (Pearson VUE OnVUE) if you test from home.

### Exam-day rules

- Read the last line of the question first: it says what is asked ("MOST cost-effective", "LEAST operational overhead").
- Remove the 2 clearly wrong options, then choose between the last 2.
- Flag hard questions, move on, and come back.
- There is no penalty for a wrong answer. Never leave a question blank.

---

## 3. Project — P1 /ask endpoint with RAG and citations

### Lab steps

1. Create `app/rag.py`:
   ```python
   def retrieve(conn, query_vec, k=5):
       sql = """
         SELECT id, doc_key, chunk_no, content, 1 - (embedding <=> %s::vector) AS score
         FROM chunks ORDER BY embedding <=> %s::vector LIMIT %s
       """
       with conn.cursor() as cur:
           cur.execute(sql, (query_vec, query_vec, k))
           return cur.fetchall()

   SYSTEM = (
     "Answer only from the context. If the context does not contain the answer, say "
     "'I don't know based on the documents.' Cite sources as [doc_key#chunk_no]."
   )

   def build_prompt(question, rows):
       ctx = "\n\n".join(f"<doc id='{r[1]}#{r[2]}'>\n{r[3]}\n</doc>" for r in rows)
       return f"<context>\n{ctx}\n</context>\n\nQuestion: {question}"
   ```
2. Add `POST /ask` with the body `{"question": "..."}`:
   - Embed the question → `retrieve` → `build_prompt` → `chat()` from Day 8.
   - Return `{"answer", "sources": [{"doc", "score"}], "usage": {...}}`.
3. Log the retrieval scores and the latency of each step (embed, search, generate).
4. Test with 5 questions that **are** in your docs and 2 that are **not**. The 2 must get "I don't know."
5. Deploy through the pipeline. Mark the milestone in the README.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Database indexes: B-tree vs LSM-tree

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

### 4.2 Read replicas and replication lag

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

---

## 5. DSA — Linked lists (light day before the exam)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d10-linked-lists-light-day-before-the-exam.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d10-linked-lists-light-day-before-the-exam.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (light day).** **Two pointers with a fixed gap.** To find the n-th node from the end in one pass, move a `fast` pointer n+1 steps ahead of `slow` (both start at a dummy node). Then move both together. When `fast` reaches the end (None), `slow` is just before the node to remove. The dummy makes removing the head safe.

**Walkthrough (1→2→3→4→5, n = 2).** dummy→1→…; fast moves 3 steps → node 3. Move both: (slow 1, fast 4), (2, 5), (3, None). slow = 3 → remove 3.next (4) → 1→2→3→5.

**Complexity.** O(L) time, one pass, O(1) space.

**Common mistakes:** a gap of n instead of n+1 (slow stops on the node itself, not before it); no dummy node → crash when removing the first node.

**Practice**

**1. [Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/)**
<details><summary>Solution</summary>

```python
def removeNthFromEnd(head, n):
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n + 1):
        fast = fast.next
    while fast:
        fast, slow = fast.next, slow.next
    slow.next = slow.next.next
    return dummy.next
```
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Database indexes: B-tree vs LSM-tree; Read replicas and replication lag (explain each aloud in 1 minute)
- [ ] DSA (Linked lists (light day before the exam)): Remove Nth Node From End of List
<!-- extras-tasks:end -->
- [ ] Study embeddings, similarity measures, HNSW/IVF, vector store options, metadata filters
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: compare `ef_search` 10 vs 100
- [ ] AIF-C01: read all weak answers aloud
- [ ] AIF-C01: 20 questions from the weakest domain
- [ ] AIF-C01: ID ready and online-exam system check done
- [ ] P1: `/ask` endpoint with retrieval, a grounded prompt and citations
- [ ] P1: 5 in-scope and 2 out-of-scope test questions pass
- [ ] Stop by 17:00, sleep by 22:00

## Resources

- pgvector HNSW options: https://github.com/pgvector/pgvector#hnsw
- Pearson VUE OnVUE system test: https://home.pearsonvue.com/aws/onvue
- AIF-C01 exam guide: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html
