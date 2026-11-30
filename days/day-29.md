# Day 29 — Mon 28 Dec — Full mock interviews · AIP-C01 final review · LinkedIn certs

> Week 4: Interview mode · AIP-C01 exam TOMORROW

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIP-C01 final review |
| 10:00–12:30 | Interview prep: 3 full mock interviews |
| 13:30–15:30 | Project: add certifications to LinkedIn |
| 16:00–17:00 | Light review only |
| 22:00 | Sleep |

---

## 1. Interview prep — 3 full mock interviews (back to back)

Ask a friend, use a mock-interview platform, or record yourself with a timer.

<!-- deep:interview:start -->
### Deep dive: how to run a useful mock interview

**Set it up like the real thing.** A timer, a shared editor or whiteboard tool, camera on, no notes. If you practise alone, record video and watch it back at 1.5× speed.

**Coding mock.** Before coding, restate the problem, ask about edge cases, and give a brute-force idea with its complexity; then improve. While coding, narrate. After coding, test with a normal case, an edge case (empty input, one element, duplicates) and state the final complexity. Grade yourself on: correctness, communication, complexity analysis, testing.

**Design mock.** Use the 7-step method; draw 5–8 boxes; put numbers on the board; spend most time on the deep dive the interviewer chooses; end with trade-offs. Grade: requirements clarity, estimates, sensible components, depth, trade-offs.

**Behavioral mock.** Two STAR stories + "tell me about yourself" + a project deep dive. Grade: specific actions, numbers, ownership, length (under 2 minutes per story).

**After each mock.** Write the 3 weakest moments and a better answer for each in `weak-answers.md`. One focused improvement per mock beats vague "do better".
<!-- deep:interview:end -->

### Mock A — coding (45 minutes)
- 2 problems: 1 medium (arrays/hash maps or sliding window), 1 practical (parse a log file and report the top 5 error codes by count; or write a retry decorator with exponential backoff).
- Talk while you code. State the time and space complexity. Test with edge cases.

### Mock B — system design (45 minutes)
- Pick one you have not done aloud yet: "Design a multi-region rate limiter" or "Design an LLM gateway for 50 internal teams" (auth, quotas, routing, fallbacks, logging, cost per team).
- Use the 7-step method from Day 22.

### Mock C — behavioral + project deep dive (30 minutes)
- "Tell me about yourself" → 2 STAR stories → a P1 deep dive with follow-up questions → "Why this company?"

### After the mocks
- Write the 3 weakest moments in `weak-answers.md` with a better answer.

---

## 2. Certification — AIP-C01 final review

<!-- deep:cert:start -->
### Deep dive: AIP-C01 — the night-before checklist

- Reread your one-page-per-domain sheets and the requirement → feature map. No new topics.
- Remember the format: 65 scored + 10 unscored questions, 180 minutes, pass at 750, compensatory scoring (you need the overall score, not every domain).
- Time plan: ~2.5 minutes per question; past question 35 at 90 minutes; 15 minutes for flagged questions at the end.
- Method for every question: qualifier → constraints → predict → eliminate → choose. Long scenarios: read slowly; underline numbers and "must" statements.
- Logistics: system check done, ID ready, quiet room, desk clear, water, join 30 minutes early.
- Sleep. A rested mind reads long scenarios much better than a crammed one.
<!-- deep:cert:end -->

### Steps

1. Read `weak-answers.md` for AIP-C01 aloud.
2. Read the requirement → feature map from Days 22 and 27.
3. Quick facts to remember:
   - 65 scored + 10 unscored, 180 minutes, pass 750, compensatory scoring.
   - Domain weights: 31 / 26 / 20 / 12 / 11.
4. Exam plan: about 2.5 minutes per question. After 90 minutes you should be past question 35. Flag and move on; keep 15 minutes for flagged questions.
5. Test the OnVUE system check. **Stop by 17:00.**

---

## 3. Project — add certifications to LinkedIn

### Steps

1. Add **AIF-C01** and **AI-300** under Licenses & Certifications, with the credential links.
2. Fill the **skills** field for each one (this is what recruiter search reads): for example "Amazon Bedrock, RAG, Prompt Engineering, Responsible AI" and "Azure Machine Learning, MLflow, MLOps, GitHub Actions, Bicep, Microsoft Foundry".
3. Update the headline and the About section with the 3 projects.
4. Turn on "Open to work" for recruiters only, with your target titles and Pune.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Cost-aware architecture (unit economics)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d29-1-cost-aware-architecture-unit-economics.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d29-1-cost-aware-architecture-unit-economics.html)

**The problem.** "The AWS bill is ₹12 lakh a month" tells you nothing about whether the system is efficient. If traffic doubled and cost rose only 20%, that is good. Unit economics measures **cost per unit of business value** and makes cost a design input.

**How it works**
1. Choose the **unit**: cost per 1,000 requests, per active customer, per order, per 1,000 LLM answers, per GB processed.
2. **Allocate** costs to the product/feature: tags (`team`, `service`, `feature`), separate accounts, Kubernetes cost allocation (Kubecost/Split Cost Allocation Data), Bedrock application inference profiles.
3. **Compute** unit cost = allocated cost / units, per day or month; track the trend.
4. **Break it down** by component to find the biggest term.
5. **Design for a target:** "≤ ₹1 per 1,000 answers" drives choices (model size, caching, batch, storage tier).
6. Review in the same meetings as performance and reliability.

**Worked example — the RAG assistant (P1).** 30,000 answers/day.
- Monthly: generation $810, embeddings/retrieval $60, ECS + RDS $250, NAT + data transfer $120, logs $60 → $1,300 / 900k answers = **$1.44 per 1,000 answers**.
- Generation is 62%. Route 60% of simple questions to a smaller model (5× cheaper) and add a semantic cache (25% hits): generation → ~$300.
- Replace NAT for S3/ECR traffic with VPC endpoints: −$80.
- New unit cost ≈ **$0.80 per 1,000** — 44% lower, with the same eval scores.

**On AWS / Azure**
- Cost Explorer, Cost and Usage Report (CUR) + Athena, Cost Categories, Budgets, Cost Anomaly Detection, Compute Optimizer; Bedrock application inference profiles for per-app LLM cost.
- Azure Cost Management + tags, budgets, Advisor.

**Trade-offs and common mistakes**
- Allocation is never perfect (shared costs) — agree on a simple, consistent rule.
- Mistake: optimizing the biggest **line item** instead of the biggest **lever** for the unit.
- Mistake: cutting cost in ways that break quality — always check SLOs and evals after a change.

**Interview Q&A**
- *Q: How do you approach cloud cost optimization?* A: Make it visible per team and per unit, find the biggest drivers, apply levers (rightsizing, commitments, Spot, storage tiers, architecture changes, model routing), and track unit cost over time.
- *Q: What is the cost of your project?* A: Have a real number: cost per month and per unit, the biggest component, and what you did to reduce it.

### 4.2 Data lifecycle and tiering

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d29-2-data-lifecycle-and-tiering.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d29-2-data-lifecycle-and-tiering.html)

**The problem.** Logs, backups, documents and data lakes grow forever. Storing everything on the fastest tier is expensive, and keeping data longer than needed is also a compliance risk. Data lifecycle management puts each piece of data on the right tier for the right time, and deletes it on schedule.

**How it works**
1. **Classify** data by how often it is read and how fast it must be available:
   - **Hot:** read often, needs ms access (recent logs for incidents, active user data).
   - **Warm:** read sometimes (last quarter's logs, older documents).
   - **Cold/archive:** rarely read, for compliance or history (minutes to hours to restore).
2. **Retention rules** from business and legal needs: for example logs 1 year, financial records 8 years, personal data only while needed.
3. **Automate** transitions and expiry with lifecycle policies — never manual cleanups.
4. **Protect** important data: versioning, Object Lock (WORM) for backups, backup copies in another account/region.
5. **Delete** on schedule (and honour deletion requests).

**Worked example — application logs, 2 TB/month.**
- Hot: CloudWatch Logs for 14 days (fast queries in incidents).
- Warm: export to S3 Standard-IA (query with Athena) until day 90.
- Cold: S3 Glacier Flexible Retrieval until day 365, then delete.
- Rough effect: instead of keeping 24 TB a year in the hot tier, ~1 TB stays hot and the rest is on tiers that cost a fraction — often a 70–90% saving on log storage, and expired data is gone automatically.

**On AWS / Azure**
- S3 storage classes + Lifecycle rules, S3 Intelligent-Tiering (automatic for unknown patterns), CloudWatch Logs retention settings, AWS Backup lifecycle (cold storage), S3 Object Lock, Glacier Deep Archive.
- Azure Blob access tiers (Hot, Cool, Cold, Archive) + lifecycle management, Log Analytics retention + archive.

**Trade-offs and common mistakes**
- Colder tiers have retrieval costs, minimum storage durations and delays — do not archive data you read weekly.
- Mistake: "infinite retention" set by default in log groups.
- Mistake: lifecycle on the bucket but not on old **versions** (noncurrent versions keep growing).

**Interview Q&A**
- *Q: How would you reduce storage cost for logs?* A: Short hot retention, export to object storage with tiered lifecycle rules, compress and partition for Athena, drop noisy debug logs at the source.
- *Q: When use Intelligent-Tiering?* A: When access patterns are unknown or change; it moves objects automatically for a small monitoring fee per object.

---

## 5. DSA — Mock coding round

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- The coding practice today is Mock A (see section 1). No extra problems.

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Cost-aware architecture (unit economics); Data lifecycle and tiering (explain each aloud in 1 minute)
<!-- extras-tasks:end -->
- [ ] Mock A: coding (45 minutes)
- [ ] Mock B: system design (45 minutes)
- [ ] Mock C: behavioral + project deep dive (30 minutes)
- [ ] Write the 3 weakest moments with better answers
- [ ] AIP-C01: read weak answers and the feature map aloud
- [ ] AIP-C01: exam time plan; OnVUE system check
- [ ] LinkedIn: add AIF-C01 and AI-300 with skills
- [ ] LinkedIn: headline, About, Open to work
- [ ] Stop by 17:00, sleep by 22:00

## Resources

- LinkedIn certifications: https://www.linkedin.com/help/linkedin/answer/a567169
- Pearson VUE OnVUE (AWS): https://home.pearsonvue.com/aws/onvue
