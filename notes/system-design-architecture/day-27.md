# Day 27 — Distributed tracing and correlation IDs · Chaos engineering

> [← Day 26](day-26.md) · [Day 27 plan](../daily-plan/day-27.md) · [Day 28 →](day-28.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Distributed tracing and correlation IDs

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

## 2. Chaos engineering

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
