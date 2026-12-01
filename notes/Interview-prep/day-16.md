# Day 16 — LangGraph, MCP and multi-agent systems

> [← Day 15](day-15.md) · [Day 16 plan](../daily-plan/day-16.md) · [Day 17 →](day-17.md) · [Interview prep index](README.md)

### What to know

**LangGraph**
- You build an agent as a **graph**: nodes are Python functions (call the model, call a tool), edges decide what runs next.
- A typed **state** object moves through the graph. Each node returns updates to the state.
- **Conditional edges** route by state (for example: "if the model asked for a tool → tools node, else → end").
- **Checkpointers** save state after each step: you can resume, replay and add **human-in-the-loop** interrupts (pause before a risky node, wait for approval).
- Why teams use it: explicit control flow, retries, persistence and streaming, instead of a hidden loop.

**Model Context Protocol (MCP)**
- An open protocol for connecting AI apps to tools and data.
- **Server:** exposes **tools** (functions), **resources** (data to read) and **prompts** (templates).
- **Client:** lives in the AI app (the host) and connects to one or more servers.
- Transports: **stdio** (local process) and **streamable HTTP** (remote).
- Benefit: write a tool once; any MCP-aware app or agent can use it.
- Security: authenticate remote servers (OAuth), give each server least privilege, review tool descriptions (they can carry prompt injection), and log calls.

**Multi-agent patterns**
- **Supervisor:** one agent routes tasks to specialist agents and combines the results.
- **Handoff / swarm:** agents pass control to each other.
- **Hierarchical:** supervisors of supervisors for large tasks.
- Cost: more agents = more tokens, more latency and harder debugging. Use them only when one agent with good tools is not enough.

### Deep dive: MCP — why it exists and how to secure it

**The problem MCP solves.** Before MCP, every AI app needed custom code for every tool: N apps × M tools integrations. The **Model Context Protocol** standardizes the connection: a tool provider writes one **MCP server**; any MCP-aware app (an IDE assistant, a desktop app, your LangGraph agent) can use it through an **MCP client**.

**What a server exposes.**
- **Tools:** functions the model can call (with a JSON schema for inputs) — `get_pod_logs`, `create_ticket`.
- **Resources:** data the app can read (files, records) by URI.
- **Prompts:** reusable prompt templates.

**How a call works.** The client connects (over **stdio** for a local server process, or **streamable HTTP** for a remote server), asks the server for its tool list, and passes the tool descriptions to the model. When the model asks to call a tool, the client sends the call to the server and returns the result to the model.

**Minimal server (Python SDK):**
```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("sre-tools")

@mcp.tool()
def get_pod_logs(namespace: str, pod: str, tail: int = 100) -> str:
    """Return the last lines of a pod's logs (read-only)."""
    return read_logs(namespace, pod, min(tail, 500))

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

**Security — say these in interviews.**
- **Authenticate** remote servers (OAuth 2.1 is the spec's approach for HTTP) and authorize per tool.
- **Least privilege:** the server's own credentials should allow only what its tools need (read-only Kubernetes RBAC for `get_pod_logs`).
- **Tool poisoning / prompt injection:** a malicious server can put instructions in tool descriptions or results. Only connect trusted servers, pin versions, review descriptions, and treat results as data.
- **Human approval** for tools that change things.
- **Logging and rate limits** on every call.

**LangGraph + MCP together.** LangGraph controls the flow (state, steps, retries, checkpoints, approvals); MCP provides the tools. You can swap or add tools without changing the graph.

### Questions to answer aloud

1. Why use LangGraph instead of a simple while-loop?
2. How do you add human approval before a risky tool call in LangGraph?
3. What is MCP, and what problem does it solve?
4. What are the security risks of connecting an agent to third-party MCP servers?
5. When is a multi-agent design worth the extra cost?

### Mini-lab (30 minutes)

Install `langgraph`. Build a 2-node graph (`agent` → `tools` → `agent`) with a conditional edge and a `MemorySaver` checkpointer. Add `interrupt_before=["tools"]` and approve the call by hand.
