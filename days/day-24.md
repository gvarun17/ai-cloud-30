# Day 24 — Wed 23 Dec — Platform system design · AIP-C01 Domains 4–5 · P2 README + demo

> Week 4: Interview mode · AIP-C01 exam in 6 days · Milestone: P2 published

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 Domains 4 and 5 |
| 09:30–12:30 | Interview prep: platform system design |
| 13:30–16:00 | Project: P2 README, demo video, LinkedIn post |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — platform system design

### Practice A: a CI/CD platform for 100 teams (45 minutes)

Cover these points:
- **Golden paths:** templates for new services (repo, pipeline, Dockerfile, Helm chart, IaC) so that teams start the right way.
- **Pipelines as code:** reusable workflows (GitHub Actions reusable workflows / composite actions) owned by the platform team and versioned.
- **Runners:** self-hosted autoscaling runners on Kubernetes (Actions Runner Controller) or Spot instances; isolation per team for security.
- **Artifacts:** one registry with immutable tags, image signing, SBOMs and scans.
- **Deploy:** GitOps (Argo CD / Flux) per environment; progressive delivery (Argo Rollouts); automatic rollback on SLO burn.
- **Security:** OIDC everywhere; no long-lived secrets; policy as code (OPA/Kyverno) as a gate.
- **Developer experience:** a portal (Backstage) with service catalog, ownership and scorecards.
- **Scale and cost:** caching (dependency and Docker layer caches), concurrency limits, cost per team.
- **Metrics:** DORA metrics — deployment frequency, lead time, change failure rate, time to restore.

### Practice B: a multi-tenant Kubernetes platform (45 minutes)

Cover these points:
- **Tenancy model:** namespace per team (soft isolation) vs cluster per team (hard isolation). Most companies use namespaces + strong policy, and separate clusters for prod vs non-prod or for regulated workloads.
- **Isolation:** ResourceQuotas and LimitRanges; NetworkPolicies (default deny); Pod Security Standards (restricted); RBAC per namespace; separate node pools for noisy or sensitive workloads (taints/tolerations).
- **Identity:** Pod Identity/IRSA per service account; no node-wide IAM permissions.
- **Policy:** Kyverno/OPA Gatekeeper — require labels, limits and approved registries; block privileged pods.
- **Platform add-ons:** ingress (AWS LB Controller), cert-manager, external-dns, External Secrets, Karpenter, metrics/logs/traces stack.
- **Cost split:** Kubecost/OpenCost by namespace and label; showback or chargeback.
- **Upgrades:** blue/green clusters or in-place with PDBs; an add-on version matrix.

### Questions to answer aloud

1. Namespace per team vs cluster per team: how do you decide?
2. How do you stop one team's pods from taking all the cluster's resources?
3. What are DORA metrics, and how does the platform improve them?
4. How do you upgrade 30 EKS clusters safely?

---

## 2. Certification — AIP-C01 Domains 4 (12%) and 5 (11%)

### Domain 4 — Operational efficiency and optimization

- **Cost:** choose the smallest model that passes your evals; prompt caching; shorter prompts and outputs; batch inference; intelligent prompt routing; provisioned throughput only when usage is steady and high; distillation to a smaller model.
- **Latency:** streaming; latency-optimized inference (for supported models); smaller models; fewer retrieval chunks; cache answers; parallel tool calls; keep the app in the same region as the model.
- **Throughput and quotas:** know the on-demand quotas (tokens and requests per minute); request increases; cross-region inference profiles; exponential backoff with jitter on `ThrottlingException`.
- **Vector store efficiency:** right embedding dimension; binary embeddings; OpenSearch Serverless capacity settings; index tuning.
- **Monitoring:** CloudWatch metrics for Bedrock (`Invocations`, `InvocationLatency`, `InputTokenCount`, `OutputTokenCount`, `InvocationThrottles`, `InvocationClientErrors`); dashboards and alarms; cost allocation with **application inference profiles** and tags.

### Domain 5 — Testing, validation and troubleshooting

- **Model evaluation jobs:** automatic (accuracy, robustness, toxicity on built-in or custom datasets), human (your team or AWS-managed), **LLM-as-a-judge** (correctness, completeness, faithfulness, harmfulness).
- **RAG evaluation** for Knowledge Bases: retrieval (context relevance, coverage) and retrieve-and-generate (correctness, faithfulness, citation precision).
- **Agent tracing:** turn on trace in agent calls to see the pre-processing, orchestration (rationale, tool calls) and post-processing steps.
- **Common errors and fixes:**
  - `AccessDeniedException`: IAM, model access not enabled, SCP, or wrong region.
  - `ThrottlingException`: quota hit → backoff, cross-region inference, provisioned throughput.
  - `ValidationException`: wrong request body, too many tokens for the context window, wrong parameter names.
  - `ModelNotReadyException` / timeouts: retry with backoff; check the model status.
  - Poor RAG answers: check ingestion sync status, chunking, retrieval results (call `Retrieve` alone), metadata filters.
- **Testing practices:** golden datasets, regression evals in CI, A/B tests, canary releases of new prompts/models.

### Self-check

1. You must track Bedrock cost per application. What do you use?
2. Users wait too long for the first words of a reply. Name 2 fixes.
3. You get `ValidationException` only on long documents. Why?
4. A Knowledge Base gives wrong answers. What do you check first?
5. Which evaluation type uses a model to judge faithfulness and completeness?

<details><summary>Answers</summary>

1. Application inference profiles with tags (and cost allocation). 2. Streaming; a smaller or latency-optimized model; a shorter prompt. 3. The input is larger than the model's context window. 4. Call `Retrieve` alone to see the retrieved chunks (and check the sync status). 5. LLM-as-a-judge evaluation.
</details>

---

## 3. Project — P2 README, demo video and LinkedIn post

### Steps

1. README: what it does; architecture (EKS, Helm, Pod Identity, MCP server, LangGraph agent, Bedrock, CloudWatch); safety design (read-only RBAC, limits, no write tools); the eval table from Day 23; cost per investigation; how to run it.
2. A **2-minute** demo: break an app → call `/investigate` → show the trace and the report.
3. LinkedIn post: "An SRE copilot that finds the root cause of Kubernetes failures" with 2 numbers (accuracy on 8 scenarios, average cost per investigation).

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Object storage and presigned URLs

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d24-1-object-storage-and-presigned-urls.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d24-1-object-storage-and-presigned-urls.html)

**The problem.** Users upload large files (videos, PDFs). If the files go through your API servers, the servers spend CPU, memory and bandwidth just moving bytes; request timeouts and API Gateway's 10 MB payload limit get in the way.

**How it works**
1. Store large objects in **object storage** (S3/Blob), and only metadata (owner, key, size, status) in the database.
2. **Presigned URLs:** the API (after checking the user's permission) signs a URL that allows **one operation** (PUT or GET) on **one object key** for a **short time** (for example 5–15 minutes). The client uses it directly with S3.
3. **Upload flow:** client → API "I want to upload" → API returns a presigned PUT URL (and records the pending upload) → the client PUTs the file to S3 (multipart for large files) → an **S3 event** triggers processing (virus scan, thumbnail, transcoding, RAG ingestion) → the DB status becomes READY.
4. **Download flow:** the API checks access and returns a presigned GET URL (or a CloudFront signed URL for cached delivery).

**Worked example.** 10,000 users each upload a 200 MB video per day = 2 TB/day.
- Through the API: 2 TB of traffic through your servers; long requests; the servers need much more bandwidth and memory.
- Presigned + direct to S3: your API handles 10,000 tiny requests; S3 takes the bytes; processing starts from events; you scale workers on the queue.

**On AWS / Azure**
- S3 presigned URLs (SDK `generate_presigned_url`), multipart upload, S3 event notifications → SQS/Lambda/EventBridge, CloudFront signed URLs/cookies; Transfer Acceleration for far clients.
- Azure Blob Storage SAS tokens (user delegation SAS), Event Grid on blob created.

**Trade-offs and common mistakes**
- Mistake: long expiry times or URLs for whole prefixes — a leaked URL is a leak of data.
- Mistake: trusting the client's file type/size — set `Content-Type`/size conditions in the signature (presigned POST policies) and validate after upload.
- Mistake: public buckets. Keep Block Public Access on.

**Interview Q&A**
- *Q: How do you let users upload 5 GB files?* A: Presigned multipart upload directly to S3, an event-driven processing pipeline, and status tracking in the DB.
- *Q: How do you secure downloads?* A: Authorize in the API, then issue a short-lived presigned or CloudFront signed URL for that one object.

### 4.2 Inverted index and search

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d24-2-inverted-index-and-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d24-2-inverted-index-and-search.html)

**The problem.** "Find all tickets that mention 'timeout error'." A SQL `LIKE '%timeout%'` scans every row and cannot rank results by relevance. Search engines use an **inverted index**.

**How it works**
1. **Analyze** each document: split into tokens, lowercase, remove stop words, stem ("errors" → "error").
2. Build the **inverted index:** for each term, a **posting list** of the documents (and positions) that contain it.
   - `timeout → [1, 3, 9]`, `error → [3, 4, 9]`
3. **Query:** analyze the query the same way, look up each term's posting list, intersect (AND) or union (OR) them → candidates `[3, 9]`.
4. **Rank** with BM25: rare terms count more (IDF), more occurrences count more but with diminishing returns, shorter documents get a boost.
5. **Scale:** split the index into **shards** (parallel search) with **replicas** (availability + read throughput). The coordinator merges top results from each shard.
6. **Hybrid search** combines BM25 with vector search (Days 10–12) for RAG.

**Worked example.** 50M support tickets.
- `LIKE` scan: minutes.
- OpenSearch with 10 shards × 1 replica: the query "timeout error" touches two short posting lists on each shard, scores ~2,000 candidates, returns the top 10 in ~30 ms.
- Updates: the DB stays the source of truth; changes stream (CDC) into the index within seconds — eventually consistent.

**On AWS / Azure**
- Amazon OpenSearch Service / Serverless (BM25 + k-NN vectors), Kendra; Postgres full-text search (`tsvector`, GIN) for smaller scale.
- Azure AI Search (BM25 + vectors + semantic ranker).

**Trade-offs and common mistakes**
- Index updates are near-real-time, not instant (refresh interval ~1 s).
- Mistake: too many small shards (overhead) or too few huge shards (slow recovery). Aim for tens of GB per shard.
- Mistake: using the search index as the primary database.

**Interview Q&A**
- *Q: How does a search engine find documents so fast?* A: An inverted index maps terms to posting lists; queries intersect short lists instead of scanning documents; results are ranked with BM25.
- *Q: How do you keep search in sync with the DB?* A: CDC or an outbox → a stream → an indexer; re-index from the DB when mappings change.

---

## 5. DSA — Dynamic programming (1-D)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d24-dynamic-programming-1-d.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d24-dynamic-programming-1-d.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Define the state (dp[i] = best answer up to i) and the transition.
- Start with recursion + memoization, then convert to a bottom-up table.
- Often you only need the last 1–2 values: O(1) space.

**Practice**

| Problem | Level |
| --- | --- |
| [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/) | Easy |
| [House Robber](https://leetcode.com/problems/house-robber/) | Medium |
| [Coin Change](https://leetcode.com/problems/coin-change/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Object storage and presigned URLs; Inverted index and search (explain each aloud in 1 minute)
- [ ] DSA (Dynamic programming (1-D)): Climbing Stairs, House Robber, Coin Change
<!-- extras-tasks:end -->
- [ ] Design a CI/CD platform for 100 teams, aloud (45 minutes)
- [ ] Design a multi-tenant Kubernetes platform, aloud (45 minutes)
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01 Domain 4: cost, latency, quotas, monitoring metrics, inference profiles
- [ ] AIP-C01 Domain 5: evaluation jobs, RAG evaluation, agent tracing, common errors
- [ ] Answer the 5 self-check questions
- [ ] AIP-C01: 2 hours of the Skill Builder prep plan
- [ ] P2: README with architecture, safety design, evals and cost
- [ ] P2: 2-minute demo video
- [ ] P2: LinkedIn post

## Resources

- Bedrock CloudWatch metrics: https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring.html
- Bedrock evaluation: https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html
- DORA metrics: https://dora.dev/guides/dora-metrics-four-keys/
