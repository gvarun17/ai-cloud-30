# Day 11 — Thu 10 Dec — AIF-C01 EXAM · RAG pipeline · P1 hybrid search + rerank

> Week 2: LLMs + RAG · Milestone: Cert 1 done

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–08:00 | Light review (scenario tables only) |
| 09:00–11:00 | **AIF-C01 exam (90 minutes)** |
| 14:00–16:00 | Project (light): hybrid search + reranker |
| 16:30–17:30 | Rest |
| Evening | Off. Read the RAG notes below only if you want to. |

---

## 1. Certification — take the AIF-C01 exam

- Log in 30 minutes early for online check-in (photos of ID and room).
- After the exam: note the topics that surprised you in `weak-answers.md`. They help with AIP-C01 later.
- The result can take up to 5 business days. Add the badge to LinkedIn when it arrives (Credly).

---

## 2. Interview prep — the RAG pipeline from start to end (read lightly today)

### What to know

**Offline (indexing) path**
1. **Load:** connectors for S3, Confluence, SharePoint, wikis, databases.
2. **Parse:** text from PDFs, HTML and tables. Keep the structure (headings, lists, tables).
3. **Chunk:** fixed size with overlap, or by structure (headings/sections), or semantic chunking. Typical: 300–1,000 tokens, 10–20% overlap.
4. **Enrich:** metadata (source, title, date, owner, access level).
5. **Embed** and **store** (vector index + keyword index).
6. **Keep it fresh:** incremental updates, deletes, re-embedding on model change.

**Online (query) path**
1. (Optional) **Rewrite the query:** expand acronyms, use chat history to make a standalone question.
2. **Retrieve:** top-k by vector, keyword or hybrid.
3. **Rerank:** a cross-encoder scores (query, chunk) pairs more accurately.
4. **Build the prompt:** instructions + context with IDs + question.
5. **Generate** with low temperature.
6. **Post-process:** check citations, apply guardrails, log everything.

**How to explain RAG from scratch (practice this — it is a common interview question)**
> "An LLM only knows what was in its training data. RAG gives it a search step. We split our documents into chunks, turn each chunk into an embedding, and store them in a vector index. When a question comes in, we embed it, find the most similar chunks, and put them into the prompt with an instruction to answer only from them and cite sources. This gives current, private and checkable answers without retraining the model. The hard parts are chunking, retrieval quality, access control, and measuring whether answers are faithful."

<!-- deep:interview:start -->
### Deep dive: chunking — the most underrated RAG decision (light reading)

Retrieval can only return what the chunks contain. Bad chunks = bad answers, whatever the model.

**Fixed-size chunks** (for example 500 tokens, 15% overlap) are simple and a fine baseline. Problem: they cut through the middle of a table, a code block or a step-by-step list.

**Structure-aware chunks** split on headings, paragraphs, list items and tables, then merge small pieces up to a size limit. For runbooks and docs this usually beats fixed-size chunks a lot. Keep the **heading path** with each chunk ("Payments › Incidents › ERR-4012") as text or metadata — it gives the chunk context.

**Hierarchical (parent-child) chunks:** index small child chunks (200 tokens) for precise matching, but give the model the larger parent section (1,000 tokens) for context.

**Semantic chunking:** split where the topic changes (embedding similarity between sentences drops). More compute at ingestion; useful for long unstructured text.

**How to choose — with evals, not opinions.** Build 3 versions of the index (fixed 500, structure-aware, parent-child), run your golden questions, and compare hit rate@5 and faithfulness. Typical outcome on documentation: structure-aware or parent-child wins by 10–20 points.

**Other ingestion details that matter:** extract tables as Markdown (not flattened text); remove navigation/boilerplate; keep document dates and owners as metadata; record the source URL for citations; handle deletes (remove chunks of deleted documents) and updates (re-embed only changed documents).
<!-- deep:interview:end -->

### Questions to answer aloud

1. Explain RAG from scratch in 2 minutes (use the script above in your own words).
2. How do you choose the chunk size?
3. What metadata do you store with each chunk, and why?
4. How do you keep the index fresh when documents change or are deleted?

---

## 3. Project — P1 hybrid search and a reranker (light)

### Lab steps

1. **Keyword search** with Postgres full-text search on the `tsv` column:
   ```sql
   SELECT id, ts_rank_cd(tsv, plainto_tsquery('english', %s)) AS kw
   FROM chunks WHERE tsv @@ plainto_tsquery('english', %s)
   ORDER BY kw DESC LIMIT 20;
   ```
2. **Vector search:** top 20 from Day 10.
3. **Merge with Reciprocal Rank Fusion (RRF):** `score = Σ 1 / (60 + rank)` over both lists. Keep the top 10.
4. **Rerank** the top 10 to the top 5. Options: a Bedrock rerank model (`bedrock-agent-runtime` Rerank API) if it is in your region, or a small cross-encoder in the container.
5. Keep a flag `RETRIEVAL_MODE=vector|hybrid|hybrid_rerank` so that you can compare modes on Day 12.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Sharding (partitioning)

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

### 4.2 Consistent hashing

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

---

## 5. DSA — Exam day — one warm-up only (optional)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (exam day — optional).** **Slow and fast pointers:** slow moves 1 step, fast moves 2. When fast reaches the end, slow has covered half the distance → the middle. The same idea detects cycles (Day 9) and finds the cycle start.

**Practice**

**1. [Middle of the Linked List](https://leetcode.com/problems/middle-of-the-linked-list/)** — *Hint:* loop while `fast and fast.next`.
<details><summary>Solution</summary>

```python
def middleNode(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow
```
O(n) time, O(1) space. For even length this returns the second middle.
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Sharding (partitioning); Consistent hashing (explain each aloud in 1 minute)
- [ ] DSA (Exam day — one warm-up only (optional)): Middle of the Linked List
<!-- extras-tasks:end -->
- [ ] Take the AIF-C01 exam
- [ ] Note surprising exam topics in `weak-answers.md`
- [ ] Read the RAG pipeline notes (light)
- [ ] Practice "explain RAG from scratch" once, aloud
- [ ] P1: keyword search query on `tsv`
- [ ] P1: RRF merge of keyword and vector results
- [ ] P1: reranker step and the `RETRIEVAL_MODE` flag
- [ ] Rest in the evening

## Resources

- Bedrock rerank: https://docs.aws.amazon.com/bedrock/latest/userguide/rerank.html
- Reciprocal Rank Fusion paper: https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
