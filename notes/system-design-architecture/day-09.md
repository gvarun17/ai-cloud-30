# Day 09 — Idempotency · Retries with exponential backoff and jitter

> [← Day 08](day-08.md) · [Day 09 plan](../daily-plan/day-09.md) · [Day 10 →](day-10.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Idempotency

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d09-1-idempotency.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d09-1-idempotency.html)

**The problem.** Networks fail. A client sends "charge ₹500", the server charges the card, but the response is lost. The client cannot tell whether it worked. If it retries, the customer may pay twice. If it does not, the order may be lost.

**How it works**
1. An operation is **idempotent** if doing it once or many times has the same effect. `GET`, `PUT x=5` and `DELETE id=7` are naturally idempotent; `POST /charge` and `x = x + 1` are not.
2. Make writes idempotent with an **idempotency key**:
   - The client makes a unique key per logical operation (a UUID) and sends it in a header (`Idempotency-Key: 7c1e…`).
   - The server stores `key → status/result` in a table (with a unique constraint) **in the same transaction** as the change, or before doing it with a "processing" status.
   - On a repeat with the same key: return the stored result and do nothing else. If the first attempt is still processing: return 409 or wait.
3. Keep keys for a limited time (24 h–7 days) with a TTL.

**Worked example.** The client sends `POST /charge` with key K1 → the server inserts K1 (processing) → charges → stores `K1 → charge ch_9, 200` → the response is lost. The client retries with K1 → the server finds K1 = done → returns `200 ch_9`. One charge.

**On AWS / Azure**
- DynamoDB conditional writes (`attribute_not_exists(pk)`) for the key table; Powertools for AWS Lambda has an idempotency utility.
- SQS FIFO deduplication IDs (5-minute window); Step Functions execution names are unique.
- Payment APIs (Stripe and others) use the same idempotency-key pattern.

**Trade-offs and common mistakes**
- Extra storage and a lookup per write.
- Mistake: the client makes a **new** key for each retry — then nothing is deduplicated.
- Mistake: checking the key and doing the work in separate steps without a lock → two parallel retries both run. Use a conditional insert.
- Mistake: forgetting that queue consumers also see duplicates (Day 14).

**Interview Q&A**
- *Q: How do you make a payment API safe to retry?* A: A client-generated idempotency key, stored with a unique constraint together with the result; replays return the stored response.
- *Q: Is PUT always idempotent?* A: A PUT that sets a full value is. A "PUT" that appends or increments is not — the HTTP verb does not make it idempotent; the semantics do.

## 2. Retries with exponential backoff and jitter

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d09-2-retries-with-exponential-backoff-and-jitter.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d09-2-retries-with-exponential-backoff-and-jitter.html)

**The problem.** Many failures are short: a timeout, a throttle, a pod restart. Retrying helps. But bad retries make outages worse: if 10,000 clients all retry at once, the struggling service gets a spike just as it tries to recover.

**How it works**
1. Retry only errors that are **transient** (timeouts, 429, 503, connection reset) and only **idempotent** operations (or ones with an idempotency key).
2. **Exponential backoff:** wait base × 2^attempt: 100 ms, 200 ms, 400 ms, 800 ms…
3. **Cap** the wait (for example 10 s) and the number of attempts (for example 3–5).
4. **Jitter:** add randomness. "Full jitter": sleep = random(0, min(cap, base × 2^attempt)). This spreads the retries out.
5. **Retry budget:** retries may be at most ~10% of total requests; if the budget is used up, fail fast.
6. Retry at **one layer** only. If the client, the gateway and the service each retry 3 times, one user call can become 27 backend calls.

**Worked example.** A service fails for 2 s; 1,000 clients each send one request.
- No backoff, no jitter: 1,000 retries hit at exactly t = 100 ms, 200 ms, 300 ms… — repeated spikes; the service never recovers.
- Exponential + full jitter: retries spread over 0–1.6 s; the load is smooth, and most succeed once the service is back.

**On AWS / Azure**
- AWS SDKs have built-in retries with backoff + jitter (standard / adaptive modes); tune `max_attempts`.
- API Gateway and Lambda async invocations have their own retries — know them to avoid multiplying.
- Step Functions `Retry` with `BackoffRate` and `JitterStrategy`; Polly in .NET on Azure.

**Trade-offs and common mistakes**
- Retries raise latency for that request and add load; timeouts must fit the total retry time.
- Mistake: retrying non-idempotent writes → duplicates.
- Mistake: retrying 4xx validation errors — they will never succeed.

**Interview Q&A**
- *Q: Why add jitter?* A: Without it, clients that failed together retry together, creating synchronized spikes (a thundering herd). Jitter decorrelates them.
- *Q: Where should retries live?* A: Usually at the edge closest to the user, with a budget; inner layers fail fast. Combine with circuit breakers (Day 18).
