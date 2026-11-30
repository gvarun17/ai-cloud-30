# Day 25 — Thu 24 Dec — AI system design 1 · AIP-C01 practice exam 1 · Polish READMEs

> Week 4: Interview mode · AIP-C01 exam in 5 days · Decision point: score < 65% → reschedule AIP-C01

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIP-C01 official practice exam 1 + review |
| 10:00–12:30 | Interview prep: AI system design 1 |
| 13:30–16:00 | Project: polish all READMEs, pin repos |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## 1. Interview prep — AI system design 1: document Q&A for 1 million documents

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

<!-- deep:interview:start -->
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
<!-- deep:interview:end -->

### Questions to answer aloud

1. How do you enforce document permissions at 1M-document scale?
2. How do you re-index when the embedding model changes, with no downtime?
3. Where does the latency go in this design? How do you hit p95 < 5 s?
4. What does one answer cost? Show the formula.

---

## 2. Certification — AIP-C01 official practice exam 1

<!-- deep:cert:start -->
### Deep dive: what to do with your practice-exam result today

**Read your score as a decision, not a feeling.**
- **≥ 75%:** keep the date. Spend Days 26–29 on weak domains and timed practice.
- **65–75%:** keep the date only if one or two domains explain most errors and you can fix them in 3 days. Otherwise move it 1–2 weeks.
- **< 65%:** reschedule to mid-January (AWS allows rescheduling up to 24 hours before the exam). Continue the rest of the plan; return to AIP-C01 after the interview-prep peak.

**Analyse errors by type (this matters more than the total).**
- *Didn't know the feature* (e.g. return of control, application inference profiles) → add to the feature list and read the docs page.
- *Knew it, misread the requirement* → practise the qualifier-first reading method (Day 22).
- *Two services confused* → write a two-line comparison (Guardrails PII filter vs Comprehend PII detection; Knowledge Bases vs Kendra vs Q Business; Agents vs AgentCore vs Step Functions).
- *Time pressure* → practise 20-question timed blocks at ~2.5 minutes per question.

**Build your final revision sheet (one page per domain).** For each domain: the 10 features most likely to appear, each with "use when …". Re-read it on Days 28–29.
<!-- deep:cert:end -->

### Steps

1. AWS Skill Builder official practice exam (or the official practice question set + a full third-party exam).
2. Real conditions: 180 minutes (or a proportional time), no notes.
3. Review **every** question. For each wrong answer, write the deciding requirement and the right feature.
4. Count errors by domain.
5. **Decision:** if you score below about 65%, reschedule AIP-C01 to mid-January (AWS allows rescheduling up to 24 hours before the exam). Keep the rest of the plan.

---

## 3. Project — polish all READMEs and pin the repos

### Checklist for each repo (P1, P2, P3)

- [ ] One-line summary at the top + a demo video link
- [ ] An architecture image
- [ ] "Why these choices" section with 3 trade-offs
- [ ] Results table with real numbers
- [ ] How to deploy and how to destroy
- [ ] Cost estimate
- [ ] CI badge
- [ ] License file
- Pin P1, P2 and P3 on your GitHub profile.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Vector search at scale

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

### 4.2 LLM gateway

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

---

## 5. DSA — Dynamic programming (more patterns)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d25-dynamic-programming-more-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d25-dynamic-programming-more-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** More DP shapes:
- **Subsequence DP:** dp[i] = the best answer for a subsequence that **ends at** i; look back at all j < i. LIS is the classic (O(n²); O(n log n) with a "tails" array + binary search).
- **Prefix/segmentation DP:** dp[i] = can the first i characters be split into valid words? dp[i] is true if some j < i has dp[j] true and `s[j:i]` is a word.
- **Grid DP:** dp[r][c] from the cell above and the cell to the left.

**Spot it when**
- "Longest increasing / common subsequence", "can this string be segmented", "number of paths in a grid", "edit distance".

**Walkthrough (LIS, [10, 9, 2, 5, 3, 7, 101, 18]).** dp starts all 1. 5: smaller before it is 2 → dp=2. 3: 2 → dp=2. 7: 2, 5, 3 → max dp 2 + 1 = 3. 101: max before = 3 → 4. 18: 4 as well. Answer 4 (2, 3, 7, 18).

**Templates**
```python
# LIS O(n^2)
dp = [1] * n
for i in range(n):
    for j in range(i):
        if a[j] < a[i]:
            dp[i] = max(dp[i], dp[j] + 1)

# LIS O(n log n): tails[k] = smallest tail of an increasing subsequence of length k+1
import bisect
tails = []
for x in a:
    i = bisect.bisect_left(tails, x)
    if i == len(tails): tails.append(x)
    else: tails[i] = x
# len(tails) is the answer
```

**Complexity.** LIS O(n²) or O(n log n); Word Break O(n² × check) (use a set of words, and limit j by the max word length); Unique Paths O(R × C), or O(C) space with one row.

**Common mistakes**
- LIS: returning dp[-1] instead of max(dp).
- Word Break: forgetting dp[0] = True.
- Grid DP: the first row/column base cases.

**Practice**

**1. [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/)** — *Hint:* either template; explain both.
<details><summary>Solution</summary>

Use the O(n log n) "tails" template; return `len(tails)`.
</details>

**2. [Word Break](https://leetcode.com/problems/word-break/)** — *Hint:* dp[i] = s[:i] can be segmented.
<details><summary>Solution</summary>

```python
def wordBreak(s, wordDict):
    words, L = set(wordDict), max(map(len, wordDict))
    dp = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - L), i):
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[-1]
```
O(n × L) checks.
</details>

**3. [Unique Paths](https://leetcode.com/problems/unique-paths/)** — *Hint:* one row: `row[c] += row[c-1]`.
<details><summary>Solution</summary>

```python
def uniquePaths(m, n):
    row = [1] * n
    for _ in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
    return row[-1]
```
O(m × n) time, O(n) space. (Math: C(m+n−2, m−1).)
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Vector search at scale; LLM gateway (explain each aloud in 1 minute)
- [ ] DSA (Dynamic programming (more patterns)): Longest Increasing Subsequence, Word Break, Unique Paths
<!-- extras-tasks:end -->
- [ ] Design document Q&A for 1M documents, aloud and recorded
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01 practice exam 1 under real conditions
- [ ] Review every question; count errors by domain
- [ ] Decide: keep 29 Dec or reschedule (score < 65%)
- [ ] Polish the README of P1, P2 and P3 (checklist above)
- [ ] Pin the 3 repos on GitHub

## Resources

- AWS Skill Builder AIP-C01 prep: https://skillbuilder.aws/
- AWS exam rescheduling policy: https://aws.amazon.com/certification/policies/before-testing/
