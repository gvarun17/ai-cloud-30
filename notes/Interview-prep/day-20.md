# Day 20 — the end-to-end delivery story

> [← Day 19](day-19.md) · [Day 20 plan](../daily-plan/day-20.md) · [Day 21 →](day-21.md) · [Interview prep index](README.md)

Most interviews include "Tell me about a project you built." Today you prepare a strong answer for P1 and P3.

### What to know

**A 3-minute project answer (structure)**
1. **Problem** (20 s): who needs it and why.
2. **Architecture** (60 s): the main components and **why** you chose each one (one trade-off for each).
3. **Delivery** (30 s): IaC, CI/CD, security scans, OIDC, rollout strategy.
4. **Quality** (30 s): evals, guardrails, monitoring, alerts.
5. **Results** (20 s): real numbers — latency p95, hit rate@5, faithfulness, cost per 1,000 requests.
6. **What you would do next** (20 s): scale, multi-tenant, cost.

**Follow-up questions to prepare**
- Why ECS Fargate and not EKS or Lambda?
- Why pgvector and not OpenSearch?
- What breaks first at 100× traffic?
- How much does it cost per month, and what is the biggest cost item?
- What was the hardest bug?
- How would you make it multi-tenant?

### Deep dive: system design answers that use your own projects

Your projects are evidence. Use them inside design answers, not only in "tell me about a project".

**Pattern: "Here is the general design — and here is what I learned building it."**
- Asked "How would you deploy a containerized service on AWS?" → describe the general answer (ALB, ECS/EKS, IaC, CI/CD with OIDC, scans, blue/green), then add: "In P1 I hit the NAT-gateway cost problem and moved ECR/S3 traffic to VPC endpoints; it cut the bill by about a third."
- Asked "How do you make an LLM feature reliable?" → evals, guardrails, tracing, fallbacks; then: "In P1 my CI gate blocked a prompt change that dropped faithfulness from 0.92 to 0.84."
- Asked about MLOps → "In P3 the pipeline registers a model only if R² passes a threshold, and the endpoint rollout uses mirrored traffic before a 10% split."

**Have your numbers ready (fill them in as you build):** p95 latency; hit rate@5 and faithfulness; cost per month and per 1,000 requests; deployment time; how many failure scenarios P2 diagnosed correctly.

**Follow-up questions to rehearse for P1:**
1. Why Fargate and not EKS or Lambda? (Simple ops for one service; long-running HTTP; Lambda cold starts and 15-min limit for ingestion; EKS when there are many services or a platform team.)
2. Why pgvector? (ADR: existing Postgres, SQL filters, small scale; revisit at 5M vectors.)
3. What breaks first at 100× traffic? (Bedrock quotas → cross-region inference/provisioned throughput; the RDS instance → read replicas or OpenSearch for retrieval; generation cost → caching and model routing.)
4. Biggest cost item and how you reduced it.
5. The hardest bug and how you found it.
6. How to make it multi-tenant (tenant ID from the token, RLS or per-tenant filters at retrieval, per-tenant quotas, cost per tenant).

### Steps

1. Write the 3-minute answer for **P1** and for **P3** in `interview/project-stories.md` (create the folder in this repo).
2. Say each answer aloud 3 times, recorded. Cut to 3 minutes.
3. Write short answers to the 6 follow-up questions for P1.
