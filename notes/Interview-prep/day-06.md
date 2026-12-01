# Day 06 — CI/CD and cloud security

> [← Day 05](day-05.md) · [Day 06 plan](../daily-plan/day-06.md) · [Day 07 →](day-07.md) · [Interview prep index](README.md)

### What to know

**Pipeline stages (a strong answer names all of them)**
1. Source: trunk-based development, short-lived branches, pull requests with review.
2. Build: reproducible builds, pinned dependencies, a build cache.
3. Test: unit → integration → contract → end-to-end. Fail fast.
4. Security: SAST (CodeQL, Semgrep), dependency scan (Dependabot), secret scan (gitleaks), IaC scan (Checkov), image scan (Trivy), SBOM (Syft).
5. Artifact: an immutable image tagged with the commit SHA. Sign it (cosign).
6. Deploy: dev → staging → prod, with the same artifact. Manual approval or automated checks for prod.
7. Verify: smoke tests, metrics, automatic rollback.

**Deployment strategies**

| Strategy | How | Risk | Rollback |
| --- | --- | --- | --- |
| Rolling | Replace instances in batches | Mixed versions for a short time | Roll forward or back in batches |
| Blue/green | Full new stack, switch traffic at once | Needs double capacity for a short time | Switch back |
| Canary | Small % of traffic first, then more | Lowest blast radius | Send traffic back to stable |
| Feature flags | Deploy dark, turn on per user/group | Flag debt | Turn the flag off |

- On AWS: CodeDeploy blue/green for ECS, ALB weighted target groups, Route 53 weighted records, Argo Rollouts on Kubernetes.
- **Database changes:** expand → migrate → contract. The old and new app versions must both work with the schema during the rollout.

**Secrets management**
- Use Secrets Manager (rotation) or SSM Parameter Store (SecureString). Load secrets at runtime through the task role.
- Never put secrets in images, git, or plain environment files. Scan for them in CI.

**OIDC from CI to the cloud**
- The CI job gets a short-lived OIDC token. AWS STS trades it for temporary credentials. The role trust policy limits which repo and branch can assume it.

**Shared responsibility model**
- AWS: security **of** the cloud (hardware, facilities, hypervisor, managed service internals).
- You: security **in** the cloud (IAM, data, encryption, network rules, OS patching on EC2, app code).
- The split moves with the service: more is AWS's job for Lambda and Bedrock than for EC2.

**Core AWS security services**
- GuardDuty (threat detection), Security Hub (findings and standards), Inspector (vulnerability scans), Macie (sensitive data in S3), Config (resource configuration history and rules), CloudTrail (API audit log), KMS (keys), WAF and Shield (web protection), IAM Access Analyzer.

### Deep dive: designing a secure pipeline from commit to production

Here is the pipeline you should be able to describe, with the reason for each stage.

**On every pull request:** unit tests and linting (fast feedback), **SAST** (CodeQL/Semgrep: insecure code patterns), **dependency scanning** (known CVEs in libraries), **secret scanning** (gitleaks: a key committed by mistake), **IaC scanning** (Checkov/tfsec: an open security group, an unencrypted bucket), and `terraform plan` posted as a comment. A reviewer approves; branch protection blocks merges that fail checks.

**On merge to main:** build the image **once**, tag it with the commit SHA, scan it (Trivy/Inspector), generate an **SBOM**, **sign** it (cosign/Notation), push to ECR with immutable tags. Authenticate to AWS with **OIDC**: GitHub issues a short-lived token; STS exchanges it for temporary credentials of a role whose trust policy allows only this repo and branch. No stored keys.

**Deploy:** dev automatically → staging automatically with integration tests → prod with a manual approval (GitHub environment protection) or automated checks. In production use **progressive delivery**: canary 5% → watch error rate and latency against the SLO for 10 minutes → 50% → 100%, with **automatic rollback** on alarm (CodeDeploy, Argo Rollouts). Admission control in the cluster can require signed images from your registry only.

**Secrets:** the app reads them at runtime from Secrets Manager/SSM through its task role — never baked into images or stored in plain environment files in git.

**Worked incident: a leaked key.** Within 15 minutes: deactivate the key (do not delete yet — keep it for investigation), check CloudTrail for what it did (look for new users, keys, instances in unusual regions), remove anything created, rotate any secrets it could read, then remove the key from git history and **replace the pattern**: move that workload to OIDC/roles so that there is no key to leak.

**Shared responsibility in one line:** AWS secures the infrastructure of the cloud; you secure your identities, data, configuration and code in it — and the line moves toward AWS as you use more managed services.

### Questions to answer aloud

1. Design a CI/CD pipeline for a containerized service. Cover security and rollback.
2. Blue/green vs canary: when do you use each?
3. How do you deploy a DB schema change with zero downtime?
4. A developer pushed an AWS key to a public repo. What do you do in the first 15 minutes?
5. What is AWS responsible for when you use Lambda? What are you responsible for?
6. How does GitHub Actions get AWS access with no stored keys?

### Mini-lab (30 minutes)

Add `gitleaks` to the P1 CI workflow as a job that runs on every pull request:

```yaml
  secrets-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```
