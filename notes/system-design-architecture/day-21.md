# Day 21 — Multi-tenancy models · Cell-based architecture

> [← Day 20](day-20.md) · [Day 21 plan](../daily-plan/day-21.md) · [Day 22 →](day-22.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Multi-tenancy models

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-1-multi-tenancy-models.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-1-multi-tenancy-models.html)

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

## 2. Cell-based architecture

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d21-2-cell-based-architecture.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d21-2-cell-based-architecture.html)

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
