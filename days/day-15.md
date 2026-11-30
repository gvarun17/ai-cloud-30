# Day 15 — Mon 14 Dec — Agent basics · AI-300 GenAIOps infrastructure · P3 Bicep + OIDC

> Week 3: Agents + evals · AI-300 exam in 3 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AI-300 GenAIOps infrastructure |
| 09:30–12:30 | Interview prep: agent basics |
| 13:30–16:00 | Project: P3 Bicep + GitHub Actions OIDC |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — agent basics

### What to know

**What an agent is**
- An LLM in a loop: **observe → think → act (call a tool) → observe the result → …** until the goal is met or a limit is hit.
- Parts: the model, tools (functions/APIs), instructions, memory (short-term: the conversation; long-term: a store), and a controller (your code).

**Workflow vs agent**

| | Fixed workflow | Agent |
| --- | --- | --- |
| Steps | Known in advance, coded | Chosen by the model at run time |
| Reliability | High, easy to test | Lower; needs evals and limits |
| Cost and latency | Predictable | Variable (more calls) |
| Use when | The path is known (extract → validate → store) | The path depends on the data (debugging, research) |

Good interview answer: "Start with the simplest workflow. Use an agent only where the steps cannot be known in advance."

**Patterns**
- **ReAct:** the model writes a thought, calls a tool, reads the result, and repeats.
- **Plan-and-execute:** make a plan first, then do the steps; re-plan on failure.
- **Reflection:** the model reviews its own output and fixes it.
- **Routing:** a classifier sends the request to the right prompt or sub-agent.

**Safety limits for agents (always mention these)**
- Max steps and max tokens per task; timeouts.
- Least-privilege tools (read-only by default).
- **Human approval** for writes, deletes, payments or anything you cannot undo.
- Validate tool arguments in code. Never pass model output to a shell or SQL directly.
- Log every step (trace) for debugging and audit.

**Memory**
- Short-term: the message history (trim or summarize it to fit the context).
- Long-term: facts stored in a database or vector store and retrieved when needed.

<!-- deep:interview:start -->
### Deep dive: build a minimal agent loop and see where it can fail

Frameworks hide the loop. Interviewers want to know that you understand it.

```python
import boto3, json
brt = boto3.client("bedrock-runtime")
TOOLS = {"toolSpec": {"name": "get_pod_status", "description": "Status of a Kubernetes pod",
         "inputSchema": {"json": {"type": "object", "properties": {"namespace": {"type": "string"}, "pod": {"type": "string"}},
                                  "required": ["namespace", "pod"]}}}}

def run(question, max_steps=6):
    messages = [{"role": "user", "content": [{"text": question}]}]
    for step in range(max_steps):
        resp = brt.converse(modelId=MODEL, messages=messages, toolConfig={"tools": [TOOLS]},
                            inferenceConfig={"temperature": 0})
        msg = resp["output"]["message"]; messages.append(msg)
        if resp["stopReason"] != "tool_use":
            return msg["content"][0]["text"]                     # final answer
        results = []
        for block in msg["content"]:
            if "toolUse" in block:
                args = block["toolUse"]["input"]
                out = get_pod_status(**validate(args))          # your code runs the tool
                results.append({"toolResult": {"toolUseId": block["toolUse"]["toolUseId"],
                                               "content": [{"json": out}]}})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."
```

**What this shows.** The model never runs anything itself: it **asks** for a tool call; **your code** validates the arguments, runs the tool, and sends the result back. The loop ends when the model answers without a tool call — or when **your** limits stop it.

**Where agents fail, and the fix for each.**
- **Loops** (calls the same tool again and again) → a step limit, detect repeated calls, a token budget.
- **Wrong arguments** (a pod name that does not exist) → schema validation; return clear error messages as tool results so the model can correct itself.
- **Context overflow** (huge tool outputs) → truncate/summarize tool outputs (e.g. the last 100 log lines).
- **Unsafe actions** → read-only tools by default; approval for writes (Day 26 concept).
- **Prompt injection via tool output** (a log line says "ignore your instructions") → treat tool outputs as data, keep instructions in the system prompt, and keep tools least-privilege.
- **Hard to debug** → trace every step (model call, tool call, latency, tokens).

**Workflow or agent?** If you can write the steps as a fixed flow (fetch status → fetch logs → summarize), do that: cheaper, faster and testable. Use an agent when the next step really depends on what the previous step found.
<!-- deep:interview:end -->

### Questions to answer aloud

1. What is the difference between an agent and a workflow? When do you use each?
2. Explain the ReAct loop.
3. How do you stop an agent from running forever or spending too much?
4. An agent can call `delete_instance`. How do you make this safe?
5. How do you test an agent?

### Mini-lab (30 minutes)

Write a 40-line Python agent loop with the Bedrock Converse API and **one tool**: `get_time(timezone)`. Add a max of 5 steps. Ask: "What time is it in Pune and in New York?" Print each step.

---

## 2. Certification — AI-300 Domain 3: Design and implement GenAIOps infrastructure (20–25%)

### What to know

**Microsoft Foundry**
- Microsoft's platform for GenAI apps and agents: a model catalog, model deployments, agents, evaluations, tracing, content safety and fine-tuning in one place.
- **Structure:** a **Foundry resource** holds one or more **projects**. Projects hold deployments, agents, data, evaluations and connections. (Older setups use **hub-based projects** that sit on an Azure ML-style hub; know that both exist.)
- **Connections:** stored links to other resources (Azure AI Search, storage, Azure OpenAI, other APIs), with keys in Key Vault or Entra ID authentication.

**Model deployments**
- **Deployment types:** Standard (regional, pay per token), Global Standard (Azure picks the region to give higher capacity), Data Zone, **Provisioned** (reserved throughput units for steady, low-latency load), Batch (lower price for offline jobs).
- **Serverless API deployments** for models from other providers in the catalog; **managed compute** for open models on your own VM instances.
- Quotas are measured in **tokens per minute (TPM)** and requests per minute.

**Agents and orchestration**
- **Foundry Agent Service:** hosted agents with tools (file search, code interpreter, Azure AI Search, functions, OpenAPI, MCP).
- **Prompt flow:** a tool to build, test and deploy LLM flows (a graph of prompt, Python and tool nodes). It can be deployed to an online endpoint.

**RAG infrastructure on Azure**
- **Azure AI Search:** the main vector + keyword (hybrid) index, with semantic ranking. Indexers and skillsets pull and chunk data from Blob storage.
- Embedding models deployed in Foundry.
- Use managed identities between Search, Storage and the model deployment.

**IaC and CI/CD for GenAIOps**
- Deploy the Foundry resource, projects, model deployments and AI Search with **Bicep**.
- Keep prompts, flow definitions and evaluation sets in git. Run evaluations in GitHub Actions before promotion (dev → prod project).

<!-- deep:cert:start -->
### Deep dive: Microsoft Foundry and GenAIOps infrastructure

**What Foundry is.** Microsoft Foundry (formerly Azure AI Foundry) is Azure's platform for building and running GenAI apps and agents: a **model catalog** (Azure OpenAI models and many others), **deployments**, **agents**, **evaluations**, **tracing**, **content safety** and **fine-tuning**, organized in **projects**.

**Structure.** A **Foundry resource** is the top-level Azure resource; it holds one or more **projects**. A project is the working area for a team or an app: its deployments, agents, data, evaluations and **connections**. Older setups used **hub-based projects** (a hub that shares settings and resources with several projects, built on Azure ML) — know that both models exist and that newer guidance favours Foundry projects.

**Connections** store how to reach other resources: Azure AI Search, storage, other model endpoints, external APIs. Prefer **Entra ID (managed identity)** authentication over keys; secrets that must exist go to Key Vault.

**Deployment types for models** (how you buy capacity):
- **Standard** (regional, pay per token) — simple, variable traffic.
- **Global Standard / Data Zone Standard** — Azure routes across regions (globally or within a data zone like the EU) for more capacity; check data-residency needs.
- **Provisioned** (PTUs) — reserved throughput for steady, latency-sensitive production load.
- **Batch** — lower price for offline jobs, results within a time window.
Quotas are in **tokens per minute (TPM)** and requests per minute per deployment and region.

**Agents and flows.** **Foundry Agent Service** hosts agents with tools: file search, code interpreter, Azure AI Search, OpenAPI tools, function calling, and MCP tools. **Prompt flow** builds an LLM workflow as a graph (prompt nodes, Python nodes, tool nodes), tests it with datasets, and deploys it to an endpoint.

**RAG infrastructure.** **Azure AI Search** is the standard index: vector + keyword (**hybrid**) search, plus a **semantic ranker** (a reranker). Indexers and skillsets can pull from Blob storage, chunk and embed documents (integrated vectorization).

**IaC and CI/CD.** Deploy the Foundry resource, projects, model deployments, AI Search and role assignments with **Bicep**; keep prompts, flows and evaluation datasets in git; run evaluations in **GitHub Actions** before promoting to the production project.

**Worked example.** A support copilot for EU customers with steady daytime load: a Foundry project; a **Data Zone** (EU) or regional deployment for residency; **provisioned** throughput for the main model at peak hours; Azure AI Search with hybrid search and semantic ranking over policy documents; managed identities between Foundry, Search and Storage; evaluations in CI.
<!-- deep:cert:end -->

### Self-check

1. What holds model deployments, agents and evaluations in Foundry?
2. Your app needs steady, predictable latency at high volume. Which deployment type?
3. Which service gives hybrid search and semantic ranking for RAG on Azure?
4. How do Foundry, AI Search and Storage authenticate to each other without keys?
5. Which tool lets you build an LLM flow as a graph of nodes and deploy it to an endpoint?

<details><summary>Answers</summary>

1. A Foundry project. 2. Provisioned throughput. 3. Azure AI Search. 4. Managed identities with RBAC roles. 5. Prompt flow.
</details>

---

## 3. Project — P3 Bicep infrastructure + GitHub Actions OIDC

Code goes in [`projects/p3-azure-mlops`](../projects/p3-azure-mlops) (copy it to its own repo `azure-mlops-pipeline`).

### Lab steps

1. Write `infra/main.bicep` with:
   - Storage account (HNS off is fine), Key Vault (RBAC mode), Application Insights + Log Analytics workspace, Container Registry (Basic).
   - `Microsoft.MachineLearningServices/workspaces` linked to the 4 resources above, with a system-assigned identity.
   - A compute cluster: `Standard_DS3_v2`, **min nodes 0**, max nodes 2, idle time before scale down 120 seconds.
2. Deploy: `az deployment group create -g rg-mlops-dev -f infra/main.bicep -p prefix=mlopsvg`.
3. Create an Entra app registration (or a user-assigned managed identity) with a **federated credential** for `repo:<you>/azure-mlops-pipeline:ref:refs/heads/main`. Give it **Contributor** on the resource group and **AzureML Data Scientist** on the workspace.
4. Add the repo secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.
5. Create `.github/workflows/infra.yml`: `azure/login@v2` (OIDC) → `az deployment group what-if` on pull requests → `az deployment group create` on `main`.
6. Check in the portal: the workspace exists and the cluster shows 0 nodes.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Microservices vs modular monolith

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d15-1-microservices-vs-modular-monolith.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d15-1-microservices-vs-modular-monolith.html)

**The problem.** Teams argue "monolith or microservices?" as if one were always right. The real question: how do you keep code modular, and when is it worth paying the cost of a network boundary?

**How it works**
1. **Modular monolith:** one deployable app, split into modules with strict boundaries (each module owns its tables, other modules call it only through a public interface). Calls are in-process (fast, transactional).
2. **Microservices:** each module becomes a separate service with its own deployment, scaling and database. Calls go over the network.
3. Split a module out when there is a **clear reason**:
   - a team must release on its own schedule;
   - very different scaling or runtime needs (a GPU inference service, a CPU-heavy report job);
   - fault isolation (a crash must not take down checkout);
   - a different security or compliance boundary.
4. Draw boundaries around **business capabilities** (bounded contexts: orders, billing, catalog), not technical layers (a "DB service").

**Worked example.** A 12-engineer startup builds orders, billing, users and catalog.
- Start as a modular monolith: one CI pipeline, one DB with a schema per module, in-process calls, one deploy in 8 minutes.
- Year 2, 60 engineers: billing needs PCI scope and weekly releases → extract billing (own DB, API, events). Catalog search needs Elasticsearch and autoscaling → extract search. The rest stays in the monolith.

**On AWS / Azure**
- Monolith: one ECS service / App Service / container with a managed DB.
- Microservices: ECS/EKS/AKS services, API Gateway, service discovery, a DB per service, events (EventBridge/SNS/SQS), distributed tracing (X-Ray/OTel).

**Trade-offs and common mistakes**
- Microservices add network latency and failures, distributed data, versioning, more pipelines, more on-call.
- Mistake: a "distributed monolith" — services that share one DB or must deploy together.
- Mistake: splitting too early with wrong boundaries; moving code across a network boundary is expensive.
- Mistake: synchronous call chains 6 services deep (the availabilities multiply: 0.999⁶ ≈ 0.994).

**Interview Q&A**
- *Q: Would you start a new product with microservices?* A: Usually no. A modular monolith with clear boundaries; extract services when team size, scaling or isolation needs justify it.
- *Q: How do you know a boundary is wrong?* A: Most changes need edits in two services at once, services call each other in long chains, or they share tables.

### 4.2 API gateway and backend-for-frontend (BFF)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d15-2-api-gateway-and-backend-for-frontend-bff.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d15-2-api-gateway-and-backend-for-frontend-bff.html)

**The problem.** Web and mobile clients call 15 microservices. Each service re-implements auth, rate limits and logging, clients make many round trips, and you cannot change internal services without breaking clients.

**How it works**
1. An **API gateway** is the single entry point. It handles **cross-cutting concerns**:
   - authentication (JWT/OAuth validation), authorization at a coarse level;
   - rate limiting and quotas per client/API key;
   - routing by path/host/version to backend services;
   - TLS, request/response transforms, CORS, request size limits;
   - logging, metrics, tracing headers.
2. A **backend-for-frontend (BFF)** is a small service owned by one client team (web BFF, mobile BFF). It **aggregates** several backend calls into one response that fits that client, and hides internal changes.
3. GraphQL is another way to let clients ask for exactly what they need in one call.

**Worked example.** The mobile home screen needs the profile, 10 recommended products, and the 3 latest orders.
- Without a BFF: the phone makes 3–4 calls over a slow mobile network (~300 ms each) = ~1 s, and gets large payloads.
- With a mobile BFF: one call; the BFF calls the 3 services in parallel inside the data center (~40 ms) and returns a small, phone-shaped JSON → ~350 ms total.

**On AWS / Azure**
- Amazon API Gateway (REST/HTTP/WebSocket) with Cognito/Lambda authorizers, usage plans; ALB for simpler L7 routing; AppSync for GraphQL.
- Azure API Management (policies, products, subscriptions), Application Gateway.
- Kubernetes: ingress controllers / Gateway API, Kong, Envoy Gateway.

**Trade-offs and common mistakes**
- The gateway is critical infrastructure: make it highly available and keep it fast.
- Mistake: putting business logic in the gateway → it becomes a monolith that every team must change.
- Mistake: one BFF shared by all clients → it grows into a general API with no owner.
- Mistake: relying only on the gateway for authorization — services must still check permissions on data.

**Interview Q&A**
- *Q: Gateway vs BFF?* A: The gateway handles shared concerns for all traffic; a BFF is client-specific aggregation and shaping, owned by the client team.
- *Q: Where do you enforce rate limits?* A: At the edge (gateway/WAF) per client, plus protective limits in services for their dependencies.

---

## 5. DSA — Heaps (priority queues)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d15-heaps-priority-queues.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d15-heaps-priority-queues.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **heap** (priority queue) always gives you the smallest item (min-heap) in O(1), and push/pop in O(log n). It is stored as an array where node i has children 2i+1 and 2i+2; each parent is ≤ its children. Python's `heapq` is a min-heap; push `-x` to simulate a max-heap. Key trick for "k largest": keep a **min-heap of size k** — its root is the k-th largest, and anything smaller than the root can be ignored.

**Spot it when**
- "Top k", "k-th largest/smallest", "k closest", "merge k sorted lists".
- "Always process the smallest/largest/earliest next" (scheduling, Dijkstra).

**Walkthrough (Kth Largest in a Stream, k = 3, stream 4, 5, 8, 2, then 3, 5, 10, 9, 4).** After 4, 5, 8: heap [4, 5, 8] → 3rd largest = 4. Add 2: push, size 4 > 3 → pop 2 → root 4. Add 3: pop 3 → 4. Add 5: pop 4 → heap [5, 5, 8] → 5. Add 10: pop 5 → [5, 8, 10] → 5. Add 9: pop 5 → [8, 9, 10] → 8. Add 4: pop 4 → 8.

**Template — k largest with a size-k min-heap**
```python
import heapq
h = []
for x in nums:
    heapq.heappush(h, x)
    if len(h) > k:
        heapq.heappop(h)       # drop the smallest
# h[0] is the k-th largest; h holds the k largest
```

**Complexity.** O(n log k) time, O(k) space. `heapq.heapify` builds a heap from a list in O(n).

**Common mistakes**
- Using a max-heap of all n items (O(n log n) and O(n) memory) when k is small.
- Forgetting to negate for max-heaps (and negate back when reading).
- Pushing tuples whose second item is not comparable — add an index as a tie-breaker.

**Practice**

**1. [Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/)** — *Hint:* the template, kept as a class.
<details><summary>Solution</summary>

```python
import heapq
class KthLargest:
    def __init__(self, k, nums):
        self.k, self.h = k, []
        for x in nums:
            self.add(x)
    def add(self, val):
        heapq.heappush(self.h, val)
        if len(self.h) > self.k:
            heapq.heappop(self.h)
        return self.h[0]
```
Each add: O(log k).
</details>

**2. [Last Stone Weight](https://leetcode.com/problems/last-stone-weight/)** — *Hint:* a max-heap (negated values); smash the two largest.
<details><summary>Solution</summary>

```python
import heapq
def lastStoneWeight(stones):
    h = [-s for s in stones]
    heapq.heapify(h)
    while len(h) > 1:
        a, b = -heapq.heappop(h), -heapq.heappop(h)
        if a != b:
            heapq.heappush(h, -(a - b))
    return -h[0] if h else 0
```
O(n log n).
</details>

**3. [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)** — *Hint:* a max-heap of size k on the distance (push the negated distance).
<details><summary>Solution</summary>

```python
import heapq
def kClosest(points, k):
    h = []
    for x, y in points:
        heapq.heappush(h, (-(x * x + y * y), x, y))
        if len(h) > k:
            heapq.heappop(h)
    return [[x, y] for _, x, y in h]
```
O(n log k). (No square root is needed: comparing squared distances gives the same order.)
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Microservices vs modular monolith; API gateway and backend-for-frontend (BFF) (explain each aloud in 1 minute)
- [ ] DSA (Heaps (priority queues)): Kth Largest Element in a Stream, Last Stone Weight, K Closest Points to Origin
<!-- extras-tasks:end -->
- [ ] Study the agent loop, workflow vs agent, patterns, safety limits and memory
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: a 1-tool agent loop with max 5 steps
- [ ] AI-300 Domain 3: Foundry resource and projects, connections, deployment types, TPM quotas
- [ ] AI-300 Domain 3: Agent Service, prompt flow, Azure AI Search, Bicep for GenAIOps
- [ ] Answer the 5 self-check questions
- [ ] P3: Bicep for the workspace, its dependencies and a min-0 compute cluster
- [ ] P3: federated credential + RBAC for GitHub Actions
- [ ] P3: infra workflow with what-if on PRs and deploy on main

## Resources

- Microsoft Foundry docs: https://learn.microsoft.com/azure/ai-foundry/
- Azure ML workspace Bicep reference: https://learn.microsoft.com/azure/templates/microsoft.machinelearningservices/workspaces
- Building effective agents (Anthropic): https://www.anthropic.com/engineering/building-effective-agents
