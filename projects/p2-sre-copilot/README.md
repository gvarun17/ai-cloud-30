# P2 — sre-copilot

A read-only on-call assistant for Kubernetes. It answers "why is service X failing?" by reading pod state, events, pod logs and CloudWatch logs, then reports the evidence, the likely root cause and suggested commands for a human to run.

> Create it as its own public repo named `sre-copilot`.

## Why it stands out

It combines AI engineering (LangGraph agent, MCP tools, Bedrock, evals, tracing) with platform engineering (EKS, Helm, Pod Identity, RBAC, CI/CD). Most AI portfolio projects have only the first half.

## Architecture

- **Agent:** LangGraph state graph — `agent` (Bedrock Converse with tools) ⇄ `tools` → `report`.
- **Tools (MCP server, read-only):** `list_pods`, `describe_pod`, `get_pod_logs`, `get_events`, `query_cloudwatch_logs`.
- **Limits:** max 8 steps, max 20,000 tokens, 60-second timeout, no write tools.
- **Runtime:** FastAPI `POST /investigate` on EKS (Helm chart), EKS Pod Identity for Bedrock and CloudWatch Logs, read-only ClusterRole.
- **Quality:** 8 failure scenarios with expected root causes; LLM-as-a-judge scoring; traces per investigation (Langfuse / LangSmith / OpenTelemetry).

## Milestones

| Day | Milestone | Day guide |
| --- | --- | --- |
| 19 | Design doc + LangGraph skeleton with stub tools | [day-19](../../days/day-19.md) |
| 20 | Real Kubernetes and CloudWatch tools + read-only RBAC | [day-20](../../days/day-20.md) |
| 21 | MCP server + step/token/time limits + example reports | [day-21](../../days/day-21.md) |
| 22 | EKS (Terraform) + Helm chart + CI/CD | [day-22](../../days/day-22.md) |
| 23 | 8-scenario evals + tracing | [day-23](../../days/day-23.md) |
| 24 | README, demo video, LinkedIn post | [day-24](../../days/day-24.md) |

## Target layout

```
sre_copilot/
  graph.py         # LangGraph state, nodes, edges
  tools.py         # read-only Kubernetes + CloudWatch tools
  mcp_server.py    # FastMCP server exposing the tools
  prompts.py
  main.py          # FastAPI: POST /investigate
charts/sre-copilot/  # Helm chart
infra/             # Terraform: EKS cluster, Pod Identity
evals/             # scenarios.yaml, run.py
examples/          # saved investigation reports
.github/workflows/ # ci.yml
```

## Cost notes

- Destroy the EKS cluster at the end of each work day (`terraform destroy`). Recreate it for demos.
- Use small Spot nodes for the node group.
