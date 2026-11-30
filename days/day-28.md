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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 AWS Well-Architected Framework

- **What:** Six pillars: operational excellence, security, reliability, performance efficiency, cost optimization, sustainability.
- **When / trade-off:** A checklist to review any design. Interviewers like answers that touch several pillars.
- **Say it in an interview:** "Let me check this design against reliability, security and cost."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d28-1-aws-well-architected-framework.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d28-1-aws-well-architected-framework.html)

### 4.2 Architecture Decision Records (ADRs)

- **What:** Short documents that record one decision: context, options, decision, consequences.
- **When / trade-off:** Keeps the "why" for future engineers. Cheap to write; valuable in reviews and interviews.
- **Say it in an interview:** "I wrote an ADR for pgvector vs OpenSearch; here are the trade-offs."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d28-2-architecture-decision-records-adrs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d28-2-architecture-decision-records-adrs.html)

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
