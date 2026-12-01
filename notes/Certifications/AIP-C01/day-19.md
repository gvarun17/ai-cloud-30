# Day 19 — AIP-C01: start

> [Day 19 plan](../../daily-plan/day-19.md) · [Day 20 →](day-20.md) · [AIP-C01 index](README.md)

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

### Self-check

1. Your app must work with models from 3 providers with one code path. Which API?
2. You get throttling errors at peak in one region. Which Bedrock feature helps first?
3. You must score 2 million documents overnight at the lowest price. Which option?
4. You want a small, cheap model that behaves like a large one on your task. Which customization?
5. Your system prompt is 6,000 tokens and the same for every call. What cuts cost and latency?

<details><summary>Answers</summary>

1. The Converse API. 2. A cross-region inference profile (and retries with backoff). 3. Batch inference. 4. Model distillation. 5. Prompt caching.
</details>
