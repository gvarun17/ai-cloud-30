# Day 21 — P2 MCP server + agent loop limits

> [Day 21 plan](../../../daily-plan/day-21.md) · [Project](../README.md)

### Lab steps

1. Create `sre_copilot/mcp_server.py` with the official MCP Python SDK (`FastMCP`). Expose the 5 tools from Day 20. Use streamable HTTP transport.
2. Change the agent to load its tools from the MCP server (MCP client → convert tool schemas to Bedrock `toolConfig`).
3. Enforce limits in code: max 8 steps, max 20,000 tokens, 60-second total timeout. Return a partial report when a limit is hit.
4. Add a `report` node that writes: summary, evidence, likely root cause, suggested commands (as text only).
5. Test 3 broken scenarios on kind. Save each report in `examples/`.
