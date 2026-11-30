# Day 26 — Fri 25 Dec — AI system design 2 · AIP-C01 weak domains · GitHub profile README

> Week 4: Interview mode · AIP-C01 exam in 4 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 weak domains |
| 09:30–12:30 | Interview prep: AI system design 2 |
| 13:30–16:00 | Project: GitHub profile README |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — AI system design 2: a customer-support agent

### Practice (45 minutes, aloud)

**Requirements to state**
- Chat and email support for an e-commerce company; 50,000 conversations a day.
- The agent can: look up orders, track shipments, start returns, and answer policy questions.
- Refunds over a set amount need a human. Hand off to a human agent when the user asks or when confidence is low.
- Cost target: under a fixed amount per conversation. CSAT must not drop.

**Design to cover**
1. **Channels → conversation service** (session state in DynamoDB/Redis).
2. **Router:** classify intent; simple FAQs go to RAG only (cheap); actions go to the agent.
3. **Agent:** tools `get_order`, `track_shipment`, `create_return`, `refund` (with an approval step), `search_policy` (RAG). Tool schemas validated; user identity passed from auth, **never** from the model.
4. **Guardrails:** PII masking, denied topics, prompt-attack filter, grounding check for policy answers.
5. **Human handoff:** a queue to human agents with the conversation summary; the agent stops acting.
6. **Monitoring:** traces; resolution rate, handoff rate, CSAT, cost per conversation, guardrail hits; alerts on spikes.
7. **Evals:** scripted conversations for each intent; tool-call accuracy; policy correctness; red-team tests.
8. **Cost:** small model for routing and FAQs, larger model for complex cases; cap steps and tokens per conversation.

<!-- deep:interview:start -->
### Deep dive: designing an agent that is safe enough for customers

A customer-support agent is a classic design question because it combines LLMs, tools, safety and business metrics.

**Identity first.** The user's identity comes from the authenticated session and is passed **to the tools by your code**. The model never decides whose order to read. Tools take the user ID from the server context, not from model arguments.

**Tool design.** Small, specific tools with strict schemas: `get_order(order_id)` (checks that the order belongs to the session user), `track_shipment(order_id)`, `create_return(order_id, reason)`, `issue_refund(order_id, amount)` with a policy check in code (amount limits, refund windows) and **human approval** above a threshold.

**Conversation flow.** A router classifies intent: FAQs → RAG answer (cheap, fast); account actions → the agent with tools; complaints or high-risk topics → human handoff. The agent has a step limit and a token budget per conversation.

**Safety layers.** Guardrails on input and output (prompt attacks, PII masking, denied topics like legal/medical advice), grounding checks on policy answers, refusal templates, rate limits per user, and a "talk to a human" option at any time.

**Human handoff.** Triggered by the user, by low confidence, by repeated failures, by sensitive topics, or by risky actions. The human agent receives a summary, the conversation and the proposed action.

**Measuring success.** Containment/resolution rate, CSAT, handoff rate, time to resolution, cost per conversation, guardrail intervention rate, and an **offline eval set** of scripted conversations per intent (tool-call accuracy, policy correctness). Launch to 5% of traffic, compare with human-only support, then expand.
<!-- deep:interview:end -->

### Questions to answer aloud

1. How does the agent know which customer it is talking to? Why must this not come from the model?
2. When and how does the agent hand off to a human?
3. How do you measure whether the agent is good enough to launch?
4. What is the cost per conversation, and how do you lower it?

---

## 2. Certification — AIP-C01 weak domains

<!-- deep:cert:start -->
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
<!-- deep:cert:end -->

### Steps

1. Take your 2 weakest domains from practice exam 1.
2. Re-read the day notes for them (Domain 1: Days 19–20; Domain 2: Days 21–22; Domain 3: Day 23; Domains 4–5: Day 24).
3. Do 25 questions for each weak domain.
4. **Read long scenario questions slowly.** This exam punishes skimming. For each question:
   - Underline the requirement words: "least operational overhead", "most cost-effective", "lowest latency", "must not leave the VPC".
   - Name the deciding requirement before you look at the options.
   - Remove options that break any requirement.

---

## 3. Project — GitHub profile README

### Steps

1. Create the repo `<your-username>/<your-username>` with a `README.md`:
   - One line: who you are and what you build.
   - **Featured projects:** P1, P2, P3 — one line each + demo video link + repo link.
   - **Certifications:** AIF-C01, AI-300, AIP-C01 (expected).
   - **Stack:** AWS, Azure, Kubernetes, Terraform, Bicep, Python, Bedrock, LangGraph, MCP, MLflow.
   - Contact: LinkedIn, email.
2. Keep it short: a recruiter reads it in 30 seconds.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Semantic cache and prompt cache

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

### 4.2 Human-in-the-loop agents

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

---

## 5. DSA — Design-style coding: tries and caches

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d26-design-style-coding-tries-and-caches.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d26-design-style-coding-tries-and-caches.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** "Design-style" coding questions ask you to build a small data structure with fast operations. They are common in platform interviews because they look like real systems.
- **Trie (prefix tree):** each node has children by character and an end-of-word flag. Insert/search/prefix in O(length of word). Used for autocomplete and routing tables.
- **LRU cache:** O(1) `get` and `put` with eviction of the least recently used key = a **hash map** (key → node) + a **doubly linked list** ordered by use (move to front on access, evict from the back). In Python, `OrderedDict` gives both.
- **Time-based key-value store:** for each key keep a list of (timestamp, value) in increasing time order; `get(key, t)` = binary search for the last timestamp ≤ t.

**Spot it when**
- "Design a data structure that supports … in O(1)/O(log n)".
- Prefix search / autocomplete → trie. "Evict the oldest/least used" → map + linked list. "Value at time t" → sorted list + binary search.

**Walkthrough (LRU, capacity 2).** put(1,1), put(2,2) → order 1, 2. get(1) → 1 becomes most recent → order 2, 1. put(3,3) → over capacity → evict 2 → order 1, 3. get(2) → -1. put(4,4) → evict 1 → order 3, 4.

**Templates**
```python
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity):
        self.cap, self.od = capacity, OrderedDict()
    def get(self, key):
        if key not in self.od:
            return -1
        self.od.move_to_end(key)
        return self.od[key]
    def put(self, key, value):
        self.od[key] = value
        self.od.move_to_end(key)
        if len(self.od) > self.cap:
            self.od.popitem(last=False)
```
Be ready to also write the version with your own doubly linked list (interviewers often ask for it).

**Complexity.** LRU O(1) per operation; trie O(L) per operation; time map O(log n) for get.

**Common mistakes**
- LRU: forgetting to move a key to the front on **get** (not only on put).
- Trie: confusing "a word ends here" with "a prefix exists".
- Time map: returning a value with timestamp > t.

**Practice**

**1. [Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/)**
<details><summary>Solution</summary>

```python
class Trie:
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True
    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node
    def search(self, word):
        node = self._walk(word)
        return bool(node and node.get("$"))
    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```
O(L) per operation.
</details>

**2. [LRU Cache](https://leetcode.com/problems/lru-cache/)** — *Hint:* the template; then practice the doubly-linked-list version.
<details><summary>Solution</summary>

The `OrderedDict` template above. O(1) per operation.
</details>

**3. [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/)** — *Hint:* timestamps arrive in increasing order, so each key's list is already sorted.
<details><summary>Solution</summary>

```python
import bisect
from collections import defaultdict
class TimeMap:
    def __init__(self):
        self.times, self.vals = defaultdict(list), defaultdict(list)
    def set(self, key, value, timestamp):
        self.times[key].append(timestamp); self.vals[key].append(value)
    def get(self, key, timestamp):
        i = bisect.bisect_right(self.times[key], timestamp)
        return self.vals[key][i - 1] if i else ""
```
set O(1), get O(log n).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Semantic cache and prompt cache; Human-in-the-loop agents (explain each aloud in 1 minute)
- [ ] DSA (Design-style coding: tries and caches): Implement Trie (Prefix Tree), LRU Cache, Time Based Key-Value Store
<!-- extras-tasks:end -->
- [ ] Design the customer-support agent, aloud and recorded
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01: re-read notes for the 2 weakest domains
- [ ] AIP-C01: 25 questions for each weak domain, read slowly
- [ ] GitHub profile README with projects, certs and stack

## Resources

- Agents design (AWS prescriptive guidance): https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/introduction.html
- GitHub profile README: https://docs.github.com/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme
