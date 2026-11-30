# Day 18 — Thu 17 Dec — AI-300 EXAM · Safety and guardrails · P3 README + demo

> Week 3: Agents + evals · Milestones: Cert 2 done · P3 published

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–08:00 | Light review (last-day summary table from Day 17) |
| 09:00–11:30 | **AI-300 exam (120 minutes)** |
| 14:00–16:00 | Project (light): P3 README + demo video |
| 16:30–17:30 | Rest |
| Evening | Off. Read the safety notes below only if you want to. |

---

## 1. Certification — take the AI-300 exam

- Use Microsoft Learn for quick lookups only. Do not spend more than 1–2 minutes on any lookup.
- Answer every question; flag and come back.
- Some questions may be case studies or interactive. Read the case requirements first.
- After the exam: note the surprising topics in `weak-answers.md`.

---

## 2. Interview prep — safety and guardrails (read lightly today)

### What to know

**Threats (OWASP Top 10 for LLM apps, the main ones)**
- **Prompt injection:** direct (from the user) and indirect (from retrieved documents, web pages, emails, tool outputs).
- **Sensitive information disclosure:** the model leaks PII, secrets or other users' data.
- **Excessive agency:** tools with too much power and no approval step.
- **Improper output handling:** model output goes into SQL, shell, HTML or code without checks.
- **Data and model poisoning:** bad data in training or in the RAG index.
- **Unbounded consumption:** very long prompts or loops that run up cost (denial of wallet).

**Defenses in layers**
1. **Input:** content filters, Prompt Shields / prompt attack filters, length limits, rate limits per user.
2. **Retrieval:** filter by the user's permissions (document-level ACLs) **before** the model sees anything; clean HTML/hidden text in ingestion.
3. **Prompt:** keep instructions separate from data; mark untrusted content as data.
4. **Tools:** least privilege, argument validation, allow-lists, human approval for risky actions.
5. **Output:** PII redaction, grounding checks, schema validation, encode output for its destination.
6. **Monitoring:** log prompts and responses (with PII masked), alert on guardrail hits and cost spikes.

**Hallucination controls**
- RAG with citations; "say I don't know" instructions; contextual grounding checks; low temperature; evals for faithfulness; show sources in the UI.

<!-- deep:interview:start -->
### Deep dive: threat-model an LLM app in 10 minutes (light reading)

A threat model answers: what can go wrong, how likely, how bad, and what control reduces it. For an LLM app, walk the data flow:

**User input → app.** Risks: direct prompt injection/jailbreaks, abusive content, very long inputs (cost). Controls: input filters (Guardrails/Prompt Shields), length and rate limits per user, authentication.

**App → retrieval.** Risks: retrieving documents the user may not see; poisoned documents with hidden instructions (indirect injection). Controls: permission filters **at retrieval time**; sanitize documents at ingestion (strip hidden text, scripts); document provenance.

**App → model.** Risks: sending PII/secrets to the provider; data residency. Controls: PII masking before the call; regional/data-zone deployments; private endpoints; provider terms that do not train on your data.

**Model → tools.** Risks: excessive agency (deleting, paying, emailing); injection that triggers tool calls. Controls: least-privilege tool credentials, read-only by default, human approval for risky tools, argument validation, allow-lists.

**Model output → user/systems.** Risks: hallucinations presented as fact; toxic output; output used as code/SQL/HTML (injection into other systems). Controls: grounding checks and citations; output filters; never execute model output without validation; encode output for its target.

**Operations.** Risks: unbounded cost (long loops, huge prompts), logs full of PII, no audit trail. Controls: token budgets and step limits, quotas per user/team, redacted logs, traces with user IDs, alerts on cost and guardrail hits.

Saying "I'd threat-model the data flow" and walking these six steps is a strong senior-level answer.
<!-- deep:interview:end -->

### Questions to answer aloud (when you have time)

1. A customer-support bot reads emails. How can an attacker abuse it, and how do you stop it?
2. Name the defense layers for an LLM app from input to output.
3. How do you stop a RAG app from leaking documents across teams?

---

## 3. Project — P3 README and demo (light)

### Steps

1. README sections: what it is; architecture (Bicep resources, workspace, cluster, pipeline, registry, endpoint, monitoring); CI/CD workflows; the blue/green rollout steps; drift monitoring; cost notes; how to run it.
2. Record a **2-minute** demo: the pipeline graph and the MLflow metrics → the registered model → the traffic split → a drift result.
3. Add the video link to the README. Pin the repo.
4. LinkedIn post with the repo link (or save it for Day 30's summary post).

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Circuit breaker

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d18-1-circuit-breaker.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d18-1-circuit-breaker.html)

**The problem.** The recommendations service is slow (5 s timeouts). The shop page keeps calling it, every page waits 5 s, threads pile up, and the whole site goes down because of a non-critical feature. Retrying makes it worse.

**How it works**
A **circuit breaker** wraps calls to a dependency and has three states:
1. **Closed (normal):** calls pass through. The breaker counts failures (errors or timeouts) in a rolling window.
2. **Open:** when failures pass a threshold (for example 50% of the last 20 calls, or 5 in 10 s), the breaker opens. Calls **fail fast** without trying, and the caller uses a **fallback** (cached data, a default, a degraded UI).
3. **Half-open:** after a cool-down (for example 30 s), a few trial calls are allowed. If they succeed, the breaker closes; if they fail, it opens again.

**Worked example.** Shop page p50 = 120 ms. Recommendations start timing out at 2 s.
- No breaker: every page takes 2 s+; the thread pool (200) fills in seconds at 150 RPS; the shop page goes down.
- Breaker: after 10 failures in 5 s it opens; the page shows cached "top sellers" in 1 ms; the page stays at 120 ms; every 30 s one trial call checks whether recommendations are back.

**On AWS / Azure**
- Libraries: resilience4j (Java), Polly (.NET), `pybreaker`/`tenacity` (Python); service meshes (Istio outlier detection, Envoy circuit breaking).
- Combine with timeouts (always set them!), retries with budgets (Day 9) and bulkheads (next concept).

**Trade-offs and common mistakes**
- Thresholds that are too sensitive open on small blips; too loose and they open too late. Tune with real traffic.
- Mistake: a breaker without a useful fallback — then failing fast is just a faster error. Decide what the user sees.
- Mistake: one breaker for all endpoints of a dependency when only one endpoint is broken.

**Interview Q&A**
- *Q: Retry vs circuit breaker?* A: Retries handle short, random failures; a breaker handles sustained failure by stopping calls. Use both: retries inside a closed breaker, with a budget.
- *Q: What fallback would you use for a payment provider?* A: For payments there may be no safe fallback: fail fast with a clear message, offer another provider, or queue the payment for later if the business allows it.

### 4.2 Bulkhead

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d18-2-bulkhead.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d18-2-bulkhead.html)

**The problem.** One API calls payments and search using a single shared pool of 100 threads. The payment provider hangs; within seconds all 100 threads are waiting on payments, and search requests — which are healthy — cannot get a thread. One slow dependency takes down everything.

**How it works**
1. Like the watertight compartments in a ship: **partition resources** so that a flood in one part cannot sink the rest.
2. Give each dependency (or each tenant, or each request type) its own **bounded pool**: threads, connections, queue slots, or concurrency limits.
3. When a pool is full, requests for **that** dependency are rejected fast; others are unaffected.
4. Bulkheads appear at many levels: thread pools in code, separate connection pools, separate queues per consumer, separate Kubernetes node pools, separate cells (Day 21), separate AWS accounts.

**Worked example.** An API instance with 100 threads: payments pool = 30, search pool = 50, everything else = 20.
- The payment provider hangs: 30 payment threads block; payment calls get 503 after a short queue; search still has its 50 threads and keeps p95 = 80 ms.
- Without bulkheads: total outage.

**On AWS / Azure**
- Lambda **reserved concurrency** per function (a hard bulkhead); separate SQS queues per workload; per-tenant API Gateway usage plans.
- Kubernetes: separate Deployments/node pools, ResourceQuotas per namespace, PriorityClasses.
- Separate DB connection pools (RDS Proxy per app), separate accounts/subscriptions for blast radius.

**Trade-offs and common mistakes**
- Some capacity sits idle in one pool while another is full — less efficient, more predictable.
- Pool sizes must be tuned (Little's law, Day 8).
- Mistake: bulkheads on threads but a single shared DB connection pool underneath.

**Interview Q&A**
- *Q: How do you stop a noisy tenant from hurting others?* A: Per-tenant quotas and rate limits, separate queues or partitions, and for big tenants separate cells or resources — bulkheads at the tenant level.
- *Q: Bulkhead vs circuit breaker?* A: A bulkhead limits **how much** of your resources a failure can use; a breaker **stops calling** a failing dependency. They work well together.

---

## 5. DSA — Exam day — one warm-up only (optional)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (exam day — optional).** **Merge from the back.** When the output is stored in one of the inputs (nums1 has empty space at the end), fill from the end with the larger of the two last values. You never overwrite a value you still need.

**Practice**

**1. [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/)**
<details><summary>Solution</summary>

```python
def merge(nums1, m, nums2, n):
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[w] = nums1[i]; i -= 1
        else:
            nums1[w] = nums2[j]; j -= 1
        w -= 1
```
O(m + n) time, O(1) space.
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Circuit breaker; Bulkhead (explain each aloud in 1 minute)
- [ ] DSA (Exam day — one warm-up only (optional)): Merge Sorted Array
<!-- extras-tasks:end -->
- [ ] Take the AI-300 exam
- [ ] Note surprising exam topics in `weak-answers.md`
- [ ] Read the safety notes (light)
- [ ] P3: README with architecture, CI/CD, rollout, monitoring and cost
- [ ] P3: 2-minute demo video linked in the README
- [ ] Rest in the evening

## Resources

- OWASP Top 10 for LLM applications: https://genai.owasp.org/llm-top-10/
- Azure AI Content Safety: https://learn.microsoft.com/azure/ai-services/content-safety/
