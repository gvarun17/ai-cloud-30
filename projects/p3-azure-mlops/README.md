# P3 — azure-mlops-pipeline

An end-to-end MLOps pipeline on Azure Machine Learning: infrastructure as code with Bicep, a training pipeline with MLflow tracking, quality-gated model registration, a managed online endpoint with blue/green rollout, and drift monitoring — all driven by GitHub Actions with OIDC.

> Create it as its own public repo named `azure-mlops-pipeline`. It doubles as hands-on prep for the AI-300 exam.

## Architecture

- **Infra (Bicep):** storage account, Key Vault (RBAC), Application Insights + Log Analytics, Container Registry, Azure ML workspace (system-assigned identity), CPU compute cluster (min nodes 0).
- **Auth:** GitHub Actions → Entra ID federated credential (OIDC). No client secrets.
- **Training:** pipeline job of 3 components — `prep` → `train` (MLflow autolog) → `register` (only if R² ≥ threshold).
- **Serving:** managed online endpoint with `blue` and `green` deployments; mirror traffic → 10% → 100%.
- **Monitoring:** data collector + model monitoring (data drift against the training baseline); alerts in Azure Monitor.

## Milestones

| Day | Milestone | Day guide |
| --- | --- | --- |
| 15 | Bicep infra + federated credential + infra workflow | [day-15](../../days/day-15.md) |
| 16 | Data asset + components + pipeline job + training workflow | [day-16](../../days/day-16.md) |
| 17 | Managed online endpoint, blue/green, drift monitoring | [day-17](../../days/day-17.md) |
| 18 | README + demo video | [day-18](../../days/day-18.md) |

## Target layout

```
infra/main.bicep
components/        # prep.yml, train.yml, register.yml
src/               # prep.py, train.py, register.py
pipelines/train-pipeline.yml
endpoints/         # endpoint.yml, blue.yml, green.yml, sample.json
monitoring/        # monitor.yml
.github/workflows/ # infra.yml, train.yml, deploy.yml
```

## Cost notes

- Use an Azure free account. Keep the compute cluster at min nodes 0.
- Online endpoints bill per instance hour: delete them after the demo.
- Delete the resource group when you are done: `az group delete -n rg-mlops-dev`.
