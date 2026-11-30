# Day 16 — Tue 15 Dec — LangGraph, MCP, multi-agent · AI-300 GenAI QA + optimization, practice test 2 · P3 training pipeline

> Week 3: Agents + evals · AI-300 exam in 2 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AI-300 Domains 4–5 + practice test 2 |
| 10:00–12:30 | Interview prep: LangGraph, MCP, multi-agent |
| 13:30–16:00 | Project: P3 training pipeline with MLflow |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## 1. Interview prep — LangGraph, MCP and multi-agent systems

### What to know

**LangGraph**
- You build an agent as a **graph**: nodes are Python functions (call the model, call a tool), edges decide what runs next.
- A typed **state** object moves through the graph. Each node returns updates to the state.
- **Conditional edges** route by state (for example: "if the model asked for a tool → tools node, else → end").
- **Checkpointers** save state after each step: you can resume, replay and add **human-in-the-loop** interrupts (pause before a risky node, wait for approval).
- Why teams use it: explicit control flow, retries, persistence and streaming, instead of a hidden loop.

**Model Context Protocol (MCP)**
- An open protocol for connecting AI apps to tools and data.
- **Server:** exposes **tools** (functions), **resources** (data to read) and **prompts** (templates).
- **Client:** lives in the AI app (the host) and connects to one or more servers.
- Transports: **stdio** (local process) and **streamable HTTP** (remote).
- Benefit: write a tool once; any MCP-aware app or agent can use it.
- Security: authenticate remote servers (OAuth), give each server least privilege, review tool descriptions (they can carry prompt injection), and log calls.

**Multi-agent patterns**
- **Supervisor:** one agent routes tasks to specialist agents and combines the results.
- **Handoff / swarm:** agents pass control to each other.
- **Hierarchical:** supervisors of supervisors for large tasks.
- Cost: more agents = more tokens, more latency and harder debugging. Use them only when one agent with good tools is not enough.

<!-- deep:interview:start -->
### Deep dive: MCP — why it exists and how to secure it

**The problem MCP solves.** Before MCP, every AI app needed custom code for every tool: N apps × M tools integrations. The **Model Context Protocol** standardizes the connection: a tool provider writes one **MCP server**; any MCP-aware app (an IDE assistant, a desktop app, your LangGraph agent) can use it through an **MCP client**.

**What a server exposes.**
- **Tools:** functions the model can call (with a JSON schema for inputs) — `get_pod_logs`, `create_ticket`.
- **Resources:** data the app can read (files, records) by URI.
- **Prompts:** reusable prompt templates.

**How a call works.** The client connects (over **stdio** for a local server process, or **streamable HTTP** for a remote server), asks the server for its tool list, and passes the tool descriptions to the model. When the model asks to call a tool, the client sends the call to the server and returns the result to the model.

**Minimal server (Python SDK):**
```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("sre-tools")

@mcp.tool()
def get_pod_logs(namespace: str, pod: str, tail: int = 100) -> str:
    """Return the last lines of a pod's logs (read-only)."""
    return read_logs(namespace, pod, min(tail, 500))

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

**Security — say these in interviews.**
- **Authenticate** remote servers (OAuth 2.1 is the spec's approach for HTTP) and authorize per tool.
- **Least privilege:** the server's own credentials should allow only what its tools need (read-only Kubernetes RBAC for `get_pod_logs`).
- **Tool poisoning / prompt injection:** a malicious server can put instructions in tool descriptions or results. Only connect trusted servers, pin versions, review descriptions, and treat results as data.
- **Human approval** for tools that change things.
- **Logging and rate limits** on every call.

**LangGraph + MCP together.** LangGraph controls the flow (state, steps, retries, checkpoints, approvals); MCP provides the tools. You can swap or add tools without changing the graph.
<!-- deep:interview:end -->

### Questions to answer aloud

1. Why use LangGraph instead of a simple while-loop?
2. How do you add human approval before a risky tool call in LangGraph?
3. What is MCP, and what problem does it solve?
4. What are the security risks of connecting an agent to third-party MCP servers?
5. When is a multi-agent design worth the extra cost?

### Mini-lab (30 minutes)

Install `langgraph`. Build a 2-node graph (`agent` → `tools` → `agent`) with a conditional edge and a `MemorySaver` checkpointer. Add `interrupt_before=["tools"]` and approve the call by hand.

---

## 2. Certification — AI-300 Domains 4 and 5 + practice test 2

### Domain 4 — GenAI quality assurance and observability (10–15%)

**Evaluations in Foundry**
- **Quality evaluators (AI-assisted):** groundedness, relevance, coherence, fluency, similarity, retrieval quality.
- **NLP metrics:** F1, BLEU, ROUGE, METEOR (against a reference answer).
- **Risk and safety evaluators:** hate/unfairness, sexual, violence, self-harm, protected material, indirect attack (jailbreak through documents).
- **Agent evaluators:** intent resolution, tool-call accuracy, task adherence.
- Run evaluations from the portal or the SDK on a test dataset (JSONL), and in CI before release.
- **Continuous evaluation** samples production traffic and evaluates it.

**Observability**
- **Tracing** with OpenTelemetry: each model call, tool call and retrieval is a span. Traces go to **Application Insights**.
- Monitor tokens, latency, errors and evaluation scores on dashboards. Alert on drops.

**Content safety**
- **Azure AI Content Safety:** filters for hate, sexual, violence and self-harm (severity levels), **Prompt Shields** (direct and indirect prompt attacks), groundedness detection, protected material detection.
- Default content filters apply to model deployments; you can configure stricter ones.

### Domain 5 — Optimize GenAI systems and model performance (10–15%)

- **Model choice:** a smaller model when quality is enough (lower cost and latency). Use benchmarks and your own evals.
- **Prompt optimization:** shorter prompts, fewer examples, structured outputs.
- **RAG tuning:** chunk size, top-k, hybrid search, semantic ranker.
- **Caching:** cache repeated answers and reused prompt prefixes.
- **Throughput:** provisioned throughput for steady load; batch for offline work; spread across regions (Global/Data Zone deployments).
- **Fine-tuning lifecycle:** prepare JSONL training data → fine-tune (for example LoRA-based supervised fine-tuning) → evaluate against the base model → deploy the fine-tuned model → monitor. **Distillation:** train a smaller model on a larger model's outputs.
- Monitor inference cost and performance; set quotas and alerts.

### Practice test 2

1. A new practice set, timed (120 minutes or a proportional time).
2. **Target: 75% or more.**
3. Update the weak-domain counts. Tomorrow you study only the 2 weakest domains.

<!-- deep:cert:start -->
### Deep dive: evaluating and optimizing GenAI apps on Azure

**Why evaluation is its own domain.** GenAI output is non-deterministic, and prompt/model/data changes can silently make it worse. AI-300 expects you to treat evaluation like testing in CI/CD.

**Evaluators in Foundry (know the families).**
- **AI-assisted quality** (a judge model scores 1–5): **groundedness** (is the answer supported by the provided context?), **relevance** (does it answer the question?), **coherence**, **fluency**, **similarity** to a ground-truth answer; **retrieval** quality for RAG.
- **NLP metrics** (need a reference answer): F1, BLEU, ROUGE, METEOR.
- **Risk and safety** evaluators: hate/unfairness, sexual, violence, self-harm, protected material, **indirect attacks** (jailbreaks hidden in documents), code vulnerabilities.
- **Agent** evaluators: intent resolution, **tool-call accuracy**, task adherence.

**Where evaluations run.** On a test dataset (JSONL with query, context, response, ground truth) from the portal or SDK; in **GitHub Actions** as a release gate (fail the pipeline if groundedness drops below a threshold); and **continuously** on sampled production traffic.

**Observability.** Instrument the app with **OpenTelemetry tracing** — each model call, retrieval and tool call becomes a span — and send traces to **Application Insights**. Dashboards: tokens, latency, errors, evaluation scores, safety flags.

**Content safety.** **Azure AI Content Safety** provides harm categories with severity levels, **Prompt Shields** (detects direct jailbreak attempts and **indirect** attacks in documents/tool outputs), **groundedness detection**, and **protected material** detection. Deployments have default content filters you can make stricter.

**Optimization levers (cost, latency, quality).**
- **Model choice:** a smaller model when evaluations show quality is enough; route by task difficulty.
- **Prompt:** shorter prompts, fewer few-shot examples, structured outputs; put stable content first to benefit from **prompt caching**.
- **RAG:** chunk size, top-k, hybrid search + semantic ranker, filters.
- **Capacity:** provisioned throughput for steady load; batch for offline; global/data-zone deployments for capacity.
- **Fine-tuning lifecycle:** prepare JSONL examples → fine-tune (often LoRA-based) → **evaluate against the base model** → deploy → monitor; **distillation** trains a small model on a large model's outputs.

**Worked example.** A new prompt raised fluency but groundedness fell from 4.4 to 3.9 on the test set. The CI gate (≥ 4.2) blocks the release. Fix: add "answer only from the sources, cite them" and move the instructions before the documents; groundedness returns to 4.5.
<!-- deep:cert:end -->

### Self-check

1. Which evaluator checks that an answer is supported by the retrieved context?
2. Which Azure AI Content Safety feature detects prompt attacks hidden in documents?
3. Where do Foundry traces go?
4. Name 3 ways to cut the cost of a GenAI app on Azure.
5. What are the steps of the fine-tuning lifecycle?

<details><summary>Answers</summary>

1. Groundedness. 2. Prompt Shields (indirect attacks). 3. Application Insights (OpenTelemetry). 4. Smaller model, shorter prompts, caching, batch, provisioned throughput for steady load. 5. Prepare data → fine-tune → evaluate vs base → deploy → monitor.
</details>

---

## 3. Project — P3 training pipeline with MLflow

### Lab steps

1. Use a public tabular dataset (for example the scikit-learn diabetes data, saved as CSV). Register it as a data asset:
   `az ml data create --name diabetes-data --version 1 --type uri_file --path data/diabetes.csv`.
2. Write the components in `components/`:
   - `prep.yml` + `src/prep.py`: clean and split into train/test.
   - `train.yml` + `src/train.py`: train a model, `mlflow.autolog()`, log RMSE and R² on the test set.
   - `register.yml` + `src/register.py`: register the model **only if** R² ≥ a threshold.
3. Write `pipelines/train-pipeline.yml` that connects the 3 components on `cpu-cluster`.
4. Add `.github/workflows/train.yml`: on a push that changes `src/` or `components/`, sign in with OIDC and run `az ml job create -f pipelines/train-pipeline.yml --stream`.
5. Check in the studio: the pipeline graph, the MLflow metrics, and the registered model version.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Saga pattern

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-1-saga-pattern.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-1-saga-pattern.html)

**The problem.** Placing an order touches three services, each with its own database: orders, payments, inventory. You cannot use one database transaction across them, and two-phase commit (2PC) is slow, blocks on failures and is often unsupported. How do you keep the business process consistent?

**How it works**
1. Split the process into **local transactions**, one per service: T1 create order, T2 charge payment, T3 reserve stock.
2. For each step, define a **compensating transaction** that semantically undoes it: C1 cancel order, C2 refund payment, C3 release stock.
3. Run the steps in order. If step k fails, run the compensations for steps k−1 … 1 in reverse.
4. Two styles:
   - **Orchestration:** a coordinator (Step Functions, Temporal, Durable Functions) calls each step and handles failures. Clear state and timeouts.
   - **Choreography:** each service reacts to events (`PaymentCaptured` → inventory reserves). No coordinator, but the flow is spread out.
5. Each step and compensation must be **idempotent** (they can be retried).

**Worked example.** Order 42: T1 order = PENDING ✓ → T2 charge ₹2,000 ✓ → T3 reserve stock ✕ (out of stock).
- Compensate: C2 refund ₹2,000 → C1 order = CANCELLED; notify the customer.
- The data is never "half done" for long, and every state is visible (PENDING, PAID, CANCELLED).

**On AWS / Azure**
- AWS Step Functions (Standard workflows, Retry/Catch per state, `.waitForTaskToken` for callbacks); EventBridge for choreography.
- Azure Durable Functions, Logic Apps; Temporal on Kubernetes.

**Trade-offs and common mistakes**
- Not isolated like ACID: other users can see intermediate states. Design the UI and business rules for them ("pending").
- Some actions cannot be undone (an email was sent). Order steps so that irreversible ones come last, or use "pivot" steps.
- Mistake: compensations that can fail with no retry or alert.

**Interview Q&A**
- *Q: How do you handle a transaction across microservices?* A: A saga: local transactions with compensations, orchestrated by Step Functions (or choreographed with events), with idempotent steps and visible states.
- *Q: When orchestration over choreography?* A: When the process is business-critical, has many steps, timeouts or human approvals — the orchestrator gives one place to see and fix state.

### 4.2 Transactional outbox

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-2-transactional-outbox.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-2-transactional-outbox.html)

**The problem.** The orders service saves an order in its DB and then publishes `OrderPlaced` to Kafka. If the process crashes between the two, the order exists but no event is sent (downstream never ships it). If you publish first and the DB write fails, you announce an order that does not exist. This is the **dual-write problem**.

**How it works**
1. In the **same DB transaction** as the business change, insert a row into an **outbox** table: `{id, aggregate_id, type, payload, created_at, sent_at NULL}`.
2. The transaction commits both or neither — atomic.
3. A **relay** publishes outbox rows to the broker:
   - **Polling:** every second, select unsent rows, publish, mark `sent_at`.
   - **CDC (change data capture):** read the DB log (Debezium, DynamoDB Streams) and publish new outbox rows — lower latency, no polling load.
4. The relay can crash after publishing but before marking — so delivery is **at-least-once**; consumers dedupe by event ID (Day 14).
5. The reverse pattern is the **inbox**: consumers store processed event IDs to stay idempotent.

**Worked example.** `BEGIN; INSERT orders(42 …); INSERT outbox(evt-9, 'OrderPlaced', {...}); COMMIT;`
- The relay reads evt-9, publishes it, crashes before marking. On restart it publishes evt-9 again. The shipping service sees evt-9 twice, finds it in its inbox table, and ignores the second copy. Net result: correct, exactly one shipment.

**On AWS / Azure**
- RDS/Aurora + a polling relay on ECS/Lambda; or Debezium on MSK Connect for CDC.
- DynamoDB: write the item and an event item in one `TransactWriteItems`, then use **DynamoDB Streams** → Lambda/EventBridge Pipes as the relay.
- Azure: Cosmos DB change feed; SQL + outbox + Functions.

**Trade-offs and common mistakes**
- Extra table, relay process, and some delay (ms to seconds).
- Mistake: deleting outbox rows before they are confirmed published.
- Mistake: assuming order across aggregates — keep per-aggregate order by partition key.

**Interview Q&A**
- *Q: How do you reliably publish an event when you update a DB?* A: Transactional outbox: write the event in the same transaction, then a relay or CDC publishes it; consumers are idempotent.
- *Q: Why not use a distributed transaction between the DB and Kafka?* A: Most brokers and DBs do not support XA together, and 2PC is slow and fragile. The outbox gives the same guarantee with simple parts.

---

## 5. DSA — Heaps for scheduling and streams

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d16-heaps-for-scheduling-and-streams.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d16-heaps-for-scheduling-and-streams.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Heaps also drive **greedy scheduling** (always handle the most frequent / most urgent item next) and **running statistics**. For a running median, keep **two heaps**: `lo` is a max-heap with the smaller half, `hi` is a min-heap with the larger half. Keep `len(lo) == len(hi)` or `len(lo) == len(hi) + 1`. The median is `lo`'s top (odd count) or the average of both tops (even count).

**Spot it when**
- "Median of a stream", "sliding window median".
- "Schedule tasks with cooldowns", "reorganize a string so that no two neighbours are equal", "meeting rooms" (heap of end times).

**Walkthrough (median, add 5, 15, 1, 3).** 5 → lo [5] → median 5. 15 → push to lo, move lo's max (15) to hi → lo [5], hi [15] → 10. 1 → lo [1, 5]→ move 5 to hi → hi bigger → move 5 back → lo [1, 5], hi [15] → 5. 3 → lo [1, 3, 5] → move 5 to hi → lo [1, 3], hi [5, 15] → (3 + 5)/2 = 4.

**Template — two heaps**
```python
import heapq
lo, hi = [], []                      # lo: max-heap (negated), hi: min-heap
def add(x):
    heapq.heappush(lo, -x)
    heapq.heappush(hi, -heapq.heappop(lo))     # keep lo's values <= hi's values
    if len(hi) > len(lo):
        heapq.heappush(lo, -heapq.heappop(hi))  # rebalance sizes
def median():
    return -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
```

**Complexity.** add O(log n), median O(1).

**Common mistakes**
- Mixing up the negation in `lo`.
- Rebalancing sizes without first keeping the order (all of lo ≤ all of hi).

**Practice**

**1. [Task Scheduler](https://leetcode.com/problems/task-scheduler/)** — *Hint:* the most frequent task decides the frame: (maxCount − 1) × (n + 1) + (number of tasks that have maxCount), but at least `len(tasks)`.
<details><summary>Solution</summary>

```python
from collections import Counter
def leastInterval(tasks, n):
    c = Counter(tasks).values()
    m = max(c)
    tied = sum(1 for v in c if v == m)
    return max(len(tasks), (m - 1) * (n + 1) + tied)
```
O(t) time. A heap + cooldown queue simulation also works and is good to explain.
</details>

**2. [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/)** — *Hint:* the two-heaps template, as a class.
<details><summary>Solution</summary>

The template above inside a `MedianFinder` class (`addNum`, `findMedian`). O(log n) per add, O(1) per median.
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Saga pattern; Transactional outbox (explain each aloud in 1 minute)
- [ ] DSA (Heaps for scheduling and streams): Task Scheduler, Find Median from Data Stream
<!-- extras-tasks:end -->
- [ ] Study LangGraph (state, nodes, edges, checkpointers, interrupts)
- [ ] Study MCP (servers, clients, tools/resources/prompts, transports, security)
- [ ] Study multi-agent patterns and their costs
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: LangGraph with a checkpointer and a human approval interrupt
- [ ] AI-300 Domain 4: evaluators, tracing, Content Safety, Prompt Shields
- [ ] AI-300 Domain 5: model choice, caching, throughput, the fine-tuning lifecycle
- [ ] AI-300 practice test 2, score ≥ 75%
- [ ] P3: data asset + prep/train/register components
- [ ] P3: pipeline job that registers the model only above a quality threshold
- [ ] P3: training workflow in GitHub Actions

## Resources

- LangGraph docs: https://langchain-ai.github.io/langgraph/
- MCP specification: https://modelcontextprotocol.io/
- Foundry evaluation: https://learn.microsoft.com/azure/ai-foundry/concepts/evaluation-approach-gen-ai
- Azure ML pipelines (CLI v2): https://learn.microsoft.com/azure/machine-learning/how-to-create-component-pipelines-cli
