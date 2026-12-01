# Day 12 — AI-300: start

> [Day 12 plan](../../daily-plan/day-12.md) · [Day 13 →](day-13.md) · [AI-300 index](README.md)

### Exam facts

- Exam AI-300: *Operationalizing Machine Learning and Generative AI Solutions*. It earns **Microsoft Certified: Machine Learning Operations Engineer Associate**.
- 120 minutes. Pass mark 700 out of 1,000. The price depends on your country.
- Microsoft Learn is open during the exam, but the timer does not stop.
- Skills measured:
  1. Design and implement MLOps infrastructure (15–20%)
  2. Implement machine learning model lifecycle and operations (25–30%)
  3. Design and implement GenAIOps infrastructure (20–25%)
  4. Implement generative AI quality assurance and observability (10–15%)
  5. Optimize generative AI systems and model performance (10–15%)
- Products in scope: Azure Machine Learning (SDK and CLI v2), Microsoft Foundry, GitHub Actions, Bicep, Azure CLI, MLflow.

### Azure for an AWS engineer (quick map)

| Azure | AWS equivalent |
| --- | --- |
| Tenant (Microsoft Entra ID) | Identity root (like IAM Identity Center + the org) |
| Management group | AWS Organizations OU |
| Subscription | AWS account |
| Resource group | No direct match (a folder for resources with a shared lifecycle) |
| Entra ID user / group | IAM Identity Center user / group |
| Service principal / app registration | IAM role for an app |
| **Managed identity** (system- or user-assigned) | IAM role attached to a resource |
| Azure RBAC role assignment (scope + role + principal) | IAM policy attachment |
| Key Vault | Secrets Manager + KMS |
| Storage account (Blob) | S3 |
| Container Registry (ACR) | ECR |
| Azure Monitor / Log Analytics / Application Insights | CloudWatch / CloudWatch Logs / X-Ray |
| Bicep / ARM | CloudFormation |

### Domain 1 — Design and implement MLOps infrastructure (15–20%)

**Azure Machine Learning workspace**
- The top-level resource for ML work. It links to: a **storage account** (default datastore), a **Key Vault**, **Application Insights**, and a **Container Registry**.
- **Compute:**
  - **Compute instance:** a personal dev VM (notebooks). Set auto-shutdown on idle.
  - **Compute cluster:** auto-scaling nodes for training jobs. Set **min nodes = 0** so that it costs nothing when idle.
  - **Serverless compute:** Azure ML manages the compute for a job.
  - **Kubernetes compute (attached AKS / Arc):** run jobs or endpoints on your own cluster.
- **Datastores:** connections to Blob, ADLS Gen2, Azure Files. Use identity-based access (no account keys).
- **Data assets:** versioned references to data (`uri_file`, `uri_folder`, `mltable`).
- **Environments:** a Docker image + conda/pip dependencies. Curated (built-in) or custom. Versioned.
- **Registries:** share models, environments and components across workspaces (dev → test → prod).

**Infrastructure as code**
- **Bicep:** a declarative language that compiles to ARM templates. `az deployment group create -g <rg> -f main.bicep`.
- **Azure CLI ML extension (v2):** `az ml workspace create`, `az ml compute create`, `az ml job create -f job.yml`.
- YAML files describe jobs, environments, endpoints and deployments.

**Security**
- Managed identities for the workspace and compute.
- RBAC roles: AzureML Data Scientist, AzureML Compute Operator, Contributor, Reader.
- Network isolation: managed virtual network (allow internet outbound, or allow only approved outbound), private endpoints for the workspace.

### Deep dive: what Azure Machine Learning is, in AWS terms

You know AWS well, so learn Azure ML by mapping it.

| Azure ML | Closest AWS idea |
| --- | --- |
| Workspace | A SageMaker domain/project: the home for all ML assets |
| Compute instance | A SageMaker notebook / Studio instance |
| Compute cluster (min 0) | SageMaker training compute that scales to zero |
| Serverless compute | SageMaker managed training without choosing a cluster |
| Datastore | A registered link to S3 (here: Blob/ADLS) |
| Data asset (`uri_file`, `uri_folder`, `mltable`) | A versioned dataset reference |
| Environment | A container image + dependencies (versioned) |
| Job (command, sweep, pipeline) | Training jobs, tuning jobs, SageMaker Pipelines |
| Component | A reusable pipeline step |
| Model registry | SageMaker Model Registry |
| Managed online endpoint | SageMaker real-time endpoint |
| Batch endpoint | Batch transform |
| Registry (shared) | Cross-account model/artifact sharing |
| MLflow tracking (built in) | SageMaker managed MLflow / Experiments |

**What the workspace needs.** When you create a workspace, Azure creates or links a **storage account** (default datastore and artifacts), a **Key Vault** (secrets, connection keys), **Application Insights** (monitoring of endpoints) and a **Container Registry** (environment images). Exam questions often ask which of these is used for what.

**Identity and access.** Azure uses **Microsoft Entra ID** identities and **Azure RBAC** role assignments (role + principal + scope). Give compute and endpoints **managed identities**, and grant them roles on storage and Key Vault — the same idea as an IAM role on an EC2 instance. Built-in roles: AzureML Data Scientist (run jobs, deploy), AzureML Compute Operator, Reader, Contributor.

**Infrastructure as code.** The exam names **Bicep** (declarative, compiles to ARM) and the **Azure CLI ML extension (v2)**, where jobs, environments and endpoints are YAML files: `az ml job create -f train.yml`. This feels like Terraform + kubectl-style YAML — use that intuition.

**Worked example.** A team wants training to cost nothing when idle, run on GPUs only for jobs, and keep secrets out of code: a compute cluster with min nodes 0 and a GPU SKU, environments in ACR, credentials in Key Vault accessed through the workspace's managed identity, and everything deployed from Bicep in a GitHub Actions workflow.

### Self-check

1. Which 4 Azure resources does an Azure ML workspace depend on?
2. How do you make a compute cluster cost nothing when no jobs run?
3. What is the Azure equivalent of an IAM role attached to an EC2 instance?
4. How do you share a model between a dev workspace and a prod workspace?
5. Which language do you use for Azure IaC in this exam?

<details><summary>Answers</summary>

1. Storage account, Key Vault, Application Insights, Container Registry. 2. Min nodes = 0 (with an idle scale-down time). 3. A managed identity. 4. An Azure ML registry. 5. Bicep.
</details>
