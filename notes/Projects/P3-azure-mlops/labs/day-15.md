# Day 15 — P3 Bicep infrastructure + GitHub Actions OIDC

> [Day 15 plan](../../../daily-plan/day-15.md) · [Project](../README.md)

Code goes in [`notes/Projects/P3-azure-mlops`](..) (copy it to its own repo `azure-mlops-pipeline`).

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
