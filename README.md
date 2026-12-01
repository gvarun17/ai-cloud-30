# 30-Day Cloud + AI Interview Prep

A 30-day plan to become interview-ready for Cloud, Platform and AI engineering roles.
It has 3 tracks that run every day:

| Track | Goal |
| --- | --- |
| **Interview prep** | Cloud core, platform/DevOps, LLMs, RAG, agents, system design, behavioral |
| **Certifications** | AIF-C01 (AWS AI Practitioner), AI-300 (Microsoft MLOps Engineer Associate), AIP-C01 (AWS GenAI Developer – Professional) |
| **Projects** | 3 deployed projects for your portfolio |

Start: **Mon 30 Nov 2026**. End: **Tue 29 Dec 2026**.

## Exam dates

| Exam | Date | Day | Book via |
| --- | --- | --- | --- |
| AWS Certified AI Practitioner (AIF-C01) | Thu 10 Dec | 11 | AWS Certification → Pearson VUE |
| Microsoft AI-300: Operationalizing ML and GenAI Solutions | Thu 17 Dec | 18 | Microsoft Learn → Pearson VUE |
| AWS Certified Generative AI Developer – Professional (AIP-C01) | Tue 29 Dec | 30 | AWS Certification → Pearson VUE |

## Projects

| Project | What it shows | Live by |
| --- | --- | --- |
| [P1 — Production RAG platform on AWS](notes/Projects/P1-rag-platform-aws) | Terraform, ECS Fargate, Bedrock, pgvector, evals in CI, guardrails | Day 14 |
| [P3 — MLOps pipeline on Azure ML](notes/Projects/P3-azure-mlops) | Bicep, Azure ML, MLflow, managed endpoints, blue/green, drift monitoring | Day 18 |
| [P2 — SRE Copilot on EKS](notes/Projects/P2-sre-copilot) | LangGraph agent, MCP tools, Kubernetes + CloudWatch, evals, tracing | Day 24 |

## Repository layout

```
notes/
  daily-plan/                   day-01.md … day-30.md — time blocks, links to the day's topics, task checklist
  Interview-prep/               day-01.md … day-30.md
  Certifications/
    AIF-C01/                    day-1.md … day-4.md  (4-day sprint + README with exam facts)
    AI-300/                     day-12.md … day-18.md
    AIP-C01/                    day-19.md … day-30.md
  system-design-architecture/   day-01.md … day-30.md — 2 concepts a day
  DSA/                          day-01.md … day-30.md
  Projects/
    P1-rag-platform-aws/        README, infra/ code, labs/day-XX.md
    P2-sre-copilot/             README, labs/
    P3-azure-mlops/             README, labs/
    portfolio/labs/             days 25–30 (READMEs, profile, resume)
  weak-answers.md
viz/                            interactive 3D pages (system design + DSA)
scripts/                        issue creation/update, 3D page generator
```

## How to use this repo

1. Open today's file in [`notes/daily-plan/`](notes/daily-plan). It lists the time blocks and links to each topic file for the day.
2. Study each topic file. Every folder has a README index, and every file links to the previous/next day.
3. Tick the tasks in the day's GitHub issue (the same checklist as the daily-plan file). Close the issue when the day is done.
4. Write each question that you could not answer in [`notes/weak-answers.md`](notes/weak-answers.md).

## Daily time blocks (normal day)

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification study |
| 09:30–12:30 | Interview prep |
| 13:30–16:00 | Project |
| 16:30–17:30 | DSA practice + interview questions aloud |
| 20:00–20:30 | 2 system design concepts + review wrong answers |

Practice-exam days, the day before an exam, exam days and Sundays use different blocks. Each day file shows its blocks.

## Weeks

| Week | Dates | Interview prep | Certification | Project |
| --- | --- | --- | --- | --- |
| 1 | 30 Nov – 6 Dec | Cloud core + platform | AIF-C01 | P1 infra, app, CI/CD |
| 2 | 7 – 13 Dec | LLMs + RAG | AIF-C01 exam (Day 11), AI-300 | P1 RAG, evals, guardrails |
| 3 | 14 – 20 Dec | Agents, evals, LLMOps | AI-300 exam (Day 18), AIP-C01 | P1 publish, P3, P2 start |
| 4 | 21 – 29 Dec | System design + mock interviews | AIP-C01 exam (Day 30) | P2, portfolio, resume |

## Day index

| Day | Date | Interview prep | Certification | Project |
| --- | --- | --- | --- | --- |
| [01](notes/daily-plan/day-01.md) | Mon 30 Nov | IAM and VPC | Book exams; AI and ML basics | P1: budget alarm, state, VPC |
| [02](notes/daily-plan/day-02.md) | Tue 1 Dec | Compute, storage, databases | AIF-C01 sprint Day 1: Domains 1–2 | P1: ECR, RDS + pgvector |
| [03](notes/daily-plan/day-03.md) | Wed 2 Dec | Networking and Linux | AIF-C01 sprint Day 2: Domains 3–5 | P1: FastAPI + Dockerfile |
| [04](notes/daily-plan/day-04.md) | Thu 3 Dec | Terraform and Docker | AIF-C01 sprint Day 3: Practice Exam A | P1: ECS Fargate + ALB |
| [05](notes/daily-plan/day-05.md) | Fri 4 Dec | Kubernetes | AIF-C01 sprint Day 4: Practice Exam B | P1: CI/CD with OIDC |
| [06](notes/daily-plan/day-06.md) | Sat 5 Dec | CI/CD and security | AIF-C01 review: official practice set | P1: CloudWatch |
| [07](notes/daily-plan/day-07.md) | Sun 6 Dec | Observability, FinOps, mock 1 | AIF-C01 review: Exam A retake | P1: README v0 |
| [08](notes/daily-plan/day-08.md) | Mon 7 Dec | How LLMs work | AIF-C01 review: official practice exam | P1: Bedrock + cost logging |
| [09](notes/daily-plan/day-09.md) | Tue 8 Dec | Prompting and structured output | AIF-C01 review: drills | P1: ingestion job |
| [10](notes/daily-plan/day-10.md) | Wed 9 Dec | Embeddings and vector DBs | AIF-C01 final review | P1: /ask RAG endpoint |
| [11](notes/daily-plan/day-11.md) | Thu 10 Dec | RAG pipeline | **AIF-C01 exam** | P1: hybrid search + rerank |
| [12](notes/daily-plan/day-12.md) | Fri 11 Dec | Advanced RAG | AI-300: Azure + MLOps infra | P1: evals in CI |
| [13](notes/daily-plan/day-13.md) | Sat 12 Dec | AWS AI services | AI-300: infra + ML lifecycle | P1: guardrails |
| [14](notes/daily-plan/day-14.md) | Sun 13 Dec | Review + mock 2 | AI-300: endpoints, monitoring; practice 1 | P1: demo + post |
| [15](notes/daily-plan/day-15.md) | Mon 14 Dec | Agent basics | AI-300: GenAIOps infra | P3: Bicep + OIDC |
| [16](notes/daily-plan/day-16.md) | Tue 15 Dec | LangGraph, MCP, multi-agent | AI-300: GenAI QA + optimization; practice 2 | P3: training pipeline |
| [17](notes/daily-plan/day-17.md) | Wed 16 Dec | Evaluation | AI-300: practice 3 + final review | P3: endpoint + drift |
| [18](notes/daily-plan/day-18.md) | Thu 17 Dec | Safety and guardrails | **AI-300 exam** | P3: README + demo |
| [19](notes/daily-plan/day-19.md) | Fri 18 Dec | LLMOps and serving | AIP-C01 D1: FM integration | P2: design + skeleton |
| [20](notes/daily-plan/day-20.md) | Sat 19 Dec | Deploy end to end | AIP-C01 D1: data management | P2: tools |
| [21](notes/daily-plan/day-21.md) | Sun 20 Dec | Review, mock 3, apply | AIP-C01 D2: implementation | P2: MCP server |
| [22](notes/daily-plan/day-22.md) | Mon 21 Dec | System design fundamentals | AIP-C01 D2: scenarios | P2: EKS + Helm |
| [23](notes/daily-plan/day-23.md) | Tue 22 Dec | Cloud system design | AIP-C01 D3: safety and security | P2: evals + traces |
| [24](notes/daily-plan/day-24.md) | Wed 23 Dec | Platform system design | AIP-C01 D4–D5: efficiency, testing | P2: README + demo |
| [25](notes/daily-plan/day-25.md) | Thu 24 Dec | AI system design 1 | AIP-C01 practice exam 1 | Polish READMEs |
| [26](notes/daily-plan/day-26.md) | Fri 25 Dec | AI system design 2 | AIP-C01 weak domains | GitHub profile |
| [27](notes/daily-plan/day-27.md) | Sat 26 Dec | Troubleshooting scenarios | AIP-C01 practice exam 2 | Resume bullets |
| [28](notes/daily-plan/day-28.md) | Sun 27 Dec | Behavioral round | AIP-C01 weak domains | Tear down unused AWS |
| [29](notes/daily-plan/day-29.md) | Mon 28 Dec | Full mock interviews | AIP-C01 final review | LinkedIn certs |
| [30](notes/daily-plan/day-30.md) | Tue 29 Dec | Final polish, apply | **AIP-C01 exam** | Summary post |

## Cost rules

- Set the AWS budget alarm on Day 1 (P1 bootstrap does this).
- Use an Azure free account for P3. Set compute clusters to min nodes 0.
- Run `terraform destroy` or stop compute on days you do not use it.
