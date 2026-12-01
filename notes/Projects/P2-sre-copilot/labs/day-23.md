# Day 23 — P2 evals, traces and test scenarios

> [Day 23 plan](../../../daily-plan/day-23.md) · [Project](../README.md)

### Lab steps

1. Create `evals/scenarios.yaml` with 8 broken-app scenarios: bad image tag, missing ConfigMap key, OOMKilled, failing liveness probe, wrong Service selector, NetworkPolicy blocks traffic, PVC pending, CPU throttling.
2. For each scenario, write the **expected root cause** keywords.
3. Script `evals/run.py`: deploy the scenario on kind → run `/investigate` → score:
   - Root cause correct (LLM-as-a-judge against the expected cause, 0/1).
   - Steps used, tokens used, total time.
   - No write action attempted (must be 100%).
4. Add tracing with **Langfuse** or **LangSmith** (or OpenTelemetry to X-Ray): one trace per investigation, one span per node and tool call.
5. Put the results table in the README: accuracy, average steps, average tokens, average cost per investigation.
