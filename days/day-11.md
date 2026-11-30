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

## Tasks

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
