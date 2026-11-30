# Day 22 — Mon 21 Dec — System design fundamentals · AIP-C01 Domain 2 scenarios · P2 on EKS

> Week 4: Interview mode · AIP-C01 exam in 8 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 Domain 2 scenario practice |
| 09:30–12:30 | Interview prep: system design fundamentals |
| 13:30–16:00 | Project: P2 on EKS with Helm and CI/CD |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — system design fundamentals

### A fixed method (use it in every design round)

1. **Requirements (5 min):** functional (what it does) and non-functional (scale, latency, availability, consistency, cost, security). Ask questions. Write them down.
2. **Estimates (3 min):** users, requests per second (peak = about 2–3× average), data size per day and per year, read/write ratio.
3. **API (3 min):** the main endpoints and their inputs/outputs.
4. **Data model (5 min):** entities, keys, and the database choice with a reason.
5. **High-level design (10 min):** clients → CDN → load balancer → services → cache → database → queues → workers.
6. **Deep dive (15 min):** the hardest part (scaling the hot path, consistency, failure handling).
7. **Trade-offs and wrap-up (4 min):** what you chose, what you gave up, what you would change at 10× scale.

### Building blocks

| Block | Key points |
| --- | --- |
| Caching | Cache-aside, write-through; TTLs; invalidation; hot keys; CDN for static content |
| Queues | Decouple and smooth spikes; at-least-once delivery → idempotent consumers; DLQ |
| Databases | SQL for relations and transactions; NoSQL for scale and simple access patterns |
| Sharding | By key hash or range; avoid hot shards; resharding cost |
| Replication | Leader-follower (read scale), multi-leader, quorum |
| Consistency | Strong vs eventual; read-your-writes |
| CAP | During a network partition, choose consistency or availability |
| Rate limiting | Token bucket; per user/API key; at the edge (API Gateway, WAF) |
| Idempotency | Idempotency keys for retries on payments and writes |
| Back-of-envelope | 1 day ≈ 86,400 s ≈ 10⁵ s; 1M requests/day ≈ 12 RPS |

### Practice: design a URL shortener (45 minutes, aloud)

- Requirements: create a short URL; redirect fast; 100M new URLs/month; 10:1 read:write ratio; 99.99% redirects available; links do not expire unless set.
- Estimates: about 40 writes/s on average, about 400 reads/s, plus peaks. 100M × 12 × 5 years × ~500 bytes ≈ 3 TB.
- Key points to cover: ID generation (base62 of a counter vs a random ID + collision check vs pre-generated key ranges); storage (DynamoDB with `short_id` as the partition key); redirect path with cache (CloudFront / ElastiCache); 301 vs 302 (analytics); abuse protection; analytics through a stream (Kinesis/Firehose → S3).

<!-- deep:interview:start -->
### Deep dive: a full design answer, worked end to end — a URL shortener

Use this as a model for the 7-step method. Say each step aloud.

**1. Requirements.** Functional: create a short link for a long URL; redirect; optional custom alias and expiry; basic click counts. Non-functional: 100M new links/month, 10:1 reads to writes, redirect p99 < 50 ms, 99.99% availability for redirects, links never collide.

**2. Estimates.** Writes: 100M / (30 × 10⁵ s) ≈ 40/s average (~100/s peak). Reads: ~400/s average (~1,000–4,000/s peak with viral links). Storage: 100M × 12 months × 5 years × ~500 B ≈ 3 TB. A 7-character base62 key gives 62⁷ ≈ 3.5 trillion keys — plenty.

**3. API.** `POST /links {url, alias?, ttl?} → {code}`; `GET /{code} → 301/302 Location`; `GET /links/{code}/stats`.

**4. Data model.** `links(code PK, long_url, owner, created_at, expires_at)`. Access is by key only → **DynamoDB** (single-digit ms, scales automatically) is a good fit; a SQL DB would also work at this size.

**5. High-level design.** Clients → CloudFront → API Gateway/ALB → a stateless "links" service → DynamoDB. Redirect path: CloudFront can cache popular redirects for a short TTL; the service reads DynamoDB (with DAX or ElastiCache for hot keys). Clicks go to Kinesis/Firehose → S3 → Athena for stats (off the hot path).

**6. Deep dive — key generation.** Options: (a) hash the URL (MD5 → base62, take 7 chars) — collisions must be checked and handled; same URL → same code (maybe fine); (b) a counter → base62 — unique, but needs a distributed counter and codes are guessable; (c) **random 7-char codes + conditional write** (`attribute_not_exists(code)`), retry on the rare collision — simple and safe. Pick (c) and explain why. Custom aliases use the same conditional write. 301 (cached by browsers, fewer hits, worse analytics) vs 302 (every click reaches you) — choose 302 if click stats matter.

**7. Trade-offs and scale.** Hot links → CDN/cache; abuse → rate limits per user, URL safety checks (malware lists), CAPTCHA for anonymous creation; multi-region for the redirect path with DynamoDB global tables; expiry with DynamoDB TTL.
<!-- deep:interview:end -->

### Questions to answer aloud

1. How do you estimate RPS from daily active users?
2. Cache-aside vs write-through?
3. How do you make a queue consumer safe when messages arrive twice?
4. Explain CAP with a real example.

---

## 2. Certification — AIP-C01 Domain 2 scenario practice

<!-- deep:cert:start -->
### Deep dive: how to read AIP-C01 scenario questions

AIP-C01 questions are long (often 100–200 words) and several answers are technically possible. The skill is to find **the one requirement that decides**.

**A method for each question.**
1. **Read the final sentence first:** what is asked and the qualifier — "MOST operationally efficient", "LEAST latency", "MOST cost-effective", "with the LEAST development effort", "MOST secure".
2. **Scan the scenario for hard constraints:** data residency, "must not leave the VPC", "must stream", "existing REST API", "human approval required", "near real time", "millions of documents nightly", "custom model".
3. **Predict the answer** before reading the options (for example "this needs return of control" or "prompt caching").
4. **Eliminate** options that break any hard constraint (a public endpoint when traffic must stay private; synchronous API Gateway for a 5-minute job).
5. **Choose** between the remaining ones with the qualifier: managed and serverless for "least effort"; caching/smaller models/batch for "cost"; streaming/caching/closer region for "latency".

**Distractor patterns to recognize.**
- A custom build (SageMaker endpoint, self-hosted vector DB) when a managed feature already does it.
- The right service with the wrong feature (Guardrails denied topics vs PII filters; Knowledge Bases `Retrieve` vs `RetrieveAndGenerate`).
- Fixes for the wrong problem: provisioned throughput for a latency issue caused by a long prompt (prompt caching/shorter context is the fix).
- Security answers that are too broad (`bedrock:*` on `*`) vs scoped to model ARNs.

**Today's exercise.** For 30 Domain 2 questions, write: the qualifier word, the deciding constraint, and the feature that satisfies both. This list becomes your revision sheet for Days 26–29.
<!-- deep:cert:end -->

### Steps

1. Do 30 Domain 2 practice questions (Skill Builder prep plan or a third-party set).
2. For each scenario, write the **one requirement that decides the answer** (for example "least operational overhead", "must stream", "user must confirm", "existing API").
3. Build your own map table below and add to it as you study.

### Map: requirement → AWS feature

| Requirement in the question | Likely answer |
| --- | --- |
| Least operational overhead for RAG | Bedrock Knowledge Bases |
| Full control of retrieval and ranking | Custom RAG with `Retrieve` + your prompt, or OpenSearch directly |
| Agent must call internal APIs | Bedrock Agent action groups (Lambda + OpenAPI) or AgentCore Gateway |
| Human must approve an action | User confirmation / return of control / Step Functions wait for callback |
| Long response, better UX | Streaming (`ConverseStream`) |
| Many models, one code path | Converse API |
| Multi-step flow with retries | Step Functions (or Bedrock Flows for low code) |
| Enterprise Q&A with permissions from SaaS sources | Amazon Q Business |
| Offline, large volume, low cost | Batch inference |

---

## 3. Project — P2 on EKS with Helm and CI/CD

### Lab steps

1. Create a small EKS cluster with Terraform (the `terraform-aws-modules/eks/aws` module): 1 managed node group of 2 × `t3.medium` (or Spot), private subnets. **Destroy it at the end of each work day.**
2. Use **EKS Pod Identity** (or IRSA) so that the copilot pod can call Bedrock and CloudWatch Logs. Give it read-only Logs permissions and `bedrock:InvokeModel` on one model.
3. Write a Helm chart `charts/sre-copilot`: Deployment (probes, requests/limits), Service, ServiceAccount, ClusterRole (read-only) + binding, ConfigMap for limits.
4. GitHub Actions: test → build → Trivy → push to ECR → `helm upgrade --install` (OIDC to AWS; `aws eks update-kubeconfig`).
5. Deploy a "broken" demo app in another namespace (for example a CrashLoop app). Call `/investigate` through `kubectl port-forward` and check the report.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Back-of-envelope estimation

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-1-back-of-envelope-estimation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-1-back-of-envelope-estimation.html)

**The problem.** In a design interview you must size the system before you choose parts: how many servers, how much storage, can one database handle it? Interviewers expect quick, rounded estimates, not exact math.

**How it works — the method**
1. **Users → requests:** DAU × actions per user per day = requests/day.
2. **Requests/day → per second:** divide by ~100,000 (1 day = 86,400 s). Peak = 2–3× average (more for spiky products).
3. **Read/write split:** for example 10:1.
4. **Storage:** new items/day × size × retention (+ replication factor, + indexes ~30%).
5. **Bandwidth:** RPS × payload size.
6. **Servers:** peak RPS / RPS per server (measured or assumed), + headroom for one AZ failure.
7. **Memory for cache:** hot fraction of the data (often 20%) × item size.

**Useful numbers:** 1M/day ≈ 12/s · 100M/day ≈ 1,200/s · 1 KB × 1M = 1 GB · 1 year ≈ 3.2 × 10⁷ s.

**Worked example — a photo-sharing app.** 10M DAU; each user views 50 photos and uploads 0.2 a day; photo = 500 KB, thumbnail = 20 KB.
- Reads: 500M/day ≈ 6,000/s average, ~15,000/s peak. Writes: 2M uploads/day ≈ 23/s.
- Storage: 2M × 520 KB ≈ 1 TB/day ≈ 365 TB/year (S3 with lifecycle tiers, not a DB).
- Egress: 15,000/s × 20 KB (mostly thumbnails) ≈ 300 MB/s at peak → a CDN is required.
- Metadata DB: 2M rows/day, ~1 KB each = 2 GB/day — fine for one DB with read replicas or DynamoDB.

**On AWS / Azure**
- Translate the estimates into choices: S3/Blob for large objects, CloudFront/Front Door for egress, DynamoDB/Cosmos DB for very high key-value rates, Aurora/Azure SQL for relational data.
- Check service limits (for example Lambda concurrency, API Gateway RPS quotas) against your peaks.

**Trade-offs and common mistakes**
- Mistake: spending 10 minutes on precise math. Round to powers of 10 and move on.
- Mistake: forgetting peaks, replication (×3), or indexes.
- Mistake: not using the estimate — say what it implies ("1 TB/day means object storage, not a database").

**Interview Q&A**
- *Q: 50M DAU, each sending 20 messages a day. Writes per second?* A: 1B/day ≈ 12,000/s average, ~30,000/s peak — too much for one SQL primary, so partition (for example by conversation ID) or use a store built for high write rates.
- *Q: Why estimate at all?* A: The numbers decide the architecture: one box vs sharding, DB vs object storage, whether a CDN or cache is needed.

### 4.2 Data modeling from access patterns

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-2-data-modeling-from-access-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-2-data-modeling-from-access-patterns.html)

**The problem.** Teams pick a database first ("we use Postgres" or "we use DynamoDB") and fit the data later. The right model comes from **how the data is read and written**.

**How it works**
1. **List the access patterns** with their rates and latency needs. Example: get order by ID (high), list a customer's orders newest first (high), list orders by status for ops (low), monthly revenue report (rare).
2. **Relational (SQL) model:** normalize into tables, add indexes for the patterns, use joins and transactions. Best when patterns change often or ad-hoc queries are needed.
3. **NoSQL key-value/document model (DynamoDB):** design **keys** for each pattern; denormalize; often a **single-table design**:
   - `PK = CUSTOMER#42`, `SK = ORDER#2026-11-30#9001` → one query returns a customer's orders sorted by date.
   - `PK = ORDER#9001`, `SK = ITEM#1..n` → an order with its items.
   - A **GSI** on `status` for the ops pattern.
4. Send rare analytics to a warehouse (Redshift/Athena/Synapse), not the OLTP store.

**Worked example.** An orders system with 30,000 reads/s for "my orders" and 2,000 writes/s.
- SQL: `orders(customer_id, created_at)` index; read replicas for the read load; joins with items. Works well up to large scale; flexible.
- DynamoDB: the key design above; each page is one `Query` with predictable single-digit ms latency at any scale, no connection limits; but a new pattern ("orders by product") needs a new GSI or a stream to another store.

**On AWS / Azure**
- RDS/Aurora, DynamoDB (on-demand or provisioned, GSIs, Streams), DocumentDB; Azure SQL, Cosmos DB (choose the partition key carefully), Table Storage.
- Use DynamoDB Streams / CDC to feed search and analytics stores.

**Trade-offs and common mistakes**
- SQL: flexible and familiar; scaling writes needs work.
- NoSQL: massive scale and predictable latency; rigid for new queries; data duplication.
- Mistake: designing DynamoDB tables like SQL tables (one per entity, then "joins" in code).
- Mistake: a low-cardinality partition key (`status`) → hot partitions.

**Interview Q&A**
- *Q: SQL or NoSQL for this design?* A: I list the access patterns first. If they are known, simple and at very high scale, DynamoDB with keys per pattern; if they are relational, changing, or need transactions across entities, SQL.
- *Q: What is a single-table design?* A: Several entity types in one DynamoDB table, with generic PK/SK attributes shaped so that each access pattern is one Query, avoiding joins.

---

## 5. DSA — Backtracking

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d22-backtracking.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d22-backtracking.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Backtracking** builds candidates one choice at a time and explores all of them with recursion: **choose** → **explore** (recurse) → **unchoose** (undo), then try the next choice. It is a depth-first walk of a decision tree. **Prune** branches that cannot lead to a valid answer to save time. The output size is often exponential (2ⁿ subsets, n! permutations), so state that complexity clearly.

**Spot it when**
- "All subsets / combinations / permutations", "all valid …", "N-Queens", "Sudoku", "word search".
- The question asks for **every** solution, not the best one (for the best one, DP may be better).

**Walkthrough (Subsets of [1, 2, 3]).** At index 0: choose 1 → at index 1: choose 2 → choose 3 → record [1,2,3]; unchoose 3 → record [1,2]; unchoose 2 → choose 3 → [1,3]; unchoose → [1]; unchoose 1 → choose 2 → [2,3], [2]; choose 3 → [3]; → []. 8 subsets.

**Template**
```python
res, path = [], []
def dfs(i):                       # or dfs(start) for combinations
    if DONE(i):
        res.append(path[:])       # copy!
        return
    for choice in CHOICES(i):
        if not VALID(choice):     # prune
            continue
        path.append(choice)
        dfs(NEXT(i, choice))
        path.pop()                # undo
dfs(0)
```

**Complexity.** Subsets O(n · 2ⁿ); permutations O(n · n!); combination sum depends on the target (exponential).

**Common mistakes**
- Appending `path` instead of `path[:]` (all results end up as the same, finally empty, list).
- Forgetting to undo (`pop`) → wrong paths.
- Duplicates: sort first and skip equal values at the same level (`if j > start and nums[j] == nums[j-1]: continue`).

**Practice**

**1. [Subsets](https://leetcode.com/problems/subsets/)** — *Hint:* at each index: include or exclude.
<details><summary>Solution</summary>

```python
def subsets(nums):
    res, path = [], []
    def dfs(i):
        if i == len(nums):
            res.append(path[:]); return
        path.append(nums[i]); dfs(i + 1); path.pop()
        dfs(i + 1)
    dfs(0)
    return res
```
O(n · 2ⁿ).
</details>

**2. [Combination Sum](https://leetcode.com/problems/combination-sum/)** — *Hint:* loop from `start`; the same number can be reused (recurse with j, not j + 1); stop when the remainder < 0.
<details><summary>Solution</summary>

```python
def combinationSum(candidates, target):
    candidates.sort()
    res, path = [], []
    def dfs(start, remain):
        if remain == 0:
            res.append(path[:]); return
        for j in range(start, len(candidates)):
            c = candidates[j]
            if c > remain:
                break                      # prune (sorted)
            path.append(c); dfs(j, remain - c); path.pop()
    dfs(0, target)
    return res
```
</details>

**3. [Permutations](https://leetcode.com/problems/permutations/)** — *Hint:* track which items are already used.
<details><summary>Solution</summary>

```python
def permute(nums):
    res, path, used = [], [], [False] * len(nums)
    def dfs():
        if len(path) == len(nums):
            res.append(path[:]); return
        for i, x in enumerate(nums):
            if not used[i]:
                used[i] = True; path.append(x)
                dfs()
                path.pop(); used[i] = False
    dfs()
    return res
```
O(n · n!).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Back-of-envelope estimation; Data modeling from access patterns (explain each aloud in 1 minute)
- [ ] DSA (Backtracking): Subsets, Combination Sum, Permutations
<!-- extras-tasks:end -->
- [ ] Learn the 7-step system design method
- [ ] Study the building-blocks table
- [ ] Design a URL shortener in 45 minutes, aloud and recorded
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01: 30 Domain 2 practice questions; write the deciding requirement for each
- [ ] AIP-C01: extend the requirement → feature map
- [ ] AIP-C01: 2 hours of the Skill Builder prep plan
- [ ] P2: EKS cluster with Terraform and Pod Identity
- [ ] P2: Helm chart with read-only RBAC
- [ ] P2: CI/CD deploys with Helm; one real investigation on EKS
- [ ] Destroy the EKS cluster at the end of the day

## Resources

- System Design Primer: https://github.com/donnemartin/system-design-primer
- EKS Pod Identity: https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html
- terraform-aws-modules/eks: https://registry.terraform.io/modules/terraform-aws-modules/eks/aws/latest
