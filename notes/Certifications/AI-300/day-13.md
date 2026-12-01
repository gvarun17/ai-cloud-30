# Day 13 — AI-300 infrastructure (part 2) + ML lifecycle (part 1)

> [← Day 12](day-12.md) · [Day 13 plan](../../daily-plan/day-13.md) · [Day 14 →](day-14.md) · [AI-300 index](README.md)

### Domain 1 continued — MLOps infrastructure

**Networking and security**
- **Managed virtual network:** Azure ML runs compute in a network that Microsoft manages. Modes: *allow internet outbound* or *allow only approved outbound* (with outbound rules for PyPI, your storage, etc.).
- **Private endpoints** for the workspace and its storage, Key Vault and ACR.
- Disable public network access on the workspace in production.

**CI/CD for ML with GitHub Actions**
- Sign in to Azure with **OIDC (workload identity federation)**: an Entra app registration or user-assigned managed identity with a **federated credential** for your repo and branch. No client secret.
  ```yaml
  permissions: { id-token: write, contents: read }
  steps:
    - uses: azure/login@v2
      with:
        client-id: ${{ secrets.AZURE_CLIENT_ID }}
        tenant-id: ${{ secrets.AZURE_TENANT_ID }}
        subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
    - run: az extension add -n ml -y
    - run: az ml job create -f jobs/train.yml -g rg-mlops-dev -w mlw-dev --stream
  ```
- Use **GitHub environments** (dev, prod) with required reviewers for promotion.

### Domain 2 (start) — ML model lifecycle and operations (25–30%, the largest)

**MLflow on Azure ML**
- The workspace is an MLflow tracking server. In a job, `mlflow.autolog()` or `mlflow.log_metric` / `log_param` / `log_artifact` work with no extra setup.
- Runs are grouped in **experiments**. Compare runs in the studio.
- Models logged in MLflow format can be deployed with **no scoring script** (no-code deployment).

**Jobs**
- **Command job:** run a script on compute with an environment and inputs/outputs.
  ```yaml
  $schema: https://azuremlschemas.azureedge.net/latest/commandJob.schema.json
  code: ./src
  command: python train.py --data ${{inputs.data}} --n_estimators 200
  inputs:
    data: { type: uri_file, path: azureml:diabetes-data:1 }
  environment: azureml://registries/azureml/environments/sklearn-1.5/labels/latest
  compute: azureml:cpu-cluster
  experiment_name: diabetes
  ```
- **Sweep job:** hyperparameter tuning (grid, random, Bayesian; early termination such as Bandit).
- **Pipeline job:** steps (components) connected by inputs/outputs. Steps can reuse cached results.
- **Components:** reusable, versioned steps defined in YAML.
- **AutoML:** automated model selection for tabular, vision and NLP tasks.

### Deep dive: MLflow and jobs — how training runs on Azure ML

**MLflow is built in.** Every Azure ML workspace is also an **MLflow tracking server**. In a job, `import mlflow; mlflow.autolog()` records parameters, metrics, the model and artifacts automatically for common libraries (scikit-learn, XGBoost, PyTorch Lightning). You can log your own with `mlflow.log_metric("rmse", 52.3)`. Runs are grouped into **experiments** and compared in the studio. A model logged in **MLflow format** carries its own signature and dependencies, so it can be deployed to an endpoint **without writing a scoring script** (no-code deployment) — a likely exam question.

**Jobs, from simple to complex.**
- **Command job:** one script with inputs, an environment and a compute target. The YAML lists `code`, `command`, `inputs`, `environment`, `compute`. The CLI uploads the code, builds/pulls the environment image and runs it.
- **Sweep job:** hyperparameter tuning. Search space (`choice`, `uniform`…), sampling (**grid**, **random**, **Bayesian**), a primary metric with a goal (maximize/minimize), limits (max trials, concurrency), and an **early termination policy** — **Bandit** (stop runs that are worse than the best by a slack factor), **median stopping**, **truncation selection**. Bayesian sampling does not support early termination.
- **Pipeline job:** steps (components) connected through inputs/outputs; unchanged steps can **reuse cached outputs**; pipelines can be scheduled or triggered.
- **AutoML:** automatic model and featurization search for tabular (classification, regression, forecasting), vision and NLP tasks.

**CI/CD with GitHub Actions.** The workflow signs in with **OIDC** (`azure/login` with a federated credential — no secret), installs the `ml` CLI extension, and runs `az ml job create -f pipelines/train.yml --stream`. Promotion to production uses **GitHub environments** with required reviewers and a registry to share the approved model with the prod workspace.

**Network isolation.** For production: a **managed virtual network** with "allow only approved outbound" (add outbound rules for PyPI or other sources you need), private endpoints for the workspace, and public network access disabled.

**Worked example.** A data scientist wants to tune a LightGBM model cheaply: a sweep job with random sampling, 40 trials, 4 concurrent, Bandit early termination (slack 0.1, evaluation interval 1), on a CPU cluster with min nodes 0 — then register the best run's MLflow model.

### Self-check

1. How does a GitHub Actions workflow sign in to Azure with no secret?
2. Which MLflow call logs everything automatically for scikit-learn?
3. What is the difference between a command job and a pipeline job?
4. You want to tune hyperparameters and stop bad runs early. Which job type and which policy?
5. How do you block all outbound internet from Azure ML compute except approved targets?

<details><summary>Answers</summary>

1. OIDC with a federated credential (workload identity federation) and `azure/login`. 2. `mlflow.autolog()`. 3. A command job runs one script; a pipeline job connects several steps (components). 4. A sweep job with an early termination policy (for example Bandit). 5. A managed virtual network in "allow only approved outbound" mode.
</details>
