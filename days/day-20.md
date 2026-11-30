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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Strangler fig migration

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-1-strangler-fig-migration.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-1-strangler-fig-migration.html)

**The problem.** You must replace a 10-year-old monolith. A "big bang" rewrite takes 2 years, the old system keeps changing, and the cut-over day is extremely risky. You need to migrate step by step while users keep working.

**How it works**
1. Put a **facade** (a router: ALB rules, API gateway, or a reverse proxy) in front of the legacy system. At first, it sends 100% of traffic to legacy. Nothing changes for users.
2. Pick one **small, well-bounded feature** (for example `/invoices`). Build it in the new system.
3. Route that path (or a % of its traffic, or some tenants) to the new system. Compare errors, latency and results (you can also shadow traffic first).
4. Repeat feature by feature. The new system grows around the old one like a strangler fig tree around its host.
5. Handle data: sync data between old and new (CDC, dual writes through an outbox, or an anti-corruption layer that translates models).
6. When no traffic reaches the legacy system, retire it.

**Worked example.** A monolith on EC2 serves `/orders`, `/invoices`, `/users`, `/reports`.
- Month 1: ALB in front; all paths → legacy.
- Month 2: the new invoices service is ready. Shadow traffic for a week, then route 10% of tenants, then 100%. Invoice data from legacy is synced by CDC.
- Month 6: orders and users moved. Month 9: reports moved to a data warehouse. The legacy app is switched off. There was never a big-bang cut-over.

**On AWS / Azure**
- ALB path-based routing / weighted target groups; API Gateway; CloudFront behaviors; AWS Migration Hub Refactor Spaces (built for this pattern); DMS for data sync.
- Azure API Management / Application Gateway path routing; Azure Database Migration Service.

**Trade-offs and common mistakes**
- You run two systems for a while (cost and on-call).
- Data synchronization is the hardest part — plan which system owns each piece of data at each stage.
- Mistake: starting with the most complex, most coupled feature. Start small and valuable.
- Mistake: never finishing — the last 10% stays on legacy forever. Set an end date.

**Interview Q&A**
- *Q: How would you migrate a monolith to microservices?* A: Strangler fig: a routing facade, extract one bounded context at a time, sync or move its data, compare and shift traffic gradually, and retire legacy parts.
- *Q: How do you reduce risk when switching a route?* A: Shadow traffic, compare responses, canary by tenant or percent, feature flags for instant rollback.

### 4.2 Sidecar and service mesh

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-2-sidecar-and-service-mesh.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-2-sidecar-and-service-mesh.html)

**The problem.** 50 services in 4 languages all need mTLS, retries, timeouts, metrics, tracing and traffic splitting. Implementing these in every codebase is slow and inconsistent.

**How it works**
1. **Sidecar pattern:** a helper container runs next to the app container in the same pod and shares its network and lifecycle. Examples: a log shipper, a secrets agent, a proxy.
2. **Service mesh:** a proxy (usually Envoy) runs beside every service (as a sidecar, or as a per-node proxy in "ambient"/sidecarless modes). All traffic in and out of the app goes through it.
3. The **data plane** (proxies) does: mTLS encryption and identity, retries and timeouts, load balancing per request, circuit breaking/outlier detection, traffic splitting (90/10 canary), and metrics/traces for every call.
4. The **control plane** (Istio istiod, Linkerd) distributes config, certificates and routing rules to all proxies.
5. Apps send plain HTTP to localhost; the mesh adds the features, with no code change.

**Worked example.** A canary of `reviews` v2.
- Without a mesh: new deployment, change the ALB weights or build feature flags in code.
- With Istio: a VirtualService sends 10% of requests with weight 10 to v2; Grafana shows v2's error rate per request; if errors rise, change the weight back to 0 — in seconds, without touching the app.

**On AWS / Azure**
- Istio or Linkerd on EKS/AKS; AWS App Mesh is discontinued (AWS points users to ECS Service Connect and VPC Lattice); Amazon VPC Lattice for service-to-service networking across VPCs and accounts; Istio-based add-on for AKS; Dapr sidecars on Azure Container Apps.

**Trade-offs and common mistakes**
- Each hop through a proxy adds about 0.5–2 ms and CPU/memory per pod; the control plane is another critical system to run and upgrade.
- Mistake: adopting a mesh for 5 services — the operational cost is higher than the benefit.
- Mistake: double retries (app + mesh) → retry storms. Configure retries in one place.

**Interview Q&A**
- *Q: When is a service mesh worth it?* A: Many services, polyglot, strict mTLS/zero-trust needs, and frequent traffic shifting. For a handful of services, libraries or the platform's built-ins are cheaper.
- *Q: What is the difference between the data plane and the control plane?* A: The data plane proxies carry the traffic; the control plane configures them (certificates, routes, policies) but is not in the request path.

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
