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

### Questions to answer aloud

1. How do you measure whether your RAG system improved?
2. Precision@K vs recall@K: which do you care about more for RAG, and why?
3. What are the risks of LLM-as-a-judge, and how do you reduce them?
4. How do you build a golden dataset when you have no users yet?
5. Your eval score dropped after a prompt change. What do you do?

---

## 2. Certification — AI-300 practice test 3 + final review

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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 CQRS

- **What:** Command Query Responsibility Segregation: separate the write model from one or more read models that are optimized for queries.
- **When / trade-off:** Fast, flexible reads at scale. Read models are eventually consistent and there is more code.
- **Say it in an interview:** "Writes go to Postgres; a projection keeps a denormalized search index for reads."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-1-cqrs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-1-cqrs.html)

### 4.2 Event sourcing

- **What:** Store every change as an immutable event; the current state is rebuilt by replaying events.
- **When / trade-off:** Full audit history and time travel. Harder schema changes, and you need snapshots for speed.
- **Say it in an interview:** "Good for ledgers and audit-heavy domains, overkill for simple CRUD."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d17-2-event-sourcing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d17-2-event-sourcing.html)

---

## 5. DSA — Heaps (light day before the exam)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d17-heaps-light-day-before-the-exam.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d17-heaps-light-day-before-the-exam.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Quickselect finds the k-th largest in O(n) on average; a heap gives O(n log k).

**Practice**

| Problem | Level |
| --- | --- |
| [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | Medium |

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
