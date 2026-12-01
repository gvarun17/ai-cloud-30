# Day 15 — Microservices vs modular monolith · API gateway and backend-for-frontend (BFF)

> [← Day 14](day-14.md) · [Day 15 plan](../daily-plan/day-15.md) · [Day 16 →](day-16.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Microservices vs modular monolith

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d15-1-microservices-vs-modular-monolith.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d15-1-microservices-vs-modular-monolith.html)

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

## 2. API gateway and backend-for-frontend (BFF)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d15-2-api-gateway-and-backend-for-frontend-bff.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d15-2-api-gateway-and-backend-for-frontend-bff.html)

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
