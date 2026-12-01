# Day 19 — LLMOps and model serving

> [← Day 18](day-18.md) · [Day 19 plan](../daily-plan/day-19.md) · [Day 20 →](day-20.md) · [Interview prep index](README.md)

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

### Deep dive: serving an open model yourself — sizing and trade-offs

**When to self-host.** Data must not leave your environment, very high steady volume where per-token API prices cost more than GPUs, a fine-tuned open model, or latency control. Otherwise, a managed API (Bedrock, Azure OpenAI) is usually cheaper to run and simpler.

**Memory sizing.** Weights: parameters × bytes per parameter. 8B model in FP16 ≈ 16 GB; 70B in FP16 ≈ 140 GB (needs several GPUs with tensor parallelism); 70B in 4-bit ≈ ~40 GB. Add the **KV cache**: it grows with (batch size × sequence length × layers × hidden size) — at long contexts and big batches it can be as large as the weights. Leave ~10–20% overhead.

**Throughput.** Inference servers like **vLLM** use **continuous batching** (new requests join the running batch at every decode step) and **PagedAttention** (KV cache in pages, little waste), which give several times the throughput of naive serving. Measure **TTFT** (time to first token), **ITL/TPOT** (time per output token), and total tokens/s at your target concurrency.

**Worked example.** An 8B model on one 24 GB GPU (FP16 weights 16 GB): about 6 GB left for KV cache — enough for moderate concurrency at 4k context. If you need 32k context or 100 concurrent users, use 8-bit/4-bit weights (more room for KV cache) or a bigger GPU. Cost check: GPU $/hour ÷ tokens/hour at real utilization = $/1M tokens — compare with the API price. Low utilization makes self-hosting expensive.

**Production pattern on Kubernetes.** A GPU node pool (Karpenter or a managed node group), the NVIDIA device plugin/GPU operator, vLLM deployment with readiness on model load, an HPA on queue length or GPU utilization (not CPU), a gateway in front for auth/quotas/fallback to a managed API, and DCGM metrics for GPU health.

### Questions to answer aloud

1. Why does continuous batching increase throughput?
2. How much GPU memory does a 13B model need in FP16? What can you do if it does not fit?
3. How do you cut the latency users feel for a chat app?
4. Your app is throttled by the model provider at peak time. What do you change?
5. Why build an internal model gateway?
