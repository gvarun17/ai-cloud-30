# Day 14 — Sun 13 Dec — Review + mock 2 · AI-300 endpoints + monitoring, practice test 1 · P1 demo

> Week 2: LLMs + RAG · AI-300 exam in 4 days · Milestone: P1 published · Sunday: evening off

## Time blocks

| Time | Block |
| --- | --- |
| 08:00–10:30 | Certification: AI-300 ML lifecycle (part 2) + practice test 1 |
| 11:00–13:00 | Interview prep: review + mock 2 |
| 14:00–16:00 | Project: P1 demo video + LinkedIn post |
| Evening | Off (rest) |

---

## 1. Interview prep — review and mock 2

### Steps

1. Read the `weak-answers.md` rows from Days 8–13 aloud.
2. Explain RAG from scratch in 5 minutes with no notes. Record it.
3. Mock 2: answer each question in 2–3 minutes, recorded.

### Mock 2 (60 minutes)

1. How does an LLM generate text?
2. Why do LLMs hallucinate? Three fixes.
3. TTFT vs tokens per second.
4. Estimate the monthly token cost for a given traffic pattern.
5. How do you get valid JSON from a model?
6. Explain tool calling.
7. Defend against prompt injection in a RAG app.
8. What is an embedding? Cosine similarity?
9. HNSW vs IVF.
10. pgvector vs OpenSearch vs a dedicated vector DB.
11. Explain RAG from scratch.
12. How do you choose chunk size and overlap?
13. Hybrid search and reranking: why?
14. Debug one bad RAG answer.
15. Enforce document permissions in RAG.
16. How do you measure RAG quality?
17. Bedrock vs SageMaker.
18. Build your own RAG vs Bedrock Knowledge Bases.
19. What do Bedrock Guardrails do?
20. Walk me through your P1 project in 3 minutes.

---

## 2. Certification — AI-300 ML lifecycle (part 2) + practice test 1

### What to know

**Model registry**
- Register a model from a job output or an MLflow run: `az ml model create --name diabetes --path azureml://jobs/<job>/outputs/artifacts/paths/model/ --type mlflow_model`.
- Versions, tags and stages (use tags/labels such as `stage=staging`). Promote between workspaces with a **registry**.

**Managed online endpoints (real time)**
- An **endpoint** is a stable URL + auth (key or Entra token). A **deployment** is a model + environment + compute size + instance count behind it.
- One endpoint can hold several deployments. **Traffic split** sends a % to each: this is how you do **blue/green** and **canary**.
- **Mirror traffic** copies a % of live traffic to a new deployment for testing; the response is not returned to the user.
- Autoscaling through Azure Monitor autoscale rules.
  ```yaml
  # deployment.yml
  name: green
  endpoint_name: diabetes-ep
  model: azureml:diabetes:2
  instance_type: Standard_DS3_v2
  instance_count: 1
  ```
  ```bash
  az ml online-endpoint create -f endpoint.yml
  az ml online-deployment create -f deployment.yml
  az ml online-endpoint update -n diabetes-ep --traffic "blue=90 green=10"
  ```

**Batch endpoints**
- For large offline scoring. They run on a compute cluster and write outputs to storage. They can also run pipeline components.

**Monitoring**
- **Model monitoring** in Azure ML: data drift, prediction drift, data quality, feature attribution drift. Compare production data with a baseline (training data). Alerts through Azure Monitor.
- Collect production inputs and outputs with the **data collector**.
- Application Insights for endpoint latency and errors.
- **Retraining trigger:** a drift alert → an Event Grid event → a pipeline job (or a GitHub Actions workflow).

### Practice test 1

1. The official Microsoft practice assessment may not be available yet for AI-300. Use a third-party set (for example Tutorials Dojo or a Udemy practice test).
2. Time yourself. Use Microsoft Learn for lookups only, as in the real exam.
3. Log wrong answers by domain in `weak-answers.md`.

### Self-check

1. How do you send 10% of traffic to a new model version on a managed online endpoint?
2. How do you test a new deployment with live traffic but without affecting users?
3. Which endpoint type scores 10 million rows each night?
4. Which monitoring signal compares production inputs with the training data?
5. How do you start retraining automatically when drift is found?

<details><summary>Answers</summary>

1. Two deployments; set traffic to "blue=90 green=10". 2. Mirror traffic. 3. A batch endpoint. 4. Data drift. 5. A monitoring alert → Event Grid → a pipeline job or a CI workflow.
</details>

---

## 3. Project — P1 demo video and LinkedIn post

### Steps

1. Record a **2-minute** screen video:
   - 0:00–0:20 — the problem and what P1 does.
   - 0:20–1:00 — the architecture (README) and the Terraform layout.
   - 1:00–1:30 — a live `/ask` call with citations, and an injection attempt that is blocked.
   - 1:30–2:00 — the eval table (vector vs hybrid vs rerank) and the cost dashboard.
2. Add the video link and an architecture image to the README.
3. LinkedIn post: what you built, 3 numbers (hit rate@5, faithfulness, cost per 1,000 questions), and the repo link.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Event-driven architecture

- **What:** Services react to events ("OrderPlaced") instead of calling each other directly.
- **When / trade-off:** Loose coupling and easy extension. Harder to trace and debug; needs good observability and event contracts.
- **Say it in an interview:** "I use events between bounded contexts and direct calls only where the caller needs the answer now."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-1-event-driven-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-1-event-driven-architecture.html)

### 4.2 Delivery semantics

- **What:** At-most-once (may lose), at-least-once (may duplicate), exactly-once (hard; usually at-least-once plus idempotent processing).
- **When / trade-off:** Most cloud messaging is at-least-once. Design consumers to handle duplicates.
- **Say it in an interview:** "Exactly-once in practice means at-least-once delivery with idempotent consumers."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-2-delivery-semantics.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-2-delivery-semantics.html)

---

## 5. DSA — Binary search trees

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d14-binary-search-trees.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d14-binary-search-trees.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- In-order traversal of a BST gives sorted order.
- Validate with (low, high) bounds passed down the recursion.
- Use the BST property to choose one side (LCA, search).

**Practice**

| Problem | Level |
| --- | --- |
| [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) | Medium |
| [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) | Medium |
| [Lowest Common Ancestor of a Binary Search Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Event-driven architecture; Delivery semantics (explain each aloud in 1 minute)
- [ ] DSA (Binary search trees): Validate Binary Search Tree, Kth Smallest Element in a BST, Lowest Common Ancestor of a Binary Search Tree
<!-- extras-tasks:end -->
- [ ] Read weak answers from Days 8–13 aloud
- [ ] Explain RAG from scratch in 5 minutes, recorded
- [ ] Mock 2: 20 questions in 60 minutes, recorded
- [ ] AI-300: model registry, managed online endpoints, traffic split, mirror traffic
- [ ] AI-300: batch endpoints, model monitoring, retraining triggers
- [ ] AI-300 practice test 1; log wrong answers by domain
- [ ] Answer the 5 self-check questions
- [ ] P1: 2-minute demo video
- [ ] P1: README with the video and the architecture image
- [ ] P1: LinkedIn post with 3 numbers
- [ ] Rest in the evening

## Resources

- Azure ML online endpoints: https://learn.microsoft.com/azure/machine-learning/concept-endpoints-online
- Safe rollout (blue/green): https://learn.microsoft.com/azure/machine-learning/how-to-safely-rollout-online-endpoints
- Azure ML model monitoring: https://learn.microsoft.com/azure/machine-learning/concept-model-monitoring
