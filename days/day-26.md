# Day 26 — Fri 25 Dec — AI system design 2 · AIP-C01 weak domains · GitHub profile README

> Week 4: Interview mode · AIP-C01 exam in 4 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIP-C01 weak domains |
| 09:30–12:30 | Interview prep: AI system design 2 |
| 13:30–16:00 | Project: GitHub profile README |
| 16:30–17:30 | Python practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — AI system design 2: a customer-support agent

### Practice (45 minutes, aloud)

**Requirements to state**
- Chat and email support for an e-commerce company; 50,000 conversations a day.
- The agent can: look up orders, track shipments, start returns, and answer policy questions.
- Refunds over a set amount need a human. Hand off to a human agent when the user asks or when confidence is low.
- Cost target: under a fixed amount per conversation. CSAT must not drop.

**Design to cover**
1. **Channels → conversation service** (session state in DynamoDB/Redis).
2. **Router:** classify intent; simple FAQs go to RAG only (cheap); actions go to the agent.
3. **Agent:** tools `get_order`, `track_shipment`, `create_return`, `refund` (with an approval step), `search_policy` (RAG). Tool schemas validated; user identity passed from auth, **never** from the model.
4. **Guardrails:** PII masking, denied topics, prompt-attack filter, grounding check for policy answers.
5. **Human handoff:** a queue to human agents with the conversation summary; the agent stops acting.
6. **Monitoring:** traces; resolution rate, handoff rate, CSAT, cost per conversation, guardrail hits; alerts on spikes.
7. **Evals:** scripted conversations for each intent; tool-call accuracy; policy correctness; red-team tests.
8. **Cost:** small model for routing and FAQs, larger model for complex cases; cap steps and tokens per conversation.

### Questions to answer aloud

1. How does the agent know which customer it is talking to? Why must this not come from the model?
2. When and how does the agent hand off to a human?
3. How do you measure whether the agent is good enough to launch?
4. What is the cost per conversation, and how do you lower it?

---

## 2. Certification — AIP-C01 weak domains

### Steps

1. Take your 2 weakest domains from practice exam 1.
2. Re-read the day notes for them (Domain 1: Days 19–20; Domain 2: Days 21–22; Domain 3: Day 23; Domains 4–5: Day 24).
3. Do 25 questions for each weak domain.
4. **Read long scenario questions slowly.** This exam punishes skimming. For each question:
   - Underline the requirement words: "least operational overhead", "most cost-effective", "lowest latency", "must not leave the VPC".
   - Name the deciding requirement before you look at the options.
   - Remove options that break any requirement.

---

## 3. Project — GitHub profile README

### Steps

1. Create the repo `<your-username>/<your-username>` with a `README.md`:
   - One line: who you are and what you build.
   - **Featured projects:** P1, P2, P3 — one line each + demo video link + repo link.
   - **Certifications:** AIF-C01, AI-300, AIP-C01 (expected).
   - **Stack:** AWS, Azure, Kubernetes, Terraform, Bicep, Python, Bedrock, LangGraph, MCP, MLflow.
   - Contact: LinkedIn, email.
2. Keep it short: a recruiter reads it in 30 seconds.

---

## Tasks

- [ ] Design the customer-support agent, aloud and recorded
- [ ] Answer the 4 interview questions aloud
- [ ] AIP-C01: re-read notes for the 2 weakest domains
- [ ] AIP-C01: 25 questions for each weak domain, read slowly
- [ ] GitHub profile README with projects, certs and stack

## Resources

- Agents design (AWS prescriptive guidance): https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/introduction.html
- GitHub profile README: https://docs.github.com/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme
