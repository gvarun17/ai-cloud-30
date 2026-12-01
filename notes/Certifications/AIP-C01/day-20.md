# Day 20 — AIP-C01 Domain 1 (part 2): data management and compliance

> [← Day 19](day-19.md) · [Day 20 plan](../../daily-plan/day-20.md) · [Day 21 →](day-21.md) · [AIP-C01 index](README.md)

### What to know

**Data for GenAI apps**
- **Ingestion sources:** S3, web crawler, Confluence, SharePoint, Salesforce (Bedrock Knowledge Bases connectors); custom pipelines with Glue, Lambda or Step Functions.
- **Parsing:** default text parsing, or advanced parsing with an FM / Bedrock Data Automation for PDFs with tables and images.
- **Chunking strategies in Knowledge Bases:** fixed-size, hierarchical (parent-child), semantic, or none (pre-chunked); custom chunking with a Lambda function.
- **Embeddings:** Titan Text Embeddings V2, Cohere Embed, and others. Choose the dimension (for example 256/512/1024) to balance cost and accuracy. Binary embeddings save storage.
- **Vector stores:** OpenSearch Serverless (default quick create), Aurora PostgreSQL (pgvector), Neptune Analytics (GraphRAG), S3 Vectors, Pinecone, Redis Enterprise, MongoDB Atlas.
- **Metadata:** `.metadata.json` files next to each S3 document; filter on them at query time.
- **Sync:** run an ingestion job after data changes (or on a schedule). Deleted files are removed on sync.
- **Structured data:** Knowledge Bases can turn natural-language questions into SQL for Redshift (structured data retrieval).

**Compliance and data protection**
- Encrypt with KMS (customer-managed keys for Knowledge Bases, agents, custom models and logs).
- **Model invocation logging** to CloudWatch Logs and/or S3 (prompts and responses) — protect and retain these logs carefully, because they can contain PII.
- Data residency: choose the region; check that cross-region inference meets your residency rules.
- PII: detect with Comprehend or Macie before ingestion; redact with Guardrails at runtime.
- Bedrock does not store or use your prompts and outputs to train base models.
- VPC interface endpoints (PrivateLink) for Bedrock runtime, agents and Knowledge Bases.

### Deep dive: AIP-C01 — data management and compliance for GenAI

**Ingestion choices in Bedrock Knowledge Bases.**
- **Data sources:** S3, web crawler, Confluence, SharePoint, Salesforce, and custom sources (ingest documents directly via API).
- **Parsing:** default text parsing, or **advanced parsing** with a foundation model or **Bedrock Data Automation** for PDFs with tables, charts and images.
- **Chunking:** fixed-size, **hierarchical** (search small chunks, return the parent), **semantic** (split on meaning changes), none (you pre-chunk), or a **custom Lambda** transformation.
- **Embeddings:** choose the model and dimension; smaller dimensions or binary embeddings cut storage cost.
- **Vector stores:** OpenSearch Serverless (quick create), Aurora PostgreSQL (pgvector), Neptune Analytics (GraphRAG), S3 Vectors, and third parties (Pinecone, Redis Enterprise Cloud, MongoDB Atlas).
- **Metadata:** `.metadata.json` next to each S3 object; filter at query time (department, date, access level).
- **Sync:** start an ingestion job after changes (event-driven with EventBridge, or on a schedule); deletions are removed on sync.
- **Structured data:** Knowledge Bases can answer questions over Redshift (and other structured sources) by generating SQL.

**Compliance and protection.**
- **Encryption:** KMS customer-managed keys for Knowledge Bases, agents, customization jobs, and logs.
- **Network:** VPC interface endpoints (PrivateLink) for `bedrock-runtime`, agents and Knowledge Bases; customization jobs can run in your VPC.
- **Logging:** **model invocation logging** to CloudWatch Logs/S3 records prompts and responses — useful for audits, but it may contain PII, so restrict access, encrypt and set retention. CloudTrail records API calls (who invoked what).
- **PII:** detect with **Comprehend** or **Macie** before ingestion; mask at runtime with **Guardrails** sensitive-information filters.
- **Residency:** pick regions deliberately; understand where cross-region inference may process data.
- **Access control at retrieval:** metadata filters based on the caller's identity, so that users only retrieve permitted documents.

**Worked scenario.** "HR documents must be searchable by employees, but salary documents only by HR; PDFs include tables; auditors want prompt logs kept for 1 year; data must stay in eu-central-1." → Knowledge Base with advanced parsing; metadata `access_level` and a retrieval filter built from the user's group; KMS CMK; invocation logging to an encrypted S3 bucket with lifecycle and restricted access; no cross-region inference outside the EU; PrivateLink endpoints.

### Self-check

1. Your PDFs have complex tables. Which Knowledge Bases option improves retrieval?
2. You need chunks that keep section context but search precisely. Which chunking strategy?
3. Users ask questions about sales numbers stored in Redshift. Which Knowledge Bases feature?
4. Auditors need a record of all prompts and responses. What do you turn on, and what is the risk?
5. How do you limit retrieval to the user's department?

<details><summary>Answers</summary>

1. Advanced parsing (FM-based parsing / Bedrock Data Automation). 2. Hierarchical chunking. 3. Structured data retrieval (natural language to SQL). 4. Model invocation logging; the logs may contain PII, so encrypt and limit access. 5. Metadata filters on the retrieval call.
</details>
