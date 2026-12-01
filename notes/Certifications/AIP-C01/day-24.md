# Day 24 — AIP-C01 Domains 4 (12%) and 5 (11%)

> [← Day 23](day-23.md) · [Day 24 plan](../../daily-plan/day-24.md) · [Day 25 →](day-25.md) · [AIP-C01 index](README.md)

### Domain 4 — Operational efficiency and optimization

- **Cost:** choose the smallest model that passes your evals; prompt caching; shorter prompts and outputs; batch inference; intelligent prompt routing; provisioned throughput only when usage is steady and high; distillation to a smaller model.
- **Latency:** streaming; latency-optimized inference (for supported models); smaller models; fewer retrieval chunks; cache answers; parallel tool calls; keep the app in the same region as the model.
- **Throughput and quotas:** know the on-demand quotas (tokens and requests per minute); request increases; cross-region inference profiles; exponential backoff with jitter on `ThrottlingException`.
- **Vector store efficiency:** right embedding dimension; binary embeddings; OpenSearch Serverless capacity settings; index tuning.
- **Monitoring:** CloudWatch metrics for Bedrock (`Invocations`, `InvocationLatency`, `InputTokenCount`, `OutputTokenCount`, `InvocationThrottles`, `InvocationClientErrors`); dashboards and alarms; cost allocation with **application inference profiles** and tags.

### Domain 5 — Testing, validation and troubleshooting

- **Model evaluation jobs:** automatic (accuracy, robustness, toxicity on built-in or custom datasets), human (your team or AWS-managed), **LLM-as-a-judge** (correctness, completeness, faithfulness, harmfulness).
- **RAG evaluation** for Knowledge Bases: retrieval (context relevance, coverage) and retrieve-and-generate (correctness, faithfulness, citation precision).
- **Agent tracing:** turn on trace in agent calls to see the pre-processing, orchestration (rationale, tool calls) and post-processing steps.
- **Common errors and fixes:**
  - `AccessDeniedException`: IAM, model access not enabled, SCP, or wrong region.
  - `ThrottlingException`: quota hit → backoff, cross-region inference, provisioned throughput.
  - `ValidationException`: wrong request body, too many tokens for the context window, wrong parameter names.
  - `ModelNotReadyException` / timeouts: retry with backoff; check the model status.
  - Poor RAG answers: check ingestion sync status, chunking, retrieval results (call `Retrieve` alone), metadata filters.
- **Testing practices:** golden datasets, regression evals in CI, A/B tests, canary releases of new prompts/models.

### Deep dive: AIP-C01 Domains 4 and 5 — optimize, test and troubleshoot

**Optimization (Domain 4, 12%).** Think in three dimensions and their levers.
- **Cost:** smallest model that passes evals; **prompt caching**; trim retrieved context (fewer, better chunks); cap output tokens; **batch inference** for offline; **intelligent prompt routing**; distillation; provisioned throughput only for steady high use; tag usage with **application inference profiles** for chargeback.
- **Latency:** streaming; **latency-optimized inference** for supported models; smaller models; shorter prompts; cache answers; parallel tool calls; keep components in the same region.
- **Throughput/reliability:** quotas (request increases), **cross-region inference**, retries with backoff + jitter, provisioned throughput, async queues to smooth peaks.
- **Monitoring:** CloudWatch Bedrock metrics — `Invocations`, `InvocationLatency`, `InputTokenCount`, `OutputTokenCount`, `InvocationThrottles`, `InvocationClientErrors`/`ServerErrors`; dashboards and alarms; invocation logs for deep analysis.

**Testing and validation (Domain 5, 11%).**
- **Model evaluation jobs:** automatic (built-in tasks/metrics or your dataset), **human** (your team or AWS-managed), **LLM-as-a-judge** (correctness, completeness, faithfulness, harmfulness, etc.).
- **RAG evaluation** for Knowledge Bases: retrieval-only (context relevance, coverage) and retrieve-and-generate (correctness, faithfulness, citation precision/coverage).
- **Regression testing:** golden datasets in CI; canary releases of new prompts/models; A/B tests on real traffic.

**Troubleshooting map.**
| Symptom | Likely cause → fix |
| --- | --- |
| `AccessDeniedException` | Model access not enabled, IAM missing the model ARN, SCP deny, wrong region |
| `ThrottlingException` | Quota reached → backoff, cross-region inference, quota increase, provisioned throughput |
| `ValidationException` | Wrong body/parameters, input longer than the context window, unsupported feature for that model |
| Agent does the wrong thing | Enable **trace** to see the orchestration steps; fix instructions or action-group schemas |
| KB answers poorly | Check ingestion job status/errors, call `Retrieve` alone to inspect chunks, adjust chunking/metadata filters |
| Guardrail blocks good answers | Review the guardrail trace/intervention reason; tune thresholds or topic definitions |

**Worked scenario.** "After a model upgrade, users report worse answers and higher cost." → Run the evaluation set on old vs new model; compare token usage per request in CloudWatch/invocation logs; roll back via the inference profile/config flag; fix the prompt for the new model; release as a canary.

### Self-check

1. You must track Bedrock cost per application. What do you use?
2. Users wait too long for the first words of a reply. Name 2 fixes.
3. You get `ValidationException` only on long documents. Why?
4. A Knowledge Base gives wrong answers. What do you check first?
5. Which evaluation type uses a model to judge faithfulness and completeness?

<details><summary>Answers</summary>

1. Application inference profiles with tags (and cost allocation). 2. Streaming; a smaller or latency-optimized model; a shorter prompt. 3. The input is larger than the model's context window. 4. Call `Retrieve` alone to see the retrieved chunks (and check the sync status). 5. LLM-as-a-judge evaluation.
</details>
