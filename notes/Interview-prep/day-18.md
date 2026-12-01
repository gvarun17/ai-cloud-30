# Day 18 — safety and guardrails (read lightly today)

> [← Day 17](day-17.md) · [Day 18 plan](../daily-plan/day-18.md) · [Day 19 →](day-19.md) · [Interview prep index](README.md)

### What to know

**Threats (OWASP Top 10 for LLM apps, the main ones)**
- **Prompt injection:** direct (from the user) and indirect (from retrieved documents, web pages, emails, tool outputs).
- **Sensitive information disclosure:** the model leaks PII, secrets or other users' data.
- **Excessive agency:** tools with too much power and no approval step.
- **Improper output handling:** model output goes into SQL, shell, HTML or code without checks.
- **Data and model poisoning:** bad data in training or in the RAG index.
- **Unbounded consumption:** very long prompts or loops that run up cost (denial of wallet).

**Defenses in layers**
1. **Input:** content filters, Prompt Shields / prompt attack filters, length limits, rate limits per user.
2. **Retrieval:** filter by the user's permissions (document-level ACLs) **before** the model sees anything; clean HTML/hidden text in ingestion.
3. **Prompt:** keep instructions separate from data; mark untrusted content as data.
4. **Tools:** least privilege, argument validation, allow-lists, human approval for risky actions.
5. **Output:** PII redaction, grounding checks, schema validation, encode output for its destination.
6. **Monitoring:** log prompts and responses (with PII masked), alert on guardrail hits and cost spikes.

**Hallucination controls**
- RAG with citations; "say I don't know" instructions; contextual grounding checks; low temperature; evals for faithfulness; show sources in the UI.

### Deep dive: threat-model an LLM app in 10 minutes (light reading)

A threat model answers: what can go wrong, how likely, how bad, and what control reduces it. For an LLM app, walk the data flow:

**User input → app.** Risks: direct prompt injection/jailbreaks, abusive content, very long inputs (cost). Controls: input filters (Guardrails/Prompt Shields), length and rate limits per user, authentication.

**App → retrieval.** Risks: retrieving documents the user may not see; poisoned documents with hidden instructions (indirect injection). Controls: permission filters **at retrieval time**; sanitize documents at ingestion (strip hidden text, scripts); document provenance.

**App → model.** Risks: sending PII/secrets to the provider; data residency. Controls: PII masking before the call; regional/data-zone deployments; private endpoints; provider terms that do not train on your data.

**Model → tools.** Risks: excessive agency (deleting, paying, emailing); injection that triggers tool calls. Controls: least-privilege tool credentials, read-only by default, human approval for risky tools, argument validation, allow-lists.

**Model output → user/systems.** Risks: hallucinations presented as fact; toxic output; output used as code/SQL/HTML (injection into other systems). Controls: grounding checks and citations; output filters; never execute model output without validation; encode output for its target.

**Operations.** Risks: unbounded cost (long loops, huge prompts), logs full of PII, no audit trail. Controls: token budgets and step limits, quotas per user/team, redacted logs, traces with user IDs, alerts on cost and guardrail hits.

Saying "I'd threat-model the data flow" and walking these six steps is a strong senior-level answer.

### Questions to answer aloud (when you have time)

1. A customer-support bot reads emails. How can an attacker abuse it, and how do you stop it?
2. Name the defense layers for an LLM app from input to output.
3. How do you stop a RAG app from leaking documents across teams?
