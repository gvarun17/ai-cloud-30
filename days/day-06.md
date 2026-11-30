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

<!-- deep:interview:start -->
### Deep dive: designing a secure pipeline from commit to production

Here is the pipeline you should be able to describe, with the reason for each stage.

**On every pull request:** unit tests and linting (fast feedback), **SAST** (CodeQL/Semgrep: insecure code patterns), **dependency scanning** (known CVEs in libraries), **secret scanning** (gitleaks: a key committed by mistake), **IaC scanning** (Checkov/tfsec: an open security group, an unencrypted bucket), and `terraform plan` posted as a comment. A reviewer approves; branch protection blocks merges that fail checks.

**On merge to main:** build the image **once**, tag it with the commit SHA, scan it (Trivy/Inspector), generate an **SBOM**, **sign** it (cosign/Notation), push to ECR with immutable tags. Authenticate to AWS with **OIDC**: GitHub issues a short-lived token; STS exchanges it for temporary credentials of a role whose trust policy allows only this repo and branch. No stored keys.

**Deploy:** dev automatically → staging automatically with integration tests → prod with a manual approval (GitHub environment protection) or automated checks. In production use **progressive delivery**: canary 5% → watch error rate and latency against the SLO for 10 minutes → 50% → 100%, with **automatic rollback** on alarm (CodeDeploy, Argo Rollouts). Admission control in the cluster can require signed images from your registry only.

**Secrets:** the app reads them at runtime from Secrets Manager/SSM through its task role — never baked into images or stored in plain environment files in git.

**Worked incident: a leaked key.** Within 15 minutes: deactivate the key (do not delete yet — keep it for investigation), check CloudTrail for what it did (look for new users, keys, instances in unusual regions), remove anything created, rotate any secrets it could read, then remove the key from git history and **replace the pattern**: move that workload to OIDC/roles so that there is no key to leak.

**Shared responsibility in one line:** AWS secures the infrastructure of the cloud; you secure your identities, data, configuration and code in it — and the line moves toward AWS as you use more managed services.
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: responsible AI and governance as the exam frames them

Domains 4 and 5 are 28% of the exam together. The questions are practical: a risk is described, and you choose the AWS tool or practice that addresses it.

**Bias and fairness.** Bias usually comes from the **data**: a hiring model trained on past hires repeats past patterns; a voice model trained mostly on one accent works worse for others. Detect it **before training** (data imbalance) and **after training** (different error rates across groups) with **SageMaker Clarify**. Fix it with more representative data, re-sampling, and monitoring in production (**Model Monitor** with Clarify bias drift).

**Explainability and transparency.** Regulated decisions (loans, insurance) need explanations. Clarify gives feature importance (SHAP) per prediction. Simpler models (linear, trees) are easier to explain than deep networks — a real trade-off with accuracy. Document intended use, limits and evaluation results in **SageMaker Model Cards**; AWS publishes **AI Service Cards** for its own services.

**Human oversight.** **Amazon A2I** sends low-confidence predictions (for example a Textract field with confidence < 80%) to human reviewers, and records their decisions.

**Safety for GenAI.** **Guardrails for Amazon Bedrock**: content filters (hate, violence, sexual, misconduct, prompt attacks), denied topics, word filters, PII masking/blocking, and **contextual grounding** checks to catch answers not supported by the source.

**Security and privacy.** Encrypt data with **KMS**, keep traffic private with **VPC endpoints (PrivateLink)**, use least-privilege **IAM**, find PII in training data with **Macie**, and know that Bedrock does not use your prompts to train the base models. Watch for threats: prompt injection, data poisoning, model inversion/extraction.

**Governance and compliance.** **CloudTrail** (who called which API), **AWS Config** (configuration history and rules), **Audit Manager** (collect evidence for audits), **Artifact** (AWS's compliance reports), **Trusted Advisor** and **Inspector**. Data governance means knowing data **lineage** (where training data came from), retention, residency and access logging.

**Worked example.** "A bank's model rejects more applicants from one region; regulators ask why." → Clarify to measure bias and explain features, Model Cards to document, A2I for human review of borderline cases, CloudTrail/Config/Audit Manager for evidence.
<!-- deep:cert:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Zero-trust networking

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d06-1-zero-trust-networking.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d06-1-zero-trust-networking.html)

**The problem.** The old model trusts anything inside the network ("castle and moat"). One compromised laptop or pod can then reach every database. Zero trust says: the network location gives no trust; every request must prove who it is and be allowed.

**How it works**
1. **Strong identity for everything:** users (SSO + MFA), devices (managed and healthy), and workloads (an IAM role, a SPIFFE ID, a managed identity).
2. **Authenticate every call:** mTLS between services, or signed tokens (OIDC/JWT, AWS SigV4).
3. **Authorize every call** with least privilege: "the orders service may call `GET /payments/{id}`" — not "anything in the VPC may call anything".
4. **Short-lived credentials:** minutes to hours, issued automatically (STS, a service mesh CA, workload identity).
5. **Continuous checks and logs:** decisions are logged; access can change if risk changes.

**Worked example.** An attacker gets a shell in a reporting pod.
- Flat network: the pod can reach the payments DB on 5432 with a shared password from an env file → data breach.
- Zero trust: NetworkPolicies allow the reporting pod to reach only the reporting API; the DB accepts only IAM-authenticated connections from the payments role; the mesh requires mTLS identities. The attacker can do only what the reporting service could do — and the denied attempts raise alerts.

**On AWS / Azure**
- IAM roles everywhere (IRSA/Pod Identity, ECS task roles), STS, IAM database auth, Verified Access (for users), VPC Lattice (service-to-service auth), PrivateLink.
- Azure: Entra ID, managed identities, Conditional Access, Private Endpoints.
- Kubernetes: NetworkPolicies, Istio/Linkerd mTLS with authorization policies.

**Trade-offs and common mistakes**
- More moving parts: a CA, identity issuance, policy management. Roll it out step by step.
- Mistake: mTLS on, but everything allowed to call everything — authentication without authorization.
- Mistake: long-lived static keys in config files.

**Interview Q&A**
- *Q: What does zero trust mean in practice for microservices?* A: Each service has its own identity, all calls use mTLS or signed tokens, policies allow only the needed calls, credentials are short-lived, and every decision is logged.
- *Q: We have a VPN. Isn't that enough?* A: A VPN only proves that you are on the network. After that, everything is reachable. Zero trust checks each request, so a stolen laptop or a compromised pod has a small blast radius.

### 4.2 Defense in depth

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d06-2-defense-in-depth.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d06-2-defense-in-depth.html)

**The problem.** Every security control fails sometimes: a WAF rule is missed, a security group is too open, a key leaks. If one control is all that protects your data, one mistake becomes a breach.

**How it works**
Place independent layers, so that an attacker must beat several of them:
1. **Edge:** WAF (SQL injection, XSS, bot rules), DDoS protection (Shield), rate limits.
2. **Network:** private subnets, security groups that allow only the needed ports from the needed sources, NACLs for broad blocks, VPC endpoints instead of internet paths.
3. **Identity:** least-privilege IAM, MFA, short-lived credentials, SCPs as account guardrails.
4. **Workload:** patched images, non-root containers, read-only filesystems, Pod Security Standards, image scanning and signing.
5. **Data:** encryption at rest (KMS) and in transit (TLS), Macie for sensitive data, backups with locks.
6. **Detection and response:** CloudTrail, GuardDuty, Security Hub, alerts and runbooks.

**Worked example.** An access key for a CI user leaks on GitHub.
- Layer 3: the key's policy only allows `ecr:PutImage` on one repo, and an SCP denies `iam:*` and use of unapproved regions.
- Layer 6: GuardDuty flags API calls from an unusual IP; an EventBridge rule disables the key automatically.
- Layer 5: even if it reached S3, the data is encrypted with a KMS key that the CI role cannot use.
- Result: an incident, not a breach. (And the real fix: CI should use OIDC with no keys.)

**On AWS / Azure**
- AWS WAF, Shield, Security Groups, NACLs, Network Firewall, IAM, SCPs, KMS, Macie, GuardDuty, Inspector, Security Hub, Config.
- Azure: Front Door WAF, NSGs, Azure Firewall, Entra ID, Key Vault, Defender for Cloud, Policy.

**Trade-offs and common mistakes**
- Each layer adds cost and operations work; choose layers by risk.
- Mistake: layers that are not independent (one admin role can turn them all off). Separate duties and use SCPs.
- Mistake: no detection layer — you cannot respond to what you do not see.

**Interview Q&A**
- *Q: How would you secure a public web app on AWS?* A: Walk the layers: CloudFront + WAF + Shield; ALB in public subnets, app and DB in private subnets with tight security groups; IAM roles with least privilege; patched, scanned images; KMS encryption and TLS; CloudTrail, GuardDuty and Security Hub with alerting.
- *Q: What is the most important layer?* A: Identity. Most cloud breaches come from leaked or over-privileged credentials.

---

## 5. DSA — Stacks

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d06-stacks.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d06-stacks.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **stack** is last-in, first-out (LIFO): push on top, pop from the top, both O(1). Use it when the **most recent unfinished thing** must be handled first: matching brackets, undo, nested structures, evaluating expressions. You can store extra data with each entry (for example the minimum so far) to answer queries in O(1).

**Spot it when**
- Matching pairs / nesting: `([]{})`, HTML tags, function calls.
- "Evaluate an expression", "simplify a path", "decode a string".
- "Get min/max in O(1) while pushing and popping".

**Walkthrough (Valid Parentheses, s = "([]{})").** `(` push → [(]. `[` push → [(, []. `]` matches top `[` → pop → [(]. `{` push → [(, {]. `}` matches `{` → pop → [(]. `)` matches `(` → pop → []. Empty at the end → valid. A mismatch or a pop from an empty stack → invalid.

**Template**
```python
stack = []
for token in items:
    if OPENS(token):
        stack.append(token)
    else:
        if not stack or not MATCHES(stack[-1], token):
            return False
        stack.pop()
return not stack
```

**Complexity.** O(n) time, O(n) space in the worst case.

**Common mistakes**
- Forgetting the final `not stack` check ("((" is invalid).
- Popping from an empty stack (check first).
- In RPN: the operand order for `-` and `/` (pop b, then a, compute a − b); `int(a / b)` for truncation toward zero in Python.

**Practice**

**1. [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/)** — *Hint:* map each closing bracket to its opening one.
<details><summary>Solution</summary>

```python
def isValid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for ch in s:
        if ch in pairs:
            if not st or st[-1] != pairs[ch]:
                return False
            st.pop()
        else:
            st.append(ch)
    return not st
```
O(n) time, O(n) space.
</details>

**2. [Min Stack](https://leetcode.com/problems/min-stack/)** — *Hint:* push pairs `(value, min_so_far)`.
<details><summary>Solution</summary>

```python
class MinStack:
    def __init__(self):
        self.st = []
    def push(self, val):
        m = min(val, self.st[-1][1]) if self.st else val
        self.st.append((val, m))
    def pop(self):
        self.st.pop()
    def top(self):
        return self.st[-1][0]
    def getMin(self):
        return self.st[-1][1]
```
All operations O(1).
</details>

**3. [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/)** — *Hint:* push numbers; on an operator, pop two, compute, push the result.
<details><summary>Solution</summary>

```python
def evalRPN(tokens):
    st = []
    for t in tokens:
        if t in "+-*/":
            b, a = st.pop(), st.pop()
            if t == "+": st.append(a + b)
            elif t == "-": st.append(a - b)
            elif t == "*": st.append(a * b)
            else: st.append(int(a / b))
        else:
            st.append(int(t))
    return st[0]
```
O(n) time, O(n) space.
</details>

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
