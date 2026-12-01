# Day 09 — Tue 8 Dec — Prompting and structured output · AIF-C01 practice exam 3 · P1 ingestion job

> Week 2: LLMs + RAG · AIF-C01 exam in 2 days

## Time blocks
| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIF-C01 practice exam 3 + review |
| 10:00–12:30 | Interview prep: prompting and structured output |
| 13:30–16:00 | Project: P1 ingestion job |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## Today's topics

| Track | Topic | Notes |
| --- | --- | --- |
| Interview prep | prompting and structured output | [open](../Interview-prep/day-09.md) |
| Certification (AIF-C01) | AIF-C01 practice exam 3 | [open](../Certifications/AIF-C01/day-09.md) |
| System design and architecture | Idempotency · Retries with exponential backoff and jitter | [open](../system-design-architecture/day-09.md) |
| DSA | Linked lists | [open](../DSA/day-09.md) |
| Project | P1 ingestion job: S3 → chunk → embed → pgvector | [open](../Projects/P1-rag-platform-aws/labs/day-09.md) |

**Interactive 3D views:** [Idempotency](https://gvarun17.github.io/aws-aif-study/viz/design/d09-1-idempotency.html) · [Retries with exponential backoff and jitter](https://gvarun17.github.io/aws-aif-study/viz/design/d09-2-retries-with-exponential-backoff-and-jitter.html) · [DSA](https://gvarun17.github.io/aws-aif-study/viz/dsa/d09-linked-lists.html)

## Tasks
- [ ] Design concepts: Idempotency; Retries with exponential backoff and jitter (explain each aloud in 1 minute)
- [ ] DSA (Linked lists): Reverse Linked List, Merge Two Sorted Lists, Linked List Cycle
- [ ] Study prompt parts, techniques, structured output and tool calling
- [ ] Study prompt-injection defenses
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: 3 prompt styles, count valid JSON outputs
- [ ] AIF-C01 practice exam 3, score ≥ 80%
- [ ] Learn the Domains 4–5 scenario-pattern table
- [ ] P1: docs bucket in Terraform
- [ ] P1: `chunks` table with HNSW and GIN indexes
- [ ] P1: `ingest.py` (chunk, embed, upsert) running as an ECS task
- [ ] P1: ingest 20–30 documents

## Resources
- Bedrock prompt engineering guidelines: https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-engineering-guidelines.html
- Bedrock tool use: https://docs.aws.amazon.com/bedrock/latest/userguide/tool-use.html
- OWASP Top 10 for LLM applications: https://genai.owasp.org/llm-top-10/
