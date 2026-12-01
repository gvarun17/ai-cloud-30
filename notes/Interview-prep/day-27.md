# Day 27 — troubleshooting scenarios

> [← Day 26](day-26.md) · [Day 27 plan](../daily-plan/day-27.md) · [Day 28 →](day-28.md) · [Interview prep index](README.md)

### A fixed debug method (say it at the start of every answer)

1. **Scope:** who is affected, since when, what changed (deploys, config, traffic, dependencies)?
2. **Stop the bleeding:** roll back, fail over, scale out, or turn off a feature flag — before the full root cause.
3. **Follow the request path:** DNS → CDN → load balancer → app → dependencies → database. Check each layer's metrics and logs.
4. **Form a hypothesis, test it, repeat.**
5. **Fix, verify with metrics, and write a blameless postmortem** with action items.

### Practice: 10 scenarios (time each answer; aim for 3–4 minutes)

| # | Scenario | Key checks |
| --- | --- | --- |
| 1 | Pod in CrashLoopBackOff after a deploy | `logs --previous`, `describe` (exit code, OOMKilled), config/secret changes, probes; roll back |
| 2 | ALB returns 502 | Target health, app listening on the right port, app crashes, keep-alive timeout mismatch, security groups |
| 3 | ALB returns 504 | App slower than the idle timeout, slow DB queries, a dependency hanging, thread pool exhaustion |
| 4 | p95 latency doubled, no errors | Recent deploy, DB slow queries/locks, cache hit rate, GC pauses, noisy neighbor, CPU throttling, a dependency |
| 5 | AWS bill up 40% this month | Cost Explorer by service/tag; NAT data processing, cross-AZ traffic, logs volume, forgotten resources, missing Savings Plans |
| 6 | RAG bot hallucinates more after a docs migration | Ingestion and parsing errors, sync status, chunk counts, retrieval results for failing questions, embedding model change |
| 7 | Bedrock calls fail with ThrottlingException at peak | Quotas, retries with jitter, cross-region inference, provisioned throughput, caching |
| 8 | Terraform apply wants to destroy and recreate a database | A forced-replacement attribute changed; `count` index shift; use `moved`, `ignore_changes`, `prevent_destroy` |
| 9 | Disk full on a node | `df -h`, `du`, container logs, image cache (`crictl rmi --prune`), log rotation; inodes |
| 10 | Intermittent DNS failures in Kubernetes | CoreDNS load and replicas, `ndots` setting, conntrack table, node-local DNS cache |

### Deep dive: how to answer troubleshooting questions like a senior engineer

Interviewers care less about the final cause than about **how you search**. Use the same structure every time, and talk while you think.

**1. Clarify and scope (1 minute).** What exactly fails (errors, latency, partial)? For whom (all users, one region, one tenant)? Since when? What changed (deploy, config, traffic, dependency, certificate expiry)?

**2. Mitigate first.** If users are hurting: roll back the recent change, fail over, scale out, or disable a feature flag — **then** find the root cause. Saying this shows production experience.

**3. Follow the request path with evidence.** Metrics (where did the error/latency start?), traces (which hop?), logs (why?). Check the layers in order: DNS → CDN → load balancer → service → dependencies → data store → infrastructure (nodes, disks, network).

**4. Hypothesis → test → narrow.** "If it's the DB, I'd expect high query latency and connection waits — let me check." Rule things out quickly.

**5. Fix, verify, prevent.** Confirm with metrics that the symptom is gone. Then a blameless postmortem: timeline, root cause, contributing factors, and action items (alerts, tests, guardrails) so it cannot happen the same way again.

**Worked example (ALB 504s after a deploy).** Scope: all users, checkout only, since the 14:05 deploy. Mitigate: roll back → 504s stop (confirms the deploy). Root cause: the new version calls a pricing API synchronously with a 60 s timeout; the pricing API is slow; requests exceed the ALB's idle timeout. Fix: 2 s timeout + circuit breaker + cached prices; add a latency SLO alert and a load test for checkout in CI.

### Questions to answer aloud

Pick 5 scenarios at random and answer each with the fixed method, recorded.
