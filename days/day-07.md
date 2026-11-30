# Day 07 — Sun 6 Dec — Observability, FinOps, mock 1 · AIF-C01 practice set · P1 README v0

> Week 1: Cloud core + platform · AIF-C01 exam in 4 days · Sunday: evening off

## Time blocks

| Time | Block |
| --- | --- |
| 08:00–10:30 | Certification: AIF-C01 official practice question set + review |
| 11:00–13:00 | Interview prep: observability, FinOps, mock 1 |
| 14:00–16:00 | Project: P1 README v0 |
| Evening | Off (rest) |

---

## 1. Interview prep — observability, FinOps and mock 1

### What to know

**The three signals**
- **Metrics:** numbers over time. Cheap to store. Good for alerts and dashboards.
- **Logs:** events with detail. Use structured JSON logs with a request ID.
- **Traces:** the path of one request across services (spans). Find where the time goes. OpenTelemetry is the standard; X-Ray, Datadog APM, Jaeger and Tempo are backends.

**Golden signals and methods**
- Four golden signals (Google SRE): latency, traffic, errors, saturation.
- RED (for services): rate, errors, duration.
- USE (for resources): utilization, saturation, errors.

**SLI, SLO and error budget**
- **SLI:** what you measure, for example "the % of requests that succeed in under 300 ms."
- **SLO:** the target, for example "99.9% over 30 days."
- **Error budget:** 100% − SLO. 99.9% over 30 days = about 43 minutes. While the budget remains, ship features. When it is spent, focus on reliability.
- **SLA:** a contract with customers, usually looser than the SLO.

**Alerts that do not cause fatigue**
- Page only on symptoms that hurt users (SLO burn rate), not on causes (CPU at 80%).
- Use multi-window burn-rate alerts (for example, fast burn over 1 hour and slow burn over 6 hours).
- Every page must be actionable and have a runbook link.
- Send non-urgent issues to tickets, not pages.

**FinOps levers**

| Lever | Example |
| --- | --- |
| Rightsizing | Compute Optimizer suggests smaller instances |
| Commitments | Savings Plans (compute), Reserved Instances (RDS) |
| Spot | Stateless workers, CI runners, batch |
| Storage tiers | S3 lifecycle to IA/Glacier, gp2 → gp3 |
| Schedules | Stop dev environments at night and weekends |
| Architecture | VPC endpoints instead of NAT for S3; Graviton instances; caching |
| Visibility | Cost allocation tags, Cost Explorer, budgets, anomaly detection |
| GenAI-specific | Smaller models, shorter prompts, caching, batch inference |

- Practice: show cost per unit (cost per 1,000 requests, cost per customer), not only the total bill.

### Mock 1 (60 minutes, timed)

Answer each question aloud in 2–3 minutes. Record yourself. Mark the weak ones in `weak-answers.md`.

1. Explain IAM policy evaluation.
2. Design a VPC for a 3-tier app across 2 AZs.
3. SG vs NACL.
4. ALB vs NLB.
5. RDS Multi-AZ vs read replicas.
6. What happens when you type a URL?
7. A private instance cannot reach the internet. Debug it.
8. Terraform state and locking.
9. How do you handle drift?
10. Make a Docker image small and safe.
11. kubectl apply: what happens inside the cluster?
12. CrashLoopBackOff: your steps.
13. Liveness vs readiness.
14. Pod permissions on EKS.
15. A CI/CD pipeline from commit to production.
16. Blue/green vs canary.
17. A leaked AWS key: first 15 minutes.
18. Metrics, logs and traces.
19. Define SLI, SLO and error budget with an example.
20. Cut the AWS bill by 30%: where do you look first?

---

## 2. Certification — AIF-C01 official practice question set

### Steps

1. Open AWS Skill Builder → "AWS Certified AI Practitioner Official Practice Question Set" (free).
2. Do it in exam mode, with no notes.
3. For each wrong answer, write in `weak-answers.md`: the domain, the right answer, and why your answer was wrong.
4. Count your wrong answers by domain. The domain with the most errors is your focus on Days 8–10.

### Review: services that are easy to confuse

| Pair | Difference |
| --- | --- |
| Comprehend vs Textract | Comprehend understands text (sentiment, entities). Textract extracts text from documents. |
| Kendra vs Bedrock Knowledge Bases | Kendra is an enterprise search service. Knowledge Bases is managed RAG for an FM. |
| Clarify vs Model Monitor | Clarify finds bias and explains predictions. Model Monitor watches drift in production. |
| A2I vs Ground Truth | A2I: human review of predictions. Ground Truth: human labeling of training data. |
| Fine-tuning vs continued pre-training | Fine-tuning uses labeled examples. Continued pre-training uses unlabeled domain data. |
| Guardrails vs IAM | Guardrails control model content. IAM controls who can call the model. |
| Q Business vs Q Developer | Business: assistant over company data. Developer: coding assistant. |

---

## 3. Project — P1 README v0

### Lab steps

Write `README.md` in the P1 repo with these sections:

1. **What it is:** one paragraph.
2. **Architecture:** a list of components (VPC, ALB, ECS Fargate, ECR, RDS + pgvector, CloudWatch, GitHub Actions with OIDC). Add a diagram image later if you want.
3. **How to deploy:** bootstrap, dev env, first image push.
4. **CI/CD:** stages and the security scans.
5. **Observability:** the dashboard and the alarms.
6. **Cost:** the monthly estimate and what is off by default (NAT).
7. **Roadmap:** Bedrock, ingestion, RAG endpoint, evals, guardrails.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Telemetry pipeline

- **What:** Apps emit metrics, logs and traces (OpenTelemetry) to collectors, which filter, sample and route them to backends.
- **When / trade-off:** A collector layer lets you change vendors and control cost (sampling, dropping debug logs).
- **Say it in an interview:** "Collect everything at the edge, then sample and route centrally to control cost."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-1-telemetry-pipeline.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-1-telemetry-pipeline.html)

### 4.2 Backpressure

- **What:** A slow consumer signals the producer to slow down (bounded queues, 429 responses, TCP flow control) instead of being overwhelmed.
- **When / trade-off:** Protects the system under load. Without it, queues grow without limit and latency explodes.
- **Say it in an interview:** "Bounded queues plus 429s keep a slow dependency from taking down the caller."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-2-backpressure.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-2-backpressure.html)

---

## 5. DSA — Monotonic stack + weekly review

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d07-monotonic-stack-weekly-review.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d07-monotonic-stack-weekly-review.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- A monotonic stack keeps items in increasing or decreasing order; pop while the new item breaks the order.
- It answers "next greater / next smaller element" in O(n).
- Review: solve again 2 problems from this week that you found hard, without looking.

**Practice**

| Problem | Level |
| --- | --- |
| [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) | Medium |
| Redo: your 2 hardest problems from Days 1–6 | Review |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Telemetry pipeline; Backpressure (explain each aloud in 1 minute)
- [ ] DSA (Monotonic stack + weekly review): Daily Temperatures, Redo: your 2 hardest problems from Days 1–6
<!-- extras-tasks:end -->
- [ ] Study the three signals, golden signals, SLI/SLO/error budget, burn-rate alerts
- [ ] Study the FinOps levers table
- [ ] Mock 1: 20 questions in 60 minutes, recorded
- [ ] Add mock 1 weak answers to `weak-answers.md`
- [ ] AIF-C01: official practice question set in exam mode
- [ ] Log every wrong answer by domain
- [ ] Review the table of easy-to-confuse services
- [ ] P1: README v0 with architecture, deploy, CI/CD, observability, cost, roadmap
- [ ] Rest in the evening

## Resources

- AWS Skill Builder: https://skillbuilder.aws/
- Google SRE book — SLOs: https://sre.google/sre-book/service-level-objectives/
- AWS Cost Optimization pillar: https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html
