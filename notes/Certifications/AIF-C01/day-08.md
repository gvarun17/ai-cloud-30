# Day 08 — AIF-C01 practice exam 2

> [← Day 07](day-07.md) · [Day 08 plan](../../daily-plan/day-08.md) · [Day 09 →](day-09.md) · [AIF-C01 index](README.md)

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
