# Day 25 — Vector search at scale · LLM gateway

> [← Day 24](day-24.md) · [Day 25 plan](../daily-plan/day-25.md) · [Day 26 →](day-26.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Vector search at scale

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d25-1-vector-search-at-scale.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d25-1-vector-search-at-scale.html)

**The problem.** A RAG system holds 20 million chunk embeddings of 1,024 dimensions. Exact search compares the query with every vector (20M × 1,024 multiplications per query) — too slow. Memory is also huge. How do you search vectors at scale?

**How it works**
1. **ANN indexes** trade a little recall for big speed:
   - **HNSW:** a multi-layer graph. Search starts at the top layer and greedily moves to closer neighbours, layer by layer. Very fast and accurate; memory-heavy. Tuning: `M` (links per node), `ef_construction`, `ef_search` (higher = better recall, slower).
   - **IVF:** cluster vectors into `nlist` cells (k-means); search only the `nprobe` closest cells.
2. **Compression:**
   - **Scalar quantization** (float32 → int8): 4× smaller.
   - **Product quantization (PQ):** split the vector into sub-vectors and store codes: 10–60× smaller, lower recall (often re-rank the top results with full vectors).
   - **Binary embeddings / smaller dimensions** (Matryoshka models: 1,024 → 256).
3. **Sharding:** split vectors across nodes (by tenant, or randomly); query all relevant shards in parallel and merge the top-k (scatter-gather).
4. **Filters:** metadata filters (tenant, date, ACL) combined with ANN; pre-filtering can hurt recall — use engines with filtered HNSW or partition by the filter field (tenant).

**Worked example.** 20M × 1,024 × 4 bytes = 82 GB of raw vectors; HNSW adds ~20–40% for links → ~110 GB of RAM.
- int8 quantization → ~28 GB; 256 dimensions → ~7 GB. Recall@10 measured on your eval set drops from 0.97 to 0.94 — acceptable with a reranker.
- 4 shards → each ~2–7 GB; p95 query latency ~20 ms.

**On AWS / Azure**
- OpenSearch k-NN (HNSW/IVF, FAISS/Lucene engines, quantization), Aurora/RDS pgvector (HNSW, `halfvec`), S3 Vectors for cheap large-scale storage, Bedrock Knowledge Bases on top.
- Azure AI Search vector indexes (HNSW, quantization), Cosmos DB vector search.

**Trade-offs and common mistakes**
- Recall vs latency vs memory — measure recall on **your** queries, not on benchmarks.
- Mistake: re-embedding with a new model in place — build a new index, dual-run, then switch.
- Mistake: ACL filtering after retrieval (users may see others' data in top-k counts or leaks).

**Interview Q&A**
- *Q: How do you scale vector search to 1B vectors?* A: Quantization (PQ/int8) or smaller dimensions, IVF-PQ or DiskANN-style disk indexes, sharding by tenant or ID with scatter-gather, and reranking the top candidates.
- *Q: HNSW `ef_search`: what does it change?* A: How many candidates are explored per query: higher gives better recall and higher latency.

## 2. LLM gateway

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d25-2-llm-gateway.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d25-2-llm-gateway.html)

**The problem.** 30 teams call LLM providers directly with their own API keys. Nobody knows total spend, PII may leak into prompts, a provider outage breaks many apps, and every team re-builds retries, logging and fallbacks.

**How it works**
An **LLM gateway** is an internal service that all LLM traffic goes through:
1. **Auth and identity:** teams call the gateway with their own credentials; provider keys stay in the gateway.
2. **Quotas and budgets:** tokens per minute and $ per month per team/app; reject or downgrade when exceeded.
3. **Routing:** choose a model per request — by policy (cheap model for classification, larger model for reasoning), by region (data residency), or by load.
4. **Reliability:** retries with backoff, **fallback** to another model/provider/region on 429/5xx, timeouts, circuit breakers.
5. **Safety:** PII masking/redaction before the prompt leaves, guardrails on input/output, prompt-injection filters, logging with redaction.
6. **Caching:** exact and semantic caching (next day), prompt caching where the provider supports it.
7. **Observability and cost:** log tokens, latency, model, team and cost for every call; dashboards and chargeback.
8. **One API:** an OpenAI-compatible or Converse-style API, so changing models does not change app code.

**Worked example.** Team A's chatbot spikes to 3× traffic at 10:00.
- The gateway sees Team A at 95% of its TPM quota, routes simple turns to a smaller model, and returns 429 for the rest with Retry-After.
- At 10:05 Provider 1 returns 429s across the board; the gateway fails over to the same model in another region (cross-region inference) or to Provider 2. Other teams see no impact.
- Month-end report: Team A spent $4,100, 70% on one prompt that resends a 6,000-token system prompt — the gateway's data shows that prompt caching would cut it by half.

**On AWS / Azure**
- Bedrock (one API for many models, cross-region inference, guardrails, application inference profiles for cost tracking) behind API Gateway + Lambda/ECS; open-source gateways such as LiteLLM or Envoy AI Gateway on EKS.
- Azure API Management **AI gateway** policies (token limits, semantic caching, load balancing across Azure OpenAI deployments).

**Trade-offs and common mistakes**
- The gateway is on every request path: keep it fast (single-digit ms overhead), stateless and multi-AZ.
- Mistake: logging full prompts with PII into plain logs.
- Mistake: one global quota — one team can starve all others.

**Interview Q&A**
- *Q: Design an LLM platform for 50 internal teams.* A: An LLM gateway with auth, per-team quotas, routing and fallbacks, guardrails and PII masking, caching, and full cost and quality observability; teams never hold provider keys.
- *Q: How do you control LLM cost?* A: Per-team budgets, model routing (small models first), prompt caching, semantic caching, max-token limits, batch for offline work, and showing cost per feature.
