# Day 22 — AIP-C01 Domain 2 scenario practice

> [← Day 21](day-21.md) · [Day 22 plan](../../daily-plan/day-22.md) · [Day 23 →](day-23.md) · [AIP-C01 index](README.md)

### Deep dive: how to read AIP-C01 scenario questions

AIP-C01 questions are long (often 100–200 words) and several answers are technically possible. The skill is to find **the one requirement that decides**.

**A method for each question.**
1. **Read the final sentence first:** what is asked and the qualifier — "MOST operationally efficient", "LEAST latency", "MOST cost-effective", "with the LEAST development effort", "MOST secure".
2. **Scan the scenario for hard constraints:** data residency, "must not leave the VPC", "must stream", "existing REST API", "human approval required", "near real time", "millions of documents nightly", "custom model".
3. **Predict the answer** before reading the options (for example "this needs return of control" or "prompt caching").
4. **Eliminate** options that break any hard constraint (a public endpoint when traffic must stay private; synchronous API Gateway for a 5-minute job).
5. **Choose** between the remaining ones with the qualifier: managed and serverless for "least effort"; caching/smaller models/batch for "cost"; streaming/caching/closer region for "latency".

**Distractor patterns to recognize.**
- A custom build (SageMaker endpoint, self-hosted vector DB) when a managed feature already does it.
- The right service with the wrong feature (Guardrails denied topics vs PII filters; Knowledge Bases `Retrieve` vs `RetrieveAndGenerate`).
- Fixes for the wrong problem: provisioned throughput for a latency issue caused by a long prompt (prompt caching/shorter context is the fix).
- Security answers that are too broad (`bedrock:*` on `*`) vs scoped to model ARNs.

**Today's exercise.** For 30 Domain 2 questions, write: the qualifier word, the deciding constraint, and the feature that satisfies both. This list becomes your revision sheet for Days 26–29.

### Steps

1. Do 30 Domain 2 practice questions (Skill Builder prep plan or a third-party set).
2. For each scenario, write the **one requirement that decides the answer** (for example "least operational overhead", "must stream", "user must confirm", "existing API").
3. Build your own map table below and add to it as you study.

### Map: requirement → AWS feature

| Requirement in the question | Likely answer |
| --- | --- |
| Least operational overhead for RAG | Bedrock Knowledge Bases |
| Full control of retrieval and ranking | Custom RAG with `Retrieve` + your prompt, or OpenSearch directly |
| Agent must call internal APIs | Bedrock Agent action groups (Lambda + OpenAPI) or AgentCore Gateway |
| Human must approve an action | User confirmation / return of control / Step Functions wait for callback |
| Long response, better UX | Streaming (`ConverseStream`) |
| Many models, one code path | Converse API |
| Multi-step flow with retries | Step Functions (or Bedrock Flows for low code) |
| Enterprise Q&A with permissions from SaaS sources | Amazon Q Business |
| Offline, large volume, low cost | Batch inference |
