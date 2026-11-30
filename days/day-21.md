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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Multi-tenancy models

- **What:** Silo (separate stack per tenant), pool (shared stack, tenant ID on every row), bridge (mix: shared app, separate databases).
- **When / trade-off:** Silo gives isolation and per-tenant cost clarity but costs more. Pool is efficient but needs strong isolation in code and noisy-neighbor controls.
- **Say it in an interview:** "Pool for small tenants, silo for regulated or very large tenants."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-1-multi-tenancy-models.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-1-multi-tenancy-models.html)

### 4.2 Cell-based architecture

- **What:** Split the system into independent copies (cells), each serving a slice of customers, with a thin routing layer in front.
- **When / trade-off:** A failure or bad deploy hits only one cell. Cross-cell features and routing are harder.
- **Say it in an interview:** "Cells cap the blast radius: one bad deploy affects 5% of customers, not 100%."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-2-cell-based-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-2-cell-based-architecture.html)

---

## 5. DSA — Union-Find (disjoint set)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d21-union-find-disjoint-set.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d21-union-find-disjoint-set.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- `find` with path compression and `union` by rank: almost O(1) per operation.
- Use it to detect cycles and count connected components.

**Practice**

| Problem | Level |
| --- | --- |
| [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | Medium |
| Redo: 1 graph problem from Days 19–20 | Review |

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
