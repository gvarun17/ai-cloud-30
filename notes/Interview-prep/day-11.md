# Day 11 — the RAG pipeline from start to end (read lightly today)

> [← Day 10](day-10.md) · [Day 11 plan](../daily-plan/day-11.md) · [Day 12 →](day-12.md) · [Interview prep index](README.md)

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

### Deep dive: chunking — the most underrated RAG decision (light reading)

Retrieval can only return what the chunks contain. Bad chunks = bad answers, whatever the model.

**Fixed-size chunks** (for example 500 tokens, 15% overlap) are simple and a fine baseline. Problem: they cut through the middle of a table, a code block or a step-by-step list.

**Structure-aware chunks** split on headings, paragraphs, list items and tables, then merge small pieces up to a size limit. For runbooks and docs this usually beats fixed-size chunks a lot. Keep the **heading path** with each chunk ("Payments › Incidents › ERR-4012") as text or metadata — it gives the chunk context.

**Hierarchical (parent-child) chunks:** index small child chunks (200 tokens) for precise matching, but give the model the larger parent section (1,000 tokens) for context.

**Semantic chunking:** split where the topic changes (embedding similarity between sentences drops). More compute at ingestion; useful for long unstructured text.

**How to choose — with evals, not opinions.** Build 3 versions of the index (fixed 500, structure-aware, parent-child), run your golden questions, and compare hit rate@5 and faithfulness. Typical outcome on documentation: structure-aware or parent-child wins by 10–20 points.

**Other ingestion details that matter:** extract tables as Markdown (not flattened text); remove navigation/boilerplate; keep document dates and owners as metadata; record the source URL for citations; handle deletes (remove chunks of deleted documents) and updates (re-embed only changed documents).

### Questions to answer aloud

1. Explain RAG from scratch in 2 minutes (use the script above in your own words).
2. How do you choose the chunk size?
3. What metadata do you store with each chunk, and why?
4. How do you keep the index fresh when documents change or are deleted?
