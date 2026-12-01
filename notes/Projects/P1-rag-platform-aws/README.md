# P1 — rag-platform-aws

A production-style RAG (retrieval-augmented generation) platform on AWS.
Built with Terraform, ECS Fargate, Amazon Bedrock, Postgres + pgvector and GitHub Actions.

> Copy this folder into its own public repo named `rag-platform-aws`.

## Milestones

| Day | Milestone | Day guide |
| --- | --- | --- |
| 1 | Budget alarm, remote state, VPC | [day-01](labs/day-01.md) |
| 2 | ECR + RDS Postgres with pgvector | [day-02](labs/day-02.md) |
| 3 | FastAPI app + multi-stage Dockerfile | [day-03](labs/day-03.md) |
| 4 | App on ECS Fargate behind an ALB | [day-04](labs/day-04.md) |
| 5 | CI/CD with GitHub OIDC, tests and Trivy | [day-05](labs/day-05.md) |
| 6 | CloudWatch dashboard and alarms | [day-06](labs/day-06.md) |
| 7 | README v0 | [day-07](labs/day-07.md) |
| 8 | Bedrock call with token and cost logging | [day-08](labs/day-08.md) |
| 9 | Ingestion job: S3 → chunk → embed → pgvector | [day-09](labs/day-09.md) |
| 10 | /ask RAG endpoint with citations | [day-10](labs/day-10.md) |
| 11 | Hybrid search + reranker | [day-11](labs/day-11.md) |
| 12 | Golden set + evals as a CI gate | [day-12](labs/day-12.md) |
| 13 | Bedrock Guardrails + injection tests (v1 live) | [day-13](labs/day-13.md) |
| 14 | Demo video + LinkedIn post | [day-14](labs/day-14.md) |

## Layout (target)

```
infra/
  bootstrap/        # run once: S3 state bucket + budget alarm (local state)  [Day 1, included]
  modules/vpc/      # VPC, 2 public + 2 private subnets, optional NAT, S3 endpoint  [Day 1, included]
  modules/ecr/      # [Day 2]
  modules/rds/      # [Day 2]
  modules/ecs-service/   # [Day 4]
  modules/github-oidc/   # [Day 5]
  modules/observability/ # [Day 6]
  envs/dev/         # dev environment, remote state in S3  [Day 1, included]
app/                # FastAPI app, llm.py, rag.py, ingest.py  [Days 3, 8–11]
evals/              # golden.jsonl, injection_tests.jsonl, run_evals.py  [Days 12–13]
.github/workflows/  # ci.yml  [Day 5]
```

## Day 1: set up

1. Bootstrap (one time, local state):

   ```bash
   cd infra/bootstrap
   terraform init
   terraform apply \
     -var="state_bucket_name=<your-unique-name>-tf-state" \
     -var="alert_email=<your-email>"
   ```

   Confirm the email that AWS Budgets sends you.

2. Put the bucket name in `infra/envs/dev/main.tf` (`backend "s3"` block).

3. Create the VPC:

   ```bash
   cd ../envs/dev
   terraform fmt -recursive && terraform validate
   terraform init && terraform plan && terraform apply
   ```

## Cost notes

- The NAT gateway is off by default (`enable_nat_gateway = false`). It is billed every hour.
- The S3 gateway endpoint is free and keeps S3 traffic off the NAT gateway.
- Run `terraform destroy` in `envs/dev` on days you do not work on the project (keep the bootstrap stack).
