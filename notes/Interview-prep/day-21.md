# Day 21 — mock 3, resume and applications

> [← Day 20](day-20.md) · [Day 21 plan](../daily-plan/day-21.md) · [Day 22 →](day-22.md) · [Interview prep index](README.md)

### Deep dive: a resume that gets interviews in a month

**What recruiters scan for in 30 seconds:** the title you are aiming for, the main tools, recent relevant work, numbers, and certifications. Make those easy to find.

**Structure (2 pages max).**
1. **Headline:** "Cloud / Platform Engineer — AWS, Kubernetes, Terraform — building production GenAI and MLOps systems."
2. **Summary (3 lines):** years of experience, your strongest result (with a number), and what you build now.
3. **Skills (grouped):** Cloud: AWS (ECS, EKS, Bedrock, …), Azure (ML, Foundry). IaC/CI: Terraform, Bicep, GitHub Actions. Containers: Docker, Kubernetes, Helm. AI: RAG, agents (LangGraph, MCP), evals, MLflow. Observability: Datadog, Grafana, OpenTelemetry. Languages: Python, Bash.
4. **Projects (P1–P3):** one line on what it is + 2 bullets with results + repo/demo links.
5. **Experience:** for Capital One and earlier roles, 4–6 bullets each in the form **"Did X using Y, which gave Z"** with real numbers (deploy time, cost saved, incidents reduced, scale handled).
6. **Certifications:** AIF-C01 (Dec 2026), AI-300 (Dec 2026), AIP-C01 (expected).
7. **Education.**

**The career break.** No need to hide it: a one-line entry "2026 — Upskilling: GenAI and MLOps (3 deployed projects, 2 certifications)" turns a gap into evidence.

**Applying efficiently.** Tailor the summary and the first 3 bullets to each role's top keywords (copy the exact tool names from the job post where they are true for you). Apply within 2–3 days of a post. For each application, send a short note to a recruiter or engineer: one sentence about the most relevant project, with the link. Track everything in a table and follow up after 5–7 days.

### Mock 3 (45 minutes, AI focus)

1. Agent vs workflow.
2. The ReAct loop.
3. Safety limits for an agent with write tools.
4. LangGraph: why and how.
5. What is MCP?
6. Supervisor multi-agent pattern: pros and cons.
7. How do you measure RAG quality?
8. LLM-as-a-judge risks.
9. Defense layers for prompt injection.
10. Continuous batching and KV cache.
11. GPU memory for a 7B model.
12. Cut LLM latency users feel.
13. Your P1 project in 3 minutes.
14. Your P3 project in 3 minutes.
15. What breaks first in P1 at 100× traffic?

### Resume update (45 minutes)

- Headline: "Cloud / Platform Engineer — AWS, Kubernetes, Terraform — building production GenAI systems."
- A **Projects** section with P1 and P3: one line on what it is, then 2 bullets with numbers.
  - Example: "Built a RAG platform on AWS (Terraform, ECS Fargate, Bedrock, pgvector); hybrid search with reranking raised hit rate@5 from X to Y; evals and guardrails run in CI."
- A **Certifications** section: AIF-C01 (date), AI-300 (date), AIP-C01 (expected Dec 2026).
- Keep it to 2 pages. Put measurable results first in each bullet.

### First applications (30 minutes)

- Send **10 applications** for Cloud Engineer, Platform Engineer, DevOps Engineer (AI platform), and GenAI/AI Engineer roles in Pune (onsite/hybrid).
- Track them in a simple table: company, role, date, link, status, next step.
