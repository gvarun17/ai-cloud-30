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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Saga pattern

- **What:** A long business transaction across services is a chain of local transactions. If one step fails, compensating actions undo the earlier steps. Choreography (events) or orchestration (Step Functions).
- **When / trade-off:** Avoids distributed locks and two-phase commit. Compensations must be designed and tested.
- **Say it in an interview:** "Order → payment → inventory as a saga, with refund and release as compensations."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-1-saga-pattern.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-1-saga-pattern.html)

### 4.2 Transactional outbox

- **What:** Write the business change and an "event to publish" row in the same DB transaction. A relay reads the outbox and publishes to the broker.
- **When / trade-off:** Solves the dual-write problem (DB updated but event lost). Adds a relay process.
- **Say it in an interview:** "Never write to the DB and the broker separately; use an outbox."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d16-2-transactional-outbox.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d16-2-transactional-outbox.html)

---

## 5. DSA — Heaps for scheduling and streams

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d16-heaps-for-scheduling-and-streams.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d16-heaps-for-scheduling-and-streams.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Greedy + heap: always process the most frequent or most urgent item next.
- Two heaps (max-heap for the lower half, min-heap for the upper half) give a running median.

**Practice**

| Problem | Level |
| --- | --- |
| [Task Scheduler](https://leetcode.com/problems/task-scheduler/) | Medium |
| [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) | Hard |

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
