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

<!-- deep:interview:start -->
### Deep dive: how to answer troubleshooting questions like a senior engineer

Interviewers care less about the final cause than about **how you search**. Use the same structure every time, and talk while you think.

**1. Clarify and scope (1 minute).** What exactly fails (errors, latency, partial)? For whom (all users, one region, one tenant)? Since when? What changed (deploy, config, traffic, dependency, certificate expiry)?

**2. Mitigate first.** If users are hurting: roll back the recent change, fail over, scale out, or disable a feature flag — **then** find the root cause. Saying this shows production experience.

**3. Follow the request path with evidence.** Metrics (where did the error/latency start?), traces (which hop?), logs (why?). Check the layers in order: DNS → CDN → load balancer → service → dependencies → data store → infrastructure (nodes, disks, network).

**4. Hypothesis → test → narrow.** "If it's the DB, I'd expect high query latency and connection waits — let me check." Rule things out quickly.

**5. Fix, verify, prevent.** Confirm with metrics that the symptom is gone. Then a blameless postmortem: timeline, root cause, contributing factors, and action items (alerts, tests, guardrails) so it cannot happen the same way again.

**Worked example (ALB 504s after a deploy).** Scope: all users, checkout only, since the 14:05 deploy. Mitigate: roll back → 504s stop (confirms the deploy). Root cause: the new version calls a pricing API synchronously with a 60 s timeout; the pricing API is slow; requests exceed the ALB's idle timeout. Fix: 2 s timeout + circuit breaker + cached prices; add a latency SLO alert and a load test for checkout in CI.
<!-- deep:interview:end -->

### Questions to answer aloud

Pick 5 scenarios at random and answer each with the fixed method, recorded.

---

## 2. Certification — AIP-C01 practice exam 2

<!-- deep:cert:start -->
### Deep dive: practice exam 2 — turn the score into a final plan

1. Take the exam under **real conditions** (time, no notes, no pauses).
2. **Score ≥ 80%:** you are ready. Days 28–29: light review of your revision sheet and flash cards only.
3. **70–80%:** review every wrong answer tonight; tomorrow, 2 hours on the single weakest domain.
4. **< 70%:** consider moving the exam (rescheduling is allowed up to 24 hours before). The decision is fine either way — the certification is worth more passed in January than failed in December.
5. Update the requirement → feature map with every new pattern you saw. Read it once more before sleeping.
<!-- deep:cert:end -->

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

**The idea.** Cloud, DevOps and platform interviews often replace puzzles with **practical coding**: parse a log, limit a rate, retry a call, call an API and handle errors. They grade: clean structure (small functions), correct handling of bad input, the use of the standard library, a small test, and how you talk about edge cases, performance and production concerns (memory for big files, time zones, concurrency).

**How to approach any practical task (say it out loud)**
1. Restate the input/output and ask about edge cases (empty file, malformed lines, huge input).
2. Write the simplest correct version with clear function names.
3. Stream large inputs line by line; do not load a 10 GB file into memory.
4. Add error handling and one or two tests.
5. Discuss what you would add in production: logging, metrics, config, concurrency, tests.

**Practice**

**1. Parse an access log: top 5 status codes and top 5 slowest paths.** Input lines like `2026-12-26T10:01:02Z GET /api/orders 200 123ms`.
<details><summary>Solution</summary>

```python
import sys, heapq
from collections import Counter

def parse(line):
    try:
        ts, method, path, status, dur = line.split()
        return path, int(status), int(dur.rstrip("ms"))
    except ValueError:
        return None                          # skip malformed lines

def analyze(lines, k=5):
    codes, slow = Counter(), []              # slow: min-heap of (duration, path), size k
    bad = 0
    for line in lines:
        rec = parse(line)
        if not rec:
            bad += 1; continue
        path, status, dur = rec
        codes[status] += 1
        heapq.heappush(slow, (dur, path))
        if len(slow) > k:
            heapq.heappop(slow)
    return codes.most_common(k), sorted(slow, reverse=True), bad

if __name__ == "__main__":
    with open(sys.argv[1]) as f:              # streams line by line
        print(analyze(f))
```
O(n log k) time, O(k + distinct codes) memory. Test with an empty file and a malformed line.
</details>

**2. Token-bucket rate limiter class with `allow(key)`** — capacity per key, refill rate per second.
<details><summary>Solution</summary>

```python
import time, threading

class RateLimiter:
    def __init__(self, capacity, rate, clock=time.monotonic):
        self.cap, self.rate, self.clock = capacity, rate, clock
        self.buckets = {}                     # key -> (tokens, last_time)
        self.lock = threading.Lock()

    def allow(self, key):
        now = self.clock()
        with self.lock:
            tokens, last = self.buckets.get(key, (self.cap, now))
            tokens = min(self.cap, tokens + (now - last) * self.rate)
            ok = tokens >= 1
            self.buckets[key] = (tokens - 1 if ok else tokens, now)
            return ok
```
O(1) per call. Mention: inject the clock for tests; old keys need expiry; for many servers, keep buckets in Redis with an atomic Lua script.
</details>

**3. A `retry` decorator with exponential backoff, jitter and max attempts.**
<details><summary>Solution</summary>

```python
import random, time, functools

def retry(attempts=4, base=0.1, cap=5.0, retry_on=(TimeoutError, ConnectionError)):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except retry_on:
                    if attempt == attempts - 1:
                        raise
                    time.sleep(random.uniform(0, min(cap, base * 2 ** attempt)))  # full jitter
        return wrapper
    return deco

@retry(attempts=3)
def call_api():
    ...
```
Mention: retry only idempotent calls and transient errors; log each attempt; respect `Retry-After`; a total deadline.
</details>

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
