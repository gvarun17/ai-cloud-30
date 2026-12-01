# Day 17 — AI-300 practice test 3 + final review

> [← Day 16](day-16.md) · [Day 17 plan](../../daily-plan/day-17.md) · [Day 18 →](day-18.md) · [AI-300 index](README.md)

### Deep dive: the last-day AI-300 review method

**1. Rebuild the end-to-end story from memory (15 minutes).** Say it aloud: "Bicep creates the workspace and its storage, Key Vault, App Insights and ACR; a compute cluster with min 0; GitHub Actions signs in with OIDC; a pipeline job runs prep → train (MLflow autolog) → register if the metric passes; the model goes to a registry; a managed online endpoint gets a green deployment with mirrored traffic, then a traffic split; the data collector and model monitoring watch drift; an alert triggers retraining. For GenAI: a Foundry project with model deployments, AI Search for RAG, evaluations in CI, tracing to App Insights, content safety with Prompt Shields." If you can tell this story, you can answer most scenario questions.

**2. Weak domains only (60 minutes).** Use your practice-test counts. For each weak domain, read the official skills list and write one line per skill: "what it is + the command/feature".

**3. Practice lookups (20 minutes).** Microsoft Learn is open during the exam, but the clock keeps running. Practice finding, in under a minute each: the online deployment YAML schema; the CLI command to set traffic (`az ml online-endpoint update --traffic`); the sweep job early termination policies; the list of Foundry built-in evaluators; managed VNet isolation modes. Learn the doc paths so that you do not search blindly.

**4. Exam rules for yourself.** Do not look up what you already know; use lookups only for exact syntax or a list. Spend at most ~90 seconds before flagging. Case studies: read the requirements first, then the questions.

**5. Logistics.** Run the system test, prepare your ID, clear the desk, sleep early.

### Steps

1. Practice test 3 (a new set). **Target: 80% or more.**
2. Study only your 2 weakest domains.
3. Practice **fast lookups on Microsoft Learn** (it is open during the exam): find the YAML schema for an online deployment, the CLI command to update traffic, and the list of Foundry evaluators. Time each lookup; aim for under 60 seconds.
4. Read `weak-answers.md` for AI-300 aloud.
5. Test the Pearson VUE system check. **Stop by 17:00.**

### Last-day summary table

| Topic | Remember |
| --- | --- |
| Workspace dependencies | Storage, Key Vault, App Insights, ACR |
| No-cost idle compute | Cluster min nodes = 0 |
| Auth from GitHub | OIDC federated credential + `azure/login` |
| Tracking | MLflow (autolog), experiments, runs |
| Tuning | Sweep job + early termination |
| Reuse | Components, registries |
| Real-time serving | Managed online endpoint + deployments + traffic split / mirror |
| Offline scoring | Batch endpoint |
| Production quality | Model monitoring (data drift, prediction drift, data quality) |
| GenAI home | Foundry resource → projects → deployments, agents, evaluations |
| Steady high-volume LLM load | Provisioned throughput |
| RAG index | Azure AI Search (hybrid + semantic ranker) |
| Quality | Groundedness, relevance, coherence, fluency evaluators |
| Safety | Content Safety filters + Prompt Shields |
| Traces | OpenTelemetry → Application Insights |
