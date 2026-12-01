# Day 16 — AI-300 Domains 4 and 5 + practice test 2

> [← Day 15](day-15.md) · [Day 16 plan](../../daily-plan/day-16.md) · [Day 17 →](day-17.md) · [AI-300 index](README.md)

### Domain 4 — GenAI quality assurance and observability (10–15%)

**Evaluations in Foundry**
- **Quality evaluators (AI-assisted):** groundedness, relevance, coherence, fluency, similarity, retrieval quality.
- **NLP metrics:** F1, BLEU, ROUGE, METEOR (against a reference answer).
- **Risk and safety evaluators:** hate/unfairness, sexual, violence, self-harm, protected material, indirect attack (jailbreak through documents).
- **Agent evaluators:** intent resolution, tool-call accuracy, task adherence.
- Run evaluations from the portal or the SDK on a test dataset (JSONL), and in CI before release.
- **Continuous evaluation** samples production traffic and evaluates it.

**Observability**
- **Tracing** with OpenTelemetry: each model call, tool call and retrieval is a span. Traces go to **Application Insights**.
- Monitor tokens, latency, errors and evaluation scores on dashboards. Alert on drops.

**Content safety**
- **Azure AI Content Safety:** filters for hate, sexual, violence and self-harm (severity levels), **Prompt Shields** (direct and indirect prompt attacks), groundedness detection, protected material detection.
- Default content filters apply to model deployments; you can configure stricter ones.

### Domain 5 — Optimize GenAI systems and model performance (10–15%)

- **Model choice:** a smaller model when quality is enough (lower cost and latency). Use benchmarks and your own evals.
- **Prompt optimization:** shorter prompts, fewer examples, structured outputs.
- **RAG tuning:** chunk size, top-k, hybrid search, semantic ranker.
- **Caching:** cache repeated answers and reused prompt prefixes.
- **Throughput:** provisioned throughput for steady load; batch for offline work; spread across regions (Global/Data Zone deployments).
- **Fine-tuning lifecycle:** prepare JSONL training data → fine-tune (for example LoRA-based supervised fine-tuning) → evaluate against the base model → deploy the fine-tuned model → monitor. **Distillation:** train a smaller model on a larger model's outputs.
- Monitor inference cost and performance; set quotas and alerts.

### Practice test 2

1. A new practice set, timed (120 minutes or a proportional time).
2. **Target: 75% or more.**
3. Update the weak-domain counts. Tomorrow you study only the 2 weakest domains.

### Deep dive: evaluating and optimizing GenAI apps on Azure

**Why evaluation is its own domain.** GenAI output is non-deterministic, and prompt/model/data changes can silently make it worse. AI-300 expects you to treat evaluation like testing in CI/CD.

**Evaluators in Foundry (know the families).**
- **AI-assisted quality** (a judge model scores 1–5): **groundedness** (is the answer supported by the provided context?), **relevance** (does it answer the question?), **coherence**, **fluency**, **similarity** to a ground-truth answer; **retrieval** quality for RAG.
- **NLP metrics** (need a reference answer): F1, BLEU, ROUGE, METEOR.
- **Risk and safety** evaluators: hate/unfairness, sexual, violence, self-harm, protected material, **indirect attacks** (jailbreaks hidden in documents), code vulnerabilities.
- **Agent** evaluators: intent resolution, **tool-call accuracy**, task adherence.

**Where evaluations run.** On a test dataset (JSONL with query, context, response, ground truth) from the portal or SDK; in **GitHub Actions** as a release gate (fail the pipeline if groundedness drops below a threshold); and **continuously** on sampled production traffic.

**Observability.** Instrument the app with **OpenTelemetry tracing** — each model call, retrieval and tool call becomes a span — and send traces to **Application Insights**. Dashboards: tokens, latency, errors, evaluation scores, safety flags.

**Content safety.** **Azure AI Content Safety** provides harm categories with severity levels, **Prompt Shields** (detects direct jailbreak attempts and **indirect** attacks in documents/tool outputs), **groundedness detection**, and **protected material** detection. Deployments have default content filters you can make stricter.

**Optimization levers (cost, latency, quality).**
- **Model choice:** a smaller model when evaluations show quality is enough; route by task difficulty.
- **Prompt:** shorter prompts, fewer few-shot examples, structured outputs; put stable content first to benefit from **prompt caching**.
- **RAG:** chunk size, top-k, hybrid search + semantic ranker, filters.
- **Capacity:** provisioned throughput for steady load; batch for offline; global/data-zone deployments for capacity.
- **Fine-tuning lifecycle:** prepare JSONL examples → fine-tune (often LoRA-based) → **evaluate against the base model** → deploy → monitor; **distillation** trains a small model on a large model's outputs.

**Worked example.** A new prompt raised fluency but groundedness fell from 4.4 to 3.9 on the test set. The CI gate (≥ 4.2) blocks the release. Fix: add "answer only from the sources, cite them" and move the instructions before the documents; groundedness returns to 4.5.

### Self-check

1. Which evaluator checks that an answer is supported by the retrieved context?
2. Which Azure AI Content Safety feature detects prompt attacks hidden in documents?
3. Where do Foundry traces go?
4. Name 3 ways to cut the cost of a GenAI app on Azure.
5. What are the steps of the fine-tuning lifecycle?

<details><summary>Answers</summary>

1. Groundedness. 2. Prompt Shields (indirect attacks). 3. Application Insights (OpenTelemetry). 4. Smaller model, shorter prompts, caching, batch, provisioned throughput for steady load. 5. Prepare data → fine-tune → evaluate vs base → deploy → monitor.
</details>
