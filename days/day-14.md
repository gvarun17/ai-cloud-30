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

<!-- deep:interview:start -->
### Deep dive: how to tell your project story so that it sticks

Mock 2 includes "Walk me through your P1 project". This is the question you can prepare best, and it often decides the interview.

**A 3-minute structure**
1. **Problem (20 s):** "Engineers waste time searching runbooks during incidents. I built a RAG assistant that answers with citations."
2. **Architecture (60 s):** "Terraform for the VPC, ECS Fargate behind an ALB, Aurora/RDS Postgres with pgvector, Bedrock for embeddings and generation, an ingestion job from S3. CI/CD in GitHub Actions with OIDC, Trivy scans, and evals as a gate."
3. **Key decisions (40 s):** "pgvector instead of OpenSearch: we already ran Postgres and needed SQL filters at a small scale; I wrote an ADR with a revisit point at 5M vectors. Hybrid search because error codes were missed by vectors alone."
4. **Results (30 s):** "hit rate@5 went from 0.62 to 0.90; faithfulness 0.93; p95 latency 2.1 s; about $X per 1,000 questions."
5. **What I'd do next (20 s):** "Multi-tenant access control, streaming responses, prompt caching to cut input cost."

**Prepare for the follow-ups.** "What broke?" (have a real bug story: the ingestion job duplicated chunks until I made it idempotent with upserts). "How would it scale to 100×?" (vector store sizing, read replicas or OpenSearch, caching, Bedrock quotas and cross-region inference). "How do you know it is correct?" (golden set, CI gate, guardrail tests). "What does it cost?" (a real number and the biggest driver).

**Delivery tips.** Lead with the outcome, use numbers, say "I" for your work, keep diagrams simple (5 boxes), and stop after 3 minutes — let the interviewer pick what to dig into.
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: deploying and monitoring models on Azure ML

**Managed online endpoints (real time).** Two objects: the **endpoint** (a stable HTTPS URL and its auth — key or Entra token) and one or more **deployments** behind it (model + environment + scoring code if needed + VM size + instance count). The endpoint's **traffic** setting splits requests between deployments, for example `blue=90 green=10`.

**Safe rollout, step by step.**
1. `blue` serves 100%.
2. Create `green` with the new model at **0% traffic**; test it directly (you can invoke a specific deployment).
3. **Mirror** 10% of live traffic to green: green gets copies, users still get blue's answers. Compare latency and errors.
4. Shift `blue=90 green=10`, then `50/50`, then `green=100`.
5. Delete blue. Rollback at any step = set traffic back.
Autoscaling uses Azure Monitor autoscale rules (CPU, requests). Kubernetes online endpoints run the same on your own AKS cluster.

**Batch endpoints.** For large offline scoring (millions of rows nightly): the endpoint runs a job on a compute cluster, reads input from a datastore, writes outputs to storage. They can also run pipeline components.

**Model registry and promotion.** Register models (with versions and tags) from runs or files. Use an Azure ML **registry** to share an approved model/environment from the dev workspace to the prod workspace without copying files by hand.

**Monitoring in production.**
- **Data collector:** logs the inputs and outputs of an online deployment to storage.
- **Model monitoring:** compares production data with a **baseline** (often the training data) on a schedule. Signals: **data drift** (input distributions changed), **prediction drift** (outputs changed), **data quality** (nulls, types, ranges), **feature attribution drift**. Thresholds trigger alerts.
- **Application Insights:** endpoint latency, errors, request counts.
- **Retraining:** an alert → Event Grid → a pipeline job (or a GitHub Actions workflow) retrains, evaluates, registers and rolls out with the safe-rollout steps above.

**Worked example.** After a marketing campaign, data drift on "age" exceeds the threshold. Monitoring raises an alert; a retraining pipeline trains on the last 90 days, the new model beats the old one on the holdout set, it is deployed as `green` with mirrored traffic, then promoted.
<!-- deep:cert:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Event-driven architecture

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-1-event-driven-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-1-event-driven-architecture.html)

**The problem.** In a request/response design, the checkout calls payments, then inventory, then email, then loyalty — synchronously. The chain is slow, a failure anywhere fails the checkout, and every new feature edits the checkout code.

**How it works**
1. Services publish **events**: facts about something that already happened (`OrderPlaced`, `PaymentCaptured`). Events are named in the past tense.
2. Other services **subscribe** and react on their own: event → handler → maybe a new event.
3. Kinds of events:
   - **Notification:** small, "order 42 placed" (consumers call back for details).
   - **Event-carried state transfer:** includes the data consumers need (no callback).
4. Two coordination styles:
   - **Choreography:** each service reacts to events; no central controller.
   - **Orchestration:** a workflow engine tells each service what to do (Day 16 saga).
5. Use synchronous calls only where the user needs the answer now (for example "is the card valid?").

**Worked example.** Checkout returns after it saves the order and publishes `OrderPlaced` (~80 ms instead of ~900 ms). Then: payments captures and emits `PaymentCaptured`; inventory reserves stock; email sends a confirmation after `PaymentCaptured`; analytics records everything. Email being down delays emails but no checkout fails.

**On AWS / Azure**
- EventBridge (event bus, rules, archive and replay), SNS/SQS, Kinesis/MSK, Lambda/ECS consumers, Step Functions for orchestration.
- Azure Event Grid, Service Bus, Event Hubs, Durable Functions.

**Trade-offs and common mistakes**
- **Eventual consistency:** the order exists before it is paid — the UI must show states ("payment pending").
- Harder debugging: use correlation IDs and tracing across events.
- Mistake: "events" that are really commands to one service (`SendEmail`) — then a queue or a direct call is clearer.
- Mistake: long, hidden event chains that nobody can describe — document flows, or use orchestration for critical business processes.

**Interview Q&A**
- *Q: Choreography or orchestration?* A: Choreography for loosely related reactions (analytics, notifications). Orchestration for a critical multi-step business process that needs clear state, timeouts and compensation.
- *Q: How does the user learn the final result?* A: The UI polls the order status, or the backend pushes updates through WebSockets/SSE when the final event arrives.

### 4.2 Delivery semantics

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d14-2-delivery-semantics.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d14-2-delivery-semantics.html)

**The problem.** A message broker and a consumer can fail at any moment. You must know what guarantee you get: can a message be lost? Can it arrive twice?

**How it works**
1. **At-most-once:** acknowledge before processing. If the consumer crashes after the ack, the message is lost. Rarely acceptable.
2. **At-least-once:** process, then acknowledge. If the crash happens after processing but before the ack, the broker delivers it again → **duplicates**. This is the default for SQS, Kafka (commit after processing), EventBridge, SNS.
3. **Exactly-once:** each message has its effect once. Across systems this is not possible in general; in practice you build **effectively-once** = at-least-once delivery + **idempotent processing**:
   - Deduplicate by message ID in a processed-IDs table (with a TTL), in the same transaction as the business change; or
   - Make the operation naturally idempotent (an upsert keyed by order ID, "set status = PAID").
4. Kafka transactions give exactly-once **within Kafka** (read-process-write between topics); external side effects still need idempotency.

**Worked example.** A consumer adds loyalty points for `PaymentCaptured` (order 77, +50 points).
- At-least-once without dedup: a crash before the ack → redelivery → +100 points. Bug.
- With dedup: `INSERT INTO processed(message_id)` and `UPDATE points` in one transaction; the redelivery fails the unique constraint and is skipped → +50.

**On AWS / Azure**
- SQS: visibility timeout + delete after success; DLQ after maxReceiveCount; FIFO has 5-minute deduplication.
- Lambda event source mappings: partial batch failure reporting to avoid reprocessing a whole batch.
- Azure Service Bus: peek-lock + complete; duplicate detection window.

**Trade-offs and common mistakes**
- Dedup storage and a transaction per message add cost.
- Mistake: a visibility timeout shorter than the processing time → the message is delivered to a second worker while the first is still working.
- Mistake: trusting "exactly-once" marketing for side effects such as emails or payments.

**Interview Q&A**
- *Q: Can you guarantee exactly-once delivery?* A: Not end to end over unreliable networks. I use at-least-once delivery and make consumers idempotent, so the effect happens once.
- *Q: How do you handle a poison message?* A: Limit the retries, move it to a DLQ with the error, alert, fix, and replay from the DLQ.

---

## 5. DSA — Binary search trees

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d14-binary-search-trees.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d14-binary-search-trees.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** In a **binary search tree (BST)**, every value in a node's left subtree is smaller and every value in its right subtree is larger — for **all** descendants, not only the direct children. So: an **in-order traversal gives sorted values**, and search/insert can go to one side at each step (O(h)). To **validate** a BST, pass down the allowed range `(low, high)`: going left, the high bound becomes the node's value; going right, the low bound becomes the node's value.

**Spot it when**
- "Validate BST", "k-th smallest", "lowest common ancestor in a BST", "range sum", "closest value".

**Walkthrough (5 → (3 → 1, 6), (8 → 7, 9)).** Root 5 in (−∞, ∞) ✓. 3 in (−∞, 5) ✓. 1 in (−∞, 3) ✓. 6 in (3, 5) ✗ — 6 is greater than the root 5, but it is in the left subtree. A check that only compares 6 with its parent 3 would miss this.

**Template**
```python
def valid(node, lo=float("-inf"), hi=float("inf")):
    if not node:
        return True
    if not (lo < node.val < hi):
        return False
    return valid(node.left, lo, node.val) and valid(node.right, node.val, hi)
```

**Complexity.** O(n) to validate; O(h) for search/insert/LCA in a BST (log n if balanced).

**Common mistakes**
- Comparing only with the parent.
- Using `<=` when duplicates are not allowed (or the reverse).
- For k-th smallest: recursion that does not stop early.

**Practice**

**1. [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above. O(n) time, O(h) space.
</details>

**2. [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)** — *Hint:* iterative in-order traversal; stop at the k-th node.
<details><summary>Solution</summary>

```python
def kthSmallest(root, k):
    st, node = [], root
    while st or node:
        while node:
            st.append(node); node = node.left
        node = st.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
```
O(h + k) time, O(h) space.
</details>

**3. [Lowest Common Ancestor of a BST](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/)** — *Hint:* if both values are smaller, go left; if both are larger, go right; otherwise you are at the split point.
<details><summary>Solution</summary>

```python
def lowestCommonAncestor(root, p, q):
    node = root
    while node:
        if p.val < node.val and q.val < node.val:
            node = node.left
        elif p.val > node.val and q.val > node.val:
            node = node.right
        else:
            return node
```
O(h) time, O(1) space.
</details>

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
