# Day 28 — AWS Well-Architected Framework · Architecture Decision Records (ADRs)

> [← Day 27](day-27.md) · [Day 28 plan](../daily-plan/day-28.md) · [Day 29 →](day-29.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. AWS Well-Architected Framework

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d28-1-aws-well-architected-framework.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d28-1-aws-well-architected-framework.html)

**The problem.** In a design review or interview, it is easy to focus on features and forget security, cost or operations. The AWS Well-Architected Framework is a checklist of six areas (pillars) that a good design must cover.

**The six pillars (with the questions to ask)**
1. **Operational excellence:** Can we deploy safely and often (IaC, CI/CD, small changes)? Do we have runbooks, dashboards, alarms and post-incident reviews?
2. **Security:** Least-privilege identity, traceability (logs), protection at every layer, data encrypted in transit and at rest, prepared incident response.
3. **Reliability:** Multi-AZ, automatic recovery, tested backups and DR, quotas, change management, scaling for demand.
4. **Performance efficiency:** Right resource types and sizes, caching, CDNs, measure and load test, use managed and serverless services where they fit.
5. **Cost optimization:** Pay only for what you use, rightsizing, Savings Plans/Spot, storage tiers, cost visibility per team and per unit.
6. **Sustainability:** Use resources efficiently (high utilization, Graviton, managed services), reduce data movement and storage, choose regions with care.

**How to use it — worked example: review of P1 (the RAG platform)**
- Ops: Terraform + CI/CD ✓; runbook for "eval score dropped" ✗ → add.
- Security: OIDC, private subnets, guardrails ✓; KMS customer-managed key for the docs bucket ✗ → add.
- Reliability: ECS across 2 AZs ✓; RDS is single-AZ ✗ → Multi-AZ in prod; Bedrock throttling → add retries + cross-region inference.
- Performance: p95 2.4 s; generation dominates → streaming + a smaller model for simple questions.
- Cost: NAT gateway is 40% of the bill → VPC endpoints.
- Sustainability: Graviton tasks; scale to fewer tasks at night.

**On AWS / Azure**
- AWS Well-Architected Tool (free reviews, lenses for Serverless, SaaS, GenAI, ML).
- Azure Well-Architected Framework: five pillars (reliability, security, cost optimization, operational excellence, performance efficiency) + Azure Advisor.

**Trade-offs and common mistakes**
- Pillars pull against each other (multi-region reliability vs cost). Make the trade-off explicit and tie it to business needs.
- Mistake: treating the review as a one-time document instead of a regular practice.

**Interview Q&A**
- *Q: How would you review an existing architecture?* A: Walk the six pillars with the team, list high-risk issues, prioritize by business impact, and track fixes — and repeat after big changes.
- *Q: Give a trade-off between two pillars.* A: Multi-region active-active improves reliability but roughly doubles cost and adds operational complexity; for many systems, multi-AZ plus warm standby is the better balance.

## 2. Architecture Decision Records (ADRs)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d28-2-architecture-decision-records-adrs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d28-2-architecture-decision-records-adrs.html)

**The problem.** A year later, nobody remembers **why** the team chose pgvector over OpenSearch, or why the service is synchronous. New engineers repeat old debates or undo good decisions. Architecture Decision Records (ADRs) keep the reasons.

**How it works**
1. An ADR is a **short markdown file** (one page) in the repo: `docs/adr/0003-vector-store.md`.
2. Standard sections:
   - **Title and status:** Proposed / Accepted / Superseded by ADR-0009.
   - **Context:** the problem, constraints, requirements and forces (scale, budget, team skills, deadlines).
   - **Options considered:** 2–4 options with pros and cons.
   - **Decision:** what we chose, in one or two sentences.
   - **Consequences:** what becomes easier, what becomes harder, risks, and when to revisit.
3. ADRs are **immutable**: to change a decision, write a new ADR that supersedes the old one.
4. Review ADRs in pull requests like code.

**Worked example — ADR-0003: Vector store for P1**
- Context: 50k documents → ~1M chunks, filters by team and date, a small budget, Postgres already in use, one engineer.
- Options: (A) pgvector on the existing RDS; (B) OpenSearch Serverless; (C) a managed vector DB (Pinecone).
- Decision: A — pgvector with HNSW.
- Consequences: no new service to run; SQL filters and joins; hybrid search with Postgres full-text. Limits: memory on the RDS instance; revisit at 5M vectors or if p95 retrieval > 100 ms.

**On AWS / Azure**
- Tool-agnostic. Keep ADRs next to the code (or in a docs site). AWS Prescriptive Guidance and the Azure Well-Architected guidance both recommend ADRs.

**Trade-offs and common mistakes**
- Small cost (30 minutes per decision); high value in onboarding, audits and interviews.
- Mistake: ADRs only for big decisions after the fact — write them when the decision is made.
- Mistake: no "revisit when" condition.

**Interview Q&A**
- *Q: How do you document architecture decisions?* A: ADRs in the repo: context, options, decision and consequences, reviewed in PRs and superseded rather than edited.
- *Q: Tell me about a technical decision you made.* A: Use your ADR structure as the answer: the context, the options you weighed, why you chose one, and what you would revisit — it is a ready-made STAR answer.
