# Day 06 — Zero-trust networking · Defense in depth

> [← Day 05](day-05.md) · [Day 06 plan](../daily-plan/day-06.md) · [Day 07 →](day-07.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Zero-trust networking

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

## 2. Defense in depth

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
