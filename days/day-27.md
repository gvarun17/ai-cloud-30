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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Distributed tracing and correlation IDs

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d27-1-distributed-tracing-and-correlation-ids.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d27-1-distributed-tracing-and-correlation-ids.html)

**The problem.** A checkout request passes through a gateway, 6 services, a queue and 2 databases. It takes 3 s. Each service's logs look normal. Which hop is slow? Without a way to follow one request across services, debugging is guesswork.

**How it works**
1. The first service (or the gateway) creates a **trace ID** for the request.
2. Each unit of work is a **span**: name, start time, duration, status, attributes (HTTP route, DB statement type), and its **parent span ID**.
3. The trace context is **propagated** in headers on every call — the W3C `traceparent` header (`00-<trace-id>-<span-id>-01`) — and in message attributes for queues.
4. Each service exports its spans (OpenTelemetry → a collector → a tracing backend). The backend assembles them into a tree/waterfall.
5. Add the **trace ID to every log line** (structured logging), so that you can jump from a slow span to the exact logs, and from an error log to its trace.
6. **Sampling** controls cost (Day 7): keep all errors and slow traces.

**Worked example.** p99 checkout latency rose from 400 ms to 3 s after a deploy.
- Open one slow trace: gateway 3,010 ms → orders 2,980 ms → payments 2,900 ms → `SELECT … FROM payment_methods` span 2,850 ms.
- Search logs for that trace ID: the query lost its index after a migration (`Seq Scan` on 40M rows).
- Fix: recreate the index. Time to find: 5 minutes instead of hours.

**On AWS / Azure**
- AWS X-Ray / CloudWatch Application Signals with ADOT (OpenTelemetry), trace IDs through API Gateway, Lambda, SQS (message attributes) and Step Functions.
- Azure Application Insights (OpenTelemetry), correlated with Log Analytics.

**Trade-offs and common mistakes**
- Instrumentation overhead and storage cost — sample wisely.
- Mistake: a service that does not forward the header breaks the trace into pieces. Use auto-instrumentation and check propagation across queues.
- Mistake: logs without the trace ID — you cannot join logs and traces.

**Interview Q&A**
- *Q: How do you debug latency in microservices?* A: Distributed tracing: find slow traces for the endpoint, look at the critical path in the waterfall, then use the trace ID to read the logs of the slow span.
- *Q: How is the trace context passed through a queue?* A: As message attributes/headers when publishing; the consumer extracts them and starts a span linked to the producer's span.

### 4.2 Chaos engineering

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d27-2-chaos-engineering.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d27-2-chaos-engineering.html)

**The problem.** Your design says "survives an AZ failure", but nobody has tested it. Real outages reveal hidden dependencies (a single NAT gateway, a hard-coded endpoint, retries that are too aggressive). Chaos engineering finds these weaknesses on purpose, at a time you choose.

**How it works**
1. **Steady state:** pick a measurable signal of "working normally" (for example checkout success rate ≥ 99.5%, p95 < 500 ms).
2. **Hypothesis:** "If one AZ loses all its EC2 instances, the steady state holds."
3. **Plan the blast radius:** start in staging, then a small part of production; set **stop conditions** (a CloudWatch alarm that aborts the experiment automatically).
4. **Inject the fault:** terminate instances, add network latency or packet loss, throttle an API, fill a disk, kill pods, fail a dependency.
5. **Observe:** dashboards, traces, alerts. Did the system and the team behave as expected?
6. **Learn and fix**, then run the experiment again; automate regular runs (game days).

**Worked example.** Hypothesis: losing AZ-b keeps the error rate under 1%.
- AWS FIS stops all instances in AZ-b in staging; stop condition: error rate > 5% for 1 minute.
- Result: errors reach 0.4% for 30 s (good), but the app's DB connection pool took 90 s to drop dead connections, and one service had all its replicas in AZ-b (a topology spread constraint was missing).
- Fixes: a shorter TCP keepalive and pool validation; Kubernetes `topologySpreadConstraints`. A re-run shows 0.1% errors for 10 s.

**On AWS / Azure**
- AWS Fault Injection Service (EC2, ECS, EKS, RDS failover, network disruption, AZ power-interruption scenarios), Resilience Hub; Chaos Mesh / Litmus on Kubernetes.
- Azure Chaos Studio.

**Trade-offs and common mistakes**
- Risk of real impact — use stop conditions, start small, communicate with the business.
- Mistake: chaos without good observability — you learn nothing.
- Mistake: running experiments once. Systems change; repeat regularly.

**Interview Q&A**
- *Q: How do you know your system is resilient?* A: Define SLO-based steady states and run controlled fault-injection experiments (AZ loss, dependency failure, latency) with stop conditions, then fix what they reveal.
- *Q: What is the first chaos experiment you would run?* A: Kill one instance/pod of each service in staging, then a single dependency's latency, then a full AZ — increasing the blast radius step by step.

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
