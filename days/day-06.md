# Day 06 — Sat 5 Dec — CI/CD and security · AIF-C01 Domains 4–5 · P1 CloudWatch

> Week 1: Cloud core + platform · AIF-C01 exam in 5 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIF-C01 Domains 4 and 5 |
| 09:30–12:30 | Interview prep: CI/CD and cloud security |
| 13:30–16:00 | Project: P1 CloudWatch dashboard and alarms |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — CI/CD and cloud security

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

---

## 2. Certification — AIF-C01 Domains 4 and 5 (14% each)

### Domain 4: Guidelines for Responsible AI

**Features of responsible AI**
- **Fairness / bias:** the model must not treat groups unfairly.
- **Inclusivity** and **diversity** of training data.
- **Robustness:** works with noisy or unusual inputs.
- **Safety:** avoids harmful output.
- **Veracity:** truthful output.
- **Transparency and explainability:** people can understand how the model works and why it gave an output.
- **Privacy and security**, **governance**, **controllability**.

**Sources of bias**
- Sampling bias (data does not represent the population), measurement bias, labeling bias, historical bias, and feedback loops.
- Effects: unfair decisions, legal risk, loss of trust.

**AWS tools for responsible AI**
- **SageMaker Clarify:** bias detection before and after training, and explainability (SHAP feature importance).
- **SageMaker Model Monitor:** drift and quality in production.
- **Amazon Augmented AI (A2I):** human review of low-confidence predictions.
- **Guardrails for Amazon Bedrock:** content filters, denied topics, word filters, PII redaction, contextual grounding checks.
- **SageMaker Model Cards:** document intended use, risks and evaluation.
- **AWS AI Service Cards:** AWS documentation on its own AI services.

**Trade-offs**
- Interpretable models (linear regression, decision trees) vs high-performance but opaque models (deep learning). Choose based on the need to explain decisions.
- Environmental impact: larger models use more energy.
- Legal risks: IP infringement, biased output, loss of customer trust, hallucinations used as facts.

### Domain 5: Security, Compliance, and Governance for AI Solutions

**Securing AI systems**
- IAM roles and least privilege for every service that calls a model.
- Encryption at rest (KMS) and in transit (TLS).
- **PrivateLink / VPC endpoints** for Bedrock and SageMaker, so traffic stays off the public internet.
- **Macie** to find PII in S3 training data.
- Data lineage and source citation; secure data engineering (data quality, access control, logging).
- Bedrock does not use your prompts and outputs to train its base models, and it does not share them with model providers.
- Threats to know: prompt injection, data poisoning, model inversion, training data extraction.

**Compliance and governance**
- **AWS Artifact:** download AWS compliance reports (SOC, ISO, PCI) and agreements.
- **AWS Audit Manager:** collect evidence for audits.
- **AWS Config:** track resource configuration and rules.
- **CloudTrail:** log every API call, including Bedrock and SageMaker calls.
- **Amazon Inspector:** vulnerability scanning.
- **AWS Trusted Advisor:** best-practice checks.
- Data governance: data residency, retention, lifecycle, logging, monitoring.
- Standards to know by name: ISO 42001 (AI management system), the EU AI Act, NIST AI RMF.

### Self-check

1. Which tool detects bias in a training dataset before you train?
2. Which service sends low-confidence predictions to human reviewers?
3. How do you stop a Bedrock app from answering questions about competitors?
4. Where do you download AWS's SOC 2 report?
5. Your training data in S3 may contain credit card numbers. Which service finds them?
6. How do you keep Bedrock calls off the public internet?

<details><summary>Answers</summary>

1. SageMaker Clarify. 2. Amazon A2I. 3. Guardrails for Amazon Bedrock (denied topics). 4. AWS Artifact. 5. Amazon Macie. 6. A VPC interface endpoint (PrivateLink) for Bedrock.
</details>

---

## 3. Project — P1 CloudWatch dashboard and alarms

### Lab steps

1. In Terraform (`infra/modules/observability`):
   - `aws_sns_topic` + an email subscription for alerts.
   - `aws_cloudwatch_metric_alarm` on the ALB:
     - `HTTPCode_Target_5XX_Count` > 5 in 5 minutes.
     - `TargetResponseTime` p95 > 1 second for 3 periods.
     - `UnHealthyHostCount` > 0 for 2 periods.
   - An alarm on the ECS service: `CPUUtilization` > 80% for 10 minutes.
   - `aws_cloudwatch_dashboard` with: request count, p50/p95/p99 latency, 5XX count, ECS CPU and memory, RDS CPU and connections.
2. Apply. Make a 5XX on purpose (add a `/boom` route that raises an error), call it 10 times, and check that the alarm fires and the email arrives.
3. Remove `/boom` after the test.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Zero-trust networking

- **What:** No request is trusted because of where it comes from. Every call is authenticated and authorized (mTLS, IAM, short-lived tokens).
- **When / trade-off:** Limits the blast radius of a breach. It adds identity infrastructure and some latency.
- **Say it in an interview:** "Network location is not identity; every service call carries a verifiable identity."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d06-1-zero-trust-networking.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d06-1-zero-trust-networking.html)

### 4.2 Defense in depth

- **What:** Several independent layers of security: edge (WAF), network (SGs, NACLs), identity (IAM), workload (pod security), data (encryption), and detection (GuardDuty).
- **When / trade-off:** One failed control does not mean a breach. More layers mean more to operate.
- **Say it in an interview:** "I assume each layer will fail sometime, so no single control protects the data."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d06-2-defense-in-depth.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d06-2-defense-in-depth.html)

---

## 5. DSA — Stacks

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d06-stacks.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d06-stacks.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Use a stack for matching pairs and for "most recent" items.
- Keep extra data per stack entry (for example the current minimum).
- Evaluate expressions by pushing operands and popping on operators.

**Practice**

| Problem | Level |
| --- | --- |
| [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) | Easy |
| [Min Stack](https://leetcode.com/problems/min-stack/) | Medium |
| [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Zero-trust networking; Defense in depth (explain each aloud in 1 minute)
- [ ] DSA (Stacks): Valid Parentheses, Min Stack, Evaluate Reverse Polish Notation
<!-- extras-tasks:end -->
- [ ] Study the pipeline stages, deployment strategies and DB migration pattern
- [ ] Study secrets management, OIDC and the shared responsibility model
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: add a gitleaks job to the P1 CI workflow
- [ ] AIF-C01 Domain 4: responsible AI features, sources of bias, Clarify, A2I, Guardrails
- [ ] AIF-C01 Domain 5: securing AI, Artifact, Audit Manager, Config, CloudTrail, Macie
- [ ] Answer the 6 self-check questions
- [ ] P1: SNS topic, alarms and dashboard in Terraform
- [ ] P1: fire a test alarm and receive the email

## Resources

- AIF-C01 Domain 4: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01-domain4.html
- AIF-C01 Domain 5: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01-domain5.html
- Guardrails for Amazon Bedrock: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html
