# Day 24 — platform system design

> [← Day 23](day-23.md) · [Day 24 plan](../daily-plan/day-24.md) · [Day 25 →](day-25.md) · [Interview prep index](README.md)

### Practice A: a CI/CD platform for 100 teams (45 minutes)

Cover these points:
- **Golden paths:** templates for new services (repo, pipeline, Dockerfile, Helm chart, IaC) so that teams start the right way.
- **Pipelines as code:** reusable workflows (GitHub Actions reusable workflows / composite actions) owned by the platform team and versioned.
- **Runners:** self-hosted autoscaling runners on Kubernetes (Actions Runner Controller) or Spot instances; isolation per team for security.
- **Artifacts:** one registry with immutable tags, image signing, SBOMs and scans.
- **Deploy:** GitOps (Argo CD / Flux) per environment; progressive delivery (Argo Rollouts); automatic rollback on SLO burn.
- **Security:** OIDC everywhere; no long-lived secrets; policy as code (OPA/Kyverno) as a gate.
- **Developer experience:** a portal (Backstage) with service catalog, ownership and scorecards.
- **Scale and cost:** caching (dependency and Docker layer caches), concurrency limits, cost per team.
- **Metrics:** DORA metrics — deployment frequency, lead time, change failure rate, time to restore.

### Practice B: a multi-tenant Kubernetes platform (45 minutes)

Cover these points:
- **Tenancy model:** namespace per team (soft isolation) vs cluster per team (hard isolation). Most companies use namespaces + strong policy, and separate clusters for prod vs non-prod or for regulated workloads.
- **Isolation:** ResourceQuotas and LimitRanges; NetworkPolicies (default deny); Pod Security Standards (restricted); RBAC per namespace; separate node pools for noisy or sensitive workloads (taints/tolerations).
- **Identity:** Pod Identity/IRSA per service account; no node-wide IAM permissions.
- **Policy:** Kyverno/OPA Gatekeeper — require labels, limits and approved registries; block privileged pods.
- **Platform add-ons:** ingress (AWS LB Controller), cert-manager, external-dns, External Secrets, Karpenter, metrics/logs/traces stack.
- **Cost split:** Kubecost/OpenCost by namespace and label; showback or chargeback.
- **Upgrades:** blue/green clusters or in-place with PDBs; an add-on version matrix.

### Deep dive: platform engineering — what "good" looks like

Platform engineering = building an **internal product** (paved roads) that makes the right way the easy way for application teams. Interviewers test whether you think like a product owner for developers.

**Golden paths.** A template (Backstage software template or a repo template) creates a new service with: a Dockerfile, a Helm chart or ECS task definition, Terraform for its database/queue, CI/CD workflows (tests, scans, signing, deploy), dashboards and alerts with SLOs, and ownership metadata. A developer goes from idea to a deployed "hello world" in under an hour.

**Self-service with guardrails.** Teams create resources through the platform (Crossplane/ACK, Terraform modules, a portal) within policies (OPA/Kyverno, SCPs): approved regions, tags required, encryption on, no public buckets. Exceptions go through a reviewed process.

**Multi-tenant clusters.** Namespace per team with ResourceQuotas, LimitRanges, default-deny NetworkPolicies, Pod Security "restricted", per-namespace RBAC and IAM via Pod Identity. Separate clusters (or accounts) for prod vs non-prod and for regulated workloads. Karpenter for nodes; cost split by namespace/labels.

**Measuring the platform.** DORA metrics (deployment frequency, lead time for changes, change failure rate, time to restore), onboarding time, adoption of golden paths, developer satisfaction surveys, cost per service.

**Upgrades without drama.** A version matrix for Kubernetes and add-ons; upgrade non-prod first; blue/green clusters for major changes or in-place with PDBs and surge settings; automated conformance tests after each upgrade.

**Worked answer: "Design a CI/CD platform for 100 teams."** Reusable workflows versioned by the platform team; autoscaling self-hosted runners (Actions Runner Controller) isolated per team; shared caches; one registry with signing and scanning; GitOps (Argo CD ApplicationSets) for deploys; Argo Rollouts canaries with SLO-based analysis; OIDC everywhere; policy gates; DORA dashboards per team.

### Questions to answer aloud

1. Namespace per team vs cluster per team: how do you decide?
2. How do you stop one team's pods from taking all the cluster's resources?
3. What are DORA metrics, and how does the platform improve them?
4. How do you upgrade 30 EKS clusters safely?
