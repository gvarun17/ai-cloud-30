# Day 19 — Rate limiting algorithms · Load shedding and graceful degradation

> [← Day 18](day-18.md) · [Day 19 plan](../daily-plan/day-19.md) · [Day 20 →](day-20.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Rate limiting algorithms

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-1-rate-limiting-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-1-rate-limiting-algorithms.html)

**The problem.** One client sends 5,000 requests a second (a bug, a scraper, or an attack) and uses all your capacity. You need a per-client limit that allows normal bursts but blocks abuse.

**How it works — the main algorithms**
1. **Token bucket:** a bucket holds up to B tokens and refills at R tokens/second. Each request takes one token; with no token, reject (429). Allows bursts up to B, average rate R. **Most common.**
2. **Leaky bucket:** requests go into a queue that drains at a fixed rate. Smooth output; bursts wait or are dropped.
3. **Fixed window counter:** count requests per minute window. Simple, but allows 2× bursts at the window boundary (59 s and 61 s).
4. **Sliding window log/counter:** count requests in the last 60 s exactly (log) or approximately (weighted two windows). Fair, a bit more costly.

**Distributed limits.** With 20 API instances, a per-instance limit of 100/s gives a client up to 2,000/s. For a global limit, keep counters in **Redis** (an atomic Lua script or `INCR` + `EXPIRE`), or use the gateway's built-in limits.

**Worked example.** Token bucket B = 10, R = 5/s for API key k1.
- t = 0: 10 requests at once → all allowed (burst), bucket = 0.
- t = 0.1 s: 1 request → 0.5 tokens → rejected (429, `Retry-After: 1`).
- t = 1 s: bucket = 5 → the next 5 requests are allowed.
- Long-run maximum = 5/s; normal clients never notice.

**On AWS / Azure**
- API Gateway throttling (rate + burst = a token bucket) and usage plans per API key; AWS WAF rate-based rules (per IP); CloudFront + WAF.
- Azure API Management `rate-limit-by-key` / `quota-by-key`; Front Door WAF rate limiting.
- In-app: Redis-based limiters; Envoy local and global rate limiting.

**Trade-offs and common mistakes**
- Global limits need a shared store (latency + a dependency). Fail open or closed when Redis is down? Usually fail open with a local fallback limit.
- Mistake: limiting by IP only (NAT puts many users behind one IP). Use API keys/user IDs.
- Return `429` with `Retry-After` and rate-limit headers so that clients can back off.

**Interview Q&A**
- *Q: Design a rate limiter for an API.* A: Token bucket per API key in Redis with an atomic script; limits configured per plan; enforced at the gateway; 429 + Retry-After; metrics and alerts; a local fallback if Redis fails.
- *Q: Token bucket vs fixed window?* A: The token bucket allows controlled bursts and has no boundary spike; the fixed window is simpler but can let 2× the limit through around boundaries.

## 2. Load shedding and graceful degradation

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-2-load-shedding-and-graceful-degradation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-2-load-shedding-and-graceful-degradation.html)

**The problem.** A sale starts and traffic is 3× normal. If you try to serve everything, every request slows down, timeouts spread, and you serve nothing well. It is better to serve the most important requests fully and turn off the rest.

**How it works**
1. **Classify** traffic by priority in advance: critical (login, checkout, payments), important (search, product pages), optional (recommendations, reviews, analytics beacons).
2. **Detect overload:** CPU, queue length, concurrency, or latency above a threshold.
3. **Shed load:** reject low-priority requests **early** (at the edge or the first service), with 503/429, before they use resources. Some systems use adaptive concurrency limits (the server limits in-flight requests based on latency).
4. **Degrade gracefully:** turn off optional features with feature flags; serve cached or static versions; reduce quality (smaller images, fewer results).
5. **Recover:** turn features back on gradually.

**Worked example.** Normal capacity: 10,000 RPS. Sale traffic: 25,000 RPS.
- No shedding: all requests queue; p99 latency goes from 200 ms to 20 s; checkout error rate 40%.
- With shedding: the edge drops recommendation and review calls (8,000 RPS) and serves the cached home page; checkout and search (12,000 RPS) get the capacity; auto scaling adds instances over the next 5 minutes; optional features return.

**On AWS / Azure**
- CloudFront/WAF rules, API Gateway throttles per route, ALB + app-level admission control; feature flags (AWS AppConfig, LaunchDarkly, Azure App Configuration).
- Kubernetes: priority classes, HPA + Karpenter for scale-out, but shedding covers the minutes before new capacity is ready.

**Trade-offs and common mistakes**
- Some users get errors on purpose — agree on priorities with the business beforehand.
- Mistake: shedding too late (after timeouts) — then resources are already used.
- Mistake: retries from clients undo the shedding; send `Retry-After` and honour it.

**Interview Q&A**
- *Q: How do you prepare for a big sale?* A: Load test; pre-scale; set priorities; feature flags for optional features; edge caching; load shedding and rate limits; a war-room runbook.
- *Q: Load shedding vs rate limiting?* A: Rate limiting is per client and always on; load shedding is system-wide and triggers on overload, by request priority.
