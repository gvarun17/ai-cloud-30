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

### Questions to answer aloud

1. How do you enforce document permissions at 1M-document scale?
2. How do you re-index when the embedding model changes, with no downtime?
3. Where does the latency go in this design? How do you hit p95 < 5 s?
4. What does one answer cost? Show the formula.

---

## 2. Certification — AIP-C01 official practice exam 1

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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Vector search at scale

- **What:** ANN indexes (HNSW, IVF-PQ) find similar vectors fast. At scale: shard by tenant or ID range, quantize vectors, and filter with metadata.
- **When / trade-off:** Memory is the main cost. Recall falls with aggressive quantization or filtering.
- **Say it in an interview:** "20M 1,024-dim vectors are ~80 GB raw, so I quantize or reduce dimensions."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d25-1-vector-search-at-scale.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d25-1-vector-search-at-scale.html)

### 4.2 LLM gateway

- **What:** One internal service in front of all model providers: auth, quotas per team, routing, fallbacks, caching, logging, PII masking and cost tracking.
- **When / trade-off:** Central control and one place to change providers. It must be highly available and add little latency.
- **Say it in an interview:** "Teams call the gateway, never the model APIs directly."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d25-2-llm-gateway.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d25-2-llm-gateway.html)

---

## 5. DSA — Dynamic programming (more patterns)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d25-dynamic-programming-more-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d25-dynamic-programming-more-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Subsequence DP (LIS): dp[i] = best ending at i; O(n²), or O(n log n) with binary search.
- Word Break: dp[i] = can the prefix of length i be split.
- Grid DP: dp[r][c] = dp[r-1][c] + dp[r][c-1].

**Practice**

| Problem | Level |
| --- | --- |
| [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) | Medium |
| [Word Break](https://leetcode.com/problems/word-break/) | Medium |
| [Unique Paths](https://leetcode.com/problems/unique-paths/) | Medium |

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
