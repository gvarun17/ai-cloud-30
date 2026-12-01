# Day 02 — Load balancing algorithms · Caching strategies

> [← Day 01](day-01.md) · [Day 02 plan](../daily-plan/day-02.md) · [Day 03 →](day-03.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Load balancing algorithms

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-1-load-balancing-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-1-load-balancing-algorithms.html)

**The problem.** You have several servers behind a load balancer. How does the load balancer choose a server for each request? A bad choice overloads one server while others sit idle.

**How it works**
1. **Round robin:** server 1, 2, 3, 1, 2, 3… Fair when all requests cost about the same.
2. **Weighted round robin:** bigger servers get a bigger share (weights 2:1:1).
3. **Least connections / least outstanding requests:** send the request to the server with the fewest requests in progress. Good when request times vary a lot (some take 10 ms, some 3 s).
4. **Hash-based (IP hash / consistent hashing):** the same client or key always goes to the same server. Useful for local caches and WebSockets.
5. The load balancer also runs **health checks** and removes unhealthy targets.

**Worked example.** Three servers. 1 in 10 requests is a slow report (3 s); the others take 50 ms.
- Round robin keeps sending server B its normal share even while B is busy with two slow reports, so fast requests queue behind them and p99 latency jumps.
- Least outstanding requests sees B has 2 in progress, while A and C have 0, and routes around B. The p99 stays low.

**On AWS / Azure**
- ALB: round robin (default) or **least outstanding requests** (a target group setting).
- NLB: flow hash (source/destination IP + port), so each TCP connection stays on one target.
- Kubernetes Services: kube-proxy distributes connections; for gRPC (long-lived HTTP/2 connections) use a mesh or a client-side balancer, or all traffic sticks to one pod.
- Azure Load Balancer: hash-based (5-tuple). Application Gateway: round robin.

**Trade-offs and common mistakes**
- Hashing gives locality but can create hot spots (one heavy user). Use consistent hashing with virtual nodes (Day 11).
- Mistake: long-lived connections (gRPC, WebSockets) + an L4 balancer → uneven load. Balance per request at L7.
- Mistake: health checks that only test "process is up". Check a real dependency path, but keep the check cheap.

**Interview Q&A**
- *Q: Requests vary from 10 ms to 5 s. Which algorithm?* A: Least outstanding requests, because it adapts to the real load on each server.
- *Q: Why is gRPC load balancing tricky?* A: HTTP/2 multiplexes many requests on one long-lived connection, so a connection-level balancer pins them to one server. You need request-level (L7) balancing.

## 2. Caching strategies

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-2-caching-strategies.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-2-caching-strategies.html)

**The problem.** The database answers a product lookup in 20 ms and can take 3,000 reads a second. Traffic is 30,000 reads a second, and 80% of reads hit the same 1,000 products. You want most reads served from memory.

**How it works**
1. **Cache-aside (lazy loading)** — the default:
   - Read: check the cache → on a hit, return. On a miss, read the DB, write the value to the cache with a TTL, then return.
   - Write: update the DB, then **delete** the cache key (do not update it), so the next read reloads fresh data.
2. **Write-through:** every write goes to the cache and the DB together. The cache is always fresh; writes are slower.
3. **Write-back (write-behind):** write to the cache now, flush to the DB later. Very fast writes, but data is lost if the cache fails before the flush.
4. **TTL + eviction:** keys expire after a time; when memory is full, LRU/LFU eviction removes keys.

**Worked example.** 30,000 reads/s, cache hit rate 95%.
- DB reads = 5% × 30,000 = 1,500/s. That is within the DB's 3,000/s limit.
- Average latency ≈ 0.95 × 1 ms + 0.05 × 21 ms ≈ 2 ms (was 20 ms).
- If the hit rate drops to 80%, DB reads = 6,000/s, which is over the limit. The hit rate is the number to monitor.

**On AWS / Azure**
- ElastiCache (Redis/Valkey, Memcached), DynamoDB Accelerator (DAX) for DynamoDB, CloudFront for HTTP responses; Azure Cache for Redis.

**Trade-offs and common mistakes**
- **Stale data:** a TTL limits how stale it can be. Delete on write for important data.
- **Cache stampede:** a hot key expires and 1,000 requests hit the DB at once. Fix: request coalescing (one request reloads it, others wait), a random TTL, or early refresh.
- **Cold start:** after a cache restart, the DB gets all traffic. Warm the cache or rate-limit.
- Mistake: caching per-user data under a shared key (a data leak). Put the user ID in the key.

**Interview Q&A**
- *Q: Why delete the key on update instead of setting the new value?* A: Two concurrent writers can set the cache in the wrong order and leave old data in it for a full TTL. Deleting is safer; the next read loads the current DB value.
- *Q: How do you stop a cache stampede?* A: Single-flight locking per key, a small random jitter on TTLs, and serving stale data while one worker refreshes.
