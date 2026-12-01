# Day 08 — Latency numbers to know · Throughput, latency and Little's law

> [← Day 07](day-07.md) · [Day 08 plan](../daily-plan/day-08.md) · [Day 09 →](day-09.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Latency numbers to know

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-1-latency-numbers-to-know.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-1-latency-numbers-to-know.html)

**The problem.** In a design interview you must judge quickly whether a design can meet a latency target. You need rough numbers for how long things take.

**The numbers (order of magnitude)**

| Operation | Time |
| --- | --- |
| CPU L1 cache read | ~1 ns |
| Main memory read | ~100 ns |
| Read 1 MB from memory | ~10–50 µs |
| SSD random read | ~100 µs |
| Network round trip, same AZ | ~0.2–0.5 ms |
| Round trip between AZs | ~1–2 ms |
| Redis GET (network included) | ~0.5–1 ms |
| Indexed DB query | ~1–10 ms |
| HDD seek | ~5–10 ms |
| Round trip Mumbai ↔ US East | ~180–250 ms |
| LLM time to first token | ~0.3–2 s |

**How to use them**
1. Write the request path as a list of steps.
2. Put a time on each step from the table.
3. Add them (sequential steps) or take the max (parallel steps).
4. Compare with the target (for example p95 < 200 ms) and find the biggest term.

**Worked example.** A product page: gateway (1 ms) → product service → 3 DB queries in sequence (3 × 5 ms) → a call to the pricing service in another region (200 ms) → render (10 ms) ≈ 226 ms. The cross-region call is 88% of the time. Fix: put a regional cache or a replica of the pricing data in the same region → about 30 ms.

**On AWS / Azure**
- Keep chatty services in the same region (and ideally the same AZ for hot paths); use cross-AZ for resilience, knowing it costs ~1 ms and data-transfer fees.
- Use CloudWatch/X-Ray (or Application Insights) traces to get the real numbers instead of guessing.

**Trade-offs and common mistakes**
- Mistake: N+1 queries — 100 sequential 5 ms queries is 500 ms. Batch them.
- Mistake: optimizing CPU code (ns) while the request makes 3 cross-region calls (ms).
- Averages hide tails: if one call has p99 = 1 s, a page that makes 10 such calls hits it often.

**Interview Q&A**
- *Q: Can we serve 50 ms p95 from a single region to users in India and the US?* A: No: the round trip to the far region alone is about 200 ms. You need a CDN/edge for static parts and regional deployments (or read replicas) for dynamic data.
- *Q: Why do microservices often get slower than the monolith?* A: Each in-memory call (~ns) becomes a network call (~ms) with serialization and retries; long synchronous chains add up.

## 2. Throughput, latency and Little's law

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-2-throughput-latency-and-little-s-law.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-2-throughput-latency-and-little-s-law.html)

**The problem.** How many servers, threads or DB connections do you need? Throughput (requests per second) and latency (time per request) are linked, and Little's law gives the link.

**How it works**
- **Little's law:** L = λ × W
  - L = average number of requests **in the system** (in flight)
  - λ = arrival rate (requests per second)
  - W = average time each request spends in the system (seconds)
- It holds for any stable system: a thread pool, a queue, a whole service.
- Use it to size **concurrency**: threads, connections, Lambda concurrency, pods.

**Worked example 1 — thread pool.** λ = 200 req/s, W = 0.5 s → L = 100 requests in flight. With 4 instances you need about 25 concurrent workers per instance, plus headroom (say 40).

**Worked example 2 — latency spike.** The DB slows and W becomes 2 s at the same λ. L = 400. The pools (4 × 40 = 160) are exhausted, new requests queue, W rises further → a spiral. This is why you need **timeouts** (cap W) and **backpressure** (cap λ).

**Worked example 3 — Lambda.** 1,000 req/s, 300 ms each → 300 concurrent executions. Check the account's concurrency limit and the DB's connection limit (use RDS Proxy).

**On AWS / Azure**
- Lambda concurrency = λ × duration; RDS max connections; ALB target capacity; Azure Functions scale limits.
- Watch: in-flight requests, pool usage, and queue wait time.

**Trade-offs and common mistakes**
- Higher throughput often means larger batches and more waiting (higher latency) — choose per use case.
- Mistake: sizing on average latency only; size on p95/p99 W for headroom.
- Mistake: more threads than the dependency can handle — you just move the queue to the DB.

**Interview Q&A**
- *Q: Our service handles 300 RPS at 100 ms. How many DB connections?* A: In-flight ≈ 300 × 0.1 = 30 (if every request holds a connection for the whole time). With headroom, 40–50 across all instances — and use a pooler so that instances share them.
- *Q: Why did latency explode when traffic rose only 20%?* A: Near full utilization, queueing time grows very fast (it approaches infinity as utilization → 100%). Keep utilization of critical resources around 60–70%.
