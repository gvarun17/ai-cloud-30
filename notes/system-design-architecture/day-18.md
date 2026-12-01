# Day 18 — Circuit breaker · Bulkhead

> [← Day 17](day-17.md) · [Day 18 plan](../daily-plan/day-18.md) · [Day 19 →](day-19.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Circuit breaker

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

## 2. Bulkhead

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
