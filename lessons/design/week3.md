=== d15-1 ===
**The problem.** Teams argue "monolith or microservices?" as if one were always right. The real question: how do you keep code modular, and when is it worth paying the cost of a network boundary?

**How it works**
1. **Modular monolith:** one deployable app, split into modules with strict boundaries (each module owns its tables, other modules call it only through a public interface). Calls are in-process (fast, transactional).
2. **Microservices:** each module becomes a separate service with its own deployment, scaling and database. Calls go over the network.
3. Split a module out when there is a **clear reason**:
   - a team must release on its own schedule;
   - very different scaling or runtime needs (a GPU inference service, a CPU-heavy report job);
   - fault isolation (a crash must not take down checkout);
   - a different security or compliance boundary.
4. Draw boundaries around **business capabilities** (bounded contexts: orders, billing, catalog), not technical layers (a "DB service").

**Worked example.** A 12-engineer startup builds orders, billing, users and catalog.
- Start as a modular monolith: one CI pipeline, one DB with a schema per module, in-process calls, one deploy in 8 minutes.
- Year 2, 60 engineers: billing needs PCI scope and weekly releases → extract billing (own DB, API, events). Catalog search needs Elasticsearch and autoscaling → extract search. The rest stays in the monolith.

**On AWS / Azure**
- Monolith: one ECS service / App Service / container with a managed DB.
- Microservices: ECS/EKS/AKS services, API Gateway, service discovery, a DB per service, events (EventBridge/SNS/SQS), distributed tracing (X-Ray/OTel).

**Trade-offs and common mistakes**
- Microservices add network latency and failures, distributed data, versioning, more pipelines, more on-call.
- Mistake: a "distributed monolith" — services that share one DB or must deploy together.
- Mistake: splitting too early with wrong boundaries; moving code across a network boundary is expensive.
- Mistake: synchronous call chains 6 services deep (the availabilities multiply: 0.999⁶ ≈ 0.994).

**Interview Q&A**
- *Q: Would you start a new product with microservices?* A: Usually no. A modular monolith with clear boundaries; extract services when team size, scaling or isolation needs justify it.
- *Q: How do you know a boundary is wrong?* A: Most changes need edits in two services at once, services call each other in long chains, or they share tables.

=== d15-2 ===
**The problem.** Web and mobile clients call 15 microservices. Each service re-implements auth, rate limits and logging, clients make many round trips, and you cannot change internal services without breaking clients.

**How it works**
1. An **API gateway** is the single entry point. It handles **cross-cutting concerns**:
   - authentication (JWT/OAuth validation), authorization at a coarse level;
   - rate limiting and quotas per client/API key;
   - routing by path/host/version to backend services;
   - TLS, request/response transforms, CORS, request size limits;
   - logging, metrics, tracing headers.
2. A **backend-for-frontend (BFF)** is a small service owned by one client team (web BFF, mobile BFF). It **aggregates** several backend calls into one response that fits that client, and hides internal changes.
3. GraphQL is another way to let clients ask for exactly what they need in one call.

**Worked example.** The mobile home screen needs the profile, 10 recommended products, and the 3 latest orders.
- Without a BFF: the phone makes 3–4 calls over a slow mobile network (~300 ms each) = ~1 s, and gets large payloads.
- With a mobile BFF: one call; the BFF calls the 3 services in parallel inside the data center (~40 ms) and returns a small, phone-shaped JSON → ~350 ms total.

**On AWS / Azure**
- Amazon API Gateway (REST/HTTP/WebSocket) with Cognito/Lambda authorizers, usage plans; ALB for simpler L7 routing; AppSync for GraphQL.
- Azure API Management (policies, products, subscriptions), Application Gateway.
- Kubernetes: ingress controllers / Gateway API, Kong, Envoy Gateway.

**Trade-offs and common mistakes**
- The gateway is critical infrastructure: make it highly available and keep it fast.
- Mistake: putting business logic in the gateway → it becomes a monolith that every team must change.
- Mistake: one BFF shared by all clients → it grows into a general API with no owner.
- Mistake: relying only on the gateway for authorization — services must still check permissions on data.

**Interview Q&A**
- *Q: Gateway vs BFF?* A: The gateway handles shared concerns for all traffic; a BFF is client-specific aggregation and shaping, owned by the client team.
- *Q: Where do you enforce rate limits?* A: At the edge (gateway/WAF) per client, plus protective limits in services for their dependencies.

=== d16-1 ===
**The problem.** Placing an order touches three services, each with its own database: orders, payments, inventory. You cannot use one database transaction across them, and two-phase commit (2PC) is slow, blocks on failures and is often unsupported. How do you keep the business process consistent?

**How it works**
1. Split the process into **local transactions**, one per service: T1 create order, T2 charge payment, T3 reserve stock.
2. For each step, define a **compensating transaction** that semantically undoes it: C1 cancel order, C2 refund payment, C3 release stock.
3. Run the steps in order. If step k fails, run the compensations for steps k−1 … 1 in reverse.
4. Two styles:
   - **Orchestration:** a coordinator (Step Functions, Temporal, Durable Functions) calls each step and handles failures. Clear state and timeouts.
   - **Choreography:** each service reacts to events (`PaymentCaptured` → inventory reserves). No coordinator, but the flow is spread out.
5. Each step and compensation must be **idempotent** (they can be retried).

**Worked example.** Order 42: T1 order = PENDING ✓ → T2 charge ₹2,000 ✓ → T3 reserve stock ✕ (out of stock).
- Compensate: C2 refund ₹2,000 → C1 order = CANCELLED; notify the customer.
- The data is never "half done" for long, and every state is visible (PENDING, PAID, CANCELLED).

**On AWS / Azure**
- AWS Step Functions (Standard workflows, Retry/Catch per state, `.waitForTaskToken` for callbacks); EventBridge for choreography.
- Azure Durable Functions, Logic Apps; Temporal on Kubernetes.

**Trade-offs and common mistakes**
- Not isolated like ACID: other users can see intermediate states. Design the UI and business rules for them ("pending").
- Some actions cannot be undone (an email was sent). Order steps so that irreversible ones come last, or use "pivot" steps.
- Mistake: compensations that can fail with no retry or alert.

**Interview Q&A**
- *Q: How do you handle a transaction across microservices?* A: A saga: local transactions with compensations, orchestrated by Step Functions (or choreographed with events), with idempotent steps and visible states.
- *Q: When orchestration over choreography?* A: When the process is business-critical, has many steps, timeouts or human approvals — the orchestrator gives one place to see and fix state.

=== d16-2 ===
**The problem.** The orders service saves an order in its DB and then publishes `OrderPlaced` to Kafka. If the process crashes between the two, the order exists but no event is sent (downstream never ships it). If you publish first and the DB write fails, you announce an order that does not exist. This is the **dual-write problem**.

**How it works**
1. In the **same DB transaction** as the business change, insert a row into an **outbox** table: `{id, aggregate_id, type, payload, created_at, sent_at NULL}`.
2. The transaction commits both or neither — atomic.
3. A **relay** publishes outbox rows to the broker:
   - **Polling:** every second, select unsent rows, publish, mark `sent_at`.
   - **CDC (change data capture):** read the DB log (Debezium, DynamoDB Streams) and publish new outbox rows — lower latency, no polling load.
4. The relay can crash after publishing but before marking — so delivery is **at-least-once**; consumers dedupe by event ID (Day 14).
5. The reverse pattern is the **inbox**: consumers store processed event IDs to stay idempotent.

**Worked example.** `BEGIN; INSERT orders(42 …); INSERT outbox(evt-9, 'OrderPlaced', {...}); COMMIT;`
- The relay reads evt-9, publishes it, crashes before marking. On restart it publishes evt-9 again. The shipping service sees evt-9 twice, finds it in its inbox table, and ignores the second copy. Net result: correct, exactly one shipment.

**On AWS / Azure**
- RDS/Aurora + a polling relay on ECS/Lambda; or Debezium on MSK Connect for CDC.
- DynamoDB: write the item and an event item in one `TransactWriteItems`, then use **DynamoDB Streams** → Lambda/EventBridge Pipes as the relay.
- Azure: Cosmos DB change feed; SQL + outbox + Functions.

**Trade-offs and common mistakes**
- Extra table, relay process, and some delay (ms to seconds).
- Mistake: deleting outbox rows before they are confirmed published.
- Mistake: assuming order across aggregates — keep per-aggregate order by partition key.

**Interview Q&A**
- *Q: How do you reliably publish an event when you update a DB?* A: Transactional outbox: write the event in the same transaction, then a relay or CDC publishes it; consumers are idempotent.
- *Q: Why not use a distributed transaction between the DB and Kafka?* A: Most brokers and DBs do not support XA together, and 2PC is slow and fragile. The outbox gives the same guarantee with simple parts.

=== d17-1 ===
**The problem.** One data model must serve two very different jobs: writes that enforce business rules (normalized, transactional) and reads that need fast, flexible queries (search, filters, dashboards, denormalized views). One model does both badly.

**How it works**
1. **Command side (write model):** handles commands (`PlaceOrder`, `CancelOrder`), validates rules, writes to a store optimized for consistency (for example Postgres, normalized).
2. **Changes flow out** as events or CDC.
3. **Projectors** update one or more **read models**, each built for a query: an OpenSearch index for search, a DynamoDB table keyed for "orders by customer", a materialized view for dashboards.
4. **Query side** reads only from read models.
5. Read models are **eventually consistent** with the write side (usually ms–seconds behind) and can be **rebuilt** from the source.

**Worked example.** An order system.
- Writes: 200/s into normalized Postgres tables (orders, order_items, payments) with constraints.
- Reads: 20,000/s for "my orders" pages and full-text search for support agents.
- Projections: DynamoDB `PK=customer_id, SK=created_at` with a ready-to-render order summary (one query per page), and an OpenSearch index for support search. The write DB load from reads falls to ~0.

**On AWS / Azure**
- Aurora/RDS + DynamoDB Streams/Debezium → Lambda projectors → DynamoDB/OpenSearch; EventBridge Pipes.
- Azure SQL/Cosmos DB + change feed → Functions → Cognitive Search/Cosmos containers.

**Trade-offs and common mistakes**
- More moving parts and eventual consistency: after a write, the read model may not show it yet (show the command result directly, or wait for the projection version).
- Mistake: CQRS everywhere — for simple CRUD it is overkill.
- Mistake: projectors that are not idempotent or cannot be replayed from the start.

**Interview Q&A**
- *Q: When do you use CQRS?* A: When read and write workloads differ a lot in shape or scale (heavy search/reporting over a transactional core), or several read views are needed.
- *Q: How do you handle "I just saved it but I can't see it"?* A: Return the new state from the command, use read-your-writes (query the write side for that user briefly), or wait until the projection reaches the write's version.

=== d17-2 ===
**The problem.** A normal table stores only the current state: balance = 120. You cannot tell how it got there, audit every change, or answer "what was the balance on 3 March?" without separate audit tables that may drift.

**How it works**
1. Store every change as an **immutable event** in an append-only **event store**: `AccountOpened`, `Deposited(100)`, `Withdrew(30)`, `Deposited(50)`.
2. **Current state = replay** of the events for that entity (fold them in order): 0 + 100 − 30 + 50 = 120.
3. To change state, load the events, apply the business rule, and **append** new events (with optimistic concurrency: expected version = 3).
4. **Snapshots** every N events speed up loading: start from the snapshot, replay only later events.
5. Events feed **projections** (CQRS read models) and other services.

**Worked example.** A wallet. A dispute arrives: "I never withdrew 30."
- With event sourcing you show the exact `Withdrew(30)` event: time, device, request ID, and the balance before and after.
- A bug in the interest calculation was found? Fix the code and **rebuild** the projections from the events — the source data was never overwritten.

**On AWS / Azure**
- DynamoDB as an event store (`PK=account_id`, `SK=version`, conditional put on version), Streams → projections; Kinesis/MSK for event distribution; EventStoreDB on EKS.
- Azure Cosmos DB (change feed) for event stores.

**Trade-offs and common mistakes**
- Changing event schemas is hard (events are forever): use versioned events and upcasters.
- Queries need projections; you cannot simply "SELECT current state" without them.
- GDPR deletion is tricky (crypto-shredding: encrypt personal data per user and delete the key).
- Mistake: using it for simple CRUD domains. It fits ledgers, orders, audit-heavy and collaborative domains.

**Interview Q&A**
- *Q: Event sourcing vs an audit log table?* A: In event sourcing the events **are** the source of truth and state is derived; an audit table is a side copy that can drift from the real data.
- *Q: How do you avoid two writers corrupting a stream?* A: Optimistic concurrency: append only if the stream's current version equals the expected version; otherwise reload and retry.

=== d18-1 ===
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

=== d18-2 ===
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

=== d19-1 ===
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

=== d19-2 ===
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

=== d20-1 ===
**The problem.** You must replace a 10-year-old monolith. A "big bang" rewrite takes 2 years, the old system keeps changing, and the cut-over day is extremely risky. You need to migrate step by step while users keep working.

**How it works**
1. Put a **facade** (a router: ALB rules, API gateway, or a reverse proxy) in front of the legacy system. At first, it sends 100% of traffic to legacy. Nothing changes for users.
2. Pick one **small, well-bounded feature** (for example `/invoices`). Build it in the new system.
3. Route that path (or a % of its traffic, or some tenants) to the new system. Compare errors, latency and results (you can also shadow traffic first).
4. Repeat feature by feature. The new system grows around the old one like a strangler fig tree around its host.
5. Handle data: sync data between old and new (CDC, dual writes through an outbox, or an anti-corruption layer that translates models).
6. When no traffic reaches the legacy system, retire it.

**Worked example.** A monolith on EC2 serves `/orders`, `/invoices`, `/users`, `/reports`.
- Month 1: ALB in front; all paths → legacy.
- Month 2: the new invoices service is ready. Shadow traffic for a week, then route 10% of tenants, then 100%. Invoice data from legacy is synced by CDC.
- Month 6: orders and users moved. Month 9: reports moved to a data warehouse. The legacy app is switched off. There was never a big-bang cut-over.

**On AWS / Azure**
- ALB path-based routing / weighted target groups; API Gateway; CloudFront behaviors; AWS Migration Hub Refactor Spaces (built for this pattern); DMS for data sync.
- Azure API Management / Application Gateway path routing; Azure Database Migration Service.

**Trade-offs and common mistakes**
- You run two systems for a while (cost and on-call).
- Data synchronization is the hardest part — plan which system owns each piece of data at each stage.
- Mistake: starting with the most complex, most coupled feature. Start small and valuable.
- Mistake: never finishing — the last 10% stays on legacy forever. Set an end date.

**Interview Q&A**
- *Q: How would you migrate a monolith to microservices?* A: Strangler fig: a routing facade, extract one bounded context at a time, sync or move its data, compare and shift traffic gradually, and retire legacy parts.
- *Q: How do you reduce risk when switching a route?* A: Shadow traffic, compare responses, canary by tenant or percent, feature flags for instant rollback.

=== d20-2 ===
**The problem.** 50 services in 4 languages all need mTLS, retries, timeouts, metrics, tracing and traffic splitting. Implementing these in every codebase is slow and inconsistent.

**How it works**
1. **Sidecar pattern:** a helper container runs next to the app container in the same pod and shares its network and lifecycle. Examples: a log shipper, a secrets agent, a proxy.
2. **Service mesh:** a proxy (usually Envoy) runs beside every service (as a sidecar, or as a per-node proxy in "ambient"/sidecarless modes). All traffic in and out of the app goes through it.
3. The **data plane** (proxies) does: mTLS encryption and identity, retries and timeouts, load balancing per request, circuit breaking/outlier detection, traffic splitting (90/10 canary), and metrics/traces for every call.
4. The **control plane** (Istio istiod, Linkerd) distributes config, certificates and routing rules to all proxies.
5. Apps send plain HTTP to localhost; the mesh adds the features, with no code change.

**Worked example.** A canary of `reviews` v2.
- Without a mesh: new deployment, change the ALB weights or build feature flags in code.
- With Istio: a VirtualService sends 10% of requests with weight 10 to v2; Grafana shows v2's error rate per request; if errors rise, change the weight back to 0 — in seconds, without touching the app.

**On AWS / Azure**
- Istio or Linkerd on EKS/AKS; AWS App Mesh is discontinued (AWS points users to ECS Service Connect and VPC Lattice); Amazon VPC Lattice for service-to-service networking across VPCs and accounts; Istio-based add-on for AKS; Dapr sidecars on Azure Container Apps.

**Trade-offs and common mistakes**
- Each hop through a proxy adds about 0.5–2 ms and CPU/memory per pod; the control plane is another critical system to run and upgrade.
- Mistake: adopting a mesh for 5 services — the operational cost is higher than the benefit.
- Mistake: double retries (app + mesh) → retry storms. Configure retries in one place.

**Interview Q&A**
- *Q: When is a service mesh worth it?* A: Many services, polyglot, strict mTLS/zero-trust needs, and frequent traffic shifting. For a handful of services, libraries or the platform's built-ins are cheaper.
- *Q: What is the difference between the data plane and the control plane?* A: The data plane proxies carry the traffic; the control plane configures them (certificates, routes, policies) but is not in the request path.

=== d21-1 ===
**The problem.** A SaaS product serves many customers (tenants). Should they share infrastructure (cheap, efficient) or each get their own (isolated, more expensive)? The answer affects cost, security, noisy neighbours and operations.

**How it works — the three models**
1. **Silo:** each tenant has its own stack (account/VPC/cluster/DB). Strong isolation, easy per-tenant cost and data residency, simple compliance. Highest cost; many stacks to operate (automation is essential).
2. **Pool:** all tenants share the app and the DB. Each row has `tenant_id`; every query filters on it (enforced by row-level security or a data access layer). Most efficient; needs strong isolation in code and per-tenant quotas.
3. **Bridge / hybrid:** shared app tier, separate databases or schemas per tenant; or pool for small tenants and silo for large or regulated ones ("tiered tenancy").
4. **Tenant context:** the tenant ID comes from the authenticated token (never from a query parameter) and flows to every service, log and metric.

**Worked example.** 2,000 small business tenants + 3 banks.
- Small tenants: pool. One EKS cluster, one Aurora cluster with RLS policies (`tenant_id = current_setting('app.tenant')`), per-tenant rate limits and usage metering.
- Banks: silo. A dedicated AWS account per bank, deployed from the same Terraform/Helm, in the region the bank requires, with its own KMS keys.
- Cost: the pool costs ~₹200 per tenant per month; each silo costs much more and is priced accordingly.

**On AWS / Azure**
- AWS SaaS patterns: account-per-tenant with Organizations/Control Tower; pooled DynamoDB with tenant-scoped IAM (`dynamodb:LeadingKeys` condition); Aurora/Postgres RLS; per-tenant cost via tags and metering.
- Azure: subscription per tenant (silo) or shared with Entra ID tenant claims; Azure SQL elastic pools for DB-per-tenant.

**Trade-offs and common mistakes**
- Mistake: trusting a tenant ID sent by the client. Take it from the token.
- Mistake: no per-tenant limits in the pool → noisy neighbours.
- Mistake: tenant data mixed in caches, logs or search indexes without the tenant in the key.

**Interview Q&A**
- *Q: How do you guarantee tenant A never sees tenant B's data in a pooled DB?* A: The tenant from the auth token sets the DB session context; Postgres RLS policies filter every query; tests for cross-tenant access; tenant-scoped cache keys; per-tenant encryption keys for sensitive data.
- *Q: When silo?* A: Regulated or very large tenants, data residency demands, or contracts that need dedicated resources.

=== d21-2 ===
**The problem.** Even with multi-AZ, a bad deploy, a poison request or a software bug can take down the **whole** service, because all customers share one big deployment. You want failures to affect only a small slice of customers.

**How it works**
1. Build the full stack (app, cache, DB, queues) as a **cell**: an independent, complete copy that serves a subset of customers. Cells share nothing in the request path.
2. A thin **cell router** maps each customer (or tenant/shard key) to a home cell, using a mapping table or a hash.
3. Each cell has a **fixed maximum size**. To grow, add more cells (scale out by cells, not by making one stack bigger).
4. **Deploy cell by cell** in waves (1 cell → 10% → 50% → all), and stop at the first sign of trouble.
5. The router must be very simple and highly reliable — it is the only shared part.

**Worked example.** 20 cells, each serving 5% of customers, each with its own Aurora cluster and ECS services.
- A bad release goes to cell 1 first (5% of customers). Error alarms fire in 5 minutes; the pipeline stops and rolls back. 95% of customers never saw it.
- A "poison" customer whose data triggers a crash bug can break only their cell — and you can move them to a quarantine cell.

**On AWS / Azure**
- AWS uses cell-based architecture inside many services; patterns: account or VPC per cell, Route 53 / API Gateway / a custom routing layer, DynamoDB for the mapping table, staged deploys with CodePipeline or deployment waves.
- Azure: "deployment stamps" pattern — the same idea.

**Trade-offs and common mistakes**
- More infrastructure copies (cost) and features that need all customers (global search, reports) must be built across cells, outside the request path.
- Moving a customer between cells needs a data migration process.
- Mistake: shared dependencies (one global DB or cache) — then a cell is not really isolated.

**Interview Q&A**
- *Q: How do you limit the blast radius of a bad deploy?* A: Cells or stamps with staged rollouts, automated rollback on alarms, plus canaries inside each cell.
- *Q: Cells vs sharding?* A: Sharding splits only the data; cells split the whole stack (compute, cache, data), so failures and deploys are isolated too.
