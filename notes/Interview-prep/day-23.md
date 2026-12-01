# Day 23 — cloud system design: high availability and disaster recovery

> [← Day 22](day-22.md) · [Day 23 plan](../daily-plan/day-23.md) · [Day 24 →](day-24.md) · [Interview prep index](README.md)

### What to know

**Highly available web app on AWS (one region)**
- Route 53 → CloudFront (+ WAF) → ALB across 3 AZs → ECS/EKS/ASG across 3 AZs → Aurora (Multi-AZ, 1 writer + readers) + ElastiCache (Multi-AZ) → S3.
- Stateless app tier; sessions in ElastiCache or DynamoDB.
- Health checks at every layer; auto scaling on a target metric.
- Async work through SQS with DLQs.
- Secrets in Secrets Manager; KMS encryption; private subnets for app and data.

**Disaster recovery strategies**

| Strategy | RTO / RPO | Cost | How |
| --- | --- | --- | --- |
| Backup and restore | Hours / hours | Lowest | AWS Backup, cross-region copies; IaC to rebuild |
| Pilot light | Tens of minutes / minutes | Low | Data replicated (Aurora Global DB, S3 CRR); core infra off or minimal |
| Warm standby | Minutes / seconds–minutes | Medium | A scaled-down full copy running in region 2 |
| Multi-site active/active | ~0 / ~0 | Highest | Both regions serve traffic; DynamoDB global tables; Route 53 latency/failover |

- **RTO:** how long you can be down. **RPO:** how much data (time) you can lose.
- Test DR regularly (game days). An untested DR plan is not a plan.
- Failover: Route 53 health checks + failover records, or Application Recovery Controller for controlled failover.

### Practice: design a highly available web app with a DR plan (45 minutes, aloud)

Requirements: an e-commerce API, 2,000 RPS at peak, p95 < 200 ms, 99.95% availability, RPO 1 minute, RTO 15 minutes.

Cover: the single-region HA design; the DR choice (warm standby fits RPO 1 min / RTO 15 min); Aurora Global Database (typical replication lag under 1 second); S3 cross-region replication; IaC to scale region 2; a DNS failover plan; the runbook; and the cost trade-off.

### Deep dive: choosing a disaster-recovery strategy with the business

**Start with the business, not the technology.** Ask: what does one hour of downtime cost? How much data loss is acceptable? Then set **RTO** (maximum time to restore service) and **RPO** (maximum data loss, in time) per system. Payments might need RTO 15 min / RPO ~0; an internal report might accept RTO 24 h / RPO 24 h.

**Match the strategy to RTO/RPO and budget.**
- **Backup & restore** (RTO hours, RPO hours): AWS Backup with cross-region copies; IaC to rebuild. Cheapest. Test restores!
- **Pilot light** (RTO tens of minutes, RPO minutes): data replicated continuously (Aurora Global Database, S3 CRR, DynamoDB global tables); minimal core infrastructure in the DR region; compute is created on failover by IaC/ASG.
- **Warm standby** (RTO minutes, RPO seconds): a smaller full copy running in DR; scale up on failover.
- **Multi-site active/active** (RTO ~0, RPO ~0–seconds): both regions serve traffic (Day 23 concept).

**The parts people forget.** DNS/traffic failover (Route 53 failover records, ARC routing controls); **secrets, certificates, AMIs and container images** in the DR region; **quotas** in the DR region (can you launch 200 instances there?); data stores that are not replicated (Elasticsearch, Redis); third-party allow-lists that include only primary-region IPs; and the **runbook** — who decides to fail over, and how to fail back.

**Testing.** Quarterly game days: fail over a non-critical service for real, measure the actual RTO and RPO, update the runbook. AWS Resilience Hub can assess RTO/RPO against policies; FIS can inject failures.

**Worked answer.** "For an e-commerce API with RTO 15 min / RPO 1 min, I'd use warm standby: Aurora Global Database (typically under 1 s lag), S3 CRR for assets, the app tier running at 20% in us-west-2 behind Route 53 failover with ARC controls, images replicated to ECR there, quotas raised, and a tested runbook. Cost is roughly +30–40%, versus ~2× for active-active."

### Questions to answer aloud

1. RTO vs RPO, with an example.
2. Pilot light vs warm standby: how do you choose?
3. How do you keep sessions working when an AZ fails?
4. How do you test a DR plan?
