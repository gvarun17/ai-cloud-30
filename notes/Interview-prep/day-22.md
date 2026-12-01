# Day 22 — system design fundamentals

> [← Day 21](day-21.md) · [Day 22 plan](../daily-plan/day-22.md) · [Day 23 →](day-23.md) · [Interview prep index](README.md)

### A fixed method (use it in every design round)

1. **Requirements (5 min):** functional (what it does) and non-functional (scale, latency, availability, consistency, cost, security). Ask questions. Write them down.
2. **Estimates (3 min):** users, requests per second (peak = about 2–3× average), data size per day and per year, read/write ratio.
3. **API (3 min):** the main endpoints and their inputs/outputs.
4. **Data model (5 min):** entities, keys, and the database choice with a reason.
5. **High-level design (10 min):** clients → CDN → load balancer → services → cache → database → queues → workers.
6. **Deep dive (15 min):** the hardest part (scaling the hot path, consistency, failure handling).
7. **Trade-offs and wrap-up (4 min):** what you chose, what you gave up, what you would change at 10× scale.

### Building blocks

| Block | Key points |
| --- | --- |
| Caching | Cache-aside, write-through; TTLs; invalidation; hot keys; CDN for static content |
| Queues | Decouple and smooth spikes; at-least-once delivery → idempotent consumers; DLQ |
| Databases | SQL for relations and transactions; NoSQL for scale and simple access patterns |
| Sharding | By key hash or range; avoid hot shards; resharding cost |
| Replication | Leader-follower (read scale), multi-leader, quorum |
| Consistency | Strong vs eventual; read-your-writes |
| CAP | During a network partition, choose consistency or availability |
| Rate limiting | Token bucket; per user/API key; at the edge (API Gateway, WAF) |
| Idempotency | Idempotency keys for retries on payments and writes |
| Back-of-envelope | 1 day ≈ 86,400 s ≈ 10⁵ s; 1M requests/day ≈ 12 RPS |

### Practice: design a URL shortener (45 minutes, aloud)

- Requirements: create a short URL; redirect fast; 100M new URLs/month; 10:1 read:write ratio; 99.99% redirects available; links do not expire unless set.
- Estimates: about 40 writes/s on average, about 400 reads/s, plus peaks. 100M × 12 × 5 years × ~500 bytes ≈ 3 TB.
- Key points to cover: ID generation (base62 of a counter vs a random ID + collision check vs pre-generated key ranges); storage (DynamoDB with `short_id` as the partition key); redirect path with cache (CloudFront / ElastiCache); 301 vs 302 (analytics); abuse protection; analytics through a stream (Kinesis/Firehose → S3).

### Deep dive: a full design answer, worked end to end — a URL shortener

Use this as a model for the 7-step method. Say each step aloud.

**1. Requirements.** Functional: create a short link for a long URL; redirect; optional custom alias and expiry; basic click counts. Non-functional: 100M new links/month, 10:1 reads to writes, redirect p99 < 50 ms, 99.99% availability for redirects, links never collide.

**2. Estimates.** Writes: 100M / (30 × 10⁵ s) ≈ 40/s average (~100/s peak). Reads: ~400/s average (~1,000–4,000/s peak with viral links). Storage: 100M × 12 months × 5 years × ~500 B ≈ 3 TB. A 7-character base62 key gives 62⁷ ≈ 3.5 trillion keys — plenty.

**3. API.** `POST /links {url, alias?, ttl?} → {code}`; `GET /{code} → 301/302 Location`; `GET /links/{code}/stats`.

**4. Data model.** `links(code PK, long_url, owner, created_at, expires_at)`. Access is by key only → **DynamoDB** (single-digit ms, scales automatically) is a good fit; a SQL DB would also work at this size.

**5. High-level design.** Clients → CloudFront → API Gateway/ALB → a stateless "links" service → DynamoDB. Redirect path: CloudFront can cache popular redirects for a short TTL; the service reads DynamoDB (with DAX or ElastiCache for hot keys). Clicks go to Kinesis/Firehose → S3 → Athena for stats (off the hot path).

**6. Deep dive — key generation.** Options: (a) hash the URL (MD5 → base62, take 7 chars) — collisions must be checked and handled; same URL → same code (maybe fine); (b) a counter → base62 — unique, but needs a distributed counter and codes are guessable; (c) **random 7-char codes + conditional write** (`attribute_not_exists(code)`), retry on the rare collision — simple and safe. Pick (c) and explain why. Custom aliases use the same conditional write. 301 (cached by browsers, fewer hits, worse analytics) vs 302 (every click reaches you) — choose 302 if click stats matter.

**7. Trade-offs and scale.** Hot links → CDN/cache; abuse → rate limits per user, URL safety checks (malware lists), CAPTCHA for anonymous creation; multi-region for the redirect path with DynamoDB global tables; expiry with DynamoDB TTL.

### Questions to answer aloud

1. How do you estimate RPS from daily active users?
2. Cache-aside vs write-through?
3. How do you make a queue consumer safe when messages arrive twice?
4. Explain CAP with a real example.
