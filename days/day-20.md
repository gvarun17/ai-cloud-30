# Day 20 — Sat 19 Dec — End-to-end delivery story · AIP-C01 Domain 1 (part 2) · P2 tools

> Week 3: Agents + evals · AIP-C01 exam in 10 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 Domain 1 (data management and compliance) |
| 09:30–12:30 | Interview prep: tell the end-to-end story of your projects |
| 13:30–16:00 | Project: P2 real tools for Kubernetes and CloudWatch |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — the end-to-end delivery story

Most interviews include "Tell me about a project you built." Today you prepare a strong answer for P1 and P3.

### What to know

**A 3-minute project answer (structure)**
1. **Problem** (20 s): who needs it and why.
2. **Architecture** (60 s): the main components and **why** you chose each one (one trade-off for each).
3. **Delivery** (30 s): IaC, CI/CD, security scans, OIDC, rollout strategy.
4. **Quality** (30 s): evals, guardrails, monitoring, alerts.
5. **Results** (20 s): real numbers — latency p95, hit rate@5, faithfulness, cost per 1,000 requests.
6. **What you would do next** (20 s): scale, multi-tenant, cost.

**Follow-up questions to prepare**
- Why ECS Fargate and not EKS or Lambda?
- Why pgvector and not OpenSearch?
- What breaks first at 100× traffic?
- How much does it cost per month, and what is the biggest cost item?
- What was the hardest bug?
- How would you make it multi-tenant?

### Steps

1. Write the 3-minute answer for **P1** and for **P3** in `interview/project-stories.md` (create the folder in this repo).
2. Say each answer aloud 3 times, recorded. Cut to 3 minutes.
3. Write short answers to the 6 follow-up questions for P1.

---

## 2. Certification — AIP-C01 Domain 1 (part 2): data management and compliance

### What to know

**Data for GenAI apps**
- **Ingestion sources:** S3, web crawler, Confluence, SharePoint, Salesforce (Bedrock Knowledge Bases connectors); custom pipelines with Glue, Lambda or Step Functions.
- **Parsing:** default text parsing, or advanced parsing with an FM / Bedrock Data Automation for PDFs with tables and images.
- **Chunking strategies in Knowledge Bases:** fixed-size, hierarchical (parent-child), semantic, or none (pre-chunked); custom chunking with a Lambda function.
- **Embeddings:** Titan Text Embeddings V2, Cohere Embed, and others. Choose the dimension (for example 256/512/1024) to balance cost and accuracy. Binary embeddings save storage.
- **Vector stores:** OpenSearch Serverless (default quick create), Aurora PostgreSQL (pgvector), Neptune Analytics (GraphRAG), S3 Vectors, Pinecone, Redis Enterprise, MongoDB Atlas.
- **Metadata:** `.metadata.json` files next to each S3 document; filter on them at query time.
- **Sync:** run an ingestion job after data changes (or on a schedule). Deleted files are removed on sync.
- **Structured data:** Knowledge Bases can turn natural-language questions into SQL for Redshift (structured data retrieval).

**Compliance and data protection**
- Encrypt with KMS (customer-managed keys for Knowledge Bases, agents, custom models and logs).
- **Model invocation logging** to CloudWatch Logs and/or S3 (prompts and responses) — protect and retain these logs carefully, because they can contain PII.
- Data residency: choose the region; check that cross-region inference meets your residency rules.
- PII: detect with Comprehend or Macie before ingestion; redact with Guardrails at runtime.
- Bedrock does not store or use your prompts and outputs to train base models.
- VPC interface endpoints (PrivateLink) for Bedrock runtime, agents and Knowledge Bases.

### Self-check

1. Your PDFs have complex tables. Which Knowledge Bases option improves retrieval?
2. You need chunks that keep section context but search precisely. Which chunking strategy?
3. Users ask questions about sales numbers stored in Redshift. Which Knowledge Bases feature?
4. Auditors need a record of all prompts and responses. What do you turn on, and what is the risk?
5. How do you limit retrieval to the user's department?

<details><summary>Answers</summary>

1. Advanced parsing (FM-based parsing / Bedrock Data Automation). 2. Hierarchical chunking. 3. Structured data retrieval (natural language to SQL). 4. Model invocation logging; the logs may contain PII, so encrypt and limit access. 5. Metadata filters on the retrieval call.
</details>

---

## 3. Project — P2 real tools for Kubernetes and CloudWatch

### Lab steps

1. Implement `tools.py` with the official `kubernetes` Python client (read-only calls):
   - `list_pods`, `describe_pod` (status, restarts, last state, events), `get_pod_logs` (with `tail_lines` and `previous=True` support), `get_events`.
   - Trim every output to a maximum size (for example 4,000 characters) so that the context stays small.
2. Implement `query_cloudwatch_logs` with `boto3` `logs.start_query` / `get_query_results` (Logs Insights), with a max time range of 60 minutes.
3. Kubernetes RBAC for the agent's ServiceAccount: a ClusterRole with only `get`, `list` and `watch` on `pods`, `pods/log`, `events`, `deployments`.
4. Write unit tests with fake clients for each tool.
5. Test on kind: break a deployment (bad image, bad env var, low memory limit) and run `/investigate`.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Strangler fig migration

- **What:** Put a facade (proxy or gateway) in front of a legacy system and move features to the new system one route at a time until the old one can be removed.
- **When / trade-off:** Low-risk, incremental migration. You run two systems for a while.
- **Say it in an interview:** "Route by path at the ALB; move one endpoint at a time with metrics to compare."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-1-strangler-fig-migration.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-1-strangler-fig-migration.html)

### 4.2 Sidecar and service mesh

- **What:** A sidecar container runs next to the app (proxy, log agent). A mesh (Istio, Linkerd) uses sidecars or node proxies for mTLS, retries, traffic splitting and telemetry.
- **When / trade-off:** Consistent networking features without code changes. Adds latency, resource use and operational complexity.
- **Say it in an interview:** "I adopt a mesh when mTLS and traffic policy across many services justify the cost."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-2-sidecar-and-service-mesh.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-2-sidecar-and-service-mesh.html)

---

## 5. DSA — Graphs: topological sort and multi-source BFS

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d20-graphs-topological-sort-and-multi-source-bfs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d20-graphs-topological-sort-and-multi-source-bfs.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Topological sort (Kahn's algorithm): repeatedly take nodes with in-degree 0. A cycle means no valid order.
- Multi-source BFS: put all starting points in the queue at once (rotting oranges).
- This is the same logic as dependency ordering in build systems and Terraform.

**Practice**

| Problem | Level |
| --- | --- |
| [Course Schedule](https://leetcode.com/problems/course-schedule/) | Medium |
| [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | Medium |
| [Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Strangler fig migration; Sidecar and service mesh (explain each aloud in 1 minute)
- [ ] DSA (Graphs: topological sort and multi-source BFS): Course Schedule, Rotting Oranges, Pacific Atlantic Water Flow
<!-- extras-tasks:end -->
- [ ] Write the 3-minute project story for P1 and P3
- [ ] Record each story 3 times; cut to 3 minutes
- [ ] Write answers to the 6 follow-up questions for P1
- [ ] AIP-C01 Domain 1: ingestion, parsing, chunking strategies, embeddings, vector stores, sync
- [ ] AIP-C01 Domain 1: KMS, invocation logging, residency, PII, PrivateLink
- [ ] AIP-C01: 2 hours of the Skill Builder Exam Prep Plan
- [ ] Answer the 5 self-check questions
- [ ] P2: read-only Kubernetes tools and a CloudWatch Logs Insights tool
- [ ] P2: read-only RBAC for the agent
- [ ] P2: unit tests with fake clients; one real run on kind

## Resources

- Bedrock Knowledge Bases chunking: https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html
- Bedrock model invocation logging: https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html
- Kubernetes Python client: https://github.com/kubernetes-client/python
