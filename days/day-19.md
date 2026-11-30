# Day 19 — Fri 18 Dec — LLMOps and serving · AIP-C01 Domain 1 (part 1) · P2 design + skeleton

> Week 3: Agents + evals · AIP-C01 exam in 11 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 exam guide + Domain 1 (FM integration) |
| 09:30–12:30 | Interview prep: LLMOps and serving |
| 13:30–16:00 | Project: P2 design + LangGraph skeleton |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — LLMOps and model serving

### What to know

**Serving open models**
- **vLLM, TGI, TensorRT-LLM, SGLang:** inference servers for LLMs.
- **Continuous batching:** new requests join a running batch at each step. This gives much higher throughput than static batching.
- **KV cache and PagedAttention:** the cache of keys/values for each sequence is stored in pages, so that GPU memory is not wasted.
- **Quantization:** 8-bit or 4-bit weights (AWQ, GPTQ, FP8) use less memory and run faster, with a small quality loss.
- **Tensor parallelism:** split one model across several GPUs when it does not fit on one.
- **Speculative decoding:** a small draft model proposes tokens, the big model checks them in one pass.

**GPU basics for interviews**
- GPU memory needed ≈ model parameters × bytes per parameter (FP16 = 2 bytes) + KV cache + overhead. A 7B model in FP16 needs about 14 GB for weights alone.
- Throughput vs latency trade-off: bigger batches give more tokens per second in total but slower responses for each user.

**Production patterns (managed or self-hosted)**
- **Streaming** responses (server-sent events) to cut perceived latency.
- **Caching:** exact-match cache for repeated questions; semantic cache (embedding similarity) with care; **prompt caching** of long, stable prefixes (supported by Bedrock for some models).
- **Rate limits and quotas** per user and per tenant; backoff and retry with jitter on throttling.
- **Fallbacks:** a second model or region when the first is down or throttled (Bedrock cross-region inference).
- **Model gateway:** one internal API in front of all model providers, for auth, quotas, logging, cost tracking and routing (LiteLLM, or your own).
- **Cost control:** routing easy requests to small models, max tokens, batch for offline jobs, budgets and alerts per team.

**LLMOps loop**
Prompts and configs in git → evals in CI → deploy → traces and metrics (tokens, latency, cost, guardrail hits, eval scores) → collect failures → add them to the eval set → repeat.

<!-- deep:interview:start -->
### Deep dive: serving an open model yourself — sizing and trade-offs

**When to self-host.** Data must not leave your environment, very high steady volume where per-token API prices cost more than GPUs, a fine-tuned open model, or latency control. Otherwise, a managed API (Bedrock, Azure OpenAI) is usually cheaper to run and simpler.

**Memory sizing.** Weights: parameters × bytes per parameter. 8B model in FP16 ≈ 16 GB; 70B in FP16 ≈ 140 GB (needs several GPUs with tensor parallelism); 70B in 4-bit ≈ ~40 GB. Add the **KV cache**: it grows with (batch size × sequence length × layers × hidden size) — at long contexts and big batches it can be as large as the weights. Leave ~10–20% overhead.

**Throughput.** Inference servers like **vLLM** use **continuous batching** (new requests join the running batch at every decode step) and **PagedAttention** (KV cache in pages, little waste), which give several times the throughput of naive serving. Measure **TTFT** (time to first token), **ITL/TPOT** (time per output token), and total tokens/s at your target concurrency.

**Worked example.** An 8B model on one 24 GB GPU (FP16 weights 16 GB): about 6 GB left for KV cache — enough for moderate concurrency at 4k context. If you need 32k context or 100 concurrent users, use 8-bit/4-bit weights (more room for KV cache) or a bigger GPU. Cost check: GPU $/hour ÷ tokens/hour at real utilization = $/1M tokens — compare with the API price. Low utilization makes self-hosting expensive.

**Production pattern on Kubernetes.** A GPU node pool (Karpenter or a managed node group), the NVIDIA device plugin/GPU operator, vLLM deployment with readiness on model load, an HPA on queue length or GPU utilization (not CPU), a gateway in front for auth/quotas/fallback to a managed API, and DCGM metrics for GPU health.
<!-- deep:interview:end -->

### Questions to answer aloud

1. Why does continuous batching increase throughput?
2. How much GPU memory does a 13B model need in FP16? What can you do if it does not fit?
3. How do you cut the latency users feel for a chat app?
4. Your app is throttled by the model provider at peak time. What do you change?
5. Why build an internal model gateway?

---

## 2. Certification — AIP-C01: start

### Exam facts

- 65 scored + 10 unscored questions, 180 minutes. Pass mark 750 out of 1,000 (overall, not per domain).
- Domains:
  1. Foundation Model Integration, Data Management, and Compliance — **31%**
  2. Implementation and Integration — 26%
  3. AI Safety, Security, and Governance — 20%
  4. Operational Efficiency and Optimization for GenAI Applications — 12%
  5. Testing, Validation, and Troubleshooting — 11%
- Questions are long scenarios across many services. Read slowly.

### Steps first

1. Read the official exam guide, including the task statements for each domain.
2. Start the **AWS Skill Builder Exam Prep Plan for AIP-C01** (about 15 hours). Do 2 hours a day from today.

### Domain 1 (part 1) — FM integration

**Choosing and calling models**
- Compare models on: quality on your task (use your own evals), latency, cost per token, context window, modality, languages, customization support, region availability.
- **Converse API** gives one request format for all chat models (messages, system prompt, tool config, guardrail config). `ConverseStream` streams the response.
- `InvokeModel` uses each provider's native body format.
- **Inference parameters:** temperature, topP, maxTokens, stopSequences (and model-specific ones such as topK).

**Throughput and capacity**
- **On-demand:** pay per token; subject to quotas (tokens and requests per minute).
- **Cross-region inference profiles:** route requests across several regions for more capacity and resilience.
- **Provisioned Throughput:** model units for a fixed term; required for most custom models.
- **Batch inference:** JSONL in S3 → output in S3, at a lower price.
- **Prompt caching:** reuse a long, stable prompt prefix to cut cost and latency.
- **Intelligent prompt routing:** Bedrock routes each request to a smaller or larger model in the same family by predicted need.

**Customizing FMs**
- Fine-tuning (labeled pairs), continued pre-training (unlabeled domain text), **model distillation** (a large teacher model trains a smaller student), **custom model import** (bring your own open-weights model).
- Customization jobs read training data from S3, need an IAM service role, and output a custom model. You then use provisioned throughput (or on-demand where it is supported) to run it.

<!-- deep:cert:start -->
### Deep dive: AIP-C01 Domain 1 — integrating foundation models

AIP-C01 is a **professional** exam: long scenarios, several services, and "most efficient / least overhead / most secure" choices. Domain 1 (31%) is the largest.

**Choosing a model, the professional way.** Not "the best model" but "the right one for the constraints": quality on **your** evaluation set (Bedrock model evaluation, LLM-as-a-judge), latency targets (TTFT and tokens/s), cost per request, context window, modality, region availability and data residency, and whether it supports features you need (tool use, prompt caching, fine-tuning, distillation).

**Calling models.** The **Converse API** (and `ConverseStream`) gives one interface across models: messages, system prompts, **tool use** (`toolConfig`), **guardrails** (`guardrailConfig`), inference parameters. `InvokeModel` uses provider-specific bodies — needed for some features or models, but more code to maintain.

**Capacity and resilience.**
- On-demand quotas (tokens/requests per minute) → handle `ThrottlingException` with backoff + jitter.
- **Cross-region inference profiles** spread requests across regions for more throughput and resilience (check residency rules).
- **Provisioned Throughput** for guaranteed capacity and for custom models.
- **Batch inference** for large offline jobs at a lower price.
- **Prompt caching** for long, repeated prompt prefixes (system prompts, documents, tool definitions).
- **Intelligent prompt routing** sends each request to a smaller or larger model in a family based on predicted difficulty.

**Customization path.** Prompting → RAG → fine-tuning (labeled pairs) → continued pre-training (unlabeled domain data) → **distillation** (teacher → smaller student) → **custom model import** (bring your own open weights). Customization jobs read data from S3 through an IAM service role and need encryption and network settings for compliance.

**Worked scenario.** "A legal-tech app summarizes 200-page contracts. Users complain about slow responses and cost is high; the same 20,000-token clause library is included in every request." → Prompt caching for the clause library prefix; `ConverseStream` for perceived latency; evaluate a smaller model on a summary test set; batch the nightly bulk summaries.
<!-- deep:cert:end -->

### Self-check

1. Your app must work with models from 3 providers with one code path. Which API?
2. You get throttling errors at peak in one region. Which Bedrock feature helps first?
3. You must score 2 million documents overnight at the lowest price. Which option?
4. You want a small, cheap model that behaves like a large one on your task. Which customization?
5. Your system prompt is 6,000 tokens and the same for every call. What cuts cost and latency?

<details><summary>Answers</summary>

1. The Converse API. 2. A cross-region inference profile (and retries with backoff). 3. Batch inference. 4. Model distillation. 5. Prompt caching.
</details>

---

## 3. Project — P2 SRE Copilot: design + LangGraph skeleton

Plan is in [`projects/p2-sre-copilot`](../projects/p2-sre-copilot). Use the repo name `sre-copilot`.

### Lab steps

1. Write `docs/design.md` (1 page):
   - **Goal:** an on-call assistant that answers "why is service X failing?" by reading Kubernetes state, pod logs and CloudWatch logs, and that suggests a fix. It is **read-only**.
   - **Tools:** `list_pods(namespace)`, `describe_pod(namespace, name)`, `get_pod_logs(namespace, name, tail)`, `get_events(namespace)`, `query_cloudwatch_logs(log_group, query, minutes)`.
   - **Limits:** max 8 steps, max 20,000 tokens per incident, no write tools.
   - **Output:** a summary, the evidence (tool outputs), the likely root cause, and suggested commands for a human to run.
2. Create the repo layout:
   ```
   sre_copilot/
     graph.py      # LangGraph state, nodes, edges
     tools.py      # tool functions (stubs today)
     prompts.py
     main.py       # FastAPI: POST /investigate
   tests/
   Dockerfile
   ```
3. In `graph.py`: a state with `messages`, `steps` and `evidence`; an `agent` node (Bedrock Converse with tool config); a `tools` node; a conditional edge that ends when there are no tool calls or `steps >= 8`.
4. Use stub tools that return fixed text. Run one investigation locally end to end.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Rate limiting algorithms

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-1-rate-limiting-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-1-rate-limiting-algorithms.html)

**The problem.** One client sends 5,000 requests a second (a bug, a scraper, or an attack) and uses all your capacity. You need a per-client limit that allows normal bursts but blocks abuse.

**How it works — the main algorithms**
1. **Token bucket:** a bucket holds up to B tokens and refills at R tokens/second. Each request takes one token; with no token, reject (429). Allows bursts up to B, average rate R. **Most common.**
2. **Leaky bucket:** requests go into a queue that drains at a fixed rate. Smooth output; bursts wait or are dropped.
3. **Fixed window counter:** count requests per minute window. Simple, but allows 2× bursts at the window boundary (59 s and 61 s).
4. **Sliding window log/counter:** count requests in the last 60 s exactly (log) or approximately (weighted two windows). Fair, a bit more costly.

**Distributed limits.** With 20 API instances, a per-instance limit of 100/s gives a client up to 2,000/s. For a global limit, keep counters in **Redis** (an atomic Lua script or `INCR` + `EXPIRE`), or use the gateway's built-in limits.

**Worked example.** Token bucket B = 10, R = 5/s for API key k1.
- t = 0: 10 requests at once → all allowed (burst), bucket = 0.
- t = 0.1 s: 1 request → 0.5 tokens → rejected (429, `Retry-After: 1`).
- t = 1 s: bucket = 5 → the next 5 requests are allowed.
- Long-run maximum = 5/s; normal clients never notice.

**On AWS / Azure**
- API Gateway throttling (rate + burst = a token bucket) and usage plans per API key; AWS WAF rate-based rules (per IP); CloudFront + WAF.
- Azure API Management `rate-limit-by-key` / `quota-by-key`; Front Door WAF rate limiting.
- In-app: Redis-based limiters; Envoy local and global rate limiting.

**Trade-offs and common mistakes**
- Global limits need a shared store (latency + a dependency). Fail open or closed when Redis is down? Usually fail open with a local fallback limit.
- Mistake: limiting by IP only (NAT puts many users behind one IP). Use API keys/user IDs.
- Return `429` with `Retry-After` and rate-limit headers so that clients can back off.

**Interview Q&A**
- *Q: Design a rate limiter for an API.* A: Token bucket per API key in Redis with an atomic script; limits configured per plan; enforced at the gateway; 429 + Retry-After; metrics and alerts; a local fallback if Redis fails.
- *Q: Token bucket vs fixed window?* A: The token bucket allows controlled bursts and has no boundary spike; the fixed window is simpler but can let 2× the limit through around boundaries.

### 4.2 Load shedding and graceful degradation

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-2-load-shedding-and-graceful-degradation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-2-load-shedding-and-graceful-degradation.html)

**The problem.** A sale starts and traffic is 3× normal. If you try to serve everything, every request slows down, timeouts spread, and you serve nothing well. It is better to serve the most important requests fully and turn off the rest.

**How it works**
1. **Classify** traffic by priority in advance: critical (login, checkout, payments), important (search, product pages), optional (recommendations, reviews, analytics beacons).
2. **Detect overload:** CPU, queue length, concurrency, or latency above a threshold.
3. **Shed load:** reject low-priority requests **early** (at the edge or the first service), with 503/429, before they use resources. Some systems use adaptive concurrency limits (the server limits in-flight requests based on latency).
4. **Degrade gracefully:** turn off optional features with feature flags; serve cached or static versions; reduce quality (smaller images, fewer results).
5. **Recover:** turn features back on gradually.

**Worked example.** Normal capacity: 10,000 RPS. Sale traffic: 25,000 RPS.
- No shedding: all requests queue; p99 latency goes from 200 ms to 20 s; checkout error rate 40%.
- With shedding: the edge drops recommendation and review calls (8,000 RPS) and serves the cached home page; checkout and search (12,000 RPS) get the capacity; auto scaling adds instances over the next 5 minutes; optional features return.

**On AWS / Azure**
- CloudFront/WAF rules, API Gateway throttles per route, ALB + app-level admission control; feature flags (AWS AppConfig, LaunchDarkly, Azure App Configuration).
- Kubernetes: priority classes, HPA + Karpenter for scale-out, but shedding covers the minutes before new capacity is ready.

**Trade-offs and common mistakes**
- Some users get errors on purpose — agree on priorities with the business beforehand.
- Mistake: shedding too late (after timeouts) — then resources are already used.
- Mistake: retries from clients undo the shedding; send `Retry-After` and honour it.

**Interview Q&A**
- *Q: How do you prepare for a big sale?* A: Load test; pre-scale; set priorities; feature flags for optional features; edge caching; load shedding and rate limits; a war-room runbook.
- *Q: Load shedding vs rate limiting?* A: Rate limiting is per client and always on; load shedding is system-wide and triggers on overload, by request priority.

---

## 5. DSA — Graphs: BFS and DFS on grids

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A grid is a **graph**: each cell is a node, and its neighbours are the cells up, down, left and right. To find connected groups (islands), start a **DFS or BFS** from each unvisited land cell and mark everything reachable from it as visited. Each start = one new group. Every cell is visited a constant number of times → O(rows × cols).

**Spot it when**
- "Number of islands/regions/provinces", "area of the largest island", "flood fill", "surrounded regions".
- For general graphs: build an adjacency list first, then the same DFS/BFS with a `visited` set.

**Walkthrough (grid 11000 / 11000 / 00100 / 00011).** (0,0) is land and unvisited → island 1; DFS marks (0,0), (0,1), (1,0), (1,1). Next unvisited land (2,2) → island 2. (3,3) → island 3; DFS also marks (3,4). Answer 3.

**Template — grid DFS (iterative, avoids recursion limits)**
```python
def count_islands(grid):
    R, C = len(grid), len(grid[0])
    seen = set()
    def flood(r, c):
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != "1" or (r, c) in seen:
                continue
            seen.add((r, c))
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    count = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "1" and (r, c) not in seen:
                count += 1
                flood(r, c)
    return count
```

**Complexity.** O(R × C) time and space.

**Common mistakes**
- Marking visited **after** pushing many duplicates (fine for correctness with the check above, but mark early in BFS to save work).
- Recursion depth errors on large grids — use an explicit stack.
- Clone Graph: creating a node twice — keep a map old → new.

**Practice**

**1. [Number of Islands](https://leetcode.com/problems/number-of-islands/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above. O(R × C).
</details>

**2. [Max Area of Island](https://leetcode.com/problems/max-area-of-island/)** — *Hint:* the flood fill returns how many cells it marked.
<details><summary>Solution</summary>

```python
def maxAreaOfIsland(grid):
    R, C = len(grid), len(grid[0])
    def area(r, c):
        if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != 1:
            return 0
        grid[r][c] = 0                        # mark visited
        return 1 + area(r+1, c) + area(r-1, c) + area(r, c+1) + area(r, c-1)
    return max((area(r, c) for r in range(R) for c in range(C)), default=0)
```
O(R × C).
</details>

**3. [Clone Graph](https://leetcode.com/problems/clone-graph/)** — *Hint:* DFS with a dict from original node to its copy; create the copy before visiting neighbours.
<details><summary>Solution</summary>

```python
def cloneGraph(node):
    if not node:
        return None
    copies = {}
    def dfs(n):
        if n in copies:
            return copies[n]
        c = Node(n.val)
        copies[n] = c
        c.neighbors = [dfs(x) for x in n.neighbors]
        return c
    return dfs(node)
```
O(V + E).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Rate limiting algorithms; Load shedding and graceful degradation (explain each aloud in 1 minute)
- [ ] DSA (Graphs: BFS and DFS on grids): Number of Islands, Max Area of Island, Clone Graph
<!-- extras-tasks:end -->
- [ ] Study serving engines, continuous batching, KV cache, quantization, GPU memory math
- [ ] Study production patterns: streaming, caching, rate limits, fallbacks, gateway, cost control
- [ ] Answer the 5 interview questions aloud
- [ ] AIP-C01: read the exam guide and the Domain 1 task statements
- [ ] AIP-C01: start the Skill Builder Exam Prep Plan
- [ ] AIP-C01 Domain 1: model choice, Converse API, throughput options, customization options
- [ ] Answer the 5 self-check questions
- [ ] P2: one-page design doc
- [ ] P2: repo layout and LangGraph skeleton with stub tools
- [ ] P2: one local end-to-end run

## Resources

- AIP-C01 exam guide: https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html
- Bedrock cross-region inference: https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html
- Bedrock prompt caching: https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html
- vLLM: https://docs.vllm.ai/
