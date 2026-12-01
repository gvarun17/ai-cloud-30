# Day 14 — AI-300 ML lifecycle (part 2) + practice test 1

> [← Day 13](day-13.md) · [Day 14 plan](../../daily-plan/day-14.md) · [Day 15 →](day-15.md) · [AI-300 index](README.md)

### What to know

**Model registry**
- Register a model from a job output or an MLflow run: `az ml model create --name diabetes --path azureml://jobs/<job>/outputs/artifacts/paths/model/ --type mlflow_model`.
- Versions, tags and stages (use tags/labels such as `stage=staging`). Promote between workspaces with a **registry**.

**Managed online endpoints (real time)**
- An **endpoint** is a stable URL + auth (key or Entra token). A **deployment** is a model + environment + compute size + instance count behind it.
- One endpoint can hold several deployments. **Traffic split** sends a % to each: this is how you do **blue/green** and **canary**.
- **Mirror traffic** copies a % of live traffic to a new deployment for testing; the response is not returned to the user.
- Autoscaling through Azure Monitor autoscale rules.
  ```yaml
  # deployment.yml
  name: green
  endpoint_name: diabetes-ep
  model: azureml:diabetes:2
  instance_type: Standard_DS3_v2
  instance_count: 1
  ```
  ```bash
  az ml online-endpoint create -f endpoint.yml
  az ml online-deployment create -f deployment.yml
  az ml online-endpoint update -n diabetes-ep --traffic "blue=90 green=10"
  ```

**Batch endpoints**
- For large offline scoring. They run on a compute cluster and write outputs to storage. They can also run pipeline components.

**Monitoring**
- **Model monitoring** in Azure ML: data drift, prediction drift, data quality, feature attribution drift. Compare production data with a baseline (training data). Alerts through Azure Monitor.
- Collect production inputs and outputs with the **data collector**.
- Application Insights for endpoint latency and errors.
- **Retraining trigger:** a drift alert → an Event Grid event → a pipeline job (or a GitHub Actions workflow).

### Practice test 1

1. The official Microsoft practice assessment may not be available yet for AI-300. Use a third-party set (for example Tutorials Dojo or a Udemy practice test).
2. Time yourself. Use Microsoft Learn for lookups only, as in the real exam.
3. Log wrong answers by domain in `weak-answers.md`.

### Deep dive: deploying and monitoring models on Azure ML

**Managed online endpoints (real time).** Two objects: the **endpoint** (a stable HTTPS URL and its auth — key or Entra token) and one or more **deployments** behind it (model + environment + scoring code if needed + VM size + instance count). The endpoint's **traffic** setting splits requests between deployments, for example `blue=90 green=10`.

**Safe rollout, step by step.**
1. `blue` serves 100%.
2. Create `green` with the new model at **0% traffic**; test it directly (you can invoke a specific deployment).
3. **Mirror** 10% of live traffic to green: green gets copies, users still get blue's answers. Compare latency and errors.
4. Shift `blue=90 green=10`, then `50/50`, then `green=100`.
5. Delete blue. Rollback at any step = set traffic back.
Autoscaling uses Azure Monitor autoscale rules (CPU, requests). Kubernetes online endpoints run the same on your own AKS cluster.

**Batch endpoints.** For large offline scoring (millions of rows nightly): the endpoint runs a job on a compute cluster, reads input from a datastore, writes outputs to storage. They can also run pipeline components.

**Model registry and promotion.** Register models (with versions and tags) from runs or files. Use an Azure ML **registry** to share an approved model/environment from the dev workspace to the prod workspace without copying files by hand.

**Monitoring in production.**
- **Data collector:** logs the inputs and outputs of an online deployment to storage.
- **Model monitoring:** compares production data with a **baseline** (often the training data) on a schedule. Signals: **data drift** (input distributions changed), **prediction drift** (outputs changed), **data quality** (nulls, types, ranges), **feature attribution drift**. Thresholds trigger alerts.
- **Application Insights:** endpoint latency, errors, request counts.
- **Retraining:** an alert → Event Grid → a pipeline job (or a GitHub Actions workflow) retrains, evaluates, registers and rolls out with the safe-rollout steps above.

**Worked example.** After a marketing campaign, data drift on "age" exceeds the threshold. Monitoring raises an alert; a retraining pipeline trains on the last 90 days, the new model beats the old one on the holdout set, it is deployed as `green` with mirrored traffic, then promoted.

### Self-check

1. How do you send 10% of traffic to a new model version on a managed online endpoint?
2. How do you test a new deployment with live traffic but without affecting users?
3. Which endpoint type scores 10 million rows each night?
4. Which monitoring signal compares production inputs with the training data?
5. How do you start retraining automatically when drift is found?

<details><summary>Answers</summary>

1. Two deployments; set traffic to "blue=90 green=10". 2. Mirror traffic. 3. A batch endpoint. 4. Data drift. 5. A monitoring alert → Event Grid → a pipeline job or a CI workflow.
</details>
