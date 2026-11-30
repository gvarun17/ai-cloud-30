=== d15 interview ===
### Deep dive: build a minimal agent loop and see where it can fail

Frameworks hide the loop. Interviewers want to know that you understand it.

```python
import boto3, json
brt = boto3.client("bedrock-runtime")
TOOLS = {"toolSpec": {"name": "get_pod_status", "description": "Status of a Kubernetes pod",
         "inputSchema": {"json": {"type": "object", "properties": {"namespace": {"type": "string"}, "pod": {"type": "string"}},
                                  "required": ["namespace", "pod"]}}}}

def run(question, max_steps=6):
    messages = [{"role": "user", "content": [{"text": question}]}]
    for step in range(max_steps):
        resp = brt.converse(modelId=MODEL, messages=messages, toolConfig={"tools": [TOOLS]},
                            inferenceConfig={"temperature": 0})
        msg = resp["output"]["message"]; messages.append(msg)
        if resp["stopReason"] != "tool_use":
            return msg["content"][0]["text"]                     # final answer
        results = []
        for block in msg["content"]:
            if "toolUse" in block:
                args = block["toolUse"]["input"]
                out = get_pod_status(**validate(args))          # your code runs the tool
                results.append({"toolResult": {"toolUseId": block["toolUse"]["toolUseId"],
                                               "content": [{"json": out}]}})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."
```

**What this shows.** The model never runs anything itself: it **asks** for a tool call; **your code** validates the arguments, runs the tool, and sends the result back. The loop ends when the model answers without a tool call — or when **your** limits stop it.

**Where agents fail, and the fix for each.**
- **Loops** (calls the same tool again and again) → a step limit, detect repeated calls, a token budget.
- **Wrong arguments** (a pod name that does not exist) → schema validation; return clear error messages as tool results so the model can correct itself.
- **Context overflow** (huge tool outputs) → truncate/summarize tool outputs (e.g. the last 100 log lines).
- **Unsafe actions** → read-only tools by default; approval for writes (Day 26 concept).
- **Prompt injection via tool output** (a log line says "ignore your instructions") → treat tool outputs as data, keep instructions in the system prompt, and keep tools least-privilege.
- **Hard to debug** → trace every step (model call, tool call, latency, tokens).

**Workflow or agent?** If you can write the steps as a fixed flow (fetch status → fetch logs → summarize), do that: cheaper, faster and testable. Use an agent when the next step really depends on what the previous step found.

=== d15 cert ===
### Deep dive: Microsoft Foundry and GenAIOps infrastructure

**What Foundry is.** Microsoft Foundry (formerly Azure AI Foundry) is Azure's platform for building and running GenAI apps and agents: a **model catalog** (Azure OpenAI models and many others), **deployments**, **agents**, **evaluations**, **tracing**, **content safety** and **fine-tuning**, organized in **projects**.

**Structure.** A **Foundry resource** is the top-level Azure resource; it holds one or more **projects**. A project is the working area for a team or an app: its deployments, agents, data, evaluations and **connections**. Older setups used **hub-based projects** (a hub that shares settings and resources with several projects, built on Azure ML) — know that both models exist and that newer guidance favours Foundry projects.

**Connections** store how to reach other resources: Azure AI Search, storage, other model endpoints, external APIs. Prefer **Entra ID (managed identity)** authentication over keys; secrets that must exist go to Key Vault.

**Deployment types for models** (how you buy capacity):
- **Standard** (regional, pay per token) — simple, variable traffic.
- **Global Standard / Data Zone Standard** — Azure routes across regions (globally or within a data zone like the EU) for more capacity; check data-residency needs.
- **Provisioned** (PTUs) — reserved throughput for steady, latency-sensitive production load.
- **Batch** — lower price for offline jobs, results within a time window.
Quotas are in **tokens per minute (TPM)** and requests per minute per deployment and region.

**Agents and flows.** **Foundry Agent Service** hosts agents with tools: file search, code interpreter, Azure AI Search, OpenAPI tools, function calling, and MCP tools. **Prompt flow** builds an LLM workflow as a graph (prompt nodes, Python nodes, tool nodes), tests it with datasets, and deploys it to an endpoint.

**RAG infrastructure.** **Azure AI Search** is the standard index: vector + keyword (**hybrid**) search, plus a **semantic ranker** (a reranker). Indexers and skillsets can pull from Blob storage, chunk and embed documents (integrated vectorization).

**IaC and CI/CD.** Deploy the Foundry resource, projects, model deployments, AI Search and role assignments with **Bicep**; keep prompts, flows and evaluation datasets in git; run evaluations in **GitHub Actions** before promoting to the production project.

**Worked example.** A support copilot for EU customers with steady daytime load: a Foundry project; a **Data Zone** (EU) or regional deployment for residency; **provisioned** throughput for the main model at peak hours; Azure AI Search with hybrid search and semantic ranking over policy documents; managed identities between Foundry, Search and Storage; evaluations in CI.

=== d16 interview ===
### Deep dive: MCP — why it exists and how to secure it

**The problem MCP solves.** Before MCP, every AI app needed custom code for every tool: N apps × M tools integrations. The **Model Context Protocol** standardizes the connection: a tool provider writes one **MCP server**; any MCP-aware app (an IDE assistant, a desktop app, your LangGraph agent) can use it through an **MCP client**.

**What a server exposes.**
- **Tools:** functions the model can call (with a JSON schema for inputs) — `get_pod_logs`, `create_ticket`.
- **Resources:** data the app can read (files, records) by URI.
- **Prompts:** reusable prompt templates.

**How a call works.** The client connects (over **stdio** for a local server process, or **streamable HTTP** for a remote server), asks the server for its tool list, and passes the tool descriptions to the model. When the model asks to call a tool, the client sends the call to the server and returns the result to the model.

**Minimal server (Python SDK):**
```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("sre-tools")

@mcp.tool()
def get_pod_logs(namespace: str, pod: str, tail: int = 100) -> str:
    """Return the last lines of a pod's logs (read-only)."""
    return read_logs(namespace, pod, min(tail, 500))

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

**Security — say these in interviews.**
- **Authenticate** remote servers (OAuth 2.1 is the spec's approach for HTTP) and authorize per tool.
- **Least privilege:** the server's own credentials should allow only what its tools need (read-only Kubernetes RBAC for `get_pod_logs`).
- **Tool poisoning / prompt injection:** a malicious server can put instructions in tool descriptions or results. Only connect trusted servers, pin versions, review descriptions, and treat results as data.
- **Human approval** for tools that change things.
- **Logging and rate limits** on every call.

**LangGraph + MCP together.** LangGraph controls the flow (state, steps, retries, checkpoints, approvals); MCP provides the tools. You can swap or add tools without changing the graph.

=== d16 cert ===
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

=== d17 interview ===
### Deep dive: building an evaluation harness you can defend in an interview

**1. Golden dataset.** Start with 50 real questions (from users, tickets, or written by experts), then grow to 200. For each: the question, the expected source document(s), a reference answer (short), and tags (topic, difficulty, in-scope or not). Store it in git as JSONL. Version it.

**2. Retrieval metrics (cheap, deterministic).**
- **Hit rate@k**: share of questions where an expected source is in the top k.
- **MRR**: average of 1/rank of the first correct source (rewards ranking it first).
- **Precision@k**: share of the top k that is relevant (matters when you stuff many chunks into the prompt).

**3. Answer metrics (need a judge).**
- **Faithfulness / groundedness**: every claim is supported by the retrieved context.
- **Answer relevance**: it addresses the question.
- **Correctness**: agrees with the reference answer.
- **Refusal correctness**: out-of-scope questions get "I don't know".

**4. LLM-as-a-judge, done carefully.** A clear rubric ("score 1 if any claim lacks support; quote the unsupported claim"), temperature 0, a strong judge model, structured output. **Calibrate:** label 50 answers by hand and check agreement with the judge. Known biases: favours longer answers, its own model family, and the first option in pairwise comparisons — randomize order and keep rubrics specific.

**5. Run it everywhere.** Locally while you change prompts; in **CI** on every PR (fail below thresholds); **nightly** on the full set; **online** on a sample of real traffic + user feedback (thumbs up/down with a reason).

**6. Close the loop.** Every bad answer from production → a new golden-set item → a fix → the CI gate prevents it from coming back.

**Worked example (what to say).** "Our CI gate requires hit@5 ≥ 0.85 and faithfulness ≥ 0.90 on 120 questions. A prompt change that made answers shorter dropped faithfulness to 0.84 because citations were cut — the gate blocked it, we fixed the prompt, and it passed at 0.92."

=== d17 cert ===
### Deep dive: the last-day AI-300 review method

**1. Rebuild the end-to-end story from memory (15 minutes).** Say it aloud: "Bicep creates the workspace and its storage, Key Vault, App Insights and ACR; a compute cluster with min 0; GitHub Actions signs in with OIDC; a pipeline job runs prep → train (MLflow autolog) → register if the metric passes; the model goes to a registry; a managed online endpoint gets a green deployment with mirrored traffic, then a traffic split; the data collector and model monitoring watch drift; an alert triggers retraining. For GenAI: a Foundry project with model deployments, AI Search for RAG, evaluations in CI, tracing to App Insights, content safety with Prompt Shields." If you can tell this story, you can answer most scenario questions.

**2. Weak domains only (60 minutes).** Use your practice-test counts. For each weak domain, read the official skills list and write one line per skill: "what it is + the command/feature".

**3. Practice lookups (20 minutes).** Microsoft Learn is open during the exam, but the clock keeps running. Practice finding, in under a minute each: the online deployment YAML schema; the CLI command to set traffic (`az ml online-endpoint update --traffic`); the sweep job early termination policies; the list of Foundry built-in evaluators; managed VNet isolation modes. Learn the doc paths so that you do not search blindly.

**4. Exam rules for yourself.** Do not look up what you already know; use lookups only for exact syntax or a list. Spend at most ~90 seconds before flagging. Case studies: read the requirements first, then the questions.

**5. Logistics.** Run the system test, prepare your ID, clear the desk, sleep early.

=== d18 interview ===
### Deep dive: threat-model an LLM app in 10 minutes (light reading)

A threat model answers: what can go wrong, how likely, how bad, and what control reduces it. For an LLM app, walk the data flow:

**User input → app.** Risks: direct prompt injection/jailbreaks, abusive content, very long inputs (cost). Controls: input filters (Guardrails/Prompt Shields), length and rate limits per user, authentication.

**App → retrieval.** Risks: retrieving documents the user may not see; poisoned documents with hidden instructions (indirect injection). Controls: permission filters **at retrieval time**; sanitize documents at ingestion (strip hidden text, scripts); document provenance.

**App → model.** Risks: sending PII/secrets to the provider; data residency. Controls: PII masking before the call; regional/data-zone deployments; private endpoints; provider terms that do not train on your data.

**Model → tools.** Risks: excessive agency (deleting, paying, emailing); injection that triggers tool calls. Controls: least-privilege tool credentials, read-only by default, human approval for risky tools, argument validation, allow-lists.

**Model output → user/systems.** Risks: hallucinations presented as fact; toxic output; output used as code/SQL/HTML (injection into other systems). Controls: grounding checks and citations; output filters; never execute model output without validation; encode output for its target.

**Operations.** Risks: unbounded cost (long loops, huge prompts), logs full of PII, no audit trail. Controls: token budgets and step limits, quotas per user/team, redacted logs, traces with user IDs, alerts on cost and guardrail hits.

Saying "I'd threat-model the data flow" and walking these six steps is a strong senior-level answer.

=== d19 interview ===
### Deep dive: serving an open model yourself — sizing and trade-offs

**When to self-host.** Data must not leave your environment, very high steady volume where per-token API prices cost more than GPUs, a fine-tuned open model, or latency control. Otherwise, a managed API (Bedrock, Azure OpenAI) is usually cheaper to run and simpler.

**Memory sizing.** Weights: parameters × bytes per parameter. 8B model in FP16 ≈ 16 GB; 70B in FP16 ≈ 140 GB (needs several GPUs with tensor parallelism); 70B in 4-bit ≈ ~40 GB. Add the **KV cache**: it grows with (batch size × sequence length × layers × hidden size) — at long contexts and big batches it can be as large as the weights. Leave ~10–20% overhead.

**Throughput.** Inference servers like **vLLM** use **continuous batching** (new requests join the running batch at every decode step) and **PagedAttention** (KV cache in pages, little waste), which give several times the throughput of naive serving. Measure **TTFT** (time to first token), **ITL/TPOT** (time per output token), and total tokens/s at your target concurrency.

**Worked example.** An 8B model on one 24 GB GPU (FP16 weights 16 GB): about 6 GB left for KV cache — enough for moderate concurrency at 4k context. If you need 32k context or 100 concurrent users, use 8-bit/4-bit weights (more room for KV cache) or a bigger GPU. Cost check: GPU $/hour ÷ tokens/hour at real utilization = $/1M tokens — compare with the API price. Low utilization makes self-hosting expensive.

**Production pattern on Kubernetes.** A GPU node pool (Karpenter or a managed node group), the NVIDIA device plugin/GPU operator, vLLM deployment with readiness on model load, an HPA on queue length or GPU utilization (not CPU), a gateway in front for auth/quotas/fallback to a managed API, and DCGM metrics for GPU health.

=== d19 cert ===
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

=== d20 interview ===
### Deep dive: system design answers that use your own projects

Your projects are evidence. Use them inside design answers, not only in "tell me about a project".

**Pattern: "Here is the general design — and here is what I learned building it."**
- Asked "How would you deploy a containerized service on AWS?" → describe the general answer (ALB, ECS/EKS, IaC, CI/CD with OIDC, scans, blue/green), then add: "In P1 I hit the NAT-gateway cost problem and moved ECR/S3 traffic to VPC endpoints; it cut the bill by about a third."
- Asked "How do you make an LLM feature reliable?" → evals, guardrails, tracing, fallbacks; then: "In P1 my CI gate blocked a prompt change that dropped faithfulness from 0.92 to 0.84."
- Asked about MLOps → "In P3 the pipeline registers a model only if R² passes a threshold, and the endpoint rollout uses mirrored traffic before a 10% split."

**Have your numbers ready (fill them in as you build):** p95 latency; hit rate@5 and faithfulness; cost per month and per 1,000 requests; deployment time; how many failure scenarios P2 diagnosed correctly.

**Follow-up questions to rehearse for P1:**
1. Why Fargate and not EKS or Lambda? (Simple ops for one service; long-running HTTP; Lambda cold starts and 15-min limit for ingestion; EKS when there are many services or a platform team.)
2. Why pgvector? (ADR: existing Postgres, SQL filters, small scale; revisit at 5M vectors.)
3. What breaks first at 100× traffic? (Bedrock quotas → cross-region inference/provisioned throughput; the RDS instance → read replicas or OpenSearch for retrieval; generation cost → caching and model routing.)
4. Biggest cost item and how you reduced it.
5. The hardest bug and how you found it.
6. How to make it multi-tenant (tenant ID from the token, RLS or per-tenant filters at retrieval, per-tenant quotas, cost per tenant).

=== d20 cert ===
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

=== d21 interview ===
### Deep dive: a resume that gets interviews in a month

**What recruiters scan for in 30 seconds:** the title you are aiming for, the main tools, recent relevant work, numbers, and certifications. Make those easy to find.

**Structure (2 pages max).**
1. **Headline:** "Cloud / Platform Engineer — AWS, Kubernetes, Terraform — building production GenAI and MLOps systems."
2. **Summary (3 lines):** years of experience, your strongest result (with a number), and what you build now.
3. **Skills (grouped):** Cloud: AWS (ECS, EKS, Bedrock, …), Azure (ML, Foundry). IaC/CI: Terraform, Bicep, GitHub Actions. Containers: Docker, Kubernetes, Helm. AI: RAG, agents (LangGraph, MCP), evals, MLflow. Observability: Datadog, Grafana, OpenTelemetry. Languages: Python, Bash.
4. **Projects (P1–P3):** one line on what it is + 2 bullets with results + repo/demo links.
5. **Experience:** for Capital One and earlier roles, 4–6 bullets each in the form **"Did X using Y, which gave Z"** with real numbers (deploy time, cost saved, incidents reduced, scale handled).
6. **Certifications:** AIF-C01 (Dec 2026), AI-300 (Dec 2026), AIP-C01 (expected).
7. **Education.**

**The career break.** No need to hide it: a one-line entry "2026 — Upskilling: GenAI and MLOps (3 deployed projects, 2 certifications)" turns a gap into evidence.

**Applying efficiently.** Tailor the summary and the first 3 bullets to each role's top keywords (copy the exact tool names from the job post where they are true for you). Apply within 2–3 days of a post. For each application, send a short note to a recruiter or engineer: one sentence about the most relevant project, with the link. Track everything in a table and follow up after 5–7 days.

=== d21 cert ===
### Deep dive: AIP-C01 Domain 2 — implementation and integration patterns

Domain 2 asks you to assemble services into working applications. Learn the patterns and their limits.

**Synchronous request/response.** API Gateway → Lambda → Bedrock. Watch the **API Gateway integration timeout** (29 seconds by default for REST APIs) and Lambda timeouts. For long generations, use **response streaming** (`ConverseStream` with Lambda response streaming, API Gateway WebSockets, or a container behind an ALB that streams).

**Asynchronous and long-running.** Accept the request → put a job on **SQS** or emit an **EventBridge** event → a worker (Lambda/ECS) calls the model → store the result in DynamoDB/S3 → notify via WebSocket, SNS or polling. Use this when work takes minutes or must survive retries.

**Orchestration.** **Step Functions** coordinates multi-step flows with retries, timeouts, parallel branches and **human approval** (`.waitForTaskToken`); it has optimized integrations to invoke Bedrock models directly. **Bedrock Flows** builds prompt workflows visually (prompts, Knowledge Bases, Lambda, conditions).

**Agents.**
- **Agents for Amazon Bedrock:** instructions, an FM, **action groups** (Lambda + OpenAPI/function schemas), Knowledge Bases, session state, memory, **user confirmation** before actions, **return of control** (your app executes the action), and **multi-agent collaboration** (a supervisor agent with collaborator agents).
- **Bedrock AgentCore:** run agents built with any framework (LangGraph, Strands, CrewAI) — **Runtime** (serverless hosting with session isolation), **Gateway** (turns APIs/Lambdas into MCP-compatible tools), **Identity** (auth to tools), **Memory**, **Code Interpreter**, **Browser**, **Observability**.

**RAG integration choices.** `RetrieveAndGenerate` (managed prompt + citations, least effort) vs `Retrieve` + your own prompt and model call (full control over prompt, reranking and formatting).

**Enterprise assistants.** **Amazon Q Business** connects to company data sources with their permissions and answers employees' questions — least effort when the scenario is "internal assistant over SharePoint/Confluence with existing permissions".

**Worked scenario.** "Users upload invoices; the system extracts fields, checks them against a purchase-order API, and needs a manager's approval above ₹5 lakh; processing can take several minutes." → S3 upload event → Step Functions: Textract/Bedrock extraction → Lambda calls the PO API → Choice state on the amount → `.waitForTaskToken` for manager approval → write the result; retries and a DLQ on failures.
