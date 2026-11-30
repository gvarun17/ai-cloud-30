# Day 23 — Tue 22 Dec — Cloud system design · AIP-C01 Domain 3 · P2 evals + traces

> Week 4: Interview mode · AIP-C01 exam in 7 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 Domain 3 (AI safety, security, governance) |
| 09:30–12:30 | Interview prep: cloud system design (HA + DR) |
| 13:30–16:00 | Project: P2 evals, traces and test scenarios |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — cloud system design: high availability and disaster recovery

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

### Questions to answer aloud

1. RTO vs RPO, with an example.
2. Pilot light vs warm standby: how do you choose?
3. How do you keep sessions working when an AZ fails?
4. How do you test a DR plan?

---

## 2. Certification — AIP-C01 Domain 3: AI Safety, Security, and Governance (20%)

### What to know

**Guardrails for Amazon Bedrock (in depth)**
- **Content filters:** hate, insults, sexual, violence, misconduct, and **prompt attack**; strength levels for input and output; text and image.
- **Denied topics:** describe a topic in natural language with examples.
- **Word filters:** custom words and a managed profanity list.
- **Sensitive information filters:** PII types (block or mask) and custom regex.
- **Contextual grounding check:** scores grounding (is the answer supported by the source?) and relevance (does it answer the query?) against thresholds — for RAG and summaries.
- **Automated reasoning checks:** check answers against formal rules written from your policy documents.
- Apply with the model call (`guardrailConfig`), to agents and Knowledge Bases, or alone with the **ApplyGuardrail** API (works with any model, including non-Bedrock).
- Versions: test a working draft, then publish a version for production.

**Security**
- IAM: least privilege on `bedrock:InvokeModel` with model ARNs; condition keys; separate roles for apps, agents and customization jobs.
- Network: VPC endpoints; customization and agent Lambdas in a VPC.
- Data: KMS CMKs; invocation logging with restricted, encrypted log groups.
- Prompt injection defense in agents and RAG (see Day 18).
- **SCPs** to block unapproved models or regions across accounts.

**Governance and responsible AI**
- **SageMaker Model Cards** and model registry for documentation and approvals.
- **CloudTrail** for every Bedrock API call; **Config** rules; **Audit Manager** frameworks for GenAI.
- **Bedrock evaluations** (automatic, human, LLM-as-a-judge) before release.
- Watermark detection for Amazon image models; AI service cards.
- Human review (A2I) for high-risk outputs.

### Self-check

1. A RAG summary must never include claims that are not in the source. Which guardrail feature?
2. You use a self-hosted model on EKS but want Bedrock's content filters. How?
3. Block all teams from using models that are not approved, in every account. How?
4. Mask phone numbers in responses but block credit card numbers. Where do you set this?
5. Who called which model, from which role, and when? Which service?

<details><summary>Answers</summary>

1. Contextual grounding check. 2. The ApplyGuardrail API. 3. An SCP (deny `bedrock:InvokeModel` on non-approved model ARNs). 4. Sensitive information (PII) filters in the guardrail (mask vs block). 5. CloudTrail.
</details>

---

## 3. Project — P2 evals, traces and test scenarios

### Lab steps

1. Create `evals/scenarios.yaml` with 8 broken-app scenarios: bad image tag, missing ConfigMap key, OOMKilled, failing liveness probe, wrong Service selector, NetworkPolicy blocks traffic, PVC pending, CPU throttling.
2. For each scenario, write the **expected root cause** keywords.
3. Script `evals/run.py`: deploy the scenario on kind → run `/investigate` → score:
   - Root cause correct (LLM-as-a-judge against the expected cause, 0/1).
   - Steps used, tokens used, total time.
   - No write action attempted (must be 100%).
4. Add tracing with **Langfuse** or **LangSmith** (or OpenTelemetry to X-Ray): one trace per investigation, one span per node and tool call.
5. Put the results table in the README: accuracy, average steps, average tokens, average cost per investigation.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Multi-region active-active

- **What:** Both regions serve traffic and accept writes. Data replicates both ways (DynamoDB global tables, Aurora Global Database for one writer).
- **When / trade-off:** Near-zero RTO and lower latency for global users. Write conflicts need a rule (last writer wins, CRDTs, or single-writer per key).
- **Say it in an interview:** "Active-active reads everywhere, but each customer's writes go to a home region."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-1-multi-region-active-active.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-1-multi-region-active-active.html)

### 4.2 Leader election and consensus

- **What:** Raft/Paxos let a cluster agree on one leader and one order of changes (etcd, ZooKeeper, Consul). A majority (quorum) must agree.
- **When / trade-off:** Gives strong consistency for small, critical state. A cluster of 2N+1 nodes survives N failures.
- **Say it in an interview:** "etcd needs a quorum, so I run 3 or 5 members across AZs."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-2-leader-election-and-consensus.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-2-leader-election-and-consensus.html)

---

## 5. DSA — Intervals

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d23-intervals.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d23-intervals.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Sort by start time first.
- Merge when the next start ≤ the current end.
- Greedy by end time to remove the fewest intervals.

**Practice**

| Problem | Level |
| --- | --- |
| [Merge Intervals](https://leetcode.com/problems/merge-intervals/) | Medium |
| [Insert Interval](https://leetcode.com/problems/insert-interval/) | Medium |
| [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Multi-region active-active; Leader election and consensus (explain each aloud in 1 minute)
- [ ] DSA (Intervals): Merge Intervals, Insert Interval, Non-overlapping Intervals
<!-- extras-tasks:end -->
- [ ] Study single-region HA and the 4 DR strategies (RTO/RPO/cost)
- [ ] Design the HA web app with a DR plan in 45 minutes, aloud and recorded
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01 Domain 3: Guardrails in depth (filters, grounding, automated reasoning, ApplyGuardrail)
- [ ] AIP-C01 Domain 3: IAM, network, data protection, SCPs, governance tools
- [ ] Answer the 5 self-check questions
- [ ] AIP-C01: 2 hours of the Skill Builder prep plan
- [ ] P2: 8 scenarios with expected root causes
- [ ] P2: eval runner with accuracy, steps, tokens, time and the no-write check
- [ ] P2: tracing for each investigation
- [ ] P2: results table in the README

## Resources

- AWS DR whitepaper: https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html
- Guardrails contextual grounding: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-contextual-grounding-check.html
- Langfuse: https://langfuse.com/docs
