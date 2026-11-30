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

### Questions to answer aloud

1. How do you estimate RPS from daily active users?
2. Cache-aside vs write-through?
3. How do you make a queue consumer safe when messages arrive twice?
4. Explain CAP with a real example.

---

## 2. Certification — AIP-C01 Domain 2 scenario practice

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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Back-of-envelope estimation

- **What:** 1 day ≈ 10⁵ seconds; 1M requests/day ≈ 12 RPS; peak ≈ 2–3× average. Storage = items × size × retention. Bandwidth = RPS × payload size.
- **When / trade-off:** Shows you can size a system before you choose components.
- **Say it in an interview:** "100M writes a month is about 40 writes a second on average, so one DB node is fine for writes."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-1-back-of-envelope-estimation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-1-back-of-envelope-estimation.html)

### 4.2 Data modeling from access patterns

- **What:** List the queries first, then design tables and keys. SQL for relations and ad-hoc queries; NoSQL (DynamoDB) when access patterns are known and scale is large.
- **When / trade-off:** A NoSQL model fitted to known queries is fast but rigid. SQL is flexible but needs care at very large scale.
- **Say it in an interview:** "In DynamoDB I design keys from the access patterns, often a single-table design."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d22-2-data-modeling-from-access-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d22-2-data-modeling-from-access-patterns.html)

---

## 5. DSA — Backtracking

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d22-backtracking.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d22-backtracking.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Build a choice, recurse, then undo the choice ("choose → explore → unchoose").
- Prune branches early when they cannot lead to an answer.
- Complexity is often exponential: say it out loud.

**Practice**

| Problem | Level |
| --- | --- |
| [Subsets](https://leetcode.com/problems/subsets/) | Medium |
| [Combination Sum](https://leetcode.com/problems/combination-sum/) | Medium |
| [Permutations](https://leetcode.com/problems/permutations/) | Medium |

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
