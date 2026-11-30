=== d01-1 ===
**The problem.** Your app runs on one server. Traffic grows, CPU reaches 90%, and response times go up. You must add capacity. There are only two ways: make the machine bigger, or add more machines.

**How it works**
1. **Vertical scaling (scale up):** move to a larger instance, for example from `m6i.large` (2 vCPU, 8 GB) to `m6i.4xlarge` (16 vCPU, 64 GB). The code does not change. On AWS this means a stop/start of the instance (a short outage) or an RDS instance class change.
2. **Horizontal scaling (scale out):** run N copies of the app behind a load balancer. Each copy serves part of the traffic. An Auto Scaling group (or a Kubernetes HPA) adds or removes copies based on a metric.
3. Horizontal scaling needs the app to be **stateless** (see the next concept): any copy must be able to serve any request.

**Worked example.** One server handles 600 requests/second (RPS) at 70% CPU. Peak traffic is 2,000 RPS.
- Vertical: you need about 3.5× the CPU. A 4× larger instance may work, but the next 2× growth has no bigger box at a sane price, and one failure takes everything down.
- Horizontal: 2,000 / 600 ≈ 3.4 → 4 servers. Add 1 more so that you survive the loss of one (N+1) → 5 servers across 2–3 Availability Zones. Next year, at 4,000 RPS, you run 8–9 servers. The design does not change.

**On AWS / Azure**
- Vertical: change the EC2 instance type, the RDS class, or the Azure VM size.
- Horizontal: EC2 Auto Scaling groups + ALB; ECS service auto scaling; EKS HPA + Karpenter; Azure VM Scale Sets; AKS.
- Databases usually scale **vertically first**, then with read replicas, then with sharding (Days 10–11).

**Trade-offs and common mistakes**
- Vertical is simple, but it has a ceiling, often needs a restart, and keeps a single point of failure.
- Horizontal costs more in complexity: a load balancer, health checks, stateless design, and data consistency.
- Mistake: scaling the app tier out while the database is the real bottleneck. Find the bottleneck first (CPU, memory, connections, I/O).
- Mistake: putting all copies in one AZ. Spread them out.

**Interview Q&A**
- *Q: When would you choose vertical scaling?* A: For a stateful component that is hard to split (a relational database), for a quick fix, or when the load is small and steady. I still plan the horizontal path.
- *Q: How many instances do you need for 5,000 RPS?* A: Measure one instance's capacity at a safe CPU level (say 500 RPS at 60%), divide (10), then add headroom for one AZ failure: with 3 AZs I would run about 15 so that 10 remain after losing one AZ.

=== d01-2 ===
**The problem.** A user logs in and the server keeps their session in memory. The next request goes to another server, which knows nothing about the session, so the user is logged out. When a server dies, all of its sessions are lost. You cannot scale out or replace servers freely.

**How it works**
1. A stateless service keeps **no per-user data between requests** in its own memory or local disk.
2. State moves out to a shared place:
   - **A session store:** Redis/ElastiCache or DynamoDB, keyed by a session ID in a cookie.
   - **A signed token:** a JWT that carries the user ID and claims. The server checks the signature on each request and stores nothing.
   - **Files:** S3, not the local disk.
3. Then every instance is the same ("cattle, not pets"). The load balancer can send any request anywhere, and auto scaling can add or kill instances at any time.

**Worked example.** A shopping cart.
- Stateful: the cart is in a Python dict on server A. A deploy restarts A and 2,000 carts are lost.
- Stateless: the cart is in Redis under `cart:{user_id}`, with a 7-day TTL. Any server reads it in about 1 ms. A deploy replaces all servers and no cart is lost.

**On AWS / Azure**
- Session store: ElastiCache (Redis/Valkey), DynamoDB with TTL, Azure Cache for Redis.
- Tokens: Cognito / Entra ID issue JWTs; API Gateway or the app validates them.
- Avoid "sticky sessions" on the ALB as the main design: they hide the problem and make the load uneven.

**Trade-offs and common mistakes**
- Each request may need one extra network call to the store (about 1 ms). Usually worth it.
- JWTs cannot be revoked easily before they expire. Keep them short-lived (5–15 minutes) and use refresh tokens.
- Mistake: in-memory caches that hold *authoritative* data. A local cache is fine only if losing it is harmless.
- Mistake: writing uploads to local disk and processing them later on the same box.

**Interview Q&A**
- *Q: How do you make a legacy stateful app scale?* A: First, sticky sessions as a short-term bridge. Then move the sessions to Redis, move files to S3, and make jobs idempotent so that any instance can run them.
- *Q: JWT or server-side sessions?* A: JWTs avoid a lookup and work across services. Server-side sessions are easy to revoke. For browser apps I often use server-side sessions in Redis; for service-to-service calls, short-lived tokens.

=== d02-1 ===
**The problem.** You have several servers behind a load balancer. How does the load balancer choose a server for each request? A bad choice overloads one server while others sit idle.

**How it works**
1. **Round robin:** server 1, 2, 3, 1, 2, 3… Fair when all requests cost about the same.
2. **Weighted round robin:** bigger servers get a bigger share (weights 2:1:1).
3. **Least connections / least outstanding requests:** send the request to the server with the fewest requests in progress. Good when request times vary a lot (some take 10 ms, some 3 s).
4. **Hash-based (IP hash / consistent hashing):** the same client or key always goes to the same server. Useful for local caches and WebSockets.
5. The load balancer also runs **health checks** and removes unhealthy targets.

**Worked example.** Three servers. 1 in 10 requests is a slow report (3 s); the others take 50 ms.
- Round robin keeps sending server B its normal share even while B is busy with two slow reports, so fast requests queue behind them and p99 latency jumps.
- Least outstanding requests sees B has 2 in progress, while A and C have 0, and routes around B. The p99 stays low.

**On AWS / Azure**
- ALB: round robin (default) or **least outstanding requests** (a target group setting).
- NLB: flow hash (source/destination IP + port), so each TCP connection stays on one target.
- Kubernetes Services: kube-proxy distributes connections; for gRPC (long-lived HTTP/2 connections) use a mesh or a client-side balancer, or all traffic sticks to one pod.
- Azure Load Balancer: hash-based (5-tuple). Application Gateway: round robin.

**Trade-offs and common mistakes**
- Hashing gives locality but can create hot spots (one heavy user). Use consistent hashing with virtual nodes (Day 11).
- Mistake: long-lived connections (gRPC, WebSockets) + an L4 balancer → uneven load. Balance per request at L7.
- Mistake: health checks that only test "process is up". Check a real dependency path, but keep the check cheap.

**Interview Q&A**
- *Q: Requests vary from 10 ms to 5 s. Which algorithm?* A: Least outstanding requests, because it adapts to the real load on each server.
- *Q: Why is gRPC load balancing tricky?* A: HTTP/2 multiplexes many requests on one long-lived connection, so a connection-level balancer pins them to one server. You need request-level (L7) balancing.

=== d02-2 ===
**The problem.** The database answers a product lookup in 20 ms and can take 3,000 reads a second. Traffic is 30,000 reads a second, and 80% of reads hit the same 1,000 products. You want most reads served from memory.

**How it works**
1. **Cache-aside (lazy loading)** — the default:
   - Read: check the cache → on a hit, return. On a miss, read the DB, write the value to the cache with a TTL, then return.
   - Write: update the DB, then **delete** the cache key (do not update it), so the next read reloads fresh data.
2. **Write-through:** every write goes to the cache and the DB together. The cache is always fresh; writes are slower.
3. **Write-back (write-behind):** write to the cache now, flush to the DB later. Very fast writes, but data is lost if the cache fails before the flush.
4. **TTL + eviction:** keys expire after a time; when memory is full, LRU/LFU eviction removes keys.

**Worked example.** 30,000 reads/s, cache hit rate 95%.
- DB reads = 5% × 30,000 = 1,500/s. That is within the DB's 3,000/s limit.
- Average latency ≈ 0.95 × 1 ms + 0.05 × 21 ms ≈ 2 ms (was 20 ms).
- If the hit rate drops to 80%, DB reads = 6,000/s, which is over the limit. The hit rate is the number to monitor.

**On AWS / Azure**
- ElastiCache (Redis/Valkey, Memcached), DynamoDB Accelerator (DAX) for DynamoDB, CloudFront for HTTP responses; Azure Cache for Redis.

**Trade-offs and common mistakes**
- **Stale data:** a TTL limits how stale it can be. Delete on write for important data.
- **Cache stampede:** a hot key expires and 1,000 requests hit the DB at once. Fix: request coalescing (one request reloads it, others wait), a random TTL, or early refresh.
- **Cold start:** after a cache restart, the DB gets all traffic. Warm the cache or rate-limit.
- Mistake: caching per-user data under a shared key (a data leak). Put the user ID in the key.

**Interview Q&A**
- *Q: Why delete the key on update instead of setting the new value?* A: Two concurrent writers can set the cache in the wrong order and leave old data in it for a full TTL. Deleting is safer; the next read loads the current DB value.
- *Q: How do you stop a cache stampede?* A: Single-flight locking per key, a small random jitter on TTLs, and serving stale data while one worker refreshes.

=== d03-1 ===
**The problem.** Your servers are in us-east-1. A user in Pune downloads a 2 MB JavaScript file. Each round trip is about 250 ms, and the download needs many round trips, so the page is slow. Every user also hits your origin for the same file.

**How it works**
1. A **CDN** has hundreds of edge locations (PoPs) close to users.
2. DNS sends the user to a nearby edge.
3. **Cache hit:** the edge has the file and returns it in a few ms.
4. **Cache miss:** the edge fetches it from the origin (S3 or your ALB), returns it, and keeps a copy until the **TTL** ends.
5. The **cache key** decides what counts as "the same" object: usually the path, plus any headers, cookies or query strings that you choose to include.
6. TLS terminates at the edge, and the edge keeps warm connections to the origin, so even uncached (dynamic) requests are faster.

**Worked example.** 1 million page views a day, each loading 3 MB of static files.
- No CDN: 3 TB/day leaves your origin, and every user waits for long-distance round trips.
- CDN with a 98% hit rate: the origin serves 60 GB/day; users get files from about 20 ms away.
- Deploy: name files with a content hash (`app.4f2a.js`). A new deploy creates `app.9c1b.js`, so there is no need to invalidate anything and no risk of stale files.

**On AWS / Azure**
- CloudFront with an S3 origin (use Origin Access Control, so S3 is not public) or an ALB origin; cache policies; AWS WAF; CloudFront Functions / Lambda@Edge.
- Azure Front Door / Azure CDN.

**Trade-offs and common mistakes**
- Stale content: long TTLs + no versioning = users see old files after a deploy.
- **Data leak:** caching a personal response (for example `/api/me`) under a key without the user's identity. Mark personal responses `Cache-Control: private, no-store`.
- Invalidations cost money and take time. Version file names instead.
- Too many values in the cache key (all headers, all cookies) → the hit rate falls to near 0.

**Interview Q&A**
- *Q: After a deploy, some users see the old site. Why?* A: The edges or browsers cached `index.html` or unversioned assets. Fix: version asset names, give `index.html` a short TTL, and invalidate it on deploy.
- *Q: Can a CDN help an API?* A: Yes: TLS at the edge, connection reuse, WAF and DDoS protection, and caching of public GET responses with short TTLs.

=== d03-2 ===
**The problem.** You run in two regions. You want users to reach the closest healthy region, and to move them automatically when a region fails.

**How it works**
1. The client asks DNS for `api.example.com`.
2. **Route 53** chooses the answer by policy:
   - **Latency-based:** the region with the lowest measured latency for that user.
   - **Geolocation:** by country or continent (also for legal reasons).
   - **Weighted:** split by percentage (10% canary).
   - **Failover:** primary/secondary, based on health checks.
3. **Health checks** test each region's endpoint from many places. If a region fails, Route 53 stops returning it.
4. Clients and resolvers **cache** the answer for the record's **TTL** (for example 60 s). Some clients ignore TTLs and cache longer.
5. **Anycast** (AWS Global Accelerator, Azure Front Door) gives one IP address announced from many locations. Traffic enters the AWS network at the nearest edge and fails over in seconds, without depending on DNS caches.

**Worked example.** TTL = 60 s, health check interval = 10 s, failure threshold = 3.
- Detect: about 30 s. DNS caches expire: up to 60 s more. So most users move in about 90 s; some clients that ignore TTLs take longer.
- With Global Accelerator: failover in about 30 s, and no client cache problem.

**On AWS / Azure**
- Route 53 routing policies + health checks; Global Accelerator; Route 53 Application Recovery Controller for planned failovers.
- Azure Traffic Manager (DNS-based), Azure Front Door (anycast + L7).

**Trade-offs and common mistakes**
- DNS failover is cheap and simple but slow and uneven because of caching.
- Mistake: a very low TTL (5 s) everywhere — more DNS queries and cost, and some resolvers ignore it anyway.
- Mistake: health checks that pass while the app is broken (they check only a static page).
- Mistake: failover to a region that cannot take the full load or has stale data.

**Interview Q&A**
- *Q: How fast does DNS failover work?* A: Detection time plus TTL, plus clients that cache too long — often 1–3 minutes. For faster and more even failover I add anycast (Global Accelerator).
- *Q: Latency vs geolocation routing?* A: Latency gives the best speed. Geolocation is for rules: data residency, local content, or legal limits.

=== d04-1 ===
**The problem.** Over months, engineers SSH into servers to patch packages and edit config. Now no two servers are the same. A bug appears on only one server, nobody knows why, and nobody can rebuild it.

**How it works**
1. Every change produces a **new artifact**: a container image or an AMI, built by CI from a commit.
2. The artifact is **versioned and immutable** (`app:git-3f2a1c`, image tag immutability on).
3. A deploy **replaces** instances: new ones start from the new artifact, pass health checks, then the old ones are removed (rolling, blue/green or canary).
4. Nobody changes running servers. SSH is off or only for read-only debugging (use SSM Session Manager with logging).
5. Rollback = deploy the previous artifact.

**Worked example.** A security patch for OpenSSL.
- Mutable: run `apt upgrade` on 40 servers with a script; 3 fail half-way; you now have 3 kinds of servers.
- Immutable: change the base image, CI builds `app:git-9d1e`, scans it, and the rolling deploy replaces all 40 tasks in 15 minutes. Every server is the same, and the old image is ready for rollback.

**On AWS / Azure**
- Containers: ECR (immutable tags) → ECS/EKS rolling or blue/green deploys.
- VMs: EC2 Image Builder or Packer → new launch template version → ASG instance refresh.
- Azure: ACR → AKS/Container Apps; Azure Image Builder → VM Scale Set upgrade.

**Trade-offs and common mistakes**
- Needs a fast, reliable pipeline: a 40-minute build makes hotfixes painful.
- State must be outside the instances (stateless services, external DBs).
- Mistake: using the `latest` tag — you cannot tell what is running, and rollback is unclear.
- Mistake: config baked into images per environment. Use one image + environment config at runtime.

**Interview Q&A**
- *Q: How do you patch 500 servers?* A: I do not patch them. I update the base image, rebuild, and roll out with an instance refresh or a rolling deploy, with health checks and an automatic rollback.
- *Q: What do you do when you must debug a live box?* A: Read-only access through SSM with session logging, take what I need, then fix it in code and redeploy. If I changed anything, I replace the instance.

=== d04-2 ===
**The problem.** Infrastructure was built by clicking in the console. Nobody knows exactly what exists, a second environment cannot be made the same, and a bad change cannot be reviewed or reverted.

**How it works**
1. **IaC:** you describe resources in code (Terraform, Bicep, CloudFormation, Pulumi). The tool compares the code with the real state and makes a plan.
2. **Workflow:** branch → pull request → CI runs `fmt`, `validate`, a security scan (Checkov) and `plan` → a reviewer reads the plan → merge → `apply`.
3. **State** records which real resources match which code (Day 4 interview notes).
4. **GitOps** adds: git is the single source of truth for what should run. An agent in the cluster (**Argo CD** or **Flux**) **pulls** the desired manifests and keeps the cluster in sync, all the time.
5. **Drift** (someone changes prod by hand) is shown as "OutOfSync" and can be reverted automatically.

**Worked example.** You need a new SQS queue for a service.
- Console: 2 minutes, no review, not in dev or staging, forgotten in 6 months.
- IaC + GitOps: a 6-line PR; the plan shows `+1 aws_sqs_queue`; it merges; the same code creates the queue in dev, staging and prod; the app's Helm values reference it; Argo CD syncs the deployment. The git history shows who, what, when and why.

**On AWS / Azure**
- Terraform (any cloud), CloudFormation/CDK (AWS), Bicep/ARM (Azure).
- GitOps: Argo CD or Flux on EKS/AKS; AKS has a Flux extension.
- Use OIDC from CI to the cloud (no stored keys).

**Trade-offs and common mistakes**
- More process for tiny changes, but far fewer outages.
- Push-based CI deploys need cluster credentials in CI; pull-based GitOps keeps them inside the cluster.
- Mistake: one huge Terraform state for everything → slow plans and a big blast radius. Split by environment and layer (network, data, app).
- Mistake: secrets in git. Use External Secrets / Secrets Manager / Key Vault references.

**Interview Q&A**
- *Q: Push (CI deploys) vs pull (GitOps)?* A: Pull keeps credentials in the cluster, fixes drift continuously, and makes git the audit log. Push is simpler for non-Kubernetes targets. I often use CI for infra (Terraform) and GitOps for apps.
- *Q: How do you stop a bad Terraform change?* A: Plan in PRs, policy as code (OPA/Sentinel/Checkov), required reviews, `prevent_destroy` on critical resources, and small state files.

=== d05-1 ===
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
- Kubernetes Services on EKS/AKS; ECS Service Connect; AWS Cloud Map; App Mesh/Istio; Azure Container Apps built-in discovery.

**Trade-offs and common mistakes**
- DNS caching in clients (Java once cached DNS forever by default) can send traffic to dead IPs. Use the Service VIP, short TTLs, or client libraries that refresh.
- Mistake: no readiness probe → traffic to pods that are still starting.
- Mistake: calling services across namespaces/regions with hard-coded hostnames.

**Interview Q&A**
- *Q: How does a pod reach another service in Kubernetes?* A: By the Service DNS name. CoreDNS returns the ClusterIP; kube-proxy (iptables/IPVS) or eBPF routes to one of the ready endpoints in the EndpointSlice.
- *Q: What happens to traffic while a pod shuts down?* A: Kubernetes removes it from endpoints and sends SIGTERM. The app should stop accepting new requests, finish in-flight ones within the grace period, and you can add a short preStop sleep so that all proxies see the change.

=== d05-2 ===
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

=== d06-1 ===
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

=== d06-2 ===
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

=== d07-1 ===
**The problem.** Every service sends metrics, logs and traces straight to a vendor with its own agent. Changing vendors means changing every service, costs grow without control, and debug logs flood the bill.

**How it works**
1. **Instrument once** with OpenTelemetry (OTel) SDKs: the app emits metrics, logs and traces in a standard format (OTLP).
2. Send to an **OTel Collector**: as an agent (a DaemonSet or sidecar) near the app and/or as a central gateway.
3. The collector runs a **pipeline**: receivers → processors → exporters.
   - Processors: **batch**, add resource attributes (service, env, cluster), **filter** (drop health-check logs), redact PII, and **sample** traces (keep 100% of errors and slow traces, 5–10% of normal ones = tail sampling).
4. **Exporters** send each signal to its backend: metrics to Prometheus/CloudWatch, logs to OpenSearch/Loki/CloudWatch Logs, traces to X-Ray/Tempo/Jaeger/Datadog.

**Worked example.** 200 services, 50,000 requests/s, each producing one trace with 20 spans.
- 100% of traces = 1M spans/s — very expensive to store.
- Tail sampling: keep all error traces (1%) and all traces over 1 s (2%), plus 5% of the rest ≈ 8% of traces → about 12× cheaper, and you still have every trace that matters for debugging.

**On AWS / Azure**
- AWS Distro for OpenTelemetry (ADOT) collector on EKS/ECS; CloudWatch, X-Ray, Amazon Managed Prometheus/Grafana.
- Azure Monitor OpenTelemetry Distro → Application Insights / Log Analytics.

**Trade-offs and common mistakes**
- A central collector is a critical component: run it highly available and watch its queue.
- Head sampling (decide at the start) is cheap but drops errors; tail sampling needs the whole trace in one collector (route by trace ID).
- Mistake: high-cardinality metric labels (user ID, request ID) → a metrics cost explosion. Put those in logs/traces, not metric labels.

**Interview Q&A**
- *Q: Our observability bill doubled. What do you do?* A: Find the biggest sources by service and signal; drop or downsample debug logs; reduce metric cardinality; use tail sampling for traces; set retention per tier.
- *Q: Why OpenTelemetry?* A: One vendor-neutral standard for all three signals; you can change or mix backends in the collector without touching app code.

=== d07-2 ===
**The problem.** A producer sends 1,000 messages/s, and the consumer can handle only 600/s because a dependency is slow. Without control, the queue or memory grows until something crashes, latency climbs for everyone, and recovery takes hours.

**How it works**
1. **Bound everything:** queues, thread pools and buffers have a maximum size.
2. When a bound is reached, **push back** instead of accepting more:
   - Return **429 / 503 with Retry-After** to callers.
   - **Block** the producer (bounded channels), so it slows down.
   - **Shed load:** drop low-priority work (Day 19).
3. Callers react: slow down, retry later with backoff, or degrade.
4. TCP does this at the network level (flow control windows); reactive streams and gRPC flow control do it in apps.

**Worked example.** A worker pool has 50 slots and a queue of 500.
- The DB slows: each job now takes 1 s, so throughput is 50/s while 200/s arrive.
- Unbounded: after 10 minutes, 90,000 jobs are waiting; a new job waits 30 minutes; memory runs out and the worker crashes.
- Bounded: the queue fills in about 3 s; new submissions get 429; the API tells clients to retry in 30 s; latency for accepted jobs stays about 10 s; nothing crashes; when the DB recovers, the system drains.

**On AWS / Azure**
- SQS absorbs spikes (the queue is the buffer); scale consumers on queue depth (`ApproximateNumberOfMessagesVisible` / age of oldest message).
- API Gateway throttling, ALB + app 429s, Lambda reserved concurrency (a hard cap).
- Kinesis/Kafka: consumers read at their own pace; monitor consumer lag.

**Trade-offs and common mistakes**
- Rejecting work feels bad but protects everyone else; unbounded queues just delay the failure.
- Mistake: retries without backoff turn back-pressure into a retry storm (Day 9).
- Mistake: a large queue hides problems — alert on queue age, not only on queue length.

**Interview Q&A**
- *Q: What happens when a consumer is slower than the producer?* A: The queue grows. I bound it, alert on lag/age, autoscale consumers if the dependency can take more, and otherwise push back with 429s so that the system stays stable.
- *Q: Where do you see backpressure in Kubernetes?* A: Readiness probes removing overloaded pods, resource limits, and the kube-apiserver's API priority and fairness, which rejects or queues requests by priority level.
