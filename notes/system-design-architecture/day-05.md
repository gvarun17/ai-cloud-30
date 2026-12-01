# Day 05 — Service discovery · Reconciliation loops (self-healing)

> [← Day 04](day-04.md) · [Day 05 plan](../daily-plan/day-05.md) · [Day 06 →](day-06.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Service discovery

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

## 2. Reconciliation loops (self-healing)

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
