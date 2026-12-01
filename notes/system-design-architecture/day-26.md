# Day 26 — Semantic cache and prompt cache · Human-in-the-loop agents

> [← Day 25](day-25.md) · [Day 26 plan](../daily-plan/day-26.md) · [Day 27 →](day-27.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Semantic cache and prompt cache

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d26-1-semantic-cache-and-prompt-cache.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d26-1-semantic-cache-and-prompt-cache.html)

**The problem.** Many users ask the same or very similar questions ("how do I reset my password?"). Each LLM call costs money and takes 1–3 s. Long system prompts are resent on every call. Caching can cut cost and latency a lot — if it is safe.

**How it works**
1. **Exact cache:** key = hash(model + normalized prompt + parameters). Only identical prompts hit. Safe and simple; low hit rate for free text.
2. **Semantic cache:**
   - Embed the user question; search a vector index of past questions.
   - If similarity ≥ a strict threshold (for example cosine ≥ 0.95) **and** the context matches (same tenant, same user permissions, same document versions), return the stored answer.
   - Otherwise call the LLM and store the new question embedding + answer with a TTL.
3. **Provider prompt caching:** the provider stores the processed **prefix** of a long prompt (system prompt, tool definitions, a large document). Later calls with the same prefix are cheaper and faster. Put stable content first and variable content last.
4. **Invalidation:** TTLs, and clear entries when the source documents change.

**Worked example.** A support bot: 100,000 questions/day, $0.004 per answer, 2.5 s latency.
- Semantic cache hit rate 35% at threshold 0.95 → saves 35,000 calls (~$140/day) and those answers return in ~50 ms.
- The 5,000-token system prompt + tool definitions are cached by the provider → input cost for the prefix falls a lot and the time to first token drops.
- A bad example: a 0.85 threshold returned the "cancel subscription" answer for "change subscription" — wrong and harmful. Keep thresholds strict and test them on an eval set.

**On AWS / Azure**
- Bedrock prompt caching (supported models), ElastiCache (Valkey/Redis) or OpenSearch/MemoryDB vector search for semantic caching.
- Azure API Management semantic caching policies with Azure Managed Redis; Azure OpenAI prompt caching.

**Trade-offs and common mistakes**
- Semantic caches can return answers for a subtly different question — strict thresholds, per-tenant/per-permission scope, short TTLs, and evals.
- Mistake: caching personalized answers in a shared cache (data leak).
- Mistake: putting dynamic content (timestamps, user names) at the start of the prompt — it breaks the prefix cache.

**Interview Q&A**
- *Q: How do you cut LLM latency and cost for an FAQ bot?* A: Exact + semantic caching with strict thresholds and tenant scope, provider prompt caching for the stable prefix, and a smaller model for simple questions.
- *Q: What can go wrong with a semantic cache?* A: False hits (a different meaning with similar words), stale answers after the docs change, and cross-user data leaks.

## 2. Human-in-the-loop agents

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d26-2-human-in-the-loop-agents.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d26-2-human-in-the-loop-agents.html)

**The problem.** An agent that can only read is safe but limited. An agent that can also act (delete instances, refund money, send emails) can cause real damage if it misunderstands, hallucinates, or is manipulated by prompt injection. You need human control at the right points without making the agent useless.

**How it works**
1. **Classify tools by risk:** read-only (get metrics, search docs) → run freely; reversible writes (create a ticket) → maybe auto with limits; irreversible or costly (delete, pay, email customers) → **require approval**.
2. **Interrupt before risky actions:** the agent proposes the action with its arguments and its reasoning/evidence, then **pauses**.
3. **Checkpoint the state** (messages, tool results, plan) so that the run can resume later — minutes or days — on any worker. In LangGraph: a checkpointer + `interrupt_before`/`interrupt()`; in Step Functions: a task token callback.
4. The **human** approves, edits the arguments, or rejects (with a reason the agent can read).
5. **Resume** from the checkpoint: run exactly the approved action, then continue.
6. Add guardrails anyway: least-privilege credentials, argument validation in code, rate limits, and an audit log of who approved what.

**Worked example.** An SRE agent finds a runaway instance costing ₹8,000/hour.
- It gathers evidence (CPU 100% for 6 h, no traffic, owner tag missing) with read tools.
- It proposes `stop_instance(i-0abc)` (not `terminate`), and pauses. Slack shows "Approve / Edit / Reject".
- The on-call engineer approves; the agent resumes and stops the instance; the audit log records the approver and the evidence.

**On AWS / Azure**
- LangGraph checkpointers (DynamoDB/Postgres/Redis), Bedrock Agents **user confirmation** and **return of control**, Bedrock AgentCore (runtime, identity, memory), Step Functions `.waitForTaskToken` with Slack/email approval.
- Azure Durable Functions external events; Foundry Agent Service with function tools that require approval.

**Trade-offs and common mistakes**
- Too many approvals → people click "approve" without reading. Approve only risky actions; batch low-risk ones.
- Mistake: the agent's credentials allow the action even without approval (the check is only in the prompt). Enforce it in code and IAM.
- Mistake: no timeout on pending approvals — runs wait forever.

**Interview Q&A**
- *Q: How do you make an ops agent safe?* A: Read-only by default, risk-tiered tools, human approval for destructive actions enforced in code, least-privilege IAM, checkpoints to pause and resume, limits on steps and tokens, and full audit logs.
- *Q: What is "return of control" in Bedrock Agents?* A: The agent returns the planned action and its parameters to your app instead of calling a Lambda, so your app can run checks or ask a human before executing it.
