# Day 25 — AI system design 1: document Q&A for 1 million documents

> [← Day 24](day-24.md) · [Day 25 plan](../daily-plan/day-25.md) · [Day 26 →](day-26.md) · [Interview prep index](README.md)

### Practice (45 minutes, aloud)

**Requirements to state**
- 1M documents (PDF, HTML, Confluence), 50 GB of text; 5,000 employees; 20 questions/second at peak.
- p95 answer latency under 5 seconds (time to first token under 1.5 s).
- Answers must cite sources; users only see documents they can access.
- Documents change daily.

**Design to cover**
1. **Ingestion:** connectors → a queue → parser workers (layout-aware PDF parsing) → chunker (structure-aware, ~500 tokens, overlap) → embedder (batched) → vector + keyword index. ACLs and metadata stored with each chunk. Incremental updates from change events; deletes handled.
2. **Index:** hybrid search (OpenSearch or Azure AI Search, or pgvector + full-text at smaller scale). Estimate: 1M docs × ~20 chunks = 20M vectors × 1,024 dims × 4 bytes ≈ 80 GB raw → use quantization or a smaller dimension.
3. **Query path:** auth → query rewrite (with chat history) → hybrid retrieve top 50 **filtered by the user's groups** → rerank to 5–8 → prompt with IDs → generate with streaming → citation check → guardrails.
4. **Evals:** golden set by department; retrieval and faithfulness metrics; CI gate; online feedback.
5. **Operations:** traces per request; dashboards for latency, tokens, cost, refusal rate; alerts.
6. **Cost:** embedding cost one time + per update; per-query cost = retrieval + rerank + generation tokens. Cache frequent questions. Route simple questions to a smaller model.
7. **Trade-offs:** managed (Knowledge Bases) vs custom; chunk size; reranker latency vs quality.

### Deep dive: AI system design — the questions behind every good answer

When asked "Design document Q&A for 1M documents", interviewers listen for these decisions. Make each one explicitly.

1. **Who can see what?** Document-level permissions from the source systems (SharePoint ACLs, Confluence spaces) stored with chunks and enforced **at retrieval** using the user's groups. Sync permission changes.
2. **How fresh must answers be?** Hourly? Real time? Drives the ingestion design (event-driven CDC vs scheduled crawls) and cost.
3. **What does "good" mean?** A golden set by department, retrieval and faithfulness targets, refusal behaviour, latency targets (TTFT < 1.5 s, full answer < 6 s).
4. **Ingestion at scale.** Queue-based workers; layout-aware parsing; dedup (same document in two places); incremental re-embedding; dead-letter handling for bad files; cost estimate for the initial embedding (tokens × price).
5. **Index design.** ~20M chunks; hybrid search; quantization or smaller dimensions to fit memory; sharding by tenant/department; reranker on the top 50.
6. **Generation.** Model routing (small model for simple questions), citations required, grounding checks, streaming.
7. **Operations.** Tracing per question (retrieval scores, chunks, model, tokens, cost); dashboards; feedback capture; alerts on eval drops, cost spikes, guardrail hits.
8. **Cost.** Per-question cost = embedding of the query + search + rerank + generation tokens; plus fixed index cost. Show a number and the main levers (caching, routing, fewer chunks).
9. **Failure modes.** Provider throttling (fallbacks, cross-region), index rebuilds (blue/green indexes), poisoned documents (sanitizing, provenance).

**How to structure the 45 minutes.** 5 min requirements + numbers; 10 min high-level boxes (ingestion, index, query path, eval, ops); 20 min deep dives on permissions, retrieval quality and cost; 5 min trade-offs and what you would build first (a managed MVP with Knowledge Bases, then custom parts where needed).

### Questions to answer aloud

1. How do you enforce document permissions at 1M-document scale?
2. How do you re-index when the embedding model changes, with no downtime?
3. Where does the latency go in this design? How do you hit p95 < 5 s?
4. What does one answer cost? Show the formula.
