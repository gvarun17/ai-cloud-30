# Day 12 — advanced RAG and failure modes

> [← Day 11](day-11.md) · [Day 12 plan](../daily-plan/day-12.md) · [Day 13 →](day-13.md) · [Interview prep index](README.md)

### What to know

**Retrieval improvements**
- **Hybrid search:** keyword (BM25) finds exact terms like error codes and names; vectors find meaning. Merge with RRF.
- **Reranking:** a cross-encoder reads the query and the chunk together. It is slower but much more accurate. Retrieve 20–50, rerank to 5.
- **Query rewriting:** turn "what about the second one?" into a standalone question using chat history.
- **Multi-query / HyDE:** make several versions of the query, or a hypothetical answer, and search with each.
- **Parent-child chunks:** search small chunks for precision, then return the bigger parent section for context.
- **Metadata filters:** date, product, team, access level.

**Failure modes and fixes**

| Failure | Symptom | Fix |
| --- | --- | --- |
| Wrong chunk retrieved | Answer is about a nearby topic | Hybrid search, reranking, better chunking, metadata filters |
| Right info split across chunks | Partial answer | Larger chunks, overlap, parent-child retrieval |
| Missing context | "I don't know" when the doc exists | Check ingestion and parsing (tables, PDFs), raise k |
| Lost in the middle | Model ignores chunks in the middle of a long context | Fewer, better-ranked chunks; put the best first |
| Stale data | Old answer after a doc update | Incremental re-indexing, delete handling, show doc dates |
| Hallucinated citation | Cites a source that does not say that | Faithfulness evals, citation check in code |
| Access leak | User sees a doc they should not | Filter by ACL at retrieval, not after |

**How to debug a bad answer (say this in interviews)**
1. Look at the retrieved chunks first. Was the right chunk in the top k?
2. If no → a retrieval problem (chunking, embedding, query, filters).
3. If yes → a generation problem (prompt, context order, model choice).
4. Add the case to the eval set so that it never comes back.

### Deep dive: a systematic way to improve a RAG system

When a RAG system gives poor answers, teams often change the model first. Strong engineers measure and fix the pipeline stage by stage.

**1. Build the golden set.** 50–200 real questions with the expected source documents (and reference answers for some). Include easy, hard, ambiguous and **out-of-scope** questions. This set is your test suite.

**2. Measure retrieval separately.** Hit rate@k and MRR. If the right chunk is not in the top 5, no prompt can fix the answer. Typical fixes, in order:
- better **chunking** (structure-aware, keep headings);
- **hybrid search** (BM25 + vectors with RRF) — big gains for IDs, error codes, product names;
- a **reranker** on the top 20–50;
- **query rewriting** for follow-up questions ("what about the second one?" → a full question);
- **metadata filters** (product, version, date).

**3. Then measure generation.** Faithfulness (claims supported by context), answer relevance, refusal correctness. Fixes: clearer instructions ("answer only from the context; cite IDs; say you don't know"), put the best chunks first, fewer but better chunks (avoid "lost in the middle"), a stronger model only if the prompt is not the issue.

**4. Make it a loop.** Every user-reported bad answer becomes a new golden-set item. CI runs the evals on every change and blocks regressions.

**Worked example.** Baseline: hit@5 = 0.62, faithfulness 0.81. Structure-aware chunking → hit@5 0.71. Hybrid search → 0.83 (error-code questions fixed). Reranker → 0.90. Prompt with citation rules → faithfulness 0.93. Total cost increase: a reranker call (~30 ms) per question. This kind of story — numbers per change — is exactly what interviewers want to hear about your project.

### Questions to answer aloud

1. Your RAG bot gives wrong answers for error codes like `ERR-4012`. Why, and what do you change?
2. How do you debug one bad RAG answer?
3. What is "lost in the middle," and how do you avoid it?
4. Where do you enforce document permissions in a RAG system?
5. How do you show that hybrid search + reranking is better than vector only?
