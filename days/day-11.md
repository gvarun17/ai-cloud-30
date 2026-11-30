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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Sharding (partitioning)

- **What:** Split data across many databases by a key: by hash (even spread) or by range (good for range queries, risk of hot spots).
- **When / trade-off:** Scales writes and storage. Cross-shard queries and transactions become hard, and resharding is costly.
- **Say it in an interview:** "Pick the shard key from the main access pattern, for example customer_id."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d11-1-sharding-partitioning.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d11-1-sharding-partitioning.html)

### 4.2 Consistent hashing

- **What:** Nodes and keys sit on a hash ring; each key goes to the next node on the ring. Adding a node moves only about 1/N of the keys. Virtual nodes even out the load.
- **When / trade-off:** Used in caches, DynamoDB-style stores and load balancers.
- **Say it in an interview:** "Consistent hashing keeps cache misses low when we add or remove nodes."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d11-2-consistent-hashing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d11-2-consistent-hashing.html)

---

## 5. DSA — Exam day — one warm-up only (optional)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Keep it light today.

**Practice**

| Problem | Level |
| --- | --- |
| [Middle of the Linked List](https://leetcode.com/problems/middle-of-the-linked-list/) | Easy |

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
