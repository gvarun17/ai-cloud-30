# Day 21 — Sun 20 Dec — Review, mock 3, start applying · AIP-C01 Domain 2 · P2 MCP server

> Week 3: Agents + evals · AIP-C01 exam in 9 days · Sunday: evening off

## Time blocks

| Time | Block |
| --- | --- |
| 08:00–10:00 | Certification: AIP-C01 Domain 2 (implementation and integration) |
| 10:30–13:00 | Interview prep: mock 3 + resume + first applications |
| 14:00–16:00 | Project: P2 MCP server + agent loop limits |
| Evening | Off (rest) |

---

## 1. Interview prep — mock 3, resume and applications

<!-- deep:interview:start -->
### Deep dive: a resume that gets interviews in a month

**What recruiters scan for in 30 seconds:** the title you are aiming for, the main tools, recent relevant work, numbers, and certifications. Make those easy to find.

**Structure (2 pages max).**
1. **Headline:** "Cloud / Platform Engineer — AWS, Kubernetes, Terraform — building production GenAI and MLOps systems."
2. **Summary (3 lines):** years of experience, your strongest result (with a number), and what you build now.
3. **Skills (grouped):** Cloud: AWS (ECS, EKS, Bedrock, …), Azure (ML, Foundry). IaC/CI: Terraform, Bicep, GitHub Actions. Containers: Docker, Kubernetes, Helm. AI: RAG, agents (LangGraph, MCP), evals, MLflow. Observability: Datadog, Grafana, OpenTelemetry. Languages: Python, Bash.
4. **Projects (P1–P3):** one line on what it is + 2 bullets with results + repo/demo links.
5. **Experience:** for Capital One and earlier roles, 4–6 bullets each in the form **"Did X using Y, which gave Z"** with real numbers (deploy time, cost saved, incidents reduced, scale handled).
6. **Certifications:** AIF-C01 (Dec 2026), AI-300 (Dec 2026), AIP-C01 (expected).
7. **Education.**

**The career break.** No need to hide it: a one-line entry "2026 — Upskilling: GenAI and MLOps (3 deployed projects, 2 certifications)" turns a gap into evidence.

**Applying efficiently.** Tailor the summary and the first 3 bullets to each role's top keywords (copy the exact tool names from the job post where they are true for you). Apply within 2–3 days of a post. For each application, send a short note to a recruiter or engineer: one sentence about the most relevant project, with the link. Track everything in a table and follow up after 5–7 days.
<!-- deep:interview:end -->

### Mock 3 (45 minutes, AI focus)

1. Agent vs workflow.
2. The ReAct loop.
3. Safety limits for an agent with write tools.
4. LangGraph: why and how.
5. What is MCP?
6. Supervisor multi-agent pattern: pros and cons.
7. How do you measure RAG quality?
8. LLM-as-a-judge risks.
9. Defense layers for prompt injection.
10. Continuous batching and KV cache.
11. GPU memory for a 7B model.
12. Cut LLM latency users feel.
13. Your P1 project in 3 minutes.
14. Your P3 project in 3 minutes.
15. What breaks first in P1 at 100× traffic?

### Resume update (45 minutes)

- Headline: "Cloud / Platform Engineer — AWS, Kubernetes, Terraform — building production GenAI systems."
- A **Projects** section with P1 and P3: one line on what it is, then 2 bullets with numbers.
  - Example: "Built a RAG platform on AWS (Terraform, ECS Fargate, Bedrock, pgvector); hybrid search with reranking raised hit rate@5 from X to Y; evals and guardrails run in CI."
- A **Certifications** section: AIF-C01 (date), AI-300 (date), AIP-C01 (expected Dec 2026).
- Keep it to 2 pages. Put measurable results first in each bullet.

### First applications (30 minutes)

- Send **10 applications** for Cloud Engineer, Platform Engineer, DevOps Engineer (AI platform), and GenAI/AI Engineer roles in Pune (onsite/hybrid).
- Track them in a simple table: company, role, date, link, status, next step.

---

## 2. Certification — AIP-C01 Domain 2: Implementation and Integration (26%)

### What to know

**Agents on AWS**
- **Agents for Amazon Bedrock:** instructions + an FM + **action groups** (a Lambda function with an OpenAPI schema or a function schema) + Knowledge Bases. Features: session attributes, **return of control** (your app runs the action), user confirmation before actions, code interpretation, memory across sessions, multi-agent collaboration (supervisor + collaborators).
- **Bedrock AgentCore:** services to run agents from any framework (LangGraph, Strands, CrewAI): Runtime (serverless hosting), Gateway (turns APIs and Lambdas into MCP tools), Identity (auth to tools), Memory, Code Interpreter, Browser, Observability.
- **Strands Agents SDK:** AWS's open-source agent framework.

**Integration patterns**
- **Synchronous API:** API Gateway → Lambda → Bedrock (watch the 29-second default API Gateway integration timeout; use streaming or async for long calls).
- **Streaming:** `ConverseStream` / `InvokeModelWithResponseStream` through Lambda response streaming, API Gateway WebSockets, or an ALB with a container.
- **Async / long tasks:** SQS or EventBridge → a worker → results in DynamoDB/S3 → notify by SNS or WebSocket.
- **Orchestration:** Step Functions with direct Bedrock integration (InvokeModel, CreateModelCustomizationJob) for multi-step flows with retries; **Bedrock Flows** for low-code prompt flows.
- **Batch:** Bedrock batch inference jobs with S3 input/output.
- **Enterprise assistants:** Amazon Q Business (connectors, permissions-aware answers); Amazon Q Developer for code.

**Application patterns**
- RAG with `Retrieve` (you build the prompt) or `RetrieveAndGenerate` (managed prompt and citations).
- Conversation memory in DynamoDB; summarize long histories.
- Tool use with the Converse API `toolConfig`; validate tool inputs in code.

<!-- deep:cert:start -->
### Deep dive: AIP-C01 Domain 2 — implementation and integration patterns

Domain 2 asks you to assemble services into working applications. Learn the patterns and their limits.

**Synchronous request/response.** API Gateway → Lambda → Bedrock. Watch the **API Gateway integration timeout** (29 seconds by default for REST APIs) and Lambda timeouts. For long generations, use **response streaming** (`ConverseStream` with Lambda response streaming, API Gateway WebSockets, or a container behind an ALB that streams).

**Asynchronous and long-running.** Accept the request → put a job on **SQS** or emit an **EventBridge** event → a worker (Lambda/ECS) calls the model → store the result in DynamoDB/S3 → notify via WebSocket, SNS or polling. Use this when work takes minutes or must survive retries.

**Orchestration.** **Step Functions** coordinates multi-step flows with retries, timeouts, parallel branches and **human approval** (`.waitForTaskToken`); it has optimized integrations to invoke Bedrock models directly. **Bedrock Flows** builds prompt workflows visually (prompts, Knowledge Bases, Lambda, conditions).

**Agents.**
- **Agents for Amazon Bedrock:** instructions, an FM, **action groups** (Lambda + OpenAPI/function schemas), Knowledge Bases, session state, memory, **user confirmation** before actions, **return of control** (your app executes the action), and **multi-agent collaboration** (a supervisor agent with collaborator agents).
- **Bedrock AgentCore:** run agents built with any framework (LangGraph, Strands, CrewAI) — **Runtime** (serverless hosting with session isolation), **Gateway** (turns APIs/Lambdas into MCP-compatible tools), **Identity** (auth to tools), **Memory**, **Code Interpreter**, **Browser**, **Observability**.

**RAG integration choices.** `RetrieveAndGenerate` (managed prompt + citations, least effort) vs `Retrieve` + your own prompt and model call (full control over prompt, reranking and formatting).

**Enterprise assistants.** **Amazon Q Business** connects to company data sources with their permissions and answers employees' questions — least effort when the scenario is "internal assistant over SharePoint/Confluence with existing permissions".

**Worked scenario.** "Users upload invoices; the system extracts fields, checks them against a purchase-order API, and needs a manager's approval above ₹5 lakh; processing can take several minutes." → S3 upload event → Step Functions: Textract/Bedrock extraction → Lambda calls the PO API → Choice state on the amount → `.waitForTaskToken` for manager approval → write the result; retries and a DLQ on failures.
<!-- deep:cert:end -->

### Self-check

1. Your agent must check a user's approval before it books a meeting. Which agent feature?
2. Your app, not Lambda, must run the action. Which agent feature?
3. A model call can take 60 seconds. Why is plain API Gateway → Lambda a problem, and what do you use?
4. You must chain 5 model calls with retries and a human approval step. Which service?
5. You want to turn an existing internal REST API into tools that MCP-aware agents can use. Which AgentCore service?

<details><summary>Answers</summary>

1. User confirmation for the action group. 2. Return of control. 3. The API Gateway timeout; use streaming (WebSockets / Lambda response streaming) or an async pattern. 4. Step Functions. 5. AgentCore Gateway.
</details>

---

## 3. Project — P2 MCP server + agent loop limits

### Lab steps

1. Create `sre_copilot/mcp_server.py` with the official MCP Python SDK (`FastMCP`). Expose the 5 tools from Day 20. Use streamable HTTP transport.
2. Change the agent to load its tools from the MCP server (MCP client → convert tool schemas to Bedrock `toolConfig`).
3. Enforce limits in code: max 8 steps, max 20,000 tokens, 60-second total timeout. Return a partial report when a limit is hit.
4. Add a `report` node that writes: summary, evidence, likely root cause, suggested commands (as text only).
5. Test 3 broken scenarios on kind. Save each report in `examples/`.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Multi-tenancy models

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-1-multi-tenancy-models.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-1-multi-tenancy-models.html)

**The problem.** A SaaS product serves many customers (tenants). Should they share infrastructure (cheap, efficient) or each get their own (isolated, more expensive)? The answer affects cost, security, noisy neighbours and operations.

**How it works — the three models**
1. **Silo:** each tenant has its own stack (account/VPC/cluster/DB). Strong isolation, easy per-tenant cost and data residency, simple compliance. Highest cost; many stacks to operate (automation is essential).
2. **Pool:** all tenants share the app and the DB. Each row has `tenant_id`; every query filters on it (enforced by row-level security or a data access layer). Most efficient; needs strong isolation in code and per-tenant quotas.
3. **Bridge / hybrid:** shared app tier, separate databases or schemas per tenant; or pool for small tenants and silo for large or regulated ones ("tiered tenancy").
4. **Tenant context:** the tenant ID comes from the authenticated token (never from a query parameter) and flows to every service, log and metric.

**Worked example.** 2,000 small business tenants + 3 banks.
- Small tenants: pool. One EKS cluster, one Aurora cluster with RLS policies (`tenant_id = current_setting('app.tenant')`), per-tenant rate limits and usage metering.
- Banks: silo. A dedicated AWS account per bank, deployed from the same Terraform/Helm, in the region the bank requires, with its own KMS keys.
- Cost: the pool costs ~₹200 per tenant per month; each silo costs much more and is priced accordingly.

**On AWS / Azure**
- AWS SaaS patterns: account-per-tenant with Organizations/Control Tower; pooled DynamoDB with tenant-scoped IAM (`dynamodb:LeadingKeys` condition); Aurora/Postgres RLS; per-tenant cost via tags and metering.
- Azure: subscription per tenant (silo) or shared with Entra ID tenant claims; Azure SQL elastic pools for DB-per-tenant.

**Trade-offs and common mistakes**
- Mistake: trusting a tenant ID sent by the client. Take it from the token.
- Mistake: no per-tenant limits in the pool → noisy neighbours.
- Mistake: tenant data mixed in caches, logs or search indexes without the tenant in the key.

**Interview Q&A**
- *Q: How do you guarantee tenant A never sees tenant B's data in a pooled DB?* A: The tenant from the auth token sets the DB session context; Postgres RLS policies filter every query; tests for cross-tenant access; tenant-scoped cache keys; per-tenant encryption keys for sensitive data.
- *Q: When silo?* A: Regulated or very large tenants, data residency demands, or contracts that need dedicated resources.

### 4.2 Cell-based architecture

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-2-cell-based-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-2-cell-based-architecture.html)

**The problem.** Even with multi-AZ, a bad deploy, a poison request or a software bug can take down the **whole** service, because all customers share one big deployment. You want failures to affect only a small slice of customers.

**How it works**
1. Build the full stack (app, cache, DB, queues) as a **cell**: an independent, complete copy that serves a subset of customers. Cells share nothing in the request path.
2. A thin **cell router** maps each customer (or tenant/shard key) to a home cell, using a mapping table or a hash.
3. Each cell has a **fixed maximum size**. To grow, add more cells (scale out by cells, not by making one stack bigger).
4. **Deploy cell by cell** in waves (1 cell → 10% → 50% → all), and stop at the first sign of trouble.
5. The router must be very simple and highly reliable — it is the only shared part.

**Worked example.** 20 cells, each serving 5% of customers, each with its own Aurora cluster and ECS services.
- A bad release goes to cell 1 first (5% of customers). Error alarms fire in 5 minutes; the pipeline stops and rolls back. 95% of customers never saw it.
- A "poison" customer whose data triggers a crash bug can break only their cell — and you can move them to a quarantine cell.

**On AWS / Azure**
- AWS uses cell-based architecture inside many services; patterns: account or VPC per cell, Route 53 / API Gateway / a custom routing layer, DynamoDB for the mapping table, staged deploys with CodePipeline or deployment waves.
- Azure: "deployment stamps" pattern — the same idea.

**Trade-offs and common mistakes**
- More infrastructure copies (cost) and features that need all customers (global search, reports) must be built across cells, outside the request path.
- Moving a customer between cells needs a data migration process.
- Mistake: shared dependencies (one global DB or cache) — then a cell is not really isolated.

**Interview Q&A**
- *Q: How do you limit the blast radius of a bad deploy?* A: Cells or stamps with staged rollouts, automated rollback on alarms, plus canaries inside each cell.
- *Q: Cells vs sharding?* A: Sharding splits only the data; cells split the whole stack (compute, cache, data), so failures and deploys are isolated too.

---

## 5. DSA — Union-Find (disjoint set)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d21-union-find-disjoint-set.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d21-union-find-disjoint-set.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Union-Find (disjoint set union)** keeps track of which items are in the same group, with two operations: `find(x)` → the group's representative (root), and `union(a, b)` → merge the two groups. With **path compression** (point nodes closer to the root while finding) and **union by rank/size** (attach the smaller tree under the larger), both are almost O(1). If `find(a) == find(b)` before you add edge (a, b), that edge creates a **cycle**.

**Spot it when**
- "Are these connected?", "number of connected components", "redundant connection", "accounts merge".
- Edges arrive one by one (online connectivity); Kruskal's minimum spanning tree.

**Walkthrough (edges [1,2], [2,3], [3,4], [1,4], [1,5]).** Union 1–2, 2–3, 3–4: all in one group. Edge [1,4]: find(1) == find(4) → already connected → this edge closes a cycle → answer [1,4].

**Template**
```python
parent = list(range(n))
size = [1] * n
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]     # path compression (halving)
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False                      # already connected (cycle)
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra; size[ra] += size[rb]
    return True
```

**Complexity.** Almost O(1) amortized per operation (inverse Ackermann); O(n) space.

**Common mistakes**
- `parent[a] = b` instead of linking the **roots**.
- 1-indexed nodes with a 0-indexed array (size n + 1).

**Practice**

**1. [Redundant Connection](https://leetcode.com/problems/redundant-connection/)** — *Hint:* the first edge for which `union` returns False.
<details><summary>Solution</summary>

```python
def findRedundantConnection(edges):
    parent = list(range(len(edges) + 1))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return [a, b]
        parent[ra] = rb
```
O(n · α(n)).
</details>

**2. Redo: one graph problem from Days 19–20** — solve it with BFS if you used DFS before (or the reverse), and compare.

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Multi-tenancy models; Cell-based architecture (explain each aloud in 1 minute)
- [ ] DSA (Union-Find (disjoint set)): Redundant Connection, Redo: 1 graph problem from Days 19–20
<!-- extras-tasks:end -->
- [ ] Mock 3: 15 questions, recorded
- [ ] Update the resume (headline, projects with numbers, certifications)
- [ ] Send 10 applications and start the tracking table
- [ ] AIP-C01 Domain 2: Bedrock Agents features, AgentCore services, Strands
- [ ] AIP-C01 Domain 2: sync, streaming, async, Step Functions, Flows, batch patterns
- [ ] Answer the 5 self-check questions
- [ ] P2: MCP server with the 5 tools
- [ ] P2: agent uses MCP tools; step, token and time limits enforced
- [ ] P2: 3 example reports in `examples/`
- [ ] Rest in the evening

## Resources

- Agents for Amazon Bedrock: https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- Amazon Bedrock AgentCore: https://docs.aws.amazon.com/bedrock-agentcore/
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
