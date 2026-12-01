# Day 17 — P3 managed online endpoint, blue/green, drift monitoring

> [Day 17 plan](../../../daily-plan/day-17.md) · [Project](../README.md)

### Lab steps

1. `endpoints/endpoint.yml` (auth mode `key` or `aml_token`) and `endpoints/blue.yml` (model `azureml:diabetes:1`, `Standard_DS2_v2`, 1 instance).
2. Deploy blue and set 100% traffic to blue. Test with `az ml online-endpoint invoke -n diabetes-ep --request-file sample.json`.
3. Train again (change a hyperparameter) → model version 2 → `green.yml`.
4. Deploy green with **0% traffic**, then **mirror 10%** of traffic to green, then move to `blue=90 green=10`, then `green=100`. Delete blue.
5. Turn on the **data collector** in the deployment and set up **model monitoring** with the training data as the baseline (data drift signal). Send some shifted data to see a drift result.
6. **Cost:** delete the endpoint after you record the demo (online endpoints bill per instance hour).
