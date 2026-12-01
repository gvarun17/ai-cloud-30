# Day 29 — Cost-aware architecture (unit economics) · Data lifecycle and tiering

> [← Day 28](day-28.md) · [Day 29 plan](../daily-plan/day-29.md) · [Day 30 →](day-30.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Cost-aware architecture (unit economics)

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

## 2. Data lifecycle and tiering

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
