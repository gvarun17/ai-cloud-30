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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Latency numbers to know

- **What:** Memory read ~100 ns; SSD read ~100 µs; same-AZ network round trip ~0.5 ms; cross-region round trip 50–150 ms; LLM time to first token ~0.3–2 s.
- **When / trade-off:** Use them for quick estimates and to spot where time goes in a design.
- **Say it in an interview:** "A cross-region call in the hot path costs more than 100 database lookups in memory."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-1-latency-numbers-to-know.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-1-latency-numbers-to-know.html)

### 4.2 Throughput, latency and Little's law

- **What:** Little's law: items in the system = arrival rate × time in system. With 200 RPS and 0.5 s latency, about 100 requests are in flight.
- **When / trade-off:** Use it to size thread pools, connection pools and concurrency limits.
- **Say it in an interview:** "At 200 RPS and 500 ms, I need about 100 concurrent workers, plus headroom."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d08-2-throughput-latency-and-little-s-law.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d08-2-throughput-latency-and-little-s-law.html)

---

## 5. DSA — Binary search

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d08-binary-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d08-binary-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Search a sorted space by halving it: O(log n).
- Use `lo <= hi` or `lo < hi` consistently; check the mid-point update to avoid infinite loops.
- Binary search on the answer: find the smallest value that makes a condition true.

**Practice**

| Problem | Level |
| --- | --- |
| [Binary Search](https://leetcode.com/problems/binary-search/) | Easy |
| [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | Medium |
| [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | Medium |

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
