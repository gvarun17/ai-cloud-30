# Day 04 — Thu 3 Dec — Terraform and Docker · AIF-C01 sprint Day 3 (Exam A) · P1 on ECS Fargate

> Week 1: Cloud core + platform · AIF-C01 exam in 7 days · Milestone: P1 skeleton live

## Time blocks
| Time | Block |
| --- | --- |
| 06:30–09:00 | Certification: Practice Exam A (90 min) + score by domain |
| 09:30–12:30 | Interview prep: Terraform and Docker |
| 13:30–16:00 | Project: P1 on ECS Fargate behind an ALB |
| 16:30–17:30 | DSA practice + questions aloud |
| 19:30–22:30 | Certification: review every explanation + drills on the 2 lowest domains |

---

## Today's topics

| Track | Topic | Notes |
| --- | --- | --- |
| Interview prep | Terraform and Docker | [open](../Interview-prep/day-04.md) |
| Certification (AIF-C01) | Sprint Day 3: Practice Exam A + drills | [open](../Certifications/AIF-C01/day-3.md) |
| System design and architecture | Immutable infrastructure · Infrastructure as Code and GitOps | [open](../system-design-architecture/day-04.md) |
| DSA | Two pointers | [open](../DSA/day-04.md) |
| Project | P1 on ECS Fargate behind an ALB | [open](../Projects/P1-rag-platform-aws/labs/day-04.md) |

**Interactive 3D views:** [Immutable infrastructure](https://gvarun17.github.io/ai-cloud-30/viz/design/d04-1-immutable-infrastructure.html) · [Infrastructure as Code and GitOps](https://gvarun17.github.io/ai-cloud-30/viz/design/d04-2-infrastructure-as-code-and-gitops.html) · [DSA](https://gvarun17.github.io/ai-cloud-30/viz/dsa/d04-two-pointers.html)

## Tasks
- [ ] Design concepts: Immutable infrastructure; Infrastructure as Code and GitOps (explain each aloud in 1 minute)
- [ ] DSA (Two pointers): Two Sum II - Input Array Is Sorted, 3Sum, Container With Most Water
- [ ] Study Terraform state, locking, drift, import, moved, for_each vs count
- [ ] Study Docker layers, multi-stage builds and image hardening
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: make drift in the console and fix it with Terraform
- [ ] AIF-C01 Practice Exam A (65 questions, 90 minutes), timed
- [ ] AIF-C01: score Exam A by domain and read every explanation
- [ ] AIF-C01: drill sets for the 2 lowest domains; log misses in `weak-answers.md`
- [ ] P1: ECS cluster, task definition, service and ALB in Terraform
- [ ] P1: push the image to ECR and get 200 from /healthz through the ALB
- [ ] P1: lock RDS access to the task security group

## Resources
- AIF-C01 Domain 3 tasks: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01-domain3.html
- Bedrock Knowledge Bases: https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html
- Terraform S3 backend: https://developer.hashicorp.com/terraform/language/backend/s3
