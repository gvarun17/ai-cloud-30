# Day 28 — Sun 27 Dec — Behavioral round · AIP-C01 weak domains (light) · Tear down unused AWS

> Week 4: Interview mode · AIP-C01 exam in 2 days · Sunday: evening off

## Time blocks

| Time | Block |
| --- | --- |
| 08:00–10:00 | Certification: AIP-C01 weak domains (light) |
| 10:30–13:00 | Interview prep: behavioral round |
| 14:00–16:00 | Project: tear down unused AWS resources |
| Evening | Off (rest) |

---

## 1. Interview prep — the behavioral round

### STAR format

- **Situation** (2–3 sentences): the context.
- **Task:** your responsibility.
- **Action** (most of the time): what **you** did, step by step. Say "I", not "we".
- **Result:** numbers, and what you learned.
- Keep each story under **2 minutes**.

### Write 6 stories from Capital One (and earlier work)

| # | Theme | Questions it answers |
| --- | --- | --- |
| 1 | A production outage you handled | "Tell me about a time under pressure", "a mistake" |
| 2 | A migration (to cloud, to Kubernetes, to IaC) | "A large project", "ambiguity" |
| 3 | A cost saving | "Impact", "ownership" |
| 4 | An automation that saved team time | "Initiative", "efficiency" |
| 5 | A disagreement with a colleague or manager | "Conflict", "influence without authority" |
| 6 | A failure and what you changed after | "Failure", "learning" |

### "Tell me about yourself" (90 seconds)

1. Now: "I'm a Cloud/DevOps engineer with 5–6 years on AWS, Kubernetes and Terraform."
2. Past highlight: the strongest result from Capital One (with a number).
3. Recent: "In the last month I built three production-style GenAI and MLOps projects and earned AIF-C01 and AI-300."
4. Why this role: link it to the company's needs.

### Explaining the career break (30 seconds, calm and positive)

"My contract at Capital One ended in mid-2026, and I moved to Pune. I used the time to upskill in GenAI and MLOps on purpose: I built three deployed projects and earned two certifications. I'm ready to bring that, plus my platform experience, to a full-time team."

### Salary and questions to ask

- Know your range before the call (market data for the role and city). Give a range; let them share their band first when you can.
- Questions to ask: "What does success look like in the first 90 days?", "How do teams deploy today?", "What is the biggest platform problem right now?", "How does the team use AI in production?"

<!-- deep:interview:start -->
### Deep dive: behavioral answers that show seniority

**What interviewers look for:** ownership, judgement under pressure, collaboration, learning from mistakes, and measurable impact. STAR is the container; the content must show these traits.

**Make the Action part specific.** Weak: "We fixed the outage." Strong: "I declared the incident, rolled back the release within 8 minutes, then found that a config change disabled connection pooling. I added a config validation test to the pipeline and a canary step, which caught two similar changes later."

**Numbers make stories credible.** Time to recover, % cost saved, deploy frequency before/after, number of teams helped, incidents reduced.

**Prepare variants.** One story can answer several questions (a migration story covers "large project", "ambiguity", "influencing others"). Map your 6 stories to the common questions in a table.

**Failure stories are a test of honesty.** Choose a real mistake with real impact, own your part without blaming others, and spend most of the time on what you changed afterwards.

**"Tell me about yourself" structure (90 s):** present (role and strengths) → past (one big result) → recent (projects and certifications) → future (why this role). End with a sentence that connects to the company's needs.

**The career-break answer** works best short and confident, followed by evidence: "I used the time deliberately — three deployed projects and two certifications — and I'm ready to bring that plus 5–6 years of platform experience to your team."
<!-- deep:interview:end -->

---

## 2. Certification — AIP-C01 weak domains (light)

- 2 hours only. Re-read the requirement → feature map and `weak-answers.md`.
- No new topics today.

---

## 3. Project — tear down unused AWS resources

### Steps

1. Destroy anything you do not need for demos: EKS cluster, NAT gateway (switch P1 back to `enable_nat_gateway = false` if you can), test Knowledge Bases and vector stores, old ECR images, extra log groups.
2. Keep P1 live at a low cost, or keep the IaC ready to recreate it in 15 minutes for interviews.
3. Azure: delete the online endpoint and stop the compute instance; keep the workspace (low cost) or delete the resource group.
4. Check Cost Explorer and the Azure cost view. Write the final monthly cost in each README.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 AWS Well-Architected Framework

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

### 4.2 Architecture Decision Records (ADRs)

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

---

## 5. DSA — Review (light day)

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Solve again, without notes, the 3 problems you marked as hardest this month.

**Practice**

| Problem | Level |
| --- | --- |
| Redo: your 3 hardest problems | Review |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: AWS Well-Architected Framework; Architecture Decision Records (ADRs) (explain each aloud in 1 minute)
- [ ] DSA (Review (light day)): Redo: your 3 hardest problems
<!-- extras-tasks:end -->
- [ ] Write 6 STAR stories; record each under 2 minutes
- [ ] Write and record "tell me about yourself" (90 seconds)
- [ ] Write and record the career-break answer (30 seconds)
- [ ] Prepare the salary range and 4 questions to ask
- [ ] AIP-C01: light review of the map and weak answers (2 hours)
- [ ] Tear down unused AWS and Azure resources
- [ ] Write the final monthly cost in each README
- [ ] Rest in the evening

## Resources

- STAR method: https://www.themuse.com/advice/star-interview-method
