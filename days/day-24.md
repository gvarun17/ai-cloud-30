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

<!-- deep:interview:start -->
### Deep dive: platform engineering — what "good" looks like

Platform engineering = building an **internal product** (paved roads) that makes the right way the easy way for application teams. Interviewers test whether you think like a product owner for developers.

**Golden paths.** A template (Backstage software template or a repo template) creates a new service with: a Dockerfile, a Helm chart or ECS task definition, Terraform for its database/queue, CI/CD workflows (tests, scans, signing, deploy), dashboards and alerts with SLOs, and ownership metadata. A developer goes from idea to a deployed "hello world" in under an hour.

**Self-service with guardrails.** Teams create resources through the platform (Crossplane/ACK, Terraform modules, a portal) within policies (OPA/Kyverno, SCPs): approved regions, tags required, encryption on, no public buckets. Exceptions go through a reviewed process.

**Multi-tenant clusters.** Namespace per team with ResourceQuotas, LimitRanges, default-deny NetworkPolicies, Pod Security "restricted", per-namespace RBAC and IAM via Pod Identity. Separate clusters (or accounts) for prod vs non-prod and for regulated workloads. Karpenter for nodes; cost split by namespace/labels.

**Measuring the platform.** DORA metrics (deployment frequency, lead time for changes, change failure rate, time to restore), onboarding time, adoption of golden paths, developer satisfaction surveys, cost per service.

**Upgrades without drama.** A version matrix for Kubernetes and add-ons; upgrade non-prod first; blue/green clusters for major changes or in-place with PDBs and surge settings; automated conformance tests after each upgrade.

**Worked answer: "Design a CI/CD platform for 100 teams."** Reusable workflows versioned by the platform team; autoscaling self-hosted runners (Actions Runner Controller) isolated per team; shared caches; one registry with signing and scanning; GitOps (Argo CD ApplicationSets) for deploys; Argo Rollouts canaries with SLO-based analysis; OIDC everywhere; policy gates; DORA dashboards per team.
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: AIP-C01 Domains 4 and 5 — optimize, test and troubleshoot

**Optimization (Domain 4, 12%).** Think in three dimensions and their levers.
- **Cost:** smallest model that passes evals; **prompt caching**; trim retrieved context (fewer, better chunks); cap output tokens; **batch inference** for offline; **intelligent prompt routing**; distillation; provisioned throughput only for steady high use; tag usage with **application inference profiles** for chargeback.
- **Latency:** streaming; **latency-optimized inference** for supported models; smaller models; shorter prompts; cache answers; parallel tool calls; keep components in the same region.
- **Throughput/reliability:** quotas (request increases), **cross-region inference**, retries with backoff + jitter, provisioned throughput, async queues to smooth peaks.
- **Monitoring:** CloudWatch Bedrock metrics — `Invocations`, `InvocationLatency`, `InputTokenCount`, `OutputTokenCount`, `InvocationThrottles`, `InvocationClientErrors`/`ServerErrors`; dashboards and alarms; invocation logs for deep analysis.

**Testing and validation (Domain 5, 11%).**
- **Model evaluation jobs:** automatic (built-in tasks/metrics or your dataset), **human** (your team or AWS-managed), **LLM-as-a-judge** (correctness, completeness, faithfulness, harmfulness, etc.).
- **RAG evaluation** for Knowledge Bases: retrieval-only (context relevance, coverage) and retrieve-and-generate (correctness, faithfulness, citation precision/coverage).
- **Regression testing:** golden datasets in CI; canary releases of new prompts/models; A/B tests on real traffic.

**Troubleshooting map.**
| Symptom | Likely cause → fix |
| --- | --- |
| `AccessDeniedException` | Model access not enabled, IAM missing the model ARN, SCP deny, wrong region |
| `ThrottlingException` | Quota reached → backoff, cross-region inference, quota increase, provisioned throughput |
| `ValidationException` | Wrong body/parameters, input longer than the context window, unsupported feature for that model |
| Agent does the wrong thing | Enable **trace** to see the orchestration steps; fix instructions or action-group schemas |
| KB answers poorly | Check ingestion job status/errors, call `Retrieve` alone to inspect chunks, adjust chunking/metadata filters |
| Guardrail blocks good answers | Review the guardrail trace/intervention reason; tune thresholds or topic definitions |

**Worked scenario.** "After a model upgrade, users report worse answers and higher cost." → Run the evaluation set on old vs new model; compare token usage per request in CloudWatch/invocation logs; roll back via the inference profile/config flag; fix the prompt for the new model; release as a canary.
<!-- deep:cert:end -->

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

**The idea.** **Dynamic programming (DP)** solves a problem by combining answers to **smaller sub-problems** that repeat. Steps: (1) define the **state** in words ("dp[a] = fewest coins to make amount a"); (2) write the **transition** (how dp[a] comes from smaller states); (3) set the **base cases**; (4) choose the **order** (bottom-up so that smaller states are ready). Start with recursion + memoization if that is easier to see, then convert to a table. If dp[i] only needs the last one or two values, keep just those (O(1) space).

**Spot it when**
- "Number of ways", "minimum/maximum cost", "can you reach/make …", with choices at each step.
- A greedy choice fails on a counterexample (coins [1, 3, 4], amount 6: greedy 4+1+1 = 3 coins; best 3+3 = 2).

**Walkthrough (Coin Change, coins [1, 2, 5], amount 11).** dp[0] = 0. dp[1] = dp[0]+1 = 1. dp[2] = min(dp[1], dp[0]) + 1 = 1. dp[3] = min(dp[2], dp[1]) + 1 = 2. … dp[5] = dp[0] + 1 = 1. … dp[10] = dp[5] + 1 = 2. dp[11] = min(dp[10], dp[9], dp[6]) + 1 = min(2, 3, 2) + 1 = 3 (5 + 5 + 1).

**Template — 1-D bottom-up**
```python
dp = [BASE] + [INIT] * n
for i in range(1, n + 1):
    for choice in CHOICES:
        if FITS(i, choice):
            dp[i] = BEST(dp[i], dp[PREV(i, choice)] + COST)
return dp[n]
```

**Complexity.** Number of states × work per state. Coin Change: O(amount × coins) time, O(amount) space.

**Common mistakes**
- An unclear state definition → wrong transitions. Write the definition in a comment first.
- Wrong initial values (use infinity for "min" problems, 0 for "count" problems with dp[0] = 1).
- House Robber: forgetting that you may skip more than one house.

**Practice**

**1. [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/)** — *Hint:* ways(n) = ways(n−1) + ways(n−2) — Fibonacci.
<details><summary>Solution</summary>

```python
def climbStairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```
O(n) time, O(1) space.
</details>

**2. [House Robber](https://leetcode.com/problems/house-robber/)** — *Hint:* at house i: rob it (best up to i−2 + money) or skip it (best up to i−1).
<details><summary>Solution</summary>

```python
def rob(nums):
    prev2 = prev1 = 0
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
```
O(n) time, O(1) space.
</details>

**3. [Coin Change](https://leetcode.com/problems/coin-change/)** — *Hint:* the walkthrough above.
<details><summary>Solution</summary>

```python
def coinChange(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1
```
O(amount × coins).
</details>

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
