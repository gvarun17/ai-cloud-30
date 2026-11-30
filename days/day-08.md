# Day 08 — Mon 7 Dec — How LLMs work · AIF-C01 practice exam 2 · P1 Bedrock + cost logging

> Week 2: LLMs + RAG · AIF-C01 exam in 3 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIF-C01 practice exam 2 + review |
| 10:00–12:30 | Interview prep: how LLMs work |
| 13:30–16:00 | Project: P1 Bedrock call with token and cost logging |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## 1. Interview prep — how LLMs work

### What to know

**From text to output**
1. **Tokenization:** text → token IDs (byte-pair encoding or similar). "Kubernetes" may be 3 tokens.
2. **Embedding layer:** each token ID → a vector. Position information is added (positional encodings or rotary embeddings).
3. **Transformer blocks** (repeated many times):
   - **Self-attention:** each token makes a query (Q), a key (K) and a value (V). The attention weight between two tokens = softmax(Q·K / √d). The output for a token = the weighted sum of the values. This lets "it" find "the server" earlier in the sentence.
   - **Multi-head attention:** several attention heads learn different relations.
   - **Feed-forward network** after attention, with residual connections and layer normalization.
4. **Output layer:** a probability for every token in the vocabulary.
5. **Decoding:** pick the next token (greedy, or sample with temperature/top-p). Add it to the input. Repeat. This is **autoregressive** generation.

**Training stages**
- **Pre-training:** predict the next token on a huge text corpus (self-supervised).
- **Supervised fine-tuning (SFT):** learn to follow instructions from example pairs.
- **Preference tuning (RLHF / DPO):** learn which answers humans prefer.

**Why models hallucinate**
- The model predicts likely text, not true text. If the facts are not in its weights or its context, it still writes something fluent.
- Fixes: RAG with trusted sources, ask for citations, lower temperature, let the model say "I don't know," and check outputs with evals.

**Context window and cost**
- The window holds the system prompt, history, retrieved documents and the response.
- Attention cost grows with sequence length. Long prompts are slower and cost more.
- Cost per call = input tokens × input price + output tokens × output price. Output tokens usually cost more.

**KV cache (for interviews about latency)**
- During generation, the model stores the keys and values of earlier tokens so that it does not compute them again. This makes each new token faster, but it uses GPU memory.
- **Time to first token (TTFT)** depends on prompt length (prefill). **Tokens per second** depends on decoding speed.

<!-- deep:interview:start -->
### Deep dive: an LLM request, end to end, with real numbers

Interviewers for AI roles want to know that you understand what happens to cost and latency inside a model call.

**1. Tokenize.** "Explain why the pod is in CrashLoopBackOff" ≈ 12 tokens. A 3,000-word runbook ≈ 4,000 tokens. Code and JSON use more tokens per character than English prose. Everything — price, limits, speed — is counted in tokens.

**2. Prefill.** The model processes **all input tokens in parallel** in one forward pass, and builds the **KV cache** (keys and values for each token in each layer). The prefill time grows with the prompt length and largely decides the **time to first token (TTFT)**. A 50,000-token prompt can take seconds before the first word appears.

**3. Decode.** Then the model generates **one token at a time**: each new token attends to all earlier tokens (read from the KV cache), the model outputs a probability for every token in its vocabulary, and sampling (temperature/top-p) picks one. Decode speed is measured in **tokens per second** per request; a 500-token answer at 50 tokens/s takes 10 s. That is why **streaming** matters: users see words after the TTFT instead of waiting for all 10 s.

**4. Stop.** Generation ends at an end-of-sequence token, a stop sequence, or max tokens.

**Cost example.** A chatbot: 100,000 requests/day; each sends a 1,200-token system prompt + 800 tokens of retrieved context + 100 tokens of question = 2,100 input tokens, and gets 300 output tokens. Daily: 210M input + 30M output tokens. With prices of $X/M input and $Y/M output, daily cost = 210·X + 30·Y. Notice that **input dominates** here because of the long fixed system prompt — prompt caching or a shorter system prompt is the biggest lever, not a shorter answer.

**Why answers differ for the same prompt.** Sampling is random above temperature 0, and even at 0 some serving systems are not perfectly deterministic (batching, floating point). For repeatable outputs: temperature 0, a fixed seed where supported, and structured output validation.

**How to talk about hallucination.** "The model optimizes for plausible continuations, not for truth. I reduce hallucinations by grounding (RAG with citations), instructing it to refuse when the context lacks the answer, using grounding checks, and measuring faithfulness with evals."
<!-- deep:interview:end -->

### Questions to answer aloud

1. Explain self-attention to a backend engineer in 2 minutes.
2. Why does an LLM hallucinate, and what are 3 ways to reduce it?
3. What is the difference between pre-training and fine-tuning?
4. Why is the same prompt sometimes answered differently?
5. A response is slow. What is the difference between TTFT and tokens per second, and what changes each?
6. Estimate the monthly cost: 100,000 requests a day, 1,500 input tokens and 300 output tokens each. (Show the formula; use any price per million tokens.)

### Mini-lab (30 minutes)

Use a tokenizer (for example `tiktoken` or the Hugging Face tokenizer of an open model) to count tokens for: one English sentence, one Python function, and one JSON object. Note which uses the most tokens per character.

---

## 2. Certification — AIF-C01 practice exam 2

<!-- deep:cert:start -->
### Deep dive: Amazon Bedrock features you must know cold

About half of AIF-C01's scenario questions touch Bedrock. Know each feature by **what problem it solves**.

- **Model choice (one API):** models from Amazon (Nova, Titan) and other providers. The **Converse API** gives one request format for chat across models. **Playgrounds** let you try models and parameters in the console.
- **Knowledge Bases (managed RAG):** data source (S3, web crawler, Confluence, SharePoint…) → parsing and chunking → embeddings (Titan/Cohere embedding models) → a vector store → `Retrieve` or `RetrieveAndGenerate` with **citations**. Solves "answer from our documents, kept up to date".
- **Agents:** an FM that plans multi-step tasks and calls **action groups** (Lambda functions with an API schema) and Knowledge Bases. Solves "do things", not only "say things" (check an order, file a ticket).
- **Guardrails:** filters for harmful content and prompt attacks, **denied topics**, word filters, **PII** masking/blocking, **contextual grounding** checks. Apply to inputs and outputs; work with agents and Knowledge Bases.
- **Model evaluation:** automatic (built-in metrics and datasets, or LLM-as-a-judge) and **human** evaluation (your team or an AWS-managed workforce). Solves "which model is best for our task?"
- **Customization:** fine-tuning (labeled data), continued pre-training (unlabeled data), **distillation** (a large model teaches a smaller one). Custom models usually need **Provisioned Throughput** to run.
- **Throughput and price options:** on-demand, batch inference (cheaper, offline), provisioned throughput.
- **Data privacy:** your prompts and outputs are not used to train the base models; data can stay in your region; use VPC endpoints (PrivateLink) and KMS.

**Practice: name the feature.**
1. "Stop the assistant from discussing investment advice" → Guardrails, denied topic.
2. "Answer questions from 10,000 PDFs in S3 with source links" → Knowledge Bases.
3. "Let users reschedule appointments through chat" → Agents with an action group calling the booking API.
4. "Compare three models on our own Q&A dataset" → Bedrock model evaluation.
5. "Make a small model behave like a large one to save cost" → distillation.
6. "Mask customer phone numbers in responses" → Guardrails sensitive-information filters.
<!-- deep:cert:end -->

### Steps

1. Use a full-length practice exam (Skill Builder official practice exam with a subscription, or a third-party set such as Tutorials Dojo).
2. 65 questions in 90 minutes, no notes.
3. Score target: 75% or more.
4. Review every question, including the right ones. Ask: "Why are the other 3 options wrong?"
5. Update `weak-answers.md` and your domain error count.

### Review: Domain 3 scenario patterns

| The question says | The answer is usually |
| --- | --- |
| "Company data", "up to date", "without retraining" | RAG / Bedrock Knowledge Bases |
| "Specific style or format", "labeled examples" | Fine-tuning |
| "Domain language", "unlabeled documents" | Continued pre-training |
| "Multi-step task", "call APIs" | Agents for Amazon Bedrock |
| "Least effort", "no ML expertise" | Bedrock (or an AI service like Comprehend) |
| "Consistent output" | Lower temperature |
| "Block harmful content", "redact PII" | Guardrails for Amazon Bedrock |

---

## 3. Project — P1 Bedrock call with token and cost logging

### Lab steps

1. In the Bedrock console, open **Model access** and enable one text model and one embedding model (for example an Amazon Titan / Nova model and Titan Text Embeddings V2) in your region.
2. Add `boto3` to `requirements.txt`. Create `app/llm.py`:
   ```python
   import boto3, json, time, logging, os

   log = logging.getLogger("llm")
   brt = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "ap-south-1"))
   MODEL_ID = os.getenv("MODEL_ID")
   PRICE_IN = float(os.getenv("PRICE_IN_PER_1M", "0"))   # USD per 1M input tokens
   PRICE_OUT = float(os.getenv("PRICE_OUT_PER_1M", "0"))

   def chat(system: str, user: str, max_tokens: int = 512, temperature: float = 0.2) -> dict:
       t0 = time.perf_counter()
       resp = brt.converse(
           modelId=MODEL_ID,
           system=[{"text": system}],
           messages=[{"role": "user", "content": [{"text": user}]}],
           inferenceConfig={"maxTokens": max_tokens, "temperature": temperature},
       )
       usage = resp["usage"]
       cost = usage["inputTokens"] / 1e6 * PRICE_IN + usage["outputTokens"] / 1e6 * PRICE_OUT
       out = {
           "text": resp["output"]["message"]["content"][0]["text"],
           "input_tokens": usage["inputTokens"],
           "output_tokens": usage["outputTokens"],
           "latency_ms": round((time.perf_counter() - t0) * 1000),
           "cost_usd": round(cost, 6),
       }
       log.info(json.dumps({k: v for k, v in out.items() if k != "text"}))
       return out
   ```
3. Add a `POST /chat` route that calls `chat()` and returns the text plus the usage fields.
4. Give the ECS **task role** `bedrock:InvokeModel` and `bedrock:Converse` on that model ARN only.
5. Publish the token counts as CloudWatch metrics. Use the Embedded Metric Format (EMF) in the log line, or `put_metric_data`. Add a "tokens and cost per hour" widget to the dashboard.
6. Deploy through the pipeline and test with `curl`.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Latency numbers to know

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-1-latency-numbers-to-know.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-1-latency-numbers-to-know.html)

**The problem.** In a design interview you must judge quickly whether a design can meet a latency target. You need rough numbers for how long things take.

**The numbers (order of magnitude)**

| Operation | Time |
| --- | --- |
| CPU L1 cache read | ~1 ns |
| Main memory read | ~100 ns |
| Read 1 MB from memory | ~10–50 µs |
| SSD random read | ~100 µs |
| Network round trip, same AZ | ~0.2–0.5 ms |
| Round trip between AZs | ~1–2 ms |
| Redis GET (network included) | ~0.5–1 ms |
| Indexed DB query | ~1–10 ms |
| HDD seek | ~5–10 ms |
| Round trip Mumbai ↔ US East | ~180–250 ms |
| LLM time to first token | ~0.3–2 s |

**How to use them**
1. Write the request path as a list of steps.
2. Put a time on each step from the table.
3. Add them (sequential steps) or take the max (parallel steps).
4. Compare with the target (for example p95 < 200 ms) and find the biggest term.

**Worked example.** A product page: gateway (1 ms) → product service → 3 DB queries in sequence (3 × 5 ms) → a call to the pricing service in another region (200 ms) → render (10 ms) ≈ 226 ms. The cross-region call is 88% of the time. Fix: put a regional cache or a replica of the pricing data in the same region → about 30 ms.

**On AWS / Azure**
- Keep chatty services in the same region (and ideally the same AZ for hot paths); use cross-AZ for resilience, knowing it costs ~1 ms and data-transfer fees.
- Use CloudWatch/X-Ray (or Application Insights) traces to get the real numbers instead of guessing.

**Trade-offs and common mistakes**
- Mistake: N+1 queries — 100 sequential 5 ms queries is 500 ms. Batch them.
- Mistake: optimizing CPU code (ns) while the request makes 3 cross-region calls (ms).
- Averages hide tails: if one call has p99 = 1 s, a page that makes 10 such calls hits it often.

**Interview Q&A**
- *Q: Can we serve 50 ms p95 from a single region to users in India and the US?* A: No: the round trip to the far region alone is about 200 ms. You need a CDN/edge for static parts and regional deployments (or read replicas) for dynamic data.
- *Q: Why do microservices often get slower than the monolith?* A: Each in-memory call (~ns) becomes a network call (~ms) with serialization and retries; long synchronous chains add up.

### 4.2 Throughput, latency and Little's law

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-2-throughput-latency-and-little-s-law.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-2-throughput-latency-and-little-s-law.html)

**The problem.** How many servers, threads or DB connections do you need? Throughput (requests per second) and latency (time per request) are linked, and Little's law gives the link.

**How it works**
- **Little's law:** L = λ × W
  - L = average number of requests **in the system** (in flight)
  - λ = arrival rate (requests per second)
  - W = average time each request spends in the system (seconds)
- It holds for any stable system: a thread pool, a queue, a whole service.
- Use it to size **concurrency**: threads, connections, Lambda concurrency, pods.

**Worked example 1 — thread pool.** λ = 200 req/s, W = 0.5 s → L = 100 requests in flight. With 4 instances you need about 25 concurrent workers per instance, plus headroom (say 40).

**Worked example 2 — latency spike.** The DB slows and W becomes 2 s at the same λ. L = 400. The pools (4 × 40 = 160) are exhausted, new requests queue, W rises further → a spiral. This is why you need **timeouts** (cap W) and **backpressure** (cap λ).

**Worked example 3 — Lambda.** 1,000 req/s, 300 ms each → 300 concurrent executions. Check the account's concurrency limit and the DB's connection limit (use RDS Proxy).

**On AWS / Azure**
- Lambda concurrency = λ × duration; RDS max connections; ALB target capacity; Azure Functions scale limits.
- Watch: in-flight requests, pool usage, and queue wait time.

**Trade-offs and common mistakes**
- Higher throughput often means larger batches and more waiting (higher latency) — choose per use case.
- Mistake: sizing on average latency only; size on p95/p99 W for headroom.
- Mistake: more threads than the dependency can handle — you just move the queue to the DB.

**Interview Q&A**
- *Q: Our service handles 300 RPS at 100 ms. How many DB connections?* A: In-flight ≈ 300 × 0.1 = 30 (if every request holds a connection for the whole time). With headroom, 40–50 across all instances — and use a pooler so that instances share them.
- *Q: Why did latency explode when traffic rose only 20%?* A: Near full utilization, queueing time grows very fast (it approaches infinity as utilization → 100%). Keep utilization of critical resources around 60–70%.

---

## 5. DSA — Binary search

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d08-binary-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d08-binary-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Binary search** finds a target in a **sorted** space by checking the middle and throwing away the half that cannot contain the answer. Each step halves the space: 1 million items need at most ~20 checks (log₂ 10⁶ ≈ 20). It also works on any **monotonic condition**: "find the smallest x such that condition(x) is true" (binary search on the answer).

**Spot it when**
- The data is sorted, or rotated-sorted.
- "Minimum speed/capacity/time such that …" (the answer space is sorted: if speed s works, any faster speed works).
- O(log n) is required.

**Walkthrough (nums = [-1,0,3,5,9,12,17,21], target 12).** lo=0, hi=7 → mid=3 (5) < 12 → lo=4. mid=5 (12) = target → return 5. Two checks.

**Templates**
```python
# 1) Exact match
lo, hi = 0, len(a) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if a[mid] == target: return mid
    if a[mid] < target: lo = mid + 1
    else: hi = mid - 1
return -1

# 2) Smallest x in [lo, hi] where ok(x) is True (binary search on the answer)
while lo < hi:
    mid = (lo + hi) // 2
    if ok(mid): hi = mid        # mid works; maybe something smaller works too
    else: lo = mid + 1
return lo
```

**Complexity.** O(log n) time, O(1) space. Binary search on the answer: O(log(range) × cost of ok()).

**Common mistakes**
- Infinite loops: with `lo < hi`, use `hi = mid` and `lo = mid + 1` (never `lo = mid`).
- Mixing the two templates' loop conditions.
- In rotated arrays: not checking which half is sorted first.

**Practice**

**1. [Binary Search](https://leetcode.com/problems/binary-search/)** — *Hint:* template 1.
<details><summary>Solution</summary>

Template 1 above. O(log n).
</details>

**2. [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/)** — *Hint:* at each step, one half is sorted. If the target is inside the sorted half's range, go there; otherwise go to the other half.
<details><summary>Solution</summary>

```python
def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```
O(log n).
</details>

**3. [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/)** — *Hint:* binary search the speed k in [1, max(piles)]; `ok(k)` = total hours `Σ ceil(p / k) ≤ h`.
<details><summary>Solution</summary>

```python
def minEatingSpeed(piles, h):
    lo, hi = 1, max(piles)
    while lo < hi:
        k = (lo + hi) // 2
        hours = sum((p + k - 1) // k for p in piles)
        if hours <= h:
            hi = k
        else:
            lo = k + 1
    return lo
```
O(n log max(piles)).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Latency numbers to know; Throughput, latency and Little's law (explain each aloud in 1 minute)
- [ ] DSA (Binary search): Binary Search, Search in Rotated Sorted Array, Koko Eating Bananas
<!-- extras-tasks:end -->
- [ ] Study tokenization, self-attention, decoding, training stages, KV cache
- [ ] Answer the 6 interview questions aloud (do the cost estimate on paper)
- [ ] Mini-lab: count tokens for text, code and JSON
- [ ] AIF-C01 practice exam 2 (65 questions, 90 minutes), score ≥ 75%
- [ ] Review every question and update `weak-answers.md`
- [ ] Learn the Domain 3 scenario-pattern table
- [ ] P1: enable model access in Bedrock
- [ ] P1: `llm.py` with the Converse API, token usage and cost logging
- [ ] P1: least-privilege Bedrock permission on the task role
- [ ] P1: token and cost metrics on the dashboard

## Resources

- Bedrock Converse API: https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html
- "Attention Is All You Need": https://arxiv.org/abs/1706.03762
- CloudWatch Embedded Metric Format: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html
