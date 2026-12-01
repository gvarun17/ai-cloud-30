# Day 08 — how LLMs work

> [← Day 07](day-07.md) · [Day 08 plan](../daily-plan/day-08.md) · [Day 09 →](day-09.md) · [Interview prep index](README.md)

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

### Deep dive: an LLM request, end to end, with real numbers

Interviewers for AI roles want to know that you understand what happens to cost and latency inside a model call.

**1. Tokenize.** "Explain why the pod is in CrashLoopBackOff" ≈ 12 tokens. A 3,000-word runbook ≈ 4,000 tokens. Code and JSON use more tokens per character than English prose. Everything — price, limits, speed — is counted in tokens.

**2. Prefill.** The model processes **all input tokens in parallel** in one forward pass, and builds the **KV cache** (keys and values for each token in each layer). The prefill time grows with the prompt length and largely decides the **time to first token (TTFT)**. A 50,000-token prompt can take seconds before the first word appears.

**3. Decode.** Then the model generates **one token at a time**: each new token attends to all earlier tokens (read from the KV cache), the model outputs a probability for every token in its vocabulary, and sampling (temperature/top-p) picks one. Decode speed is measured in **tokens per second** per request; a 500-token answer at 50 tokens/s takes 10 s. That is why **streaming** matters: users see words after the TTFT instead of waiting for all 10 s.

**4. Stop.** Generation ends at an end-of-sequence token, a stop sequence, or max tokens.

**Cost example.** A chatbot: 100,000 requests/day; each sends a 1,200-token system prompt + 800 tokens of retrieved context + 100 tokens of question = 2,100 input tokens, and gets 300 output tokens. Daily: 210M input + 30M output tokens. With prices of $X/M input and $Y/M output, daily cost = 210·X + 30·Y. Notice that **input dominates** here because of the long fixed system prompt — prompt caching or a shorter system prompt is the biggest lever, not a shorter answer.

**Why answers differ for the same prompt.** Sampling is random above temperature 0, and even at 0 some serving systems are not perfectly deterministic (batching, floating point). For repeatable outputs: temperature 0, a fixed seed where supported, and structured output validation.

**How to talk about hallucination.** "The model optimizes for plausible continuations, not for truth. I reduce hallucinations by grounding (RAG with citations), instructing it to refuse when the context lacks the answer, using grounding checks, and measuring faithfulness with evals."

### Questions to answer aloud

1. Explain self-attention to a backend engineer in 2 minutes.
2. Why does an LLM hallucinate, and what are 3 ways to reduce it?
3. What is the difference between pre-training and fine-tuning?
4. Why is the same prompt sometimes answered differently?
5. A response is slow. What is the difference between TTFT and tokens per second, and what changes each?
6. Estimate the monthly cost: 100,000 requests a day, 1,500 input tokens and 300 output tokens each. (Show the formula; use any price per million tokens.)

### Mini-lab (30 minutes)

Use a tokenizer (for example `tiktoken` or the Hugging Face tokenizer of an open model) to count tokens for: one English sentence, one Python function, and one JSON object. Note which uses the most tokens per character.
