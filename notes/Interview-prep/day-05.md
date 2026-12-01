# Day 05 — Kubernetes

> [← Day 04](day-04.md) · [Day 05 plan](../daily-plan/day-05.md) · [Day 06 →](day-06.md) · [Interview prep index](README.md)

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
