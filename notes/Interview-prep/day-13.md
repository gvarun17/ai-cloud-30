# Day 13 — AWS AI services

> [← Day 12](day-12.md) · [Day 13 plan](../daily-plan/day-13.md) · [Day 14 →](day-14.md) · [Interview prep index](README.md)

### What to know

**Amazon Bedrock features**
- **Models:** from Amazon (Nova, Titan) and other providers. One API (Converse) for all chat models.
- **Knowledge Bases:** managed RAG (data source → chunking → embedding → vector store → retrieve / retrieveAndGenerate). Supports metadata filters, hybrid search on some stores, and reranking.
- **Agents:** an FM + action groups (Lambda / OpenAPI) + Knowledge Bases + memory. **AgentCore** is a set of services to run and operate agents (any framework) at scale.
- **Guardrails:** content filters, denied topics, word filters, PII filters, contextual grounding check, automated reasoning checks. Apply to input and output. Work with any model through the `ApplyGuardrail` API.
- **Model evaluation:** automatic and human evaluation jobs, and RAG evaluation of Knowledge Bases.
- **Customization:** fine-tuning, continued pre-training, distillation, custom model import.
- **Prompt Management and Flows:** versioned prompts and low-code workflows.
- **Throughput:** on-demand, batch, provisioned throughput, cross-region inference profiles.

**SageMaker AI**
- Studio, training jobs, endpoints (real-time, serverless, async, batch), Pipelines, Model Registry, Model Monitor, Clarify, JumpStart, HyperPod (large-scale training clusters).

**Build vs managed — how to answer**

| Factor | Build your own RAG (P1) | Bedrock Knowledge Bases |
| --- | --- | --- |
| Time to first version | Days | Hours |
| Control (chunking, ranking, prompts) | Full | Limited options |
| Operations work | You run the DB, the jobs, the scaling | AWS runs most of it |
| Cost at small scale | Postgres instance always on | Pay for vector store + calls |
| Lock-in | Low | Higher |
| Debugging | Full visibility | Less visibility |

Good answer: "Start managed to prove value. Build your own parts only where you need control or lower cost at scale."

### Deep dive: designing a GenAI feature on AWS — managed first, custom where it pays

Interviewers often ask: "Design a document Q&A feature on AWS." A strong answer starts managed and explains where you would go custom.

**Version 1 (days, not weeks):** documents in **S3** → **Bedrock Knowledge Bases** (chunking + embeddings + OpenSearch Serverless) → an API (API Gateway + Lambda) that calls `RetrieveAndGenerate` with a **Guardrail** attached → returns the answer with citations. Auth with Cognito; per-user document access through metadata filters on the retrieval call. Observability with CloudWatch metrics and model invocation logging.

**What you get for free:** sync jobs, chunking options, citations, managed vector store, guardrails, no servers.

**Where custom pays off later:**
- **Retrieval quality:** you need hybrid search tuned for error codes, a specific reranker, or custom chunking (or use Knowledge Bases' custom chunking Lambda and reranking options first).
- **Cost at scale:** a large always-on vector store or many queries may be cheaper with pgvector on an existing Aurora cluster.
- **Control and debugging:** full visibility into every step, custom evals in CI.
- **Agentic flows:** multi-step tasks → **Bedrock Agents** or **AgentCore** with your own framework (LangGraph, Strands).

**Security checklist to mention:** IAM least privilege for `bedrock:InvokeModel` on specific model ARNs; VPC endpoints for Bedrock; KMS keys for the Knowledge Base and logs; Guardrails for PII and prompt attacks; document-level access control at retrieval; CloudTrail for auditing.

**Cost checklist:** choose the smallest model that passes evals; limit retrieved chunks and max tokens; cache common answers; batch offline work; watch the vector store's always-on cost; tag everything for cost per feature.

**Answer shape:** "I'd launch with Knowledge Bases to prove value in a week, measure quality with a golden set, then replace only the parts where we need more control or lower cost — for example retrieval with pgvector + hybrid search, which is what I built in my P1 project."

### Questions to answer aloud

1. Bedrock vs SageMaker: when do you use each?
2. Your company wants a document Q&A in 2 weeks. Build or Bedrock Knowledge Bases? Defend it.
3. What do Bedrock Guardrails filter, and how do you use them with a model outside Bedrock?
4. How would you stop a Bedrock agent from taking a destructive action?

### Mini-lab (45 minutes)

Create a Bedrock Knowledge Base on the same S3 docs bucket (use the quick-create vector store). Ask the same 10 golden-set questions with `RetrieveAndGenerate`. Note the answers and the latency next to your P1 results. **Delete the vector store afterwards** (it has an hourly cost).
