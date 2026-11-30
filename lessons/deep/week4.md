=== d22 interview ===
### Deep dive: a full design answer, worked end to end — a URL shortener

Use this as a model for the 7-step method. Say each step aloud.

**1. Requirements.** Functional: create a short link for a long URL; redirect; optional custom alias and expiry; basic click counts. Non-functional: 100M new links/month, 10:1 reads to writes, redirect p99 < 50 ms, 99.99% availability for redirects, links never collide.

**2. Estimates.** Writes: 100M / (30 × 10⁵ s) ≈ 40/s average (~100/s peak). Reads: ~400/s average (~1,000–4,000/s peak with viral links). Storage: 100M × 12 months × 5 years × ~500 B ≈ 3 TB. A 7-character base62 key gives 62⁷ ≈ 3.5 trillion keys — plenty.

**3. API.** `POST /links {url, alias?, ttl?} → {code}`; `GET /{code} → 301/302 Location`; `GET /links/{code}/stats`.

**4. Data model.** `links(code PK, long_url, owner, created_at, expires_at)`. Access is by key only → **DynamoDB** (single-digit ms, scales automatically) is a good fit; a SQL DB would also work at this size.

**5. High-level design.** Clients → CloudFront → API Gateway/ALB → a stateless "links" service → DynamoDB. Redirect path: CloudFront can cache popular redirects for a short TTL; the service reads DynamoDB (with DAX or ElastiCache for hot keys). Clicks go to Kinesis/Firehose → S3 → Athena for stats (off the hot path).

**6. Deep dive — key generation.** Options: (a) hash the URL (MD5 → base62, take 7 chars) — collisions must be checked and handled; same URL → same code (maybe fine); (b) a counter → base62 — unique, but needs a distributed counter and codes are guessable; (c) **random 7-char codes + conditional write** (`attribute_not_exists(code)`), retry on the rare collision — simple and safe. Pick (c) and explain why. Custom aliases use the same conditional write. 301 (cached by browsers, fewer hits, worse analytics) vs 302 (every click reaches you) — choose 302 if click stats matter.

**7. Trade-offs and scale.** Hot links → CDN/cache; abuse → rate limits per user, URL safety checks (malware lists), CAPTCHA for anonymous creation; multi-region for the redirect path with DynamoDB global tables; expiry with DynamoDB TTL.

=== d22 cert ===
### Deep dive: how to read AIP-C01 scenario questions

AIP-C01 questions are long (often 100–200 words) and several answers are technically possible. The skill is to find **the one requirement that decides**.

**A method for each question.**
1. **Read the final sentence first:** what is asked and the qualifier — "MOST operationally efficient", "LEAST latency", "MOST cost-effective", "with the LEAST development effort", "MOST secure".
2. **Scan the scenario for hard constraints:** data residency, "must not leave the VPC", "must stream", "existing REST API", "human approval required", "near real time", "millions of documents nightly", "custom model".
3. **Predict the answer** before reading the options (for example "this needs return of control" or "prompt caching").
4. **Eliminate** options that break any hard constraint (a public endpoint when traffic must stay private; synchronous API Gateway for a 5-minute job).
5. **Choose** between the remaining ones with the qualifier: managed and serverless for "least effort"; caching/smaller models/batch for "cost"; streaming/caching/closer region for "latency".

**Distractor patterns to recognize.**
- A custom build (SageMaker endpoint, self-hosted vector DB) when a managed feature already does it.
- The right service with the wrong feature (Guardrails denied topics vs PII filters; Knowledge Bases `Retrieve` vs `RetrieveAndGenerate`).
- Fixes for the wrong problem: provisioned throughput for a latency issue caused by a long prompt (prompt caching/shorter context is the fix).
- Security answers that are too broad (`bedrock:*` on `*`) vs scoped to model ARNs.

**Today's exercise.** For 30 Domain 2 questions, write: the qualifier word, the deciding constraint, and the feature that satisfies both. This list becomes your revision sheet for Days 26–29.

=== d23 interview ===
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

=== d23 cert ===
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

=== d24 interview ===
### Deep dive: platform engineering — what "good" looks like

Platform engineering = building an **internal product** (paved roads) that makes the right way the easy way for application teams. Interviewers test whether you think like a product owner for developers.

**Golden paths.** A template (Backstage software template or a repo template) creates a new service with: a Dockerfile, a Helm chart or ECS task definition, Terraform for its database/queue, CI/CD workflows (tests, scans, signing, deploy), dashboards and alerts with SLOs, and ownership metadata. A developer goes from idea to a deployed "hello world" in under an hour.

**Self-service with guardrails.** Teams create resources through the platform (Crossplane/ACK, Terraform modules, a portal) within policies (OPA/Kyverno, SCPs): approved regions, tags required, encryption on, no public buckets. Exceptions go through a reviewed process.

**Multi-tenant clusters.** Namespace per team with ResourceQuotas, LimitRanges, default-deny NetworkPolicies, Pod Security "restricted", per-namespace RBAC and IAM via Pod Identity. Separate clusters (or accounts) for prod vs non-prod and for regulated workloads. Karpenter for nodes; cost split by namespace/labels.

**Measuring the platform.** DORA metrics (deployment frequency, lead time for changes, change failure rate, time to restore), onboarding time, adoption of golden paths, developer satisfaction surveys, cost per service.

**Upgrades without drama.** A version matrix for Kubernetes and add-ons; upgrade non-prod first; blue/green clusters for major changes or in-place with PDBs and surge settings; automated conformance tests after each upgrade.

**Worked answer: "Design a CI/CD platform for 100 teams."** Reusable workflows versioned by the platform team; autoscaling self-hosted runners (Actions Runner Controller) isolated per team; shared caches; one registry with signing and scanning; GitOps (Argo CD ApplicationSets) for deploys; Argo Rollouts canaries with SLO-based analysis; OIDC everywhere; policy gates; DORA dashboards per team.

=== d24 cert ===
### Deep dive: AIP-C01 Domains 4 and 5 — optimize, test and troubleshoot

**Optimization (Domain 4, 12%).** Think in three dimensions and their levers.
- **Cost:** smallest model that passes evals; **prompt caching**; trim retrieved context (fewer, better chunks); cap output tokens; **batch inference** for offline; **intelligent prompt routing**; distillation; provisioned throughput only for steady high use; tag usage with **application inference profiles** for chargeback.
- **Latency:** streaming; **latency-optimized inference** for supported models; smaller models; shorter prompts; cache answers; parallel tool calls; keep components in the same region.
- **Throughput/reliability:** quotas (request increases), **cross-region inference**, retries with backoff + jitter, provisioned throughput, async queues to smooth peaks.
- **Monitoring:** CloudWatch Bedrock metrics — `Invocations`, `InvocationLatency`, `InputTokenCount`, `OutputTokenCount`, `InvocationThrottles`, `InvocationClientErrors`/`ServerErrors`; dashboards and alarms; invocation logs for deep analysis.

**Testing and validation (Domain 5, 11%).**
- **Model evaluation jobs:** automatic (built-in tasks/metrics or your dataset), **human** (your team or AWS-managed), **LLM-as-a-judge** (correctness, completeness, faithfulness, harmfulness, etc.).
- **RAG evaluation** for Knowledge Bases: retrieval-only (context relevance, coverage) and retrieve-and-generate (correctness, faithfulness, citation precision/coverage).
- **Regression testing:** golden datasets in CI; canary releases of new prompts/models; A/B tests on real traffic.

**Troubleshooting map.**
| Symptom | Likely cause → fix |
| --- | --- |
| `AccessDeniedException` | Model access not enabled, IAM missing the model ARN, SCP deny, wrong region |
| `ThrottlingException` | Quota reached → backoff, cross-region inference, quota increase, provisioned throughput |
| `ValidationException` | Wrong body/parameters, input longer than the context window, unsupported feature for that model |
| Agent does the wrong thing | Enable **trace** to see the orchestration steps; fix instructions or action-group schemas |
| KB answers poorly | Check ingestion job status/errors, call `Retrieve` alone to inspect chunks, adjust chunking/metadata filters |
| Guardrail blocks good answers | Review the guardrail trace/intervention reason; tune thresholds or topic definitions |

**Worked scenario.** "After a model upgrade, users report worse answers and higher cost." → Run the evaluation set on old vs new model; compare token usage per request in CloudWatch/invocation logs; roll back via the inference profile/config flag; fix the prompt for the new model; release as a canary.

=== d25 interview ===
### Deep dive: AI system design — the questions behind every good answer

When asked "Design document Q&A for 1M documents", interviewers listen for these decisions. Make each one explicitly.

1. **Who can see what?** Document-level permissions from the source systems (SharePoint ACLs, Confluence spaces) stored with chunks and enforced **at retrieval** using the user's groups. Sync permission changes.
2. **How fresh must answers be?** Hourly? Real time? Drives the ingestion design (event-driven CDC vs scheduled crawls) and cost.
3. **What does "good" mean?** A golden set by department, retrieval and faithfulness targets, refusal behaviour, latency targets (TTFT < 1.5 s, full answer < 6 s).
4. **Ingestion at scale.** Queue-based workers; layout-aware parsing; dedup (same document in two places); incremental re-embedding; dead-letter handling for bad files; cost estimate for the initial embedding (tokens × price).
5. **Index design.** ~20M chunks; hybrid search; quantization or smaller dimensions to fit memory; sharding by tenant/department; reranker on the top 50.
6. **Generation.** Model routing (small model for simple questions), citations required, grounding checks, streaming.
7. **Operations.** Tracing per question (retrieval scores, chunks, model, tokens, cost); dashboards; feedback capture; alerts on eval drops, cost spikes, guardrail hits.
8. **Cost.** Per-question cost = embedding of the query + search + rerank + generation tokens; plus fixed index cost. Show a number and the main levers (caching, routing, fewer chunks).
9. **Failure modes.** Provider throttling (fallbacks, cross-region), index rebuilds (blue/green indexes), poisoned documents (sanitizing, provenance).

**How to structure the 45 minutes.** 5 min requirements + numbers; 10 min high-level boxes (ingestion, index, query path, eval, ops); 20 min deep dives on permissions, retrieval quality and cost; 5 min trade-offs and what you would build first (a managed MVP with Knowledge Bases, then custom parts where needed).

=== d25 cert ===
### Deep dive: what to do with your practice-exam result today

**Read your score as a decision, not a feeling.**
- **≥ 75%:** keep the date. Spend Days 26–29 on weak domains and timed practice.
- **65–75%:** keep the date only if one or two domains explain most errors and you can fix them in 3 days. Otherwise move it 1–2 weeks.
- **< 65%:** reschedule to mid-January (AWS allows rescheduling up to 24 hours before the exam). Continue the rest of the plan; return to AIP-C01 after the interview-prep peak.

**Analyse errors by type (this matters more than the total).**
- *Didn't know the feature* (e.g. return of control, application inference profiles) → add to the feature list and read the docs page.
- *Knew it, misread the requirement* → practise the qualifier-first reading method (Day 22).
- *Two services confused* → write a two-line comparison (Guardrails PII filter vs Comprehend PII detection; Knowledge Bases vs Kendra vs Q Business; Agents vs AgentCore vs Step Functions).
- *Time pressure* → practise 20-question timed blocks at ~2.5 minutes per question.

**Build your final revision sheet (one page per domain).** For each domain: the 10 features most likely to appear, each with "use when …". Re-read it on Days 28–29.

=== d26 interview ===
### Deep dive: designing an agent that is safe enough for customers

A customer-support agent is a classic design question because it combines LLMs, tools, safety and business metrics.

**Identity first.** The user's identity comes from the authenticated session and is passed **to the tools by your code**. The model never decides whose order to read. Tools take the user ID from the server context, not from model arguments.

**Tool design.** Small, specific tools with strict schemas: `get_order(order_id)` (checks that the order belongs to the session user), `track_shipment(order_id)`, `create_return(order_id, reason)`, `issue_refund(order_id, amount)` with a policy check in code (amount limits, refund windows) and **human approval** above a threshold.

**Conversation flow.** A router classifies intent: FAQs → RAG answer (cheap, fast); account actions → the agent with tools; complaints or high-risk topics → human handoff. The agent has a step limit and a token budget per conversation.

**Safety layers.** Guardrails on input and output (prompt attacks, PII masking, denied topics like legal/medical advice), grounding checks on policy answers, refusal templates, rate limits per user, and a "talk to a human" option at any time.

**Human handoff.** Triggered by the user, by low confidence, by repeated failures, by sensitive topics, or by risky actions. The human agent receives a summary, the conversation and the proposed action.

**Measuring success.** Containment/resolution rate, CSAT, handoff rate, time to resolution, cost per conversation, guardrail intervention rate, and an **offline eval set** of scripted conversations per intent (tool-call accuracy, policy correctness). Launch to 5% of traffic, compare with human-only support, then expand.

=== d26 cert ===
### Deep dive: last-mile study for the weakest domains

**A 2-hour plan for today.**
1. **30 min — reread** the deep dive for your weakest domain (Domain 1: Days 19–20; Domain 2: Day 21; Domain 3: Day 23; Domains 4–5: Day 24).
2. **60 min — 25 questions** for that domain, untimed but with the full method: qualifier → constraints → predict → eliminate → choose. Read each scenario slowly; the exam punishes skimming.
3. **30 min — write** the 10 features you got wrong as flash cards: front = scenario in one line, back = feature + why.

**Common traps to rehearse.**
- "Reduce latency" when the real cause is a long prompt → prompt caching / shorter context, not provisioned throughput.
- "Least development effort for RAG" → Knowledge Bases `RetrieveAndGenerate`, not a custom pipeline.
- "Run approval before an action" → user confirmation / return of control / Step Functions task token — pick by who must execute the action.
- "Use the same safety rules for a non-Bedrock model" → ApplyGuardrail.
- "Track cost per application" → application inference profiles + tags.
- "Large offline workload" → batch inference.

=== d27 interview ===
### Deep dive: how to answer troubleshooting questions like a senior engineer

Interviewers care less about the final cause than about **how you search**. Use the same structure every time, and talk while you think.

**1. Clarify and scope (1 minute).** What exactly fails (errors, latency, partial)? For whom (all users, one region, one tenant)? Since when? What changed (deploy, config, traffic, dependency, certificate expiry)?

**2. Mitigate first.** If users are hurting: roll back the recent change, fail over, scale out, or disable a feature flag — **then** find the root cause. Saying this shows production experience.

**3. Follow the request path with evidence.** Metrics (where did the error/latency start?), traces (which hop?), logs (why?). Check the layers in order: DNS → CDN → load balancer → service → dependencies → data store → infrastructure (nodes, disks, network).

**4. Hypothesis → test → narrow.** "If it's the DB, I'd expect high query latency and connection waits — let me check." Rule things out quickly.

**5. Fix, verify, prevent.** Confirm with metrics that the symptom is gone. Then a blameless postmortem: timeline, root cause, contributing factors, and action items (alerts, tests, guardrails) so it cannot happen the same way again.

**Worked example (ALB 504s after a deploy).** Scope: all users, checkout only, since the 14:05 deploy. Mitigate: roll back → 504s stop (confirms the deploy). Root cause: the new version calls a pricing API synchronously with a 60 s timeout; the pricing API is slow; requests exceed the ALB's idle timeout. Fix: 2 s timeout + circuit breaker + cached prices; add a latency SLO alert and a load test for checkout in CI.

=== d27 cert ===
### Deep dive: practice exam 2 — turn the score into a final plan

1. Take the exam under **real conditions** (time, no notes, no pauses).
2. **Score ≥ 80%:** you are ready. Days 28–29: light review of your revision sheet and flash cards only.
3. **70–80%:** review every wrong answer tonight; tomorrow, 2 hours on the single weakest domain.
4. **< 70%:** consider moving the exam (rescheduling is allowed up to 24 hours before). The decision is fine either way — the certification is worth more passed in January than failed in December.
5. Update the requirement → feature map with every new pattern you saw. Read it once more before sleeping.

=== d28 interview ===
### Deep dive: behavioral answers that show seniority

**What interviewers look for:** ownership, judgement under pressure, collaboration, learning from mistakes, and measurable impact. STAR is the container; the content must show these traits.

**Make the Action part specific.** Weak: "We fixed the outage." Strong: "I declared the incident, rolled back the release within 8 minutes, then found that a config change disabled connection pooling. I added a config validation test to the pipeline and a canary step, which caught two similar changes later."

**Numbers make stories credible.** Time to recover, % cost saved, deploy frequency before/after, number of teams helped, incidents reduced.

**Prepare variants.** One story can answer several questions (a migration story covers "large project", "ambiguity", "influencing others"). Map your 6 stories to the common questions in a table.

**Failure stories are a test of honesty.** Choose a real mistake with real impact, own your part without blaming others, and spend most of the time on what you changed afterwards.

**"Tell me about yourself" structure (90 s):** present (role and strengths) → past (one big result) → recent (projects and certifications) → future (why this role). End with a sentence that connects to the company's needs.

**The career-break answer** works best short and confident, followed by evidence: "I used the time deliberately — three deployed projects and two certifications — and I'm ready to bring that plus 5–6 years of platform experience to your team."

=== d29 interview ===
### Deep dive: how to run a useful mock interview

**Set it up like the real thing.** A timer, a shared editor or whiteboard tool, camera on, no notes. If you practise alone, record video and watch it back at 1.5× speed.

**Coding mock.** Before coding, restate the problem, ask about edge cases, and give a brute-force idea with its complexity; then improve. While coding, narrate. After coding, test with a normal case, an edge case (empty input, one element, duplicates) and state the final complexity. Grade yourself on: correctness, communication, complexity analysis, testing.

**Design mock.** Use the 7-step method; draw 5–8 boxes; put numbers on the board; spend most time on the deep dive the interviewer chooses; end with trade-offs. Grade: requirements clarity, estimates, sensible components, depth, trade-offs.

**Behavioral mock.** Two STAR stories + "tell me about yourself" + a project deep dive. Grade: specific actions, numbers, ownership, length (under 2 minutes per story).

**After each mock.** Write the 3 weakest moments and a better answer for each in `weak-answers.md`. One focused improvement per mock beats vague "do better".

=== d29 cert ===
### Deep dive: AIP-C01 — the night-before checklist

- Reread your one-page-per-domain sheets and the requirement → feature map. No new topics.
- Remember the format: 65 scored + 10 unscored questions, 180 minutes, pass at 750, compensatory scoring (you need the overall score, not every domain).
- Time plan: ~2.5 minutes per question; past question 35 at 90 minutes; 15 minutes for flagged questions at the end.
- Method for every question: qualifier → constraints → predict → eliminate → choose. Long scenarios: read slowly; underline numbers and "must" statements.
- Logistics: system check done, ID ready, quiet room, desk clear, water, join 30 minutes early.
- Sleep. A rested mind reads long scenarios much better than a crammed one.

=== d30 interview ===
### Deep dive: applying in volume without losing quality

**The weekly rhythm after today.**
- **Monday–Friday:** 3–4 tailored applications a day. For each: adjust the summary and top bullets to the job's keywords, apply, and send one short message to a recruiter or engineer at the company with your most relevant project link.
- **Follow up** after 5–7 days, once, politely, with something new (a new demo, a certificate earned).
- **Keep skills warm:** 2 coding problems, 1 design question, 1 behavioral story each week.

**Track everything** (company, role, date, contact, status, next step, notes from calls). Patterns appear: which titles respond, which keywords matter, where you lose (screens vs technical rounds) — then adjust.

**When an interview is scheduled:** research the company's stack and products, prepare 2 project stories that match the role, review the job's key technologies on your day guides, prepare questions to ask, and confirm your salary range and notice period.

**Offer stage:** compare total compensation, role scope, team, learning, and stability. Negotiate politely with data (market ranges, competing offers), and get the final offer in writing.
