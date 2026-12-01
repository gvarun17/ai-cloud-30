# Day 14 — review and mock 2

> [← Day 13](day-13.md) · [Day 14 plan](../daily-plan/day-14.md) · [Day 15 →](day-15.md) · [Interview prep index](README.md)

### Steps

1. Read the `weak-answers.md` rows from Days 8–13 aloud.
2. Explain RAG from scratch in 5 minutes with no notes. Record it.
3. Mock 2: answer each question in 2–3 minutes, recorded.

### Deep dive: how to tell your project story so that it sticks

Mock 2 includes "Walk me through your P1 project". This is the question you can prepare best, and it often decides the interview.

**A 3-minute structure**
1. **Problem (20 s):** "Engineers waste time searching runbooks during incidents. I built a RAG assistant that answers with citations."
2. **Architecture (60 s):** "Terraform for the VPC, ECS Fargate behind an ALB, Aurora/RDS Postgres with pgvector, Bedrock for embeddings and generation, an ingestion job from S3. CI/CD in GitHub Actions with OIDC, Trivy scans, and evals as a gate."
3. **Key decisions (40 s):** "pgvector instead of OpenSearch: we already ran Postgres and needed SQL filters at a small scale; I wrote an ADR with a revisit point at 5M vectors. Hybrid search because error codes were missed by vectors alone."
4. **Results (30 s):** "hit rate@5 went from 0.62 to 0.90; faithfulness 0.93; p95 latency 2.1 s; about $X per 1,000 questions."
5. **What I'd do next (20 s):** "Multi-tenant access control, streaming responses, prompt caching to cut input cost."

**Prepare for the follow-ups.** "What broke?" (have a real bug story: the ingestion job duplicated chunks until I made it idempotent with upserts). "How would it scale to 100×?" (vector store sizing, read replicas or OpenSearch, caching, Bedrock quotas and cross-region inference). "How do you know it is correct?" (golden set, CI gate, guardrail tests). "What does it cost?" (a real number and the biggest driver).

**Delivery tips.** Lead with the outcome, use numbers, say "I" for your work, keep diagrams simple (5 boxes), and stop after 3 minutes — let the interviewer pick what to dig into.

### Mock 2 (60 minutes)

1. How does an LLM generate text?
2. Why do LLMs hallucinate? Three fixes.
3. TTFT vs tokens per second.
4. Estimate the monthly token cost for a given traffic pattern.
5. How do you get valid JSON from a model?
6. Explain tool calling.
7. Defend against prompt injection in a RAG app.
8. What is an embedding? Cosine similarity?
9. HNSW vs IVF.
10. pgvector vs OpenSearch vs a dedicated vector DB.
11. Explain RAG from scratch.
12. How do you choose chunk size and overlap?
13. Hybrid search and reranking: why?
14. Debug one bad RAG answer.
15. Enforce document permissions in RAG.
16. How do you measure RAG quality?
17. Bedrock vs SageMaker.
18. Build your own RAG vs Bedrock Knowledge Bases.
19. What do Bedrock Guardrails do?
20. Walk me through your P1 project in 3 minutes.
