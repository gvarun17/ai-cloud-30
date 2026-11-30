# Day 15 — Mon 14 Dec — Agent basics · AI-300 GenAIOps infrastructure · P3 Bicep + OIDC

> Week 3: Agents + evals · AI-300 exam in 3 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AI-300 GenAIOps infrastructure |
| 09:30–12:30 | Interview prep: agent basics |
| 13:30–16:00 | Project: P3 Bicep + GitHub Actions OIDC |
| 16:30–17:30 | Python practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — agent basics

### What to know

**What an agent is**
- An LLM in a loop: **observe → think → act (call a tool) → observe the result → …** until the goal is met or a limit is hit.
- Parts: the model, tools (functions/APIs), instructions, memory (short-term: the conversation; long-term: a store), and a controller (your code).

**Workflow vs agent**

| | Fixed workflow | Agent |
| --- | --- | --- |
| Steps | Known in advance, coded | Chosen by the model at run time |
| Reliability | High, easy to test | Lower; needs evals and limits |
| Cost and latency | Predictable | Variable (more calls) |
| Use when | The path is known (extract → validate → store) | The path depends on the data (debugging, research) |

Good interview answer: "Start with the simplest workflow. Use an agent only where the steps cannot be known in advance."

**Patterns**
- **ReAct:** the model writes a thought, calls a tool, reads the result, and repeats.
- **Plan-and-execute:** make a plan first, then do the steps; re-plan on failure.
- **Reflection:** the model reviews its own output and fixes it.
- **Routing:** a classifier sends the request to the right prompt or sub-agent.

**Safety limits for agents (always mention these)**
- Max steps and max tokens per task; timeouts.
- Least-privilege tools (read-only by default).
- **Human approval** for writes, deletes, payments or anything you cannot undo.
- Validate tool arguments in code. Never pass model output to a shell or SQL directly.
- Log every step (trace) for debugging and audit.

**Memory**
- Short-term: the message history (trim or summarize it to fit the context).
- Long-term: facts stored in a database or vector store and retrieved when needed.

### Questions to answer aloud

1. What is the difference between an agent and a workflow? When do you use each?
2. Explain the ReAct loop.
3. How do you stop an agent from running forever or spending too much?
4. An agent can call `delete_instance`. How do you make this safe?
5. How do you test an agent?

### Mini-lab (30 minutes)

Write a 40-line Python agent loop with the Bedrock Converse API and **one tool**: `get_time(timezone)`. Add a max of 5 steps. Ask: "What time is it in Pune and in New York?" Print each step.

---

## 2. Certification — AI-300 Domain 3: Design and implement GenAIOps infrastructure (20–25%)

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

### Self-check

1. What holds model deployments, agents and evaluations in Foundry?
2. Your app needs steady, predictable latency at high volume. Which deployment type?
3. Which service gives hybrid search and semantic ranking for RAG on Azure?
4. How do Foundry, AI Search and Storage authenticate to each other without keys?
5. Which tool lets you build an LLM flow as a graph of nodes and deploy it to an endpoint?

<details><summary>Answers</summary>

1. A Foundry project. 2. Provisioned throughput. 3. Azure AI Search. 4. Managed identities with RBAC roles. 5. Prompt flow.
</details>

---

## 3. Project — P3 Bicep infrastructure + GitHub Actions OIDC

Code goes in [`projects/p3-azure-mlops`](../projects/p3-azure-mlops) (copy it to its own repo `azure-mlops-pipeline`).

### Lab steps

1. Write `infra/main.bicep` with:
   - Storage account (HNS off is fine), Key Vault (RBAC mode), Application Insights + Log Analytics workspace, Container Registry (Basic).
   - `Microsoft.MachineLearningServices/workspaces` linked to the 4 resources above, with a system-assigned identity.
   - A compute cluster: `Standard_DS3_v2`, **min nodes 0**, max nodes 2, idle time before scale down 120 seconds.
2. Deploy: `az deployment group create -g rg-mlops-dev -f infra/main.bicep -p prefix=mlopsvg`.
3. Create an Entra app registration (or a user-assigned managed identity) with a **federated credential** for `repo:<you>/azure-mlops-pipeline:ref:refs/heads/main`. Give it **Contributor** on the resource group and **AzureML Data Scientist** on the workspace.
4. Add the repo secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.
5. Create `.github/workflows/infra.yml`: `azure/login@v2` (OIDC) → `az deployment group what-if` on pull requests → `az deployment group create` on `main`.
6. Check in the portal: the workspace exists and the cluster shows 0 nodes.

---

## Tasks

- [ ] Study the agent loop, workflow vs agent, patterns, safety limits and memory
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: a 1-tool agent loop with max 5 steps
- [ ] AI-300 Domain 3: Foundry resource and projects, connections, deployment types, TPM quotas
- [ ] AI-300 Domain 3: Agent Service, prompt flow, Azure AI Search, Bicep for GenAIOps
- [ ] Answer the 5 self-check questions
- [ ] P3: Bicep for the workspace, its dependencies and a min-0 compute cluster
- [ ] P3: federated credential + RBAC for GitHub Actions
- [ ] P3: infra workflow with what-if on PRs and deploy on main

## Resources

- Microsoft Foundry docs: https://learn.microsoft.com/azure/ai-foundry/
- Azure ML workspace Bicep reference: https://learn.microsoft.com/azure/templates/microsoft.machinelearningservices/workspaces
- Building effective agents (Anthropic): https://www.anthropic.com/engineering/building-effective-agents
