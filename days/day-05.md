# Day 05 — Fri 4 Dec — Kubernetes · AIF-C01 Domain 3 (part 2) · P1 CI/CD with OIDC

> Week 1: Cloud core + platform · AIF-C01 exam in 6 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIF-C01 Domain 3 (part 2) |
| 09:30–12:30 | Interview prep: Kubernetes |
| 13:30–16:00 | Project: P1 GitHub Actions pipeline |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — Kubernetes

### What to know

**Architecture**
- **Control plane:** kube-apiserver (front door), etcd (state store), kube-scheduler (puts pods on nodes), kube-controller-manager (reconcile loops), cloud-controller-manager.
- **Nodes:** kubelet (runs pods), kube-proxy or eBPF (service networking), container runtime (containerd).
- Everything is declarative: you write the desired state, and controllers make the real state match it.

**Workloads**
- **Pod:** one or more containers that share network and storage.
- **Deployment:** stateless apps, rolling updates, rollback (`kubectl rollout undo`).
- **StatefulSet:** stable names and storage (databases, Kafka).
- **DaemonSet:** one pod per node (log agents, CNI).
- **Job / CronJob:** run to completion / on a schedule.

**Networking**
- **Service:** a stable virtual IP and DNS name for a set of pods. Types: ClusterIP (internal), NodePort, LoadBalancer (cloud LB), Headless.
- **Ingress / Gateway API:** HTTP routing from outside into Services (on EKS: AWS Load Balancer Controller → ALB).
- **NetworkPolicy:** pod-level firewall rules. It needs a CNI that supports it.

**Config and security**
- ConfigMaps (config), Secrets (base64, not encrypted by default; enable KMS envelope encryption or use External Secrets / Secrets Store CSI).
- **RBAC:** Role / ClusterRole + RoleBinding / ClusterRoleBinding. ServiceAccounts for pods.
- On EKS: IRSA or EKS Pod Identity gives pods IAM roles. Never put AWS keys in pods.
- Pod Security Standards (privileged, baseline, restricted).

**Health and scaling**
- **Probes:** liveness (restart if it fails), readiness (remove from Service endpoints if it fails), startup (slow starts).
- **Requests and limits:** requests are used for scheduling; limits are the cap. Exceeding the memory limit → OOMKilled. CPU limits throttle.
- **HPA:** scales pods on CPU, memory or custom metrics. Needs metrics-server.
- **Cluster Autoscaler / Karpenter:** add or remove nodes.
- **PodDisruptionBudget:** keeps a minimum number of pods during node drains.

**Troubleshooting playbook**

| Symptom | First checks |
| --- | --- |
| `Pending` | `kubectl describe pod` → events: not enough CPU/memory, node selector/taints, PVC not bound |
| `CrashLoopBackOff` | `kubectl logs <pod> --previous`, wrong command, missing config/secret, failing liveness probe |
| `ImagePullBackOff` | Image name/tag, registry auth, network path to the registry |
| `OOMKilled` | `kubectl describe pod` (Last State), raise the memory limit or fix the leak |
| Service has no traffic | `kubectl get endpoints`, selector labels, readiness probe, NetworkPolicy |
| Node `NotReady` | kubelet logs, disk/memory pressure, CNI |

### Questions to answer aloud

1. Walk me through what happens when you run `kubectl apply -f deployment.yaml`.
2. A pod is in CrashLoopBackOff. Tell me your steps.
3. Liveness vs readiness probe: what goes wrong if you use liveness for a slow dependency?
4. How does a pod on EKS get AWS permissions safely?
5. Requests vs limits: what happens when a pod goes over each?
6. How do you do a zero-downtime deploy on Kubernetes?

### Mini-lab (45 minutes)

```bash
kind create cluster --name prep
kubectl create deployment web --image=nginx --replicas=2
kubectl expose deployment web --port=80
kubectl set image deployment/web nginx=nginx:does-not-exist   # break it
kubectl get pods -w                                           # see ImagePullBackOff
kubectl rollout undo deployment/web                           # fix it
```

Then add a readiness probe and a memory limit of `20Mi`. Watch for OOMKilled under load.

---

## 2. Certification — AIF-C01 Domain 3 (part 2): model choice, Bedrock vs SageMaker, cost

### What to know

**Bedrock vs SageMaker**

| | Amazon Bedrock | Amazon SageMaker AI |
| --- | --- | --- |
| What | Managed FMs through an API | Full platform to build, train, tune and host models |
| Infrastructure | Serverless; you do not manage it | You choose instances (or serverless inference) |
| Customization | Fine-tuning, continued pre-training, distillation, Knowledge Bases, Agents | Any model, any training code |
| Best for | GenAI apps fast, with little ML skill | Custom ML, full control, open models (JumpStart) |

**Bedrock pricing and throughput**
- **On-demand:** pay per input and output token. Good for variable traffic.
- **Batch inference:** lower price for large offline jobs.
- **Provisioned Throughput:** buy model units for a fixed time. Needed for custom (fine-tuned) models, and gives stable capacity.
- Cost levers: choose a smaller model that meets quality, shorten prompts, cache repeated answers, limit max tokens, use batch for offline work.

**Choosing a model (exam pattern)**
- Smaller and cheaper models for classification, extraction and simple Q&A.
- Larger models for complex reasoning and long documents.
- Check the context window when you need to process long inputs.
- Check modality: image generation needs an image model; document Q&A with images needs a multimodal model.
- Check region availability and the licence.

**Other Domain 3 points**
- **Bedrock Playgrounds** let you test models and parameters in the console.
- **Model evaluation in Bedrock:** automatic (with built-in metrics) or human (your team or AWS-managed).
- **Vector stores for embeddings:** OpenSearch Serverless, Aurora PostgreSQL (pgvector), Amazon Neptune, DocumentDB, RDS for PostgreSQL.

### Self-check

1. Your team has no ML engineers and needs a summarization feature in two weeks. Bedrock or SageMaker?
2. You fine-tuned a model in Bedrock. What do you need to run inference on it?
3. Name three ways to cut Bedrock cost.
4. You must run an open model with custom training code. Which service?
5. Which Bedrock option gives a lower price for millions of offline requests?

<details><summary>Answers</summary>

1. Bedrock. 2. Provisioned Throughput (for most custom models). 3. Smaller model, shorter prompts / max tokens, caching, batch inference. 4. SageMaker. 5. Batch inference.
</details>

---

## 3. Project — P1 GitHub Actions pipeline with OIDC

### Lab steps

1. In Terraform (`infra/modules/github-oidc`):
   - `aws_iam_openid_connect_provider` for `token.actions.githubusercontent.com`.
   - An IAM role whose trust policy allows `sts:AssumeRoleWithWebIdentity` only when `token.actions.githubusercontent.com:sub` = `repo:<you>/rag-platform-aws:ref:refs/heads/main` and `aud` = `sts.amazonaws.com`.
   - Permissions: push to the ECR repo, `ecs:UpdateService`, `ecs:DescribeServices`, `ecs:RegisterTaskDefinition`, `iam:PassRole` on the two task roles.
2. Create `.github/workflows/ci.yml`:
   ```yaml
   name: ci
   on:
     pull_request:
     push:
       branches: [main]
   permissions:
     id-token: write
     contents: read
   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/setup-python@v5
           with: { python-version: "3.12" }
         - run: pip install -r app/requirements.txt pytest httpx
         - run: pytest -q app/tests
     build-deploy:
       needs: test
       if: github.ref == 'refs/heads/main'
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: aws-actions/configure-aws-credentials@v4
           with:
             role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}
             aws-region: ap-south-1
         - uses: aws-actions/amazon-ecr-login@v2
           id: ecr
         - run: docker build -t ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }} .
         - uses: aquasecurity/trivy-action@master
           with:
             image-ref: ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }}
             severity: CRITICAL,HIGH
             exit-code: "1"
             ignore-unfixed: true
         - run: docker push ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }}
         # Then: render a new task definition with the new image and update the service
         # (aws-actions/amazon-ecs-render-task-definition + amazon-ecs-deploy-task-definition)
   ```
3. Add the role ARN as the repo secret `AWS_DEPLOY_ROLE_ARN`. Push to `main`. Check that the service rolls out the new image.
4. Write down: why no AWS access keys are stored anywhere.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Service discovery

- **What:** Services find each other by name, not by IP. Options: DNS (Kubernetes Services, Cloud Map), a registry (Consul), or a service mesh.
- **When / trade-off:** Needed when instances come and go. DNS-based discovery is simple but caching can send traffic to dead instances.
- **Say it in an interview:** "In Kubernetes, the Service name is the stable address; endpoints change underneath."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d05-1-service-discovery.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d05-1-service-discovery.html)

### 4.2 Reconciliation loops (self-healing)

- **What:** A controller compares the desired state with the actual state and acts to close the gap, again and again. This is how Kubernetes, ASGs and Terraform-style tools work.
- **When / trade-off:** Systems recover from failures without humans. Bad desired state is also enforced, so changes must be reviewed.
- **Say it in an interview:** "I design operators and platforms as level-triggered loops, not one-time scripts."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d05-2-reconciliation-loops-self-healing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d05-2-reconciliation-loops-self-healing.html)

---

## 5. DSA — Sliding window

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d05-sliding-window.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d05-sliding-window.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Grow the window with the right pointer; shrink it with the left pointer when a rule breaks.
- Keep counts of what is inside the window in a map.
- Typical complexity: O(n) time, O(k) space.

**Practice**

| Problem | Level |
| --- | --- |
| [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) | Easy |
| [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | Medium |
| [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | Medium |

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Service discovery; Reconciliation loops (self-healing) (explain each aloud in 1 minute)
- [ ] DSA (Sliding window): Best Time to Buy and Sell Stock, Longest Substring Without Repeating Characters, Longest Repeating Character Replacement
<!-- extras-tasks:end -->
- [ ] Study Kubernetes architecture, workloads, services, probes, requests/limits
- [ ] Learn the troubleshooting playbook table
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: break and fix a Deployment on kind; cause an OOMKilled
- [ ] AIF-C01: Bedrock vs SageMaker table; Bedrock pricing options; model choice rules
- [ ] Answer the 5 self-check questions
- [ ] P1: GitHub OIDC provider and deploy role in Terraform
- [ ] P1: CI workflow (tests, build, Trivy scan, push, deploy)
- [ ] P1: a push to main deploys a new image to ECS

## Resources

- Kubernetes debugging pods: https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/
- GitHub OIDC with AWS: https://docs.github.com/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services
- Bedrock pricing: https://aws.amazon.com/bedrock/pricing/
