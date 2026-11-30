# Day 27 — Sat 26 Dec — Troubleshooting scenarios · AIP-C01 practice exam 2 · Resume bullets

> Week 4: Interview mode · AIP-C01 exam in 3 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIP-C01 practice exam 2 + review |
| 10:00–12:30 | Interview prep: troubleshooting scenarios |
| 13:30–16:00 | Project: resume bullets with real numbers |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## 1. Interview prep — troubleshooting scenarios

### A fixed debug method (say it at the start of every answer)

1. **Scope:** who is affected, since when, what changed (deploys, config, traffic, dependencies)?
2. **Stop the bleeding:** roll back, fail over, scale out, or turn off a feature flag — before the full root cause.
3. **Follow the request path:** DNS → CDN → load balancer → app → dependencies → database. Check each layer's metrics and logs.
4. **Form a hypothesis, test it, repeat.**
5. **Fix, verify with metrics, and write a blameless postmortem** with action items.

### Practice: 10 scenarios (time each answer; aim for 3–4 minutes)

| # | Scenario | Key checks |
| --- | --- | --- |
| 1 | Pod in CrashLoopBackOff after a deploy | `logs --previous`, `describe` (exit code, OOMKilled), config/secret changes, probes; roll back |
| 2 | ALB returns 502 | Target health, app listening on the right port, app crashes, keep-alive timeout mismatch, security groups |
| 3 | ALB returns 504 | App slower than the idle timeout, slow DB queries, a dependency hanging, thread pool exhaustion |
| 4 | p95 latency doubled, no errors | Recent deploy, DB slow queries/locks, cache hit rate, GC pauses, noisy neighbor, CPU throttling, a dependency |
| 5 | AWS bill up 40% this month | Cost Explorer by service/tag; NAT data processing, cross-AZ traffic, logs volume, forgotten resources, missing Savings Plans |
| 6 | RAG bot hallucinates more after a docs migration | Ingestion and parsing errors, sync status, chunk counts, retrieval results for failing questions, embedding model change |
| 7 | Bedrock calls fail with ThrottlingException at peak | Quotas, retries with jitter, cross-region inference, provisioned throughput, caching |
| 8 | Terraform apply wants to destroy and recreate a database | A forced-replacement attribute changed; `count` index shift; use `moved`, `ignore_changes`, `prevent_destroy` |
| 9 | Disk full on a node | `df -h`, `du`, container logs, image cache (`crictl rmi --prune`), log rotation; inodes |
| 10 | Intermittent DNS failures in Kubernetes | CoreDNS load and replicas, `ndots` setting, conntrack table, node-local DNS cache |

### Questions to answer aloud

Pick 5 scenarios at random and answer each with the fixed method, recorded.

---

## 2. Certification — AIP-C01 practice exam 2

### Steps

1. A different full practice exam. **Target: 80% or more.**
2. Review every question. Update the requirement → feature map from Day 22.
3. If you are still below 70%: consider moving the exam (you can reschedule up to 24 hours before).

---

## 3. Project — resume bullets with real numbers

### Steps

1. For each project, write 2 bullets in the form **"Did X using Y, which gave Z."**
   - P1: "Built a production RAG platform on AWS (Terraform, ECS Fargate, Bedrock, pgvector) with evals and guardrails in CI; hybrid search with reranking raised hit rate@5 from __ to __ at $__ per 1,000 questions."
   - P2: "Built an SRE copilot (LangGraph, MCP, EKS) that found the root cause in __ of 8 failure scenarios with read-only access; average __ steps and $__ per investigation."
   - P3: "Built an Azure ML MLOps pipeline (Bicep, MLflow, GitHub Actions OIDC) with quality-gated model registration, blue/green rollout and drift monitoring."
2. Rewrite your Capital One bullets in the same form with numbers (deploy frequency, cost saved, incidents reduced, time saved).
3. Ask someone to read the resume for 30 seconds and tell you what they remember.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Distributed tracing and correlation IDs

- **What:** A trace ID passes through every service call (W3C traceparent header). Logs include the trace ID so that you can join logs and traces.
- **When / trade-off:** Finds where time and errors come from across services. Needs sampling to control cost.
- **Say it in an interview:** "The first thing I check in an incident is one slow trace end to end."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d27-1-distributed-tracing-and-correlation-ids.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d27-1-distributed-tracing-and-correlation-ids.html)

### 4.2 Chaos engineering

- **What:** Inject failures on purpose (kill instances, add latency, break an AZ) in a controlled way to test resilience (AWS FIS, Chaos Mesh).
- **When / trade-off:** Finds weak points before real incidents. Start small, in staging, with a stop condition.
- **Say it in an interview:** "Every game day has a hypothesis, a blast-radius limit and an abort switch."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d27-2-chaos-engineering.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d27-2-chaos-engineering.html)

---

## 5. DSA — Practical coding for DevOps/platform rounds

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d27-practical-coding-for-devops-platform-rounds.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d27-practical-coding-for-devops-platform-rounds.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Interviewers for cloud roles often ask real-world tasks instead of puzzles.
- Write clean functions, handle bad input, add a small test, and talk about edge cases.

**Practice**

| Problem | Level |
| --- | --- |
| Parse an access log and print the top 5 status codes and top 5 slowest paths | Practical |
| Write a token-bucket rate limiter class with `allow(key)` | Practical |
| Write a `retry` decorator with exponential backoff, jitter and a max attempt count | Practical |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Distributed tracing and correlation IDs; Chaos engineering (explain each aloud in 1 minute)
- [ ] DSA (Practical coding for DevOps/platform rounds): Parse an access log and print the top 5 status codes and top 5 slowest paths, Write a token-bucket rate limiter class with `allow(key)`, Write a `retry` decorator with exponential backoff, jitter and a max attempt count
<!-- extras-tasks:end -->
- [ ] Learn the 5-step debug method
- [ ] Answer 10 troubleshooting scenarios, timed
- [ ] Record 5 random scenarios with the fixed method
- [ ] AIP-C01 practice exam 2, score ≥ 80%
- [ ] Update the requirement → feature map
- [ ] Resume: 2 bullets per project with real numbers
- [ ] Resume: rewrite Capital One bullets with numbers

## Resources

- ALB troubleshooting: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html
- Google SRE — postmortem culture: https://sre.google/sre-book/postmortem-culture/
