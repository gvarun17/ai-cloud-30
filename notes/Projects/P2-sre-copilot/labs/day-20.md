# Day 20 — P2 real tools for Kubernetes and CloudWatch

> [Day 20 plan](../../../daily-plan/day-20.md) · [Project](../README.md)

### Lab steps

1. Implement `tools.py` with the official `kubernetes` Python client (read-only calls):
   - `list_pods`, `describe_pod` (status, restarts, last state, events), `get_pod_logs` (with `tail_lines` and `previous=True` support), `get_events`.
   - Trim every output to a maximum size (for example 4,000 characters) so that the context stays small.
2. Implement `query_cloudwatch_logs` with `boto3` `logs.start_query` / `get_query_results` (Logs Insights), with a max time range of 60 minutes.
3. Kubernetes RBAC for the agent's ServiceAccount: a ClusterRole with only `get`, `list` and `watch` on `pods`, `pods/log`, `events`, `deployments`.
4. Write unit tests with fake clients for each tool.
5. Test on kind: break a deployment (bad image, bad env var, low memory limit) and run `/investigate`.
