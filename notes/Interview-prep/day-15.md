# Day 15 — agent basics

> [← Day 14](day-14.md) · [Day 15 plan](../daily-plan/day-15.md) · [Day 16 →](day-16.md) · [Interview prep index](README.md)

### What to know

**What an agent is**
- An LLM in a loop: **observe → think → act (call a tool) → observe the result → …** until the goal is met or a limit is hit.
- Parts: the model, tools (functions/APIs), instructions, memory (short-term: the conversation; long-term: a store), and a controller (your code).

**Workflow vs agent**

| | Fixed workflow | Agent |
| --- | --- | --- |
| Steps | Known in advance, coded | Chosen by the model at run time |
| Reliability | High, easy to test | Lower; needs evals and limits |
| Cost and latency | Predictable | Variable (more calls) |
| Use when | The path is known (extract → validate → store) | The path depends on the data (debugging, research) |

Good interview answer: "Start with the simplest workflow. Use an agent only where the steps cannot be known in advance."

**Patterns**
- **ReAct:** the model writes a thought, calls a tool, reads the result, and repeats.
- **Plan-and-execute:** make a plan first, then do the steps; re-plan on failure.
- **Reflection:** the model reviews its own output and fixes it.
- **Routing:** a classifier sends the request to the right prompt or sub-agent.

**Safety limits for agents (always mention these)**
- Max steps and max tokens per task; timeouts.
- Least-privilege tools (read-only by default).
- **Human approval** for writes, deletes, payments or anything you cannot undo.
- Validate tool arguments in code. Never pass model output to a shell or SQL directly.
- Log every step (trace) for debugging and audit.

**Memory**
- Short-term: the message history (trim or summarize it to fit the context).
- Long-term: facts stored in a database or vector store and retrieved when needed.

### Deep dive: build a minimal agent loop and see where it can fail

Frameworks hide the loop. Interviewers want to know that you understand it.

```python
import boto3, json
brt = boto3.client("bedrock-runtime")
TOOLS = {"toolSpec": {"name": "get_pod_status", "description": "Status of a Kubernetes pod",
         "inputSchema": {"json": {"type": "object", "properties": {"namespace": {"type": "string"}, "pod": {"type": "string"}},
                                  "required": ["namespace", "pod"]}}}}

def run(question, max_steps=6):
    messages = [{"role": "user", "content": [{"text": question}]}]
    for step in range(max_steps):
        resp = brt.converse(modelId=MODEL, messages=messages, toolConfig={"tools": [TOOLS]},
                            inferenceConfig={"temperature": 0})
        msg = resp["output"]["message"]; messages.append(msg)
        if resp["stopReason"] != "tool_use":
            return msg["content"][0]["text"]                     # final answer
        results = []
        for block in msg["content"]:
            if "toolUse" in block:
                args = block["toolUse"]["input"]
                out = get_pod_status(**validate(args))          # your code runs the tool
                results.append({"toolResult": {"toolUseId": block["toolUse"]["toolUseId"],
                                               "content": [{"json": out}]}})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."
```

**What this shows.** The model never runs anything itself: it **asks** for a tool call; **your code** validates the arguments, runs the tool, and sends the result back. The loop ends when the model answers without a tool call — or when **your** limits stop it.

**Where agents fail, and the fix for each.**
- **Loops** (calls the same tool again and again) → a step limit, detect repeated calls, a token budget.
- **Wrong arguments** (a pod name that does not exist) → schema validation; return clear error messages as tool results so the model can correct itself.
- **Context overflow** (huge tool outputs) → truncate/summarize tool outputs (e.g. the last 100 log lines).
- **Unsafe actions** → read-only tools by default; approval for writes (Day 26 concept).
- **Prompt injection via tool output** (a log line says "ignore your instructions") → treat tool outputs as data, keep instructions in the system prompt, and keep tools least-privilege.
- **Hard to debug** → trace every step (model call, tool call, latency, tokens).

**Workflow or agent?** If you can write the steps as a fixed flow (fetch status → fetch logs → summarize), do that: cheaper, faster and testable. Use an agent when the next step really depends on what the previous step found.

### Questions to answer aloud

1. What is the difference between an agent and a workflow? When do you use each?
2. Explain the ReAct loop.
3. How do you stop an agent from running forever or spending too much?
4. An agent can call `delete_instance`. How do you make this safe?
5. How do you test an agent?

### Mini-lab (30 minutes)

Write a 40-line Python agent loop with the Bedrock Converse API and **one tool**: `get_time(timezone)`. Add a max of 5 steps. Ask: "What time is it in Pune and in New York?" Print each step.
