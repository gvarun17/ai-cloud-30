# Day 04 — Immutable infrastructure · Infrastructure as Code and GitOps

> [← Day 03](day-03.md) · [Day 04 plan](../daily-plan/day-04.md) · [Day 05 →](day-05.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Immutable infrastructure

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d04-1-immutable-infrastructure.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d04-1-immutable-infrastructure.html)

**The problem.** Over months, engineers SSH into servers to patch packages and edit config. Now no two servers are the same. A bug appears on only one server, nobody knows why, and nobody can rebuild it.

**How it works**
1. Every change produces a **new artifact**: a container image or an AMI, built by CI from a commit.
2. The artifact is **versioned and immutable** (`app:git-3f2a1c`, image tag immutability on).
3. A deploy **replaces** instances: new ones start from the new artifact, pass health checks, then the old ones are removed (rolling, blue/green or canary).
4. Nobody changes running servers. SSH is off or only for read-only debugging (use SSM Session Manager with logging).
5. Rollback = deploy the previous artifact.

**Worked example.** A security patch for OpenSSL.
- Mutable: run `apt upgrade` on 40 servers with a script; 3 fail half-way; you now have 3 kinds of servers.
- Immutable: change the base image, CI builds `app:git-9d1e`, scans it, and the rolling deploy replaces all 40 tasks in 15 minutes. Every server is the same, and the old image is ready for rollback.

**On AWS / Azure**
- Containers: ECR (immutable tags) → ECS/EKS rolling or blue/green deploys.
- VMs: EC2 Image Builder or Packer → new launch template version → ASG instance refresh.
- Azure: ACR → AKS/Container Apps; Azure Image Builder → VM Scale Set upgrade.

**Trade-offs and common mistakes**
- Needs a fast, reliable pipeline: a 40-minute build makes hotfixes painful.
- State must be outside the instances (stateless services, external DBs).
- Mistake: using the `latest` tag — you cannot tell what is running, and rollback is unclear.
- Mistake: config baked into images per environment. Use one image + environment config at runtime.

**Interview Q&A**
- *Q: How do you patch 500 servers?* A: I do not patch them. I update the base image, rebuild, and roll out with an instance refresh or a rolling deploy, with health checks and an automatic rollback.
- *Q: What do you do when you must debug a live box?* A: Read-only access through SSM with session logging, take what I need, then fix it in code and redeploy. If I changed anything, I replace the instance.

## 2. Infrastructure as Code and GitOps

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d04-2-infrastructure-as-code-and-gitops.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d04-2-infrastructure-as-code-and-gitops.html)

**The problem.** Infrastructure was built by clicking in the console. Nobody knows exactly what exists, a second environment cannot be made the same, and a bad change cannot be reviewed or reverted.

**How it works**
1. **IaC:** you describe resources in code (Terraform, Bicep, CloudFormation, Pulumi). The tool compares the code with the real state and makes a plan.
2. **Workflow:** branch → pull request → CI runs `fmt`, `validate`, a security scan (Checkov) and `plan` → a reviewer reads the plan → merge → `apply`.
3. **State** records which real resources match which code (Day 4 interview notes).
4. **GitOps** adds: git is the single source of truth for what should run. An agent in the cluster (**Argo CD** or **Flux**) **pulls** the desired manifests and keeps the cluster in sync, all the time.
5. **Drift** (someone changes prod by hand) is shown as "OutOfSync" and can be reverted automatically.

**Worked example.** You need a new SQS queue for a service.
- Console: 2 minutes, no review, not in dev or staging, forgotten in 6 months.
- IaC + GitOps: a 6-line PR; the plan shows `+1 aws_sqs_queue`; it merges; the same code creates the queue in dev, staging and prod; the app's Helm values reference it; Argo CD syncs the deployment. The git history shows who, what, when and why.

**On AWS / Azure**
- Terraform (any cloud), CloudFormation/CDK (AWS), Bicep/ARM (Azure).
- GitOps: Argo CD or Flux on EKS/AKS; AKS has a Flux extension.
- Use OIDC from CI to the cloud (no stored keys).

**Trade-offs and common mistakes**
- More process for tiny changes, but far fewer outages.
- Push-based CI deploys need cluster credentials in CI; pull-based GitOps keeps them inside the cluster.
- Mistake: one huge Terraform state for everything → slow plans and a big blast radius. Split by environment and layer (network, data, app).
- Mistake: secrets in git. Use External Secrets / Secrets Manager / Key Vault references.

**Interview Q&A**
- *Q: Push (CI deploys) vs pull (GitOps)?* A: Pull keeps credentials in the cluster, fixes drift continuously, and makes git the audit log. Push is simpler for non-Kubernetes targets. I often use CI for infra (Terraform) and GitOps for apps.
- *Q: How do you stop a bad Terraform change?* A: Plan in PRs, policy as code (OPA/Sentinel/Checkov), required reviews, `prevent_destroy` on critical resources, and small state files.
