# Day 05 — AIF-C01 Domain 3 (part 2): model choice, Bedrock vs SageMaker, cost

> [← Day 04](day-04.md) · [Day 05 plan](../../daily-plan/day-05.md) · [Day 06 →](day-06.md) · [AIF-C01 index](README.md)

### What to know

**Bedrock vs SageMaker**

| | Amazon Bedrock | Amazon SageMaker AI |
| --- | --- | --- |
| What | Managed FMs through an API | Full platform to build, train, tune and host models |
| Infrastructure | Serverless; you do not manage it | You choose instances (or serverless inference) |
| Customization | Fine-tuning, continued pre-training, distillation, Knowledge Bases, Agents | Any model, any training code |
| Best for | GenAI apps fast, with little ML skill | Custom ML, full control, open models (JumpStart) |

**Bedrock pricing and throughput**
- **On-demand:** pay per input and output token. Good for variable traffic.
- **Batch inference:** lower price for large offline jobs.
- **Provisioned Throughput:** buy model units for a fixed time. Needed for custom (fine-tuned) models, and gives stable capacity.
- Cost levers: choose a smaller model that meets quality, shorten prompts, cache repeated answers, limit max tokens, use batch for offline work.

**Choosing a model (exam pattern)**
- Smaller and cheaper models for classification, extraction and simple Q&A.
- Larger models for complex reasoning and long documents.
- Check the context window when you need to process long inputs.
- Check modality: image generation needs an image model; document Q&A with images needs a multimodal model.
- Check region availability and the licence.

**Other Domain 3 points**
- **Bedrock Playgrounds** let you test models and parameters in the console.
- **Model evaluation in Bedrock:** automatic (with built-in metrics) or human (your team or AWS-managed).
- **Vector stores for embeddings:** OpenSearch Serverless, Aurora PostgreSQL (pgvector), Amazon Neptune, DocumentDB, RDS for PostgreSQL.

### Deep dive: Bedrock vs SageMaker, and how cost really works

**The core decision.** Bedrock = "I want to **use** foundation models through an API, with managed RAG, agents and guardrails, and no infrastructure". SageMaker = "I want to **build, train, tune or host** models myself with full control". Many exam answers hinge on "least operational overhead" (→ Bedrock or an AI service) vs "custom model / full control / any framework" (→ SageMaker).

**How Bedrock charges.**
- **On-demand:** price per 1,000 (or 1M) input tokens + output tokens. Output tokens usually cost more. Good for variable or unpredictable use.
- **Batch:** submit many prompts in a file in S3; results arrive later in S3, at a lower price. Good for offline jobs (summarize 1M documents overnight).
- **Provisioned Throughput:** you buy **model units** for a term (or no commitment at higher hourly cost) for guaranteed throughput — and it is **required for most custom (fine-tuned) models**.
- Customization jobs and Knowledge Bases' vector stores add their own costs.

**Worked cost example.** A summarization feature: 50,000 requests/day, 2,000 input tokens and 300 output tokens each. Daily input = 100M tokens, output = 15M tokens. Multiply by the model's per-token prices to get the daily cost. Then the levers: a smaller model (often 5–10× cheaper), shorter prompts (trim context), lower max tokens, caching repeated answers, and batch for anything that does not need a real-time answer. The exam may ask which change "reduces cost the most with minimal effort" — usually choosing a smaller model that still meets quality, or batch for offline work.

**Model choice in one sentence.** Pick by modality, quality on your task, latency, context window, cost, language, and customization support; test in **Bedrock playgrounds** and confirm with **model evaluation** jobs.

**Other Domain 3 facts.** SageMaker JumpStart offers open models you deploy on your own endpoints. Bedrock **Custom Model Import** brings your own open-weights model into Bedrock. Vector stores for Knowledge Bases include OpenSearch Serverless and Aurora PostgreSQL with pgvector.

### Self-check

1. Your team has no ML engineers and needs a summarization feature in two weeks. Bedrock or SageMaker?
2. You fine-tuned a model in Bedrock. What do you need to run inference on it?
3. Name three ways to cut Bedrock cost.
4. You must run an open model with custom training code. Which service?
5. Which Bedrock option gives a lower price for millions of offline requests?

<details><summary>Answers</summary>

1. Bedrock. 2. Provisioned Throughput (for most custom models). 3. Smaller model, shorter prompts / max tokens, caching, batch inference. 4. SageMaker. 5. Batch inference.
</details>
