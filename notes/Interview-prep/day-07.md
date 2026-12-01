# Day 07 — observability, FinOps and mock 1

> [← Day 06](day-06.md) · [Day 07 plan](../daily-plan/day-07.md) · [Day 08 →](day-08.md) · [Interview prep index](README.md)

### What to know

**The three signals**
- **Metrics:** numbers over time. Cheap to store. Good for alerts and dashboards.
- **Logs:** events with detail. Use structured JSON logs with a request ID.
- **Traces:** the path of one request across services (spans). Find where the time goes. OpenTelemetry is the standard; X-Ray, Datadog APM, Jaeger and Tempo are backends.

**Golden signals and methods**
- Four golden signals (Google SRE): latency, traffic, errors, saturation.
- RED (for services): rate, errors, duration.
- USE (for resources): utilization, saturation, errors.

**SLI, SLO and error budget**
- **SLI:** what you measure, for example "the % of requests that succeed in under 300 ms."
- **SLO:** the target, for example "99.9% over 30 days."
- **Error budget:** 100% − SLO. 99.9% over 30 days = about 43 minutes. While the budget remains, ship features. When it is spent, focus on reliability.
- **SLA:** a contract with customers, usually looser than the SLO.

**Alerts that do not cause fatigue**
- Page only on symptoms that hurt users (SLO burn rate), not on causes (CPU at 80%).
- Use multi-window burn-rate alerts (for example, fast burn over 1 hour and slow burn over 6 hours).
- Every page must be actionable and have a runbook link.
- Send non-urgent issues to tickets, not pages.

**FinOps levers**

| Lever | Example |
| --- | --- |
| Rightsizing | Compute Optimizer suggests smaller instances |
| Commitments | Savings Plans (compute), Reserved Instances (RDS) |
| Spot | Stateless workers, CI runners, batch |
| Storage tiers | S3 lifecycle to IA/Glacier, gp2 → gp3 |
| Schedules | Stop dev environments at night and weekends |
| Architecture | VPC endpoints instead of NAT for S3; Graviton instances; caching |
| Visibility | Cost allocation tags, Cost Explorer, budgets, anomaly detection |
| GenAI-specific | Smaller models, shorter prompts, caching, batch inference |

- Practice: show cost per unit (cost per 1,000 requests, cost per customer), not only the total bill.

### Deep dive: turning SLOs into alerts, and finding 30% in cloud savings

**SLOs in practice.** Start from the user: "checkout succeeds quickly". SLI = good requests / all requests, where good = HTTP status < 500 and latency < 300 ms. SLO = 99.9% over 30 days. Error budget = 0.1% = about 43 minutes of full outage, or many more minutes of partial failure. Decisions follow from the budget: if half is used in the first week, slow down risky releases.

**Burn-rate alerts.** Alerting on "CPU > 80%" pages people for things users do not feel. Alert on how fast the error budget burns instead. A burn rate of 1 uses the budget exactly in 30 days. A **fast-burn** alert (burn rate ~14 over 1 hour, confirmed over 5 minutes) catches outages — it would use 2% of the budget per hour. A **slow-burn** alert (burn rate ~6 over 6 hours) catches smaller ongoing problems. Both are symptom-based and actionable, with a runbook link. Non-urgent signals become tickets.

**Using the three signals together.** The burn-rate alert fires (metrics). You open a slow **trace** for checkout and see 2 s spent in the payments call. You jump to the **logs** for that trace ID and see "connection pool exhausted". Metrics told you *that*, traces told you *where*, logs told you *why*.

**Finding 30% savings — a method, not a guess.**
1. **Visibility:** Cost Explorer by service, then by tag (team/service). Without tags, you cannot assign cost.
2. **Biggest items first.** Typical findings: idle or oversized instances (Compute Optimizer), dev environments running nights and weekends, NAT gateway data processing (fix with VPC endpoints for S3/ECR/DynamoDB), cross-AZ chatter, gp2 volumes (→ gp3, ~20% cheaper), unattached EBS volumes and old snapshots, CloudWatch Logs with infinite retention, no Savings Plans for the steady base.
3. **Commitments last:** buy Savings Plans after rightsizing, or you commit to waste.
4. **Unit cost:** show cost per 1,000 orders before and after, so the savings are real and not just less traffic.

**Worked example.** A ₹10 lakh/month bill: dev schedules (−8%), rightsizing (−9%), NAT → endpoints (−5%), gp3 + snapshot cleanup (−3%), log retention (−3%), Savings Plans on the remaining base (−10% of what is left) → about 33% total, with no user impact.

### Mock 1 (60 minutes, timed)

Answer each question aloud in 2–3 minutes. Record yourself. Mark the weak ones in `weak-answers.md`.

1. Explain IAM policy evaluation.
2. Design a VPC for a 3-tier app across 2 AZs.
3. SG vs NACL.
4. ALB vs NLB.
5. RDS Multi-AZ vs read replicas.
6. What happens when you type a URL?
7. A private instance cannot reach the internet. Debug it.
8. Terraform state and locking.
9. How do you handle drift?
10. Make a Docker image small and safe.
11. kubectl apply: what happens inside the cluster?
12. CrashLoopBackOff: your steps.
13. Liveness vs readiness.
14. Pod permissions on EKS.
15. A CI/CD pipeline from commit to production.
16. Blue/green vs canary.
17. A leaked AWS key: first 15 minutes.
18. Metrics, logs and traces.
19. Define SLI, SLO and error budget with an example.
20. Cut the AWS bill by 30%: where do you look first?
