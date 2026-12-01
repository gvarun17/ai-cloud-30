# Day 20 — Strangler fig migration · Sidecar and service mesh

> [← Day 19](day-19.md) · [Day 20 plan](../daily-plan/day-20.md) · [Day 21 →](day-21.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Strangler fig migration

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-1-strangler-fig-migration.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-1-strangler-fig-migration.html)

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

## 2. Sidecar and service mesh

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d20-2-sidecar-and-service-mesh.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d20-2-sidecar-and-service-mesh.html)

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
