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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Circuit breaker

- **What:** After many failures to a dependency, stop calling it for a while (open), then test with a few calls (half-open), then resume (closed).
- **When / trade-off:** Fails fast and gives the dependency time to recover. Needs a fallback response.
- **Say it in an interview:** "A circuit breaker plus a cached fallback keeps the page up when recommendations are down."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d18-1-circuit-breaker.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d18-1-circuit-breaker.html)

### 4.2 Bulkhead

- **What:** Isolate resources (thread pools, connection pools, queues, cells) per dependency or tenant, so that one failure cannot use up everything.
- **When / trade-off:** Limits the blast radius. Some capacity sits idle.
- **Say it in an interview:** "A slow payment provider can only exhaust its own pool, not the whole service."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d18-2-bulkhead.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d18-2-bulkhead.html)

---

## 5. DSA — Exam day — one warm-up only (optional)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Keep it light today.

**Practice**

| Problem | Level |
| --- | --- |
| [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | Easy |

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
