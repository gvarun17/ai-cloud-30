# Day 19 — P2 SRE Copilot: design + LangGraph skeleton

> [Day 19 plan](../../../daily-plan/day-19.md) · [Project](../README.md)

Plan is in [`notes/Projects/P2-sre-copilot`](..). Use the repo name `sre-copilot`.

### Lab steps

1. Write `docs/design.md` (1 page):
   - **Goal:** an on-call assistant that answers "why is service X failing?" by reading Kubernetes state, pod logs and CloudWatch logs, and that suggests a fix. It is **read-only**.
   - **Tools:** `list_pods(namespace)`, `describe_pod(namespace, name)`, `get_pod_logs(namespace, name, tail)`, `get_events(namespace)`, `query_cloudwatch_logs(log_group, query, minutes)`.
   - **Limits:** max 8 steps, max 20,000 tokens per incident, no write tools.
   - **Output:** a summary, the evidence (tool outputs), the likely root cause, and suggested commands for a human to run.
2. Create the repo layout:
   ```
   sre_copilot/
     graph.py      # LangGraph state, nodes, edges
     tools.py      # tool functions (stubs today)
     prompts.py
     main.py       # FastAPI: POST /investigate
   tests/
   Dockerfile
   ```
3. In `graph.py`: a state with `messages`, `steps` and `evidence`; an `agent` node (Bedrock Converse with tool config); a `tools` node; a conditional edge that ends when there are no tool calls or `steps >= 8`.
4. Use stub tools that return fixed text. Run one investigation locally end to end.
