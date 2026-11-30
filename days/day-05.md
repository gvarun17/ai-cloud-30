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

<!-- deep:interview:start -->
### Deep dive: what happens when you run `kubectl apply`

Walking through this flow shows that you understand Kubernetes as a system, not just commands.

1. **kubectl** reads the YAML, and sends it to the **kube-apiserver** over HTTPS with your credentials (on EKS: an IAM identity mapped through access entries or aws-auth).
2. The API server **authenticates** you, **authorizes** the request with RBAC, runs **admission controllers** (mutating: inject defaults or sidecars; validating: policies such as Pod Security or Kyverno), and stores the object in **etcd**.
3. The **Deployment controller** (in kube-controller-manager) sees a new or changed Deployment and creates or updates a **ReplicaSet**. The ReplicaSet controller creates **Pod** objects to reach the desired count.
4. The **scheduler** sees Pods with no node. It filters nodes (enough CPU/memory requests free, taints/tolerations, affinity, topology spread) and scores them, then binds each Pod to a node.
5. The **kubelet** on that node sees the Pod, pulls the image through the container runtime (containerd), sets up networking through the CNI plugin (on EKS, the VPC CNI gives the pod a VPC IP), mounts volumes and secrets, and starts the containers.
6. **Probes** run: the startup probe, then readiness — when ready, the Pod's IP is added to the Service's **EndpointSlice**, so kube-proxy/eBPF starts sending traffic to it. Liveness restarts the container if it hangs.
7. During a rolling update, `maxSurge`/`maxUnavailable` control how many new Pods start before old ones stop.

**Worked troubleshooting example.** A new version is stuck: `kubectl rollout status` waits forever. `kubectl get pods` shows the new pods `Running` but `0/1 READY`. `kubectl describe pod` shows "Readiness probe failed: HTTP 500 on /ready". The logs show the app cannot reach its database because the new version reads `DB_HOST` from a ConfigMap key that was renamed. The old pods keep serving (that is why the rollout did not cause an outage). Fix the ConfigMap, and the rollout completes. Point out that **readiness probes + rolling updates** protected users here.
<!-- deep:interview:end -->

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

<!-- deep:cert:start -->
### Deep dive: Bedrock vs SageMaker, and how cost really works

**The core decision.** Bedrock = "I want to **use** foundation models through an API, with managed RAG, agents and guardrails, and no infrastructure". SageMaker = "I want to **build, train, tune or host** models myself with full control". Many exam answers hinge on "least operational overhead" (→ Bedrock or an AI service) vs "custom model / full control / any framework" (→ SageMaker).

**How Bedrock charges.**
- **On-demand:** price per 1,000 (or 1M) input tokens + output tokens. Output tokens usually cost more. Good for variable or unpredictable use.
- **Batch:** submit many prompts in a file in S3; results arrive later in S3, at a lower price. Good for offline jobs (summarize 1M documents overnight).
- **Provisioned Throughput:** you buy **model units** for a term (or no commitment at higher hourly cost) for guaranteed throughput — and it is **required for most custom (fine-tuned) models**.
- Customization jobs and Knowledge Bases' vector stores add their own costs.

**Worked cost example.** A summarization feature: 50,000 requests/day, 2,000 input tokens and 300 output tokens each. Daily input = 100M tokens, output = 15M tokens. Multiply by the model's per-token prices to get the daily cost. Then the levers: a smaller model (often 5–10× cheaper), shorter prompts (trim context), lower max tokens, caching repeated answers, and batch for anything that does not need a real-time answer. The exam may ask which change "reduces cost the most with minimal effort" — usually choosing a smaller model that still meets quality, or batch for offline work.

**Model choice in one sentence.** Pick by modality, quality on your task, latency, context window, cost, language, and customization support; test in **Bedrock playgrounds** and confirm with **model evaluation** jobs.

**Other Domain 3 facts.** SageMaker JumpStart offers open models you deploy on your own endpoints. Bedrock **Custom Model Import** brings your own open-weights model into Bedrock. Vector stores for Knowledge Bases include OpenSearch Serverless and Aurora PostgreSQL with pgvector.
<!-- deep:cert:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Service discovery

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d05-1-service-discovery.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d05-1-service-discovery.html)

**The problem.** Service A must call service B. B runs as many instances whose IP addresses change on every deploy, scale event or failure. A cannot hard-code IPs.

**How it works**
1. **Registration:** when an instance starts and is healthy, it is added to a registry. In Kubernetes, the **EndpointSlice** controller does this for each Service, based on pod labels and readiness.
2. **Lookup:** A resolves a stable name:
   - **DNS-based:** `payments.prod.svc.cluster.local` → the Service's virtual IP (ClusterIP); kube-proxy/eBPF forwards to a ready pod.
   - **Registry API:** Consul or AWS Cloud Map return the list of healthy endpoints.
   - **Service mesh:** the sidecar knows all endpoints and balances per request.
3. **Deregistration:** when a pod fails its readiness probe or is deleted, it leaves the endpoint list, so traffic stops going to it.

**Worked example.** `payments` has 3 pods. A node dies and 1 pod is lost.
- The EndpointSlice drops that pod within seconds. Calls to `payments` go only to the 2 remaining pods.
- The Deployment creates a new pod; once its readiness probe passes, it is added. The caller changed nothing.
- Without readiness probes, a new pod gets traffic before it is ready → errors during every deploy.

**On AWS / Azure**
- Kubernetes Services on EKS/AKS; ECS Service Connect; AWS Cloud Map; Istio; Azure Container Apps built-in discovery.

**Trade-offs and common mistakes**
- DNS caching in clients (Java once cached DNS forever by default) can send traffic to dead IPs. Use the Service VIP, short TTLs, or client libraries that refresh.
- Mistake: no readiness probe → traffic to pods that are still starting.
- Mistake: calling services across namespaces/regions with hard-coded hostnames.

**Interview Q&A**
- *Q: How does a pod reach another service in Kubernetes?* A: By the Service DNS name. CoreDNS returns the ClusterIP; kube-proxy (iptables/IPVS) or eBPF routes to one of the ready endpoints in the EndpointSlice.
- *Q: What happens to traffic while a pod shuts down?* A: Kubernetes removes it from endpoints and sends SIGTERM. The app should stop accepting new requests, finish in-flight ones within the grace period, and you can add a short preStop sleep so that all proxies see the change.

### 4.2 Reconciliation loops (self-healing)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d05-2-reconciliation-loops-self-healing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d05-2-reconciliation-loops-self-healing.html)

**The problem.** Scripts that "create 3 servers" run once. When a server dies at 3 a.m., nothing brings it back. You want systems that repair themselves.

**How it works**
1. You store a **desired state**: "3 replicas of image v7".
2. A **controller** runs a loop: **observe** the actual state → **compare** with the desired state → **act** to reduce the difference → repeat.
3. It is **level-triggered**: it does not depend on seeing each event. Even if it misses the "pod died" event, the next loop sees 2 ≠ 3 and creates a pod.
4. Controllers are layered: a Deployment controller manages ReplicaSets; a ReplicaSet controller manages Pods; the scheduler places Pods; the kubelet runs the containers.
5. The same idea appears in ASGs (desired capacity), Terraform (plan = diff, apply = act), and GitOps (Argo CD sync).

**Worked example.** A Deployment with `replicas: 3`, image v7.
- You change the image to v8. The Deployment controller creates a new ReplicaSet for v8 and scales it up while scaling v7 down, within `maxSurge`/`maxUnavailable`.
- A node fails in the middle: 1 v8 pod is lost. The next loop sees 2 v8 pods and creates another one. No human is involved.

**On AWS / Azure**
- Kubernetes controllers and operators (EKS/AKS), ASG desired capacity, ECS service scheduler, Karpenter (nodes), AWS Controllers for Kubernetes / Crossplane (cloud resources as Kubernetes objects).

**Trade-offs and common mistakes**
- The loop also enforces **wrong** desired state at once (a bad image to every pod). Use progressive rollouts and review.
- Two controllers that manage the same field fight each other (HPA vs a fixed `replicas` in GitOps). Let one owner manage each field.
- Mistake: writing operators that are edge-triggered ("on create, do X") and break when an event is missed.

**Interview Q&A**
- *Q: Explain how Kubernetes keeps 3 pods running.* A: The ReplicaSet controller watches pods with its labels, compares the count with `replicas`, and creates or deletes pods to match, in a continuous loop.
- *Q: Why is level-triggered better than edge-triggered?* A: It recovers from missed events, restarts and partial failures, because each loop works from the current state, not from history.

---

## 5. DSA — Sliding window

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d05-sliding-window.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d05-sliding-window.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **sliding window** is a range `[l, r]` over an array or string. You **grow** it by moving `r` to the right one step at a time, and **shrink** it by moving `l` when the window breaks a rule (too many repeats, too big a sum). Each index enters and leaves the window at most once, so the whole scan is O(n). Keep what you need about the window in a counter or map.

**Spot it when**
- "Longest/shortest **contiguous** subarray/substring such that …"
- "Maximum sum of a subarray of size k."
- "At most k distinct / k replacements / no repeats."

**Walkthrough (Longest Substring Without Repeating, s = "abcabcbb").** r=0..2: window "abc", best 3. r=3: 'a' was seen at 0 (inside the window) → l = 1 → window "bca". r=4: 'b' at 1 → l = 2 → "cab". r=5: 'c' at 2 → l = 3 → "abc". r=6: 'b' at 4 → l = 5 → "cb". r=7: 'b' at 6 → l = 7 → "b". Best = 3.

**Template — variable-size window**
```python
from collections import defaultdict
count = defaultdict(int)
l = best = 0
for r, x in enumerate(s):
    count[x] += 1
    while WINDOW_IS_INVALID(count):
        count[s[l]] -= 1
        l += 1
    best = max(best, r - l + 1)
```

**Complexity.** O(n) time; O(k) space for the window state (k = alphabet or distinct items).

**Common mistakes**
- Jumping `l` backwards (in the "last seen" version, only move l if `last[ch] >= l`).
- Using sliding window when numbers can be **negative** and you need a sum — the window rule stops being monotonic; use prefix sums instead.
- Updating `best` before fixing the window.

**Practice**

**1. [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)** — *Hint:* track the lowest price so far; at each day, profit = price − lowest.
<details><summary>Solution</summary>

```python
def maxProfit(prices):
    low, best = float("inf"), 0
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best
```
O(n) time, O(1) space.
</details>

**2. [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)** — *Hint:* remember the last index of each character; move l past a repeat.
<details><summary>Solution</summary>

```python
def lengthOfLongestSubstring(s):
    last, l, best = {}, 0, 0
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            l = last[ch] + 1
        last[ch] = r
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(min(n, alphabet)) space.
</details>

**3. [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/)** — *Hint:* a window is valid if `length − (count of its most common char) ≤ k`.
<details><summary>Solution</summary>

```python
from collections import defaultdict
def characterReplacement(s, k):
    count = defaultdict(int)
    l = best = maxf = 0
    for r, ch in enumerate(s):
        count[ch] += 1
        maxf = max(maxf, count[ch])
        while (r - l + 1) - maxf > k:
            count[s[l]] -= 1
            l += 1
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(26) space. (`maxf` may be stale when shrinking; that is fine because the answer only grows when maxf grows.)
</details>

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
