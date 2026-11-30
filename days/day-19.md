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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Rate limiting algorithms

- **What:** Token bucket (tokens refill at a rate; allows bursts), leaky bucket (fixed outflow), fixed window, sliding window log/counter.
- **When / trade-off:** Token bucket is the common default. Distributed limits need a shared store (Redis) or local limits per node.
- **Say it in an interview:** "Token bucket per API key in Redis, with a local fallback if Redis is down."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-1-rate-limiting-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-1-rate-limiting-algorithms.html)

### 4.2 Load shedding and graceful degradation

- **What:** Under overload, reject low-priority work early (503/429) and turn off non-critical features.
- **When / trade-off:** Keeps the core path alive. You must define priorities in advance.
- **Say it in an interview:** "Checkout stays up; recommendations and reviews degrade first."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d19-2-load-shedding-and-graceful-degradation.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d19-2-load-shedding-and-graceful-degradation.html)

---

## 5. DSA — Graphs: BFS and DFS on grids

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- A grid is a graph: neighbors are up, down, left and right.
- Mark cells as visited (in place or with a set) to avoid loops.
- Count components by starting a DFS/BFS from each unvisited cell.

**Practice**

| Problem | Level |
| --- | --- |
| [Number of Islands](https://leetcode.com/problems/number-of-islands/) | Medium |
| [Max Area of Island](https://leetcode.com/problems/max-area-of-island/) | Medium |
| [Clone Graph](https://leetcode.com/problems/clone-graph/) | Medium |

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
