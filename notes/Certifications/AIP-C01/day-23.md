# Day 23 — AIP-C01 Domain 3: AI Safety, Security, and Governance (20%)

> [← Day 22](day-22.md) · [Day 23 plan](../../daily-plan/day-23.md) · [Day 24 →](day-24.md) · [AIP-C01 index](README.md)

### What to know

**Guardrails for Amazon Bedrock (in depth)**
- **Content filters:** hate, insults, sexual, violence, misconduct, and **prompt attack**; strength levels for input and output; text and image.
- **Denied topics:** describe a topic in natural language with examples.
- **Word filters:** custom words and a managed profanity list.
- **Sensitive information filters:** PII types (block or mask) and custom regex.
- **Contextual grounding check:** scores grounding (is the answer supported by the source?) and relevance (does it answer the query?) against thresholds — for RAG and summaries.
- **Automated reasoning checks:** check answers against formal rules written from your policy documents.
- Apply with the model call (`guardrailConfig`), to agents and Knowledge Bases, or alone with the **ApplyGuardrail** API (works with any model, including non-Bedrock).
- Versions: test a working draft, then publish a version for production.

**Security**
- IAM: least privilege on `bedrock:InvokeModel` with model ARNs; condition keys; separate roles for apps, agents and customization jobs.
- Network: VPC endpoints; customization and agent Lambdas in a VPC.
- Data: KMS CMKs; invocation logging with restricted, encrypted log groups.
- Prompt injection defense in agents and RAG (see Day 18).
- **SCPs** to block unapproved models or regions across accounts.

**Governance and responsible AI**
- **SageMaker Model Cards** and model registry for documentation and approvals.
- **CloudTrail** for every Bedrock API call; **Config** rules; **Audit Manager** frameworks for GenAI.
- **Bedrock evaluations** (automatic, human, LLM-as-a-judge) before release.
- Watermark detection for Amazon image models; AI service cards.
- Human review (A2I) for high-risk outputs.

### Deep dive: AIP-C01 Domain 3 — safety, security and governance

**Guardrails, configured deliberately.**
- **Content filters** per category (hate, insults, sexual, violence, misconduct) with strength per direction (input vs output), plus a **prompt attack** filter for inputs. Image content filters exist for supported models.
- **Denied topics:** natural-language definitions + example phrases ("investment advice").
- **Word filters:** custom terms, profanity list.
- **Sensitive information:** PII entity types with **BLOCK** or **ANONYMIZE (mask)**, and custom **regex** patterns (employee IDs).
- **Contextual grounding:** grounding and relevance thresholds — blocks answers not supported by the provided source (key for RAG/summarization).
- **Automated reasoning checks:** validate answers against formal policies derived from your documents.
- Use **versions** for production; attach to Converse calls, agents and Knowledge Bases; or call **ApplyGuardrail** to use the same policies for any model (including self-hosted or other providers).

**Identity and access.** Separate roles for the app, agents, Knowledge Base service roles and customization jobs. Scope `bedrock:InvokeModel` to specific model or inference-profile ARNs. Use **SCPs** or IAM conditions to deny unapproved models or regions across the organization. Use resource tags and ABAC where teams share accounts.

**Data protection.** KMS CMKs; VPC endpoints; encryption of invocation logs; least-privilege access to S3 data sources; PII detection before ingestion.

**Governance and responsible AI.** Model evaluation before release (and after changes); human review for high-risk outputs (A2I, or approvals in Step Functions); documentation (SageMaker Model Cards / your own model registry entries); **CloudTrail** for API audit, **Config** rules for configuration, **Audit Manager** for evidence; watermark detection for Amazon image models; clear user disclosure that content is AI-generated.

**Worked scenario.** "A healthcare company's assistant must never give diagnoses, must mask patient identifiers, must not answer beyond the provided clinical guidelines, and the same rules must apply to a model they host on SageMaker." → A guardrail with a denied topic (diagnosis), PII anonymize (with custom regex for patient IDs), contextual grounding thresholds; ApplyGuardrail for the SageMaker-hosted model; IAM scoped to approved models; CloudTrail + invocation logs encrypted with a CMK.

### Self-check

1. A RAG summary must never include claims that are not in the source. Which guardrail feature?
2. You use a self-hosted model on EKS but want Bedrock's content filters. How?
3. Block all teams from using models that are not approved, in every account. How?
4. Mask phone numbers in responses but block credit card numbers. Where do you set this?
5. Who called which model, from which role, and when? Which service?

<details><summary>Answers</summary>

1. Contextual grounding check. 2. The ApplyGuardrail API. 3. An SCP (deny `bedrock:InvokeModel` on non-approved model ARNs). 4. Sensitive information (PII) filters in the guardrail (mask vs block). 5. CloudTrail.
</details>
