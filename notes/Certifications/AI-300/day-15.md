# Day 15 — AI-300 Domain 3: Design and implement GenAIOps infrastructure (20–25%)

> [← Day 14](day-14.md) · [Day 15 plan](../../daily-plan/day-15.md) · [Day 16 →](day-16.md) · [AI-300 index](README.md)

### What to know

**Microsoft Foundry**
- Microsoft's platform for GenAI apps and agents: a model catalog, model deployments, agents, evaluations, tracing, content safety and fine-tuning in one place.
- **Structure:** a **Foundry resource** holds one or more **projects**. Projects hold deployments, agents, data, evaluations and connections. (Older setups use **hub-based projects** that sit on an Azure ML-style hub; know that both exist.)
- **Connections:** stored links to other resources (Azure AI Search, storage, Azure OpenAI, other APIs), with keys in Key Vault or Entra ID authentication.

**Model deployments**
- **Deployment types:** Standard (regional, pay per token), Global Standard (Azure picks the region to give higher capacity), Data Zone, **Provisioned** (reserved throughput units for steady, low-latency load), Batch (lower price for offline jobs).
- **Serverless API deployments** for models from other providers in the catalog; **managed compute** for open models on your own VM instances.
- Quotas are measured in **tokens per minute (TPM)** and requests per minute.

**Agents and orchestration**
- **Foundry Agent Service:** hosted agents with tools (file search, code interpreter, Azure AI Search, functions, OpenAPI, MCP).
- **Prompt flow:** a tool to build, test and deploy LLM flows (a graph of prompt, Python and tool nodes). It can be deployed to an online endpoint.

**RAG infrastructure on Azure**
- **Azure AI Search:** the main vector + keyword (hybrid) index, with semantic ranking. Indexers and skillsets pull and chunk data from Blob storage.
- Embedding models deployed in Foundry.
- Use managed identities between Search, Storage and the model deployment.

**IaC and CI/CD for GenAIOps**
- Deploy the Foundry resource, projects, model deployments and AI Search with **Bicep**.
- Keep prompts, flow definitions and evaluation sets in git. Run evaluations in GitHub Actions before promotion (dev → prod project).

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

### Self-check

1. What holds model deployments, agents and evaluations in Foundry?
2. Your app needs steady, predictable latency at high volume. Which deployment type?
3. Which service gives hybrid search and semantic ranking for RAG on Azure?
4. How do Foundry, AI Search and Storage authenticate to each other without keys?
5. Which tool lets you build an LLM flow as a graph of nodes and deploy it to an endpoint?

<details><summary>Answers</summary>

1. A Foundry project. 2. Provisioned throughput. 3. Azure AI Search. 4. Managed identities with RBAC roles. 5. Prompt flow.
</details>
