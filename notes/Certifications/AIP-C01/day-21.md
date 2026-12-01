# Day 21 — AIP-C01 Domain 2: Implementation and Integration (26%)

> [← Day 20](day-20.md) · [Day 21 plan](../../daily-plan/day-21.md) · [Day 22 →](day-22.md) · [AIP-C01 index](README.md)

### What to know

**Agents on AWS**
- **Agents for Amazon Bedrock:** instructions + an FM + **action groups** (a Lambda function with an OpenAPI schema or a function schema) + Knowledge Bases. Features: session attributes, **return of control** (your app runs the action), user confirmation before actions, code interpretation, memory across sessions, multi-agent collaboration (supervisor + collaborators).
- **Bedrock AgentCore:** services to run agents from any framework (LangGraph, Strands, CrewAI): Runtime (serverless hosting), Gateway (turns APIs and Lambdas into MCP tools), Identity (auth to tools), Memory, Code Interpreter, Browser, Observability.
- **Strands Agents SDK:** AWS's open-source agent framework.

**Integration patterns**
- **Synchronous API:** API Gateway → Lambda → Bedrock (watch the 29-second default API Gateway integration timeout; use streaming or async for long calls).
- **Streaming:** `ConverseStream` / `InvokeModelWithResponseStream` through Lambda response streaming, API Gateway WebSockets, or an ALB with a container.
- **Async / long tasks:** SQS or EventBridge → a worker → results in DynamoDB/S3 → notify by SNS or WebSocket.
- **Orchestration:** Step Functions with direct Bedrock integration (InvokeModel, CreateModelCustomizationJob) for multi-step flows with retries; **Bedrock Flows** for low-code prompt flows.
- **Batch:** Bedrock batch inference jobs with S3 input/output.
- **Enterprise assistants:** Amazon Q Business (connectors, permissions-aware answers); Amazon Q Developer for code.

**Application patterns**
- RAG with `Retrieve` (you build the prompt) or `RetrieveAndGenerate` (managed prompt and citations).
- Conversation memory in DynamoDB; summarize long histories.
- Tool use with the Converse API `toolConfig`; validate tool inputs in code.

### Deep dive: AIP-C01 Domain 2 — implementation and integration patterns

Domain 2 asks you to assemble services into working applications. Learn the patterns and their limits.

**Synchronous request/response.** API Gateway → Lambda → Bedrock. Watch the **API Gateway integration timeout** (29 seconds by default for REST APIs) and Lambda timeouts. For long generations, use **response streaming** (`ConverseStream` with Lambda response streaming, API Gateway WebSockets, or a container behind an ALB that streams).

**Asynchronous and long-running.** Accept the request → put a job on **SQS** or emit an **EventBridge** event → a worker (Lambda/ECS) calls the model → store the result in DynamoDB/S3 → notify via WebSocket, SNS or polling. Use this when work takes minutes or must survive retries.

**Orchestration.** **Step Functions** coordinates multi-step flows with retries, timeouts, parallel branches and **human approval** (`.waitForTaskToken`); it has optimized integrations to invoke Bedrock models directly. **Bedrock Flows** builds prompt workflows visually (prompts, Knowledge Bases, Lambda, conditions).

**Agents.**
- **Agents for Amazon Bedrock:** instructions, an FM, **action groups** (Lambda + OpenAPI/function schemas), Knowledge Bases, session state, memory, **user confirmation** before actions, **return of control** (your app executes the action), and **multi-agent collaboration** (a supervisor agent with collaborator agents).
- **Bedrock AgentCore:** run agents built with any framework (LangGraph, Strands, CrewAI) — **Runtime** (serverless hosting with session isolation), **Gateway** (turns APIs/Lambdas into MCP-compatible tools), **Identity** (auth to tools), **Memory**, **Code Interpreter**, **Browser**, **Observability**.

**RAG integration choices.** `RetrieveAndGenerate` (managed prompt + citations, least effort) vs `Retrieve` + your own prompt and model call (full control over prompt, reranking and formatting).

**Enterprise assistants.** **Amazon Q Business** connects to company data sources with their permissions and answers employees' questions — least effort when the scenario is "internal assistant over SharePoint/Confluence with existing permissions".

**Worked scenario.** "Users upload invoices; the system extracts fields, checks them against a purchase-order API, and needs a manager's approval above ₹5 lakh; processing can take several minutes." → S3 upload event → Step Functions: Textract/Bedrock extraction → Lambda calls the PO API → Choice state on the amount → `.waitForTaskToken` for manager approval → write the result; retries and a DLQ on failures.

### Self-check

1. Your agent must check a user's approval before it books a meeting. Which agent feature?
2. Your app, not Lambda, must run the action. Which agent feature?
3. A model call can take 60 seconds. Why is plain API Gateway → Lambda a problem, and what do you use?
4. You must chain 5 model calls with retries and a human approval step. Which service?
5. You want to turn an existing internal REST API into tools that MCP-aware agents can use. Which AgentCore service?

<details><summary>Answers</summary>

1. User confirmation for the action group. 2. Return of control. 3. The API Gateway timeout; use streaming (WebSockets / Lambda response streaming) or an async pattern. 4. Step Functions. 5. AgentCore Gateway.
</details>
