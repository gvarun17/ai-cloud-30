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

<!-- deep:interview:start -->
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
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: AIP-C01 Domain 3 — safety, security and governance

**Guardrails, configured deliberately.**
- **Content filters** per category (hate, insults, sexual, violence, misconduct) with strength per direction (input vs output), plus a **prompt attack** filter for inputs. Image content filters exist for supported models.
- **Denied topics:** natural-language definitions + example phrases ("investment advice").
- **Word filters:** custom terms, profanity list.
- **Sensitive information:** PII entity types with **BLOCK** or **ANONYMIZE (mask)**, and custom **regex** patterns (employee IDs).
- **Contextual grounding:** grounding and relevance thresholds — blocks answers not supported by the provided source (key for RAG/summarization).
- **Automated reasoning checks:** validate answers against formal policies derived from your documents.
- Use **versions** for production; attach to Converse calls, agents and Knowledge Bases; or call **ApplyGuardrail** to use the same policies for any model (including self-hosted or other providers).

**Identity and access.** Separate roles for the app, agents, Knowledge Base service roles and customization jobs. Scope `bedrock:InvokeModel` to specific model or inference-profile ARNs. Use **SCPs** or IAM conditions to deny unapproved models or regions across the organization. Use resource tags and ABAC where teams share accounts.

**Data protection.** KMS CMKs; VPC endpoints; encryption of invocation logs; least-privilege access to S3 data sources; PII detection before ingestion.

**Governance and responsible AI.** Model evaluation before release (and after changes); human review for high-risk outputs (A2I, or approvals in Step Functions); documentation (SageMaker Model Cards / your own model registry entries); **CloudTrail** for API audit, **Config** rules for configuration, **Audit Manager** for evidence; watermark detection for Amazon image models; clear user disclosure that content is AI-generated.

**Worked scenario.** "A healthcare company's assistant must never give diagnoses, must mask patient identifiers, must not answer beyond the provided clinical guidelines, and the same rules must apply to a model they host on SageMaker." → A guardrail with a denied topic (diagnosis), PII anonymize (with custom regex for patient IDs), contextual grounding thresholds; ApplyGuardrail for the SageMaker-hosted model; IAM scoped to approved models; CloudTrail + invocation logs encrypted with a CMK.
<!-- deep:cert:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Multi-region active-active

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-1-multi-region-active-active.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-1-multi-region-active-active.html)

**The problem.** One region can fail (rarely, but it happens), and users far from your region have high latency. Active-active runs the full system in two or more regions, all serving traffic at once.

**How it works**
1. **Routing:** Route 53 latency-based routing or Global Accelerator sends each user to the nearest healthy region.
2. **Stateless tiers** run in each region (same image, same IaC).
3. **Data** is the hard part:
   - **Multi-writer:** DynamoDB global tables / Cosmos DB multi-region writes. Each region accepts writes; changes replicate in ~1 s; conflicts resolved by **last writer wins** (or custom logic).
   - **Single writer per key:** each user/tenant has a **home region** where their writes go; other regions serve reads. No conflicts.
   - **Single global writer:** Aurora Global Database — one writer region, readers elsewhere (failover promotes a reader). Simpler, but writes from far regions are slow.
4. **Failover:** health checks remove a failed region; the others already run and have the data, so RTO ≈ minutes or less; RPO ≈ the replication lag (~1 s).

**Worked example.** A global SaaS in eu-west-1 and us-east-1 with DynamoDB global tables.
- A user in Berlin writes a document in eu-west-1; it is in us-east-1 within ~1 s.
- The same document is edited in both regions within 1 s: last writer wins, so one edit is lost. Fix: route each document's writes to its home region, or use version checks (conditional writes) and merge.
- eu-west-1 has an outage: Route 53 health checks fail; EU users go to us-east-1 (with +80 ms latency) — no data restore needed.

**On AWS / Azure**
- DynamoDB global tables, Aurora Global Database, S3 Cross-Region Replication, Route 53/Global Accelerator, Application Recovery Controller.
- Cosmos DB multi-region writes, Azure Front Door, geo-replicated Azure SQL.

**Trade-offs and common mistakes**
- Cost about 2× and much more complexity (data conflicts, testing failovers, global uniqueness).
- Mistake: "active-active" stateless tiers in front of a single-region database — that is not active-active.
- Mistake: never testing failover. Do game days.

**Interview Q&A**
- *Q: How do you handle write conflicts in active-active?* A: Avoid them (home region per user or tenant), detect them (version numbers, conditional writes), or resolve them (LWW for low-value data, CRDTs for counters/sets, app merge logic).
- *Q: Active-active or warm standby?* A: Active-active for near-zero RTO and global latency; warm standby (Day 23 interview notes) when minutes of RTO are acceptable and cost matters.

### 4.2 Leader election and consensus

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-2-leader-election-and-consensus.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-2-leader-election-and-consensus.html)

**The problem.** Several nodes must agree on one value (who is the leader, what the next log entry is) even when some nodes fail or messages are delayed. If two nodes both believe they are the leader (**split brain**), data is corrupted.

**How it works — Raft, simplified**
1. Each node is a **follower**, **candidate** or **leader**. Time is divided into **terms** (1, 2, 3…).
2. Followers expect heartbeats from the leader. If none arrives within a random **election timeout** (for example 150–300 ms), a follower becomes a candidate, increases the term, votes for itself, and asks others for votes.
3. A node grants at most **one vote per term**, and only to a candidate whose log is at least as up to date as its own.
4. A candidate with votes from a **majority (quorum)** becomes leader and sends heartbeats.
5. **Log replication:** clients send writes to the leader; it appends them to its log, sends them to followers, and **commits** an entry once a majority has stored it. Committed entries are never lost.
6. With 2N+1 nodes the cluster tolerates N failures. A minority partition cannot elect a leader or commit writes, so split brain cannot happen.

**Worked example.** 5 etcd members across 3 AZs (2 + 2 + 1).
- One AZ with 2 members fails: 3 of 5 remain → a majority → a new leader is elected in under a second; Kubernetes keeps working.
- Two AZs fail: 1 of 5 remains → no quorum → no writes (reads may be stale). This is the C in CAP.
- Why not 4 members? A 4-node cluster also tolerates only 1 failure (it needs 3 for a majority) — even numbers add cost without resilience.

**On AWS / Azure**
- etcd (Kubernetes control plane — managed for you in EKS/AKS), ZooKeeper (older Kafka), Kafka KRaft, Consul, Aurora's storage quorum (4 of 6 copies for writes).
- DynamoDB conditional writes or lease tables are used for simple leader election in apps.

**Trade-offs and common mistakes**
- Each write needs a majority round trip — consensus clusters are for small, critical metadata, not bulk data.
- Spread members across AZs; keep latency between them low.
- Mistake: a 2-node cluster (it cannot survive any failure without risking split brain).

**Interview Q&A**
- *Q: Why do etcd clusters have 3 or 5 members?* A: A majority quorum: 3 tolerates 1 failure, 5 tolerates 2; even sizes add no tolerance.
- *Q: How does Raft prevent two leaders?* A: A leader needs a majority of votes in a term, and each node votes once per term; two majorities always overlap, so two leaders in one term are impossible. Old leaders step down when they see a higher term.

---

## 5. DSA — Intervals

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d23-intervals.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d23-intervals.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Interval problems become simple after **sorting by start time**: then overlapping intervals are next to each other. Two intervals [a, b] and [c, d] (with a ≤ c) overlap if `c ≤ b`. To **merge**, extend the current end to `max(b, d)`. To **remove the fewest intervals** so that none overlap, sort by **end time** and greedily keep the interval that ends first.

**Spot it when**
- "Merge overlapping…", "insert an interval", "meeting rooms", "minimum arrows/removals", calendar and booking problems.

**Walkthrough (Merge Intervals [[1,3],[2,6],[8,10],[9,12],[15,18]]).** Sorted already. out = [[1,3]]. [2,6]: 2 ≤ 3 → merge → [1,6]. [8,10]: 8 > 6 → new. [9,12]: 9 ≤ 10 → [8,12]. [15,18]: new. Result [[1,6],[8,12],[15,18]].

**Template — merge**
```python
intervals.sort()
out = []
for s, e in intervals:
    if out and s <= out[-1][1]:
        out[-1][1] = max(out[-1][1], e)
    else:
        out.append([s, e])
```

**Complexity.** O(n log n) for the sort + O(n) sweep.

**Common mistakes**
- Not sorting first.
- `out[-1][1] = e` instead of `max(…)` (a short interval inside a long one shrinks it).
- Touching intervals ([1,2] and [2,3]): decide whether they overlap (`<=`) or not (`<`) as the problem says.

**Practice**

**1. [Merge Intervals](https://leetcode.com/problems/merge-intervals/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above; return `out`. O(n log n).
</details>

**2. [Insert Interval](https://leetcode.com/problems/insert-interval/)** — *Hint:* the list is sorted: add all intervals that end before the new one, merge all that overlap it, then add the rest.
<details><summary>Solution</summary>

```python
def insert(intervals, new):
    res, i, n = [], 0, len(intervals)
    s, e = new
    while i < n and intervals[i][1] < s:
        res.append(intervals[i]); i += 1
    while i < n and intervals[i][0] <= e:
        s, e = min(s, intervals[i][0]), max(e, intervals[i][1]); i += 1
    res.append([s, e])
    return res + intervals[i:]
```
O(n).
</details>

**3. [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/)** — *Hint:* sort by end; keep an interval if it starts at or after the last kept end; count the rest.
<details><summary>Solution</summary>

```python
def eraseOverlapIntervals(intervals):
    intervals.sort(key=lambda x: x[1])
    end, removed = float("-inf"), 0
    for s, e in intervals:
        if s >= end:
            end = e
        else:
            removed += 1
    return removed
```
O(n log n). Ending earliest leaves the most room for the rest.
</details>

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
