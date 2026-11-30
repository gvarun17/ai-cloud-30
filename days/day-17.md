# Day 17 — Wed 16 Dec — Evaluation · AI-300 practice test 3 + final review · P3 endpoint + drift

> Week 3: Agents + evals · AI-300 exam TOMORROW

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AI-300 practice test 3 + final review |
| 10:00–12:30 | Interview prep: evaluation |
| 13:30–15:30 | Project: P3 managed online endpoint + drift monitoring |
| 16:00–17:00 | Light review only |
| 22:00 | Sleep |

---

## 1. Interview prep — evaluating LLM and RAG systems

### What to know

**Why evals matter**
- LLM output is non-deterministic and changes when you change the prompt, the model or the data. Evals are your regression tests.
- Interviewers often ask: "How do you know it works?" and "How do you know your change made it better?"

**Retrieval metrics**
- **Hit rate@K / recall@K:** is a relevant chunk in the top K? What share of all relevant chunks is in the top K?
- **Precision@K:** what share of the top K is relevant?
- **MRR (mean reciprocal rank):** 1 / rank of the first relevant result, averaged.
- **nDCG:** rewards relevant results that are ranked higher.

**Answer metrics**
- **Faithfulness / groundedness:** every claim is supported by the context.
- **Answer relevance:** the answer addresses the question.
- **Correctness:** matches a reference answer (semantic similarity or a judge).
- **Context relevance / precision:** the retrieved context is on topic.
- **Refusal correctness:** says "I don't know" when the answer is not in the data.

**How to evaluate**
- **Golden dataset:** 50–200 real questions with expected sources and reference answers. Include hard and out-of-scope cases. Add every production bug to it.
- **LLM-as-a-judge:** a strong model scores answers with a clear rubric (score 1–5 with reasons). Check the judge against human labels on a sample. Watch for bias (judges prefer long answers and their own style).
- **Human review:** a sample each week; required for high-risk domains.
- **Tools:** RAGAS, DeepEval, Bedrock evaluations, Foundry evaluations, LangSmith, Langfuse.
- **In CI:** run evals on every PR; block the merge if scores drop below thresholds.
- **Online:** user feedback (thumbs up/down), sampled judge scores on production traffic, and A/B tests.

<!-- deep:interview:start -->
### Deep dive: building an evaluation harness you can defend in an interview

**1. Golden dataset.** Start with 50 real questions (from users, tickets, or written by experts), then grow to 200. For each: the question, the expected source document(s), a reference answer (short), and tags (topic, difficulty, in-scope or not). Store it in git as JSONL. Version it.

**2. Retrieval metrics (cheap, deterministic).**
- **Hit rate@k**: share of questions where an expected source is in the top k.
- **MRR**: average of 1/rank of the first correct source (rewards ranking it first).
- **Precision@k**: share of the top k that is relevant (matters when you stuff many chunks into the prompt).

**3. Answer metrics (need a judge).**
- **Faithfulness / groundedness**: every claim is supported by the retrieved context.
- **Answer relevance**: it addresses the question.
- **Correctness**: agrees with the reference answer.
- **Refusal correctness**: out-of-scope questions get "I don't know".

**4. LLM-as-a-judge, done carefully.** A clear rubric ("score 1 if any claim lacks support; quote the unsupported claim"), temperature 0, a strong judge model, structured output. **Calibrate:** label 50 answers by hand and check agreement with the judge. Known biases: favours longer answers, its own model family, and the first option in pairwise comparisons — randomize order and keep rubrics specific.

**5. Run it everywhere.** Locally while you change prompts; in **CI** on every PR (fail below thresholds); **nightly** on the full set; **online** on a sample of real traffic + user feedback (thumbs up/down with a reason).

**6. Close the loop.** Every bad answer from production → a new golden-set item → a fix → the CI gate prevents it from coming back.

**Worked example (what to say).** "Our CI gate requires hit@5 ≥ 0.85 and faithfulness ≥ 0.90 on 120 questions. A prompt change that made answers shorter dropped faithfulness to 0.84 because citations were cut — the gate blocked it, we fixed the prompt, and it passed at 0.92."
<!-- deep:interview:end -->

### Questions to answer aloud

1. How do you measure whether your RAG system improved?
2. Precision@K vs recall@K: which do you care about more for RAG, and why?
3. What are the risks of LLM-as-a-judge, and how do you reduce them?
4. How do you build a golden dataset when you have no users yet?
5. Your eval score dropped after a prompt change. What do you do?

---

## 2. Certification — AI-300 practice test 3 + final review

<!-- deep:cert:start -->
### Deep dive: the last-day AI-300 review method

**1. Rebuild the end-to-end story from memory (15 minutes).** Say it aloud: "Bicep creates the workspace and its storage, Key Vault, App Insights and ACR; a compute cluster with min 0; GitHub Actions signs in with OIDC; a pipeline job runs prep → train (MLflow autolog) → register if the metric passes; the model goes to a registry; a managed online endpoint gets a green deployment with mirrored traffic, then a traffic split; the data collector and model monitoring watch drift; an alert triggers retraining. For GenAI: a Foundry project with model deployments, AI Search for RAG, evaluations in CI, tracing to App Insights, content safety with Prompt Shields." If you can tell this story, you can answer most scenario questions.

**2. Weak domains only (60 minutes).** Use your practice-test counts. For each weak domain, read the official skills list and write one line per skill: "what it is + the command/feature".

**3. Practice lookups (20 minutes).** Microsoft Learn is open during the exam, but the clock keeps running. Practice finding, in under a minute each: the online deployment YAML schema; the CLI command to set traffic (`az ml online-endpoint update --traffic`); the sweep job early termination policies; the list of Foundry built-in evaluators; managed VNet isolation modes. Learn the doc paths so that you do not search blindly.

**4. Exam rules for yourself.** Do not look up what you already know; use lookups only for exact syntax or a list. Spend at most ~90 seconds before flagging. Case studies: read the requirements first, then the questions.

**5. Logistics.** Run the system test, prepare your ID, clear the desk, sleep early.
<!-- deep:cert:end -->

### Steps

1. Practice test 3 (a new set). **Target: 80% or more.**
2. Study only your 2 weakest domains.
3. Practice **fast lookups on Microsoft Learn** (it is open during the exam): find the YAML schema for an online deployment, the CLI command to update traffic, and the list of Foundry evaluators. Time each lookup; aim for under 60 seconds.
4. Read `weak-answers.md` for AI-300 aloud.
5. Test the Pearson VUE system check. **Stop by 17:00.**

### Last-day summary table

| Topic | Remember |
| --- | --- |
| Workspace dependencies | Storage, Key Vault, App Insights, ACR |
| No-cost idle compute | Cluster min nodes = 0 |
| Auth from GitHub | OIDC federated credential + `azure/login` |
| Tracking | MLflow (autolog), experiments, runs |
| Tuning | Sweep job + early termination |
| Reuse | Components, registries |
| Real-time serving | Managed online endpoint + deployments + traffic split / mirror |
| Offline scoring | Batch endpoint |
| Production quality | Model monitoring (data drift, prediction drift, data quality) |
| GenAI home | Foundry resource → projects → deployments, agents, evaluations |
| Steady high-volume LLM load | Provisioned throughput |
| RAG index | Azure AI Search (hybrid + semantic ranker) |
| Quality | Groundedness, relevance, coherence, fluency evaluators |
| Safety | Content Safety filters + Prompt Shields |
| Traces | OpenTelemetry → Application Insights |

---

## 3. Project — P3 managed online endpoint, blue/green, drift monitoring

### Lab steps

1. `endpoints/endpoint.yml` (auth mode `key` or `aml_token`) and `endpoints/blue.yml` (model `azureml:diabetes:1`, `Standard_DS2_v2`, 1 instance).
2. Deploy blue and set 100% traffic to blue. Test with `az ml online-endpoint invoke -n diabetes-ep --request-file sample.json`.
3. Train again (change a hyperparameter) → model version 2 → `green.yml`.
4. Deploy green with **0% traffic**, then **mirror 10%** of traffic to green, then move to `blue=90 green=10`, then `green=100`. Delete blue.
5. Turn on the **data collector** in the deployment and set up **model monitoring** with the training data as the baseline (data drift signal). Send some shifted data to see a drift result.
6. **Cost:** delete the endpoint after you record the demo (online endpoints bill per instance hour).

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 CQRS

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-1-cqrs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-1-cqrs.html)

**The problem.** One data model must serve two very different jobs: writes that enforce business rules (normalized, transactional) and reads that need fast, flexible queries (search, filters, dashboards, denormalized views). One model does both badly.

**How it works**
1. **Command side (write model):** handles commands (`PlaceOrder`, `CancelOrder`), validates rules, writes to a store optimized for consistency (for example Postgres, normalized).
2. **Changes flow out** as events or CDC.
3. **Projectors** update one or more **read models**, each built for a query: an OpenSearch index for search, a DynamoDB table keyed for "orders by customer", a materialized view for dashboards.
4. **Query side** reads only from read models.
5. Read models are **eventually consistent** with the write side (usually ms–seconds behind) and can be **rebuilt** from the source.

**Worked example.** An order system.
- Writes: 200/s into normalized Postgres tables (orders, order_items, payments) with constraints.
- Reads: 20,000/s for "my orders" pages and full-text search for support agents.
- Projections: DynamoDB `PK=customer_id, SK=created_at` with a ready-to-render order summary (one query per page), and an OpenSearch index for support search. The write DB load from reads falls to ~0.

**On AWS / Azure**
- Aurora/RDS + DynamoDB Streams/Debezium → Lambda projectors → DynamoDB/OpenSearch; EventBridge Pipes.
- Azure SQL/Cosmos DB + change feed → Functions → Cognitive Search/Cosmos containers.

**Trade-offs and common mistakes**
- More moving parts and eventual consistency: after a write, the read model may not show it yet (show the command result directly, or wait for the projection version).
- Mistake: CQRS everywhere — for simple CRUD it is overkill.
- Mistake: projectors that are not idempotent or cannot be replayed from the start.

**Interview Q&A**
- *Q: When do you use CQRS?* A: When read and write workloads differ a lot in shape or scale (heavy search/reporting over a transactional core), or several read views are needed.
- *Q: How do you handle "I just saved it but I can't see it"?* A: Return the new state from the command, use read-your-writes (query the write side for that user briefly), or wait until the projection reaches the write's version.

### 4.2 Event sourcing

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-2-event-sourcing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-2-event-sourcing.html)

**The problem.** A normal table stores only the current state: balance = 120. You cannot tell how it got there, audit every change, or answer "what was the balance on 3 March?" without separate audit tables that may drift.

**How it works**
1. Store every change as an **immutable event** in an append-only **event store**: `AccountOpened`, `Deposited(100)`, `Withdrew(30)`, `Deposited(50)`.
2. **Current state = replay** of the events for that entity (fold them in order): 0 + 100 − 30 + 50 = 120.
3. To change state, load the events, apply the business rule, and **append** new events (with optimistic concurrency: expected version = 3).
4. **Snapshots** every N events speed up loading: start from the snapshot, replay only later events.
5. Events feed **projections** (CQRS read models) and other services.

**Worked example.** A wallet. A dispute arrives: "I never withdrew 30."
- With event sourcing you show the exact `Withdrew(30)` event: time, device, request ID, and the balance before and after.
- A bug in the interest calculation was found? Fix the code and **rebuild** the projections from the events — the source data was never overwritten.

**On AWS / Azure**
- DynamoDB as an event store (`PK=account_id`, `SK=version`, conditional put on version), Streams → projections; Kinesis/MSK for event distribution; EventStoreDB on EKS.
- Azure Cosmos DB (change feed) for event stores.

**Trade-offs and common mistakes**
- Changing event schemas is hard (events are forever): use versioned events and upcasters.
- Queries need projections; you cannot simply "SELECT current state" without them.
- GDPR deletion is tricky (crypto-shredding: encrypt personal data per user and delete the key).
- Mistake: using it for simple CRUD domains. It fits ledgers, orders, audit-heavy and collaborative domains.

**Interview Q&A**
- *Q: Event sourcing vs an audit log table?* A: In event sourcing the events **are** the source of truth and state is derived; an audit table is a side copy that can drift from the real data.
- *Q: How do you avoid two writers corrupting a stream?* A: Optimistic concurrency: append only if the stream's current version equals the expected version; otherwise reload and retry.

---

## 5. DSA — Heaps (light day before the exam)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d17-heaps-light-day-before-the-exam.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d17-heaps-light-day-before-the-exam.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (light day before the exam).** **Quickselect** finds the k-th largest without sorting everything. Partition the array around a pivot (like quicksort): smaller values left, larger right. The pivot lands at its final sorted index p. If p is the target index, you are done; otherwise continue in **one** side only. Average O(n) (n + n/2 + n/4 …), worst case O(n²) with bad pivots — use a random pivot. A size-k heap (Day 15) is the safe O(n log k) alternative.

**Practice**

**1. [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)** — *Hint:* target index = n − k in ascending order.
<details><summary>Solution</summary>

```python
import random
def findKthLargest(nums, k):
    target = len(nums) - k
    lo, hi = 0, len(nums) - 1
    while True:
        r = random.randint(lo, hi)
        nums[r], nums[hi] = nums[hi], nums[r]
        pivot, p = nums[hi], lo
        for i in range(lo, hi):
            if nums[i] <= pivot:
                nums[i], nums[p] = nums[p], nums[i]
                p += 1
        nums[p], nums[hi] = nums[hi], nums[p]
        if p == target:
            return nums[p]
        if p < target:
            lo = p + 1
        else:
            hi = p - 1
```
Average O(n), O(1) space. Simpler: `heapq.nlargest(k, nums)[-1]` in O(n log k).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: CQRS; Event sourcing (explain each aloud in 1 minute)
- [ ] DSA (Heaps (light day before the exam)): Kth Largest Element in an Array
<!-- extras-tasks:end -->
- [ ] Study retrieval metrics, answer metrics, golden datasets, LLM-as-a-judge, CI and online evals
- [ ] Answer the 5 interview questions aloud
- [ ] AI-300 practice test 3, score ≥ 80%
- [ ] AI-300: study the 2 weakest domains
- [ ] AI-300: practice 3 timed lookups on Microsoft Learn
- [ ] AI-300: read weak answers aloud; system check done
- [ ] P3: blue deployment with 100% traffic
- [ ] P3: green deployment with mirror → 10% → 100%
- [ ] P3: data collector + data drift monitor
- [ ] Stop by 17:00, sleep by 22:00

## Resources

- RAGAS metrics: https://docs.ragas.io/
- Azure ML data collection: https://learn.microsoft.com/azure/machine-learning/how-to-collect-production-data
- Pearson VUE (Microsoft): https://learn.microsoft.com/credentials/certifications/online-exams
