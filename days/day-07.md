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

<!-- deep:interview:start -->
### Deep dive: turning SLOs into alerts, and finding 30% in cloud savings

**SLOs in practice.** Start from the user: "checkout succeeds quickly". SLI = good requests / all requests, where good = HTTP status < 500 and latency < 300 ms. SLO = 99.9% over 30 days. Error budget = 0.1% = about 43 minutes of full outage, or many more minutes of partial failure. Decisions follow from the budget: if half is used in the first week, slow down risky releases.

**Burn-rate alerts.** Alerting on "CPU > 80%" pages people for things users do not feel. Alert on how fast the error budget burns instead. A burn rate of 1 uses the budget exactly in 30 days. A **fast-burn** alert (burn rate ~14 over 1 hour, confirmed over 5 minutes) catches outages — it would use 2% of the budget per hour. A **slow-burn** alert (burn rate ~6 over 6 hours) catches smaller ongoing problems. Both are symptom-based and actionable, with a runbook link. Non-urgent signals become tickets.

**Using the three signals together.** The burn-rate alert fires (metrics). You open a slow **trace** for checkout and see 2 s spent in the payments call. You jump to the **logs** for that trace ID and see "connection pool exhausted". Metrics told you *that*, traces told you *where*, logs told you *why*.

**Finding 30% savings — a method, not a guess.**
1. **Visibility:** Cost Explorer by service, then by tag (team/service). Without tags, you cannot assign cost.
2. **Biggest items first.** Typical findings: idle or oversized instances (Compute Optimizer), dev environments running nights and weekends, NAT gateway data processing (fix with VPC endpoints for S3/ECR/DynamoDB), cross-AZ chatter, gp2 volumes (→ gp3, ~20% cheaper), unattached EBS volumes and old snapshots, CloudWatch Logs with infinite retention, no Savings Plans for the steady base.
3. **Commitments last:** buy Savings Plans after rightsizing, or you commit to waste.
4. **Unit cost:** show cost per 1,000 orders before and after, so the savings are real and not just less traffic.

**Worked example.** A ₹10 lakh/month bill: dev schedules (−8%), rightsizing (−9%), NAT → endpoints (−5%), gp3 + snapshot cleanup (−3%), log retention (−3%), Savings Plans on the remaining base (−10% of what is left) → about 33% total, with no user impact.
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: how to review a practice exam so that your score really goes up

Taking practice exams helps only if the review is deep. Use this method today.

**1. Review every question, not only the wrong ones.** For a right answer you guessed, write it down as if it were wrong. For each question, explain in one sentence why the right option is right **and** why each wrong option is wrong. Wrong options are often real services used for a different job — learning them teaches you a second question for free.

**2. Classify each mistake.** *Knowledge gap* (you did not know what Clarify does) → study that topic. *Misread* (you missed "LEAST operational overhead") → slow down and underline requirement words. *Confusion between two services* → add the pair to your comparison table. *Overthinking* (you picked a complex custom solution when a managed service was enough) → remember AWS exams favour managed services when the question says "least effort".

**3. Count by domain.** Compare your errors with the domain weights: an error rate of 40% in Domain 3 (28% of the exam) costs far more than 40% in Domain 5 (14%). Spend Days 8–10 in that order.

**4. Learn the question patterns.** Requirement words decide the answer:
- "least operational overhead / no ML expertise" → managed AI service or Bedrock;
- "custom model / full control" → SageMaker;
- "company data / up to date / cite sources" → RAG / Knowledge Bases;
- "consistent output" → lower temperature;
- "harmful content / PII in responses" → Guardrails;
- "explain predictions / detect bias" → Clarify;
- "human review" → A2I;
- "audit / compliance reports" → CloudTrail / Artifact / Audit Manager.

**5. Re-test.** On Day 9, take a new set. Your target is 80%+. If one domain stays weak, read the official exam guide's task statements for it and do 20 targeted questions.
<!-- deep:cert:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Telemetry pipeline

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-1-telemetry-pipeline.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-1-telemetry-pipeline.html)

**The problem.** Every service sends metrics, logs and traces straight to a vendor with its own agent. Changing vendors means changing every service, costs grow without control, and debug logs flood the bill.

**How it works**
1. **Instrument once** with OpenTelemetry (OTel) SDKs: the app emits metrics, logs and traces in a standard format (OTLP).
2. Send to an **OTel Collector**: as an agent (a DaemonSet or sidecar) near the app and/or as a central gateway.
3. The collector runs a **pipeline**: receivers → processors → exporters.
   - Processors: **batch**, add resource attributes (service, env, cluster), **filter** (drop health-check logs), redact PII, and **sample** traces (keep 100% of errors and slow traces, 5–10% of normal ones = tail sampling).
4. **Exporters** send each signal to its backend: metrics to Prometheus/CloudWatch, logs to OpenSearch/Loki/CloudWatch Logs, traces to X-Ray/Tempo/Jaeger/Datadog.

**Worked example.** 200 services, 50,000 requests/s, each producing one trace with 20 spans.
- 100% of traces = 1M spans/s — very expensive to store.
- Tail sampling: keep all error traces (1%) and all traces over 1 s (2%), plus 5% of the rest ≈ 8% of traces → about 12× cheaper, and you still have every trace that matters for debugging.

**On AWS / Azure**
- AWS Distro for OpenTelemetry (ADOT) collector on EKS/ECS; CloudWatch, X-Ray, Amazon Managed Prometheus/Grafana.
- Azure Monitor OpenTelemetry Distro → Application Insights / Log Analytics.

**Trade-offs and common mistakes**
- A central collector is a critical component: run it highly available and watch its queue.
- Head sampling (decide at the start) is cheap but drops errors; tail sampling needs the whole trace in one collector (route by trace ID).
- Mistake: high-cardinality metric labels (user ID, request ID) → a metrics cost explosion. Put those in logs/traces, not metric labels.

**Interview Q&A**
- *Q: Our observability bill doubled. What do you do?* A: Find the biggest sources by service and signal; drop or downsample debug logs; reduce metric cardinality; use tail sampling for traces; set retention per tier.
- *Q: Why OpenTelemetry?* A: One vendor-neutral standard for all three signals; you can change or mix backends in the collector without touching app code.

### 4.2 Backpressure

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-2-backpressure.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-2-backpressure.html)

**The problem.** A producer sends 1,000 messages/s, and the consumer can handle only 600/s because a dependency is slow. Without control, the queue or memory grows until something crashes, latency climbs for everyone, and recovery takes hours.

**How it works**
1. **Bound everything:** queues, thread pools and buffers have a maximum size.
2. When a bound is reached, **push back** instead of accepting more:
   - Return **429 / 503 with Retry-After** to callers.
   - **Block** the producer (bounded channels), so it slows down.
   - **Shed load:** drop low-priority work (Day 19).
3. Callers react: slow down, retry later with backoff, or degrade.
4. TCP does this at the network level (flow control windows); reactive streams and gRPC flow control do it in apps.

**Worked example.** A worker pool has 50 slots and a queue of 500.
- The DB slows: each job now takes 1 s, so throughput is 50/s while 200/s arrive.
- Unbounded: after 10 minutes, 90,000 jobs are waiting; a new job waits 30 minutes; memory runs out and the worker crashes.
- Bounded: the queue fills in about 3 s; new submissions get 429; the API tells clients to retry in 30 s; latency for accepted jobs stays about 10 s; nothing crashes; when the DB recovers, the system drains.

**On AWS / Azure**
- SQS absorbs spikes (the queue is the buffer); scale consumers on queue depth (`ApproximateNumberOfMessagesVisible` / age of oldest message).
- API Gateway throttling, ALB + app 429s, Lambda reserved concurrency (a hard cap).
- Kinesis/Kafka: consumers read at their own pace; monitor consumer lag.

**Trade-offs and common mistakes**
- Rejecting work feels bad but protects everyone else; unbounded queues just delay the failure.
- Mistake: retries without backoff turn back-pressure into a retry storm (Day 9).
- Mistake: a large queue hides problems — alert on queue age, not only on queue length.

**Interview Q&A**
- *Q: What happens when a consumer is slower than the producer?* A: The queue grows. I bound it, alert on lag/age, autoscale consumers if the dependency can take more, and otherwise push back with 429s so that the system stays stable.
- *Q: Where do you see backpressure in Kubernetes?* A: Readiness probes removing overloaded pods, resource limits, and the kube-apiserver's API priority and fairness, which rejects or queues requests by priority level.

---

## 5. DSA — Monotonic stack + weekly review

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d07-monotonic-stack-weekly-review.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d07-monotonic-stack-weekly-review.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **monotonic stack** keeps its items in increasing or decreasing order. When a new item breaks the order, you **pop** items until the order is restored — and each popped item has just found its answer: "the next greater (or smaller) element is the new item". Each index is pushed once and popped once → O(n), instead of O(n²) for "look right until you find a bigger one".

**Spot it when**
- "Next greater / next smaller element", "how many days until warmer".
- "Largest rectangle in a histogram", "stock span", "remove k digits".

**Walkthrough (Daily Temperatures, t = [73,74,75,71,69,72,76,73]).** Stack holds indexes with **decreasing** temperatures.
- i0 73 → push [0]. i1 74 > 73 → pop 0, ans[0]=1; push [1]. i2 75 → pop 1, ans[1]=1; push [2].
- i3 71 → push [2,3]. i4 69 → push [2,3,4]. i5 72 → pop 4 (ans 1), pop 3 (ans 2); 75 > 72 stop; push [2,5].
- i6 76 → pop 5 (ans 1), pop 2 (ans 4); push [6]. i7 73 → push [6,7]. Left on the stack → 0.
- Answer [1,1,4,2,1,1,0,0].

**Template — next greater element**
```python
ans = [DEFAULT] * n
stack = []                       # indexes; values decreasing
for i, x in enumerate(a):
    while stack and a[stack[-1]] < x:
        j = stack.pop()
        ans[j] = RESULT(i, j)    # x is j's next greater
    stack.append(i)
```

**Complexity.** O(n) time (each index pushed and popped once), O(n) space.

**Common mistakes**
- Storing values instead of indexes when you need distances.
- `<` vs `<=`: decide whether equal values count as "greater".
- Forgetting the items left on the stack (they have no answer → default).

**Weekly review.** Pick the 2 problems from Days 1–6 that took you longest. Solve them again **without looking**, in under 20 minutes each, and say the complexity aloud.

**Practice**

**1. [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/)** — *Hint:* the template, with `RESULT = i − j`.
<details><summary>Solution</summary>

```python
def dailyTemperatures(t):
    ans, st = [0] * len(t), []
    for i, x in enumerate(t):
        while st and t[st[-1]] < x:
            j = st.pop()
            ans[j] = i - j
        st.append(i)
    return ans
```
O(n) time, O(n) space.
</details>

**2. Redo: your 2 hardest problems from Days 1–6** — timed, no notes. Add anything you forgot to `weak-answers.md`.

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
