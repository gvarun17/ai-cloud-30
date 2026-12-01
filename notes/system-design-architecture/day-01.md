# Day 01 — Vertical vs horizontal scaling · Stateless services

> [Day 01 plan](../daily-plan/day-01.md) · [Day 02 →](day-02.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Vertical vs horizontal scaling

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d01-1-vertical-vs-horizontal-scaling.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d01-1-vertical-vs-horizontal-scaling.html)

**The problem.** Your app runs on one server. Traffic grows, CPU reaches 90%, and response times go up. You must add capacity. There are only two ways: make the machine bigger, or add more machines.

**How it works**
1. **Vertical scaling (scale up):** move to a larger instance, for example from `m6i.large` (2 vCPU, 8 GB) to `m6i.4xlarge` (16 vCPU, 64 GB). The code does not change. On AWS this means a stop/start of the instance (a short outage) or an RDS instance class change.
2. **Horizontal scaling (scale out):** run N copies of the app behind a load balancer. Each copy serves part of the traffic. An Auto Scaling group (or a Kubernetes HPA) adds or removes copies based on a metric.
3. Horizontal scaling needs the app to be **stateless** (see the next concept): any copy must be able to serve any request.

**Worked example.** One server handles 600 requests/second (RPS) at 70% CPU. Peak traffic is 2,000 RPS.
- Vertical: you need about 3.5× the CPU. A 4× larger instance may work, but the next 2× growth has no bigger box at a sane price, and one failure takes everything down.
- Horizontal: 2,000 / 600 ≈ 3.4 → 4 servers. Add 1 more so that you survive the loss of one (N+1) → 5 servers across 2–3 Availability Zones. Next year, at 4,000 RPS, you run 8–9 servers. The design does not change.

**On AWS / Azure**
- Vertical: change the EC2 instance type, the RDS class, or the Azure VM size.
- Horizontal: EC2 Auto Scaling groups + ALB; ECS service auto scaling; EKS HPA + Karpenter; Azure VM Scale Sets; AKS.
- Databases usually scale **vertically first**, then with read replicas, then with sharding (Days 10–11).

**Trade-offs and common mistakes**
- Vertical is simple, but it has a ceiling, often needs a restart, and keeps a single point of failure.
- Horizontal costs more in complexity: a load balancer, health checks, stateless design, and data consistency.
- Mistake: scaling the app tier out while the database is the real bottleneck. Find the bottleneck first (CPU, memory, connections, I/O).
- Mistake: putting all copies in one AZ. Spread them out.

**Interview Q&A**
- *Q: When would you choose vertical scaling?* A: For a stateful component that is hard to split (a relational database), for a quick fix, or when the load is small and steady. I still plan the horizontal path.
- *Q: How many instances do you need for 5,000 RPS?* A: Measure one instance's capacity at a safe CPU level (say 500 RPS at 60%), divide (10), then add headroom for one AZ failure: with 3 AZs I would run about 15 so that 10 remain after losing one AZ.

## 2. Stateless services

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d01-2-stateless-services.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d01-2-stateless-services.html)

**The problem.** A user logs in and the server keeps their session in memory. The next request goes to another server, which knows nothing about the session, so the user is logged out. When a server dies, all of its sessions are lost. You cannot scale out or replace servers freely.

**How it works**
1. A stateless service keeps **no per-user data between requests** in its own memory or local disk.
2. State moves out to a shared place:
   - **A session store:** Redis/ElastiCache or DynamoDB, keyed by a session ID in a cookie.
   - **A signed token:** a JWT that carries the user ID and claims. The server checks the signature on each request and stores nothing.
   - **Files:** S3, not the local disk.
3. Then every instance is the same ("cattle, not pets"). The load balancer can send any request anywhere, and auto scaling can add or kill instances at any time.

**Worked example.** A shopping cart.
- Stateful: the cart is in a Python dict on server A. A deploy restarts A and 2,000 carts are lost.
- Stateless: the cart is in Redis under `cart:{user_id}`, with a 7-day TTL. Any server reads it in about 1 ms. A deploy replaces all servers and no cart is lost.

**On AWS / Azure**
- Session store: ElastiCache (Redis/Valkey), DynamoDB with TTL, Azure Cache for Redis.
- Tokens: Cognito / Entra ID issue JWTs; API Gateway or the app validates them.
- Avoid "sticky sessions" on the ALB as the main design: they hide the problem and make the load uneven.

**Trade-offs and common mistakes**
- Each request may need one extra network call to the store (about 1 ms). Usually worth it.
- JWTs cannot be revoked easily before they expire. Keep them short-lived (5–15 minutes) and use refresh tokens.
- Mistake: in-memory caches that hold *authoritative* data. A local cache is fine only if losing it is harmless.
- Mistake: writing uploads to local disk and processing them later on the same box.

**Interview Q&A**
- *Q: How do you make a legacy stateful app scale?* A: First, sticky sessions as a short-term bridge. Then move the sessions to Redis, move files to S3, and make jobs idempotent so that any instance can run them.
- *Q: JWT or server-side sessions?* A: JWTs avoid a lookup and work across services. Server-side sessions are easy to revoke. For browser apps I often use server-side sessions in Redis; for service-to-service calls, short-lived tokens.
