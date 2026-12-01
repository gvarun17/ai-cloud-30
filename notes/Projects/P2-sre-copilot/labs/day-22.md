# Day 22 — P2 on EKS with Helm and CI/CD

> [Day 22 plan](../../../daily-plan/day-22.md) · [Project](../README.md)

### Lab steps

1. Create a small EKS cluster with Terraform (the `terraform-aws-modules/eks/aws` module): 1 managed node group of 2 × `t3.medium` (or Spot), private subnets. **Destroy it at the end of each work day.**
2. Use **EKS Pod Identity** (or IRSA) so that the copilot pod can call Bedrock and CloudWatch Logs. Give it read-only Logs permissions and `bedrock:InvokeModel` on one model.
3. Write a Helm chart `charts/sre-copilot`: Deployment (probes, requests/limits), Service, ServiceAccount, ClusterRole (read-only) + binding, ConfigMap for limits.
4. GitHub Actions: test → build → Trivy → push to ECR → `helm upgrade --install` (OIDC to AWS; `aws eks update-kubeconfig`).
5. Deploy a "broken" demo app in another namespace (for example a CrashLoop app). Call `/investigate` through `kubectl port-forward` and check the report.
