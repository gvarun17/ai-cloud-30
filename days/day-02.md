# Day 02 — Tue 1 Dec — Compute, storage, databases · AIF-C01 Domain 1 · P1 ECR + RDS

> Week 1: Cloud core + platform · AIF-C01 exam in 9 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIF-C01 Domain 1 |
| 09:30–12:30 | Interview prep: compute, storage, databases |
| 13:30–16:00 | Project: P1 ECR + RDS |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — compute, storage and databases

### What to know

**EC2**
- Families: general purpose (M, T), compute (C), memory (R, X), storage (I, D), accelerated (P, G, Inf, Trn).
- Pricing: On-Demand, Savings Plans (1 or 3 years, flexible), Reserved Instances, Spot (up to 90% off, can be stopped with 2 minutes' notice), Dedicated Hosts.
- T-family instances use CPU credits. A long CPU spike drains credits, and then the instance slows down.

**Auto Scaling groups (ASG)**
- They keep a desired count between a min and a max, across AZs.
- Scaling: target tracking (keep CPU at 50%), step, scheduled, predictive.
- Health checks: EC2 status or ELB health. Use ELB health so that a broken app is replaced.
- Launch templates define the AMI, the instance type, user data and the IAM instance profile.

**Load balancers**

| | ALB | NLB | GWLB |
| --- | --- | --- | --- |
| Layer | 7 (HTTP/HTTPS) | 4 (TCP/UDP/TLS) | 3 (appliances) |
| Routing | Path, host, header | Port | To firewalls / IDS |
| Static IP | No | Yes (per AZ) | — |
| Use | Web apps, microservices | Very high throughput, gRPC, static IP | Third-party appliances |

**S3**
- Storage classes: Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, Glacier Instant Retrieval, Glacier Flexible Retrieval, Glacier Deep Archive.
- Lifecycle rules move objects between classes and expire them.
- Security: Block Public Access, bucket policies, SSE-S3 / SSE-KMS encryption, Object Ownership (ACLs disabled).
- Consistency: strong read-after-write for all operations.
- Versioning + MFA Delete protect against deletes. Object Lock gives WORM.

**Databases**

| Need | Choice |
| --- | --- |
| Relational, managed | RDS (Postgres, MySQL, etc.) |
| Relational, higher performance, fast failover | Aurora |
| Key-value at any scale, single-digit ms | DynamoDB |
| Cache | ElastiCache (Redis/Valkey, Memcached) |
| Search, logs, vector search | OpenSearch |
| Data warehouse | Redshift |

- RDS Multi-AZ = a standby for high availability (synchronous). Read replicas = scale reads (asynchronous).
- DynamoDB: partition key design is key. Avoid hot partitions. On-demand vs provisioned capacity. GSIs for other access patterns. Streams for change data.

**Serverless and messaging**
- Lambda: up to 15 minutes, memory 128 MB–10 GB, billed per ms. Cold starts. Concurrency limits.
- SQS: a queue for decoupling. Standard (at-least-once) or FIFO (ordered, exactly-once processing). Visibility timeout. Dead-letter queue.
- SNS: pub/sub fan-out.
- EventBridge: event bus with rules and filtering.

<!-- deep:interview:start -->
### Deep dive: choosing compute, storage and a database for a real service

Take a concrete service: an order API with 2,000 requests/second at peak, 50 GB of order data that grows 5 GB a month, product images, and a nightly report.

**Compute.** The API is stateless and steady with daily peaks, so containers on **ECS Fargate** (or EC2 in an ASG) behind an **ALB** fit well. Target-tracking auto scaling keeps CPU around 50%. Use **Savings Plans** for the base load and let peaks run on demand. The nightly report is a batch job: run it on **Spot** capacity (it can retry if interrupted) or as an ECS scheduled task. Lambda fits spiky, short, event-driven work (image thumbnails after upload), but not long jobs (15-minute limit) or very steady high traffic, where per-request pricing costs more than containers.

**Storage.** Images go to **S3** (never the database), served through CloudFront. Lifecycle rules move old images to Standard-IA after 90 days. Block Public Access stays on; CloudFront uses Origin Access Control.

**Database.** Orders are relational (orders, items, payments) and need transactions → **Aurora PostgreSQL** with Multi-AZ. Reads are 10× writes → add a reader replica and send read-only queries (order history pages) to the reader endpoint. If one access pattern explodes later (for example a "track my order" status lookup at 50,000 reads/s), put that data in **DynamoDB** or a **cache** (ElastiCache) instead of scaling Aurora further.

**Decoupling.** "Order placed" → **SNS** fan-out to SQS queues for email, inventory and analytics, each with a DLQ. The API returns in 50 ms instead of waiting for all of them.

**Why interviewers like this answer.** Each choice has a reason tied to a requirement (stateless → containers; relational + transactions → Aurora; large files → S3; spiky events → Lambda; async work → queues). Always say the trade-off you accepted: "Aurora costs more than RDS, but it gives faster failover and up to 15 low-lag readers."
<!-- deep:interview:end -->

### Questions to answer aloud

1. Your web app has traffic spikes at 09:00 every weekday. How do you scale?
2. RDS Multi-AZ vs read replica: which one gives HA, and which one gives read scale?
3. Design a DynamoDB key for an orders table that is queried by customer and by date.
4. When do you use SQS between two services? What is a DLQ for?
5. Cut S3 cost for logs that are read often for 30 days and rarely after that.
6. When is Lambda a bad choice?

### Mini-lab (30 minutes)

Create an SQS queue with a DLQ (maxReceiveCount = 3). Send a message, receive it 3 times without deleting it, and see it move to the DLQ.

---

## 2. Certification — AIF-C01 Domain 1: Fundamentals of AI and ML (20%)

### What to know

**The ML lifecycle**
1. Define the business problem and the success metric.
2. Collect data.
3. Prepare data: clean, label, split, feature engineering.
4. Train the model.
5. Evaluate it on the test set.
6. Deploy it (endpoint or batch).
7. Monitor it: data drift, model quality, bias. Retrain when quality drops.

**AWS services along the lifecycle**
- Data labeling: SageMaker Ground Truth.
- Data preparation: SageMaker Data Wrangler, AWS Glue.
- Feature store: SageMaker Feature Store.
- Training: SageMaker training jobs; SageMaker Canvas (no-code); SageMaker JumpStart (pre-trained models).
- Deployment: SageMaker endpoints (real-time, serverless, asynchronous, batch transform).
- Monitoring: SageMaker Model Monitor. Bias and explainability: SageMaker Clarify.
- Pipelines: SageMaker Pipelines. Registry: SageMaker Model Registry.

**Classification metrics**
- Confusion matrix: TP, FP, TN, FN.
- Accuracy = (TP + TN) / all. It is misleading when classes are imbalanced.
- Precision = TP / (TP + FP). "Of the positives I predicted, how many were right?" It matters when false positives are costly (spam filter that hides real email).
- Recall = TP / (TP + FN). "Of the real positives, how many did I find?" It matters when false negatives are costly (fraud, disease).
- F1 = the harmonic mean of precision and recall.
- AUC-ROC measures how well the model separates the classes at all thresholds.

**Regression metrics**
- MAE (mean absolute error), RMSE (root mean squared error, which punishes large errors), R² (variance explained).

**Business metrics**
- Cost per prediction, ROI, customer satisfaction, time saved.

<!-- deep:cert:start -->
### Deep dive: the ML lifecycle on AWS, step by step

Domain 1 questions often describe **one stage** of an ML project and ask which service or concept fits. Learn the lifecycle as a story.

**1. Business problem and success metric.** "Reduce churn by 10%" becomes "predict which customers will cancel in the next 30 days" — a binary classification. Decide the metric now: if missing a churner is costly, **recall** matters most.

**2. Data collection and preparation.** Data comes from S3, databases and logs. **AWS Glue** or **SageMaker Data Wrangler** clean and transform it. If labels are missing, **SageMaker Ground Truth** lets humans (your team or a workforce) label data, and can use active learning to label the easy items automatically. Features that several models reuse go into **SageMaker Feature Store** (online for low-latency inference, offline for training).

**3. Training and tuning.** A **training job** runs your algorithm on managed instances; **automatic model tuning** (hyperparameter optimization) tries many settings. **SageMaker Canvas** gives business users no-code models; **JumpStart** gives pre-trained models to start from.

**4. Evaluation.** Use the held-out test set. For classification: the confusion matrix, precision, recall, F1, AUC. For regression: MAE, RMSE, R². **SageMaker Clarify** checks bias before and after training and explains which features drove predictions.

**5. Deployment.** Real-time endpoints (low latency), serverless inference (spiky, can tolerate cold starts), asynchronous inference (large payloads, minutes), batch transform (whole datasets). **Model Registry** stores versions and approval status; **SageMaker Pipelines** automates the steps (MLOps).

**6. Monitoring.** **Model Monitor** detects data drift and quality drops in production; when drift appears, retrain with new data.

**Worked metric example.** 1,000 customers; 100 really churn. The model flags 120; 80 of them really churn. Precision = 80/120 = 67%. Recall = 80/100 = 80%. Accuracy can look high (e.g. 94%) even for a weak model when classes are imbalanced — the exam likes this trap.
<!-- deep:cert:end -->

### Self-check

1. A fraud model must catch as many frauds as possible. Which metric matters most?
2. 99% of transactions are not fraud. A model always predicts "not fraud." What is its accuracy, and why is it useless?
3. Which SageMaker feature detects bias in data and models?
4. Which service gives humans a way to label training data?
5. Which deployment option fits large inputs that take minutes to process?

<details><summary>Answers</summary>

1. Recall. 2. 99%; it never finds fraud (recall = 0). 3. SageMaker Clarify. 4. SageMaker Ground Truth. 5. Asynchronous inference.
</details>

---

## 3. Project — P1: ECR and RDS Postgres with pgvector

### Lab steps

1. Create `infra/modules/ecr` with an `aws_ecr_repository`:
   - `image_scanning_configuration { scan_on_push = true }`
   - `image_tag_mutability = "IMMUTABLE"`
   - A lifecycle policy that keeps the last 10 images.
2. Create `infra/modules/rds`:
   - `aws_db_subnet_group` on the private subnets.
   - `aws_security_group` that allows port 5432 only from the app security group (add it on Day 4; for now, from the VPC CIDR).
   - `aws_db_instance`: engine `postgres` (16 or later), class `db.t4g.micro`, 20 GB gp3, `storage_encrypted = true`, `publicly_accessible = false`, `manage_master_user_password = true` (the password goes to Secrets Manager).
3. Call both modules from `infra/envs/dev/main.tf`. Apply.
4. Enable pgvector. Connect from a short-lived bastion or a CloudShell VPC environment, then run:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   SELECT extversion FROM pg_extension WHERE extname = 'vector';
   ```
5. Cost note: `db.t4g.micro` is small. Stop the instance on days you do not use it (it starts again by itself after 7 days).

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Load balancing algorithms

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-1-load-balancing-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-1-load-balancing-algorithms.html)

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

### 4.2 Caching strategies

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-2-caching-strategies.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-2-caching-strategies.html)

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

---

## 5. DSA — Hashing patterns

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d02-hashing-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d02-hashing-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Many problems become easy once you **group** or **count** items with a hash map. Choose a good **key**: items that belong together must produce the same key (for anagrams, the sorted word or a 26-letter count tuple). For "top k" problems, counting is O(n), and **bucket sort** by frequency avoids a full O(n log n) sort: frequencies are between 1 and n, so make n+1 buckets.

**Spot it when**
- "Group …", "most frequent …", "top k …", "how many times …".
- A product/sum "except self" → think **prefix** and **suffix** values instead of division or nested loops.

**Walkthrough (Top K Frequent, nums = [1,1,1,2,2,3,4,4,4,4], k = 2).** Count: {1:3, 2:2, 3:1, 4:4}. Buckets by count: bucket[1]=[3], bucket[2]=[2], bucket[3]=[1], bucket[4]=[4]. Walk from the highest bucket: 4 → then 1 → we have k=2 → answer [4, 1].

**Template — counting + buckets**
```python
from collections import Counter
count = Counter(nums)
buckets = [[] for _ in range(len(nums) + 1)]
for x, c in count.items():
    buckets[c].append(x)
res = []
for c in range(len(buckets) - 1, 0, -1):
    for x in buckets[c]:
        res.append(x)
        if len(res) == k:
            return res
```

**Complexity.** O(n) time and space for counting + buckets. With a heap of size k: O(n log k). With a full sort: O(n log n).

**Common mistakes**
- Using a list as a dict key (not hashable) — convert to a `tuple`.
- For prefix/suffix products: an off-by-one at the ends; initialize with 1.
- Returning the counts instead of the elements.

**Practice**

**1. [Group Anagrams](https://leetcode.com/problems/group-anagrams/)** — *Hint:* the key is the sorted word (or a tuple of 26 counts).
<details><summary>Solution</summary>

```python
from collections import defaultdict
def groupAnagrams(strs):
    groups = defaultdict(list)
    for w in strs:
        key = [0] * 26
        for ch in w:
            key[ord(ch) - 97] += 1
        groups[tuple(key)].append(w)
    return list(groups.values())
```
O(n · L) time with the count key (L = word length); O(n · L log L) with `sorted(w)`.
</details>

**2. [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/)** — *Hint:* count, then bucket by count (the template above). Alternative: `heapq.nlargest(k, count, key=count.get)`.
<details><summary>Solution</summary>

Use the template above. O(n) time, O(n) space.
</details>

**3. [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/)** — *Hint:* answer[i] = (product of everything left of i) × (product of everything right of i). No division.
<details><summary>Solution</summary>

```python
def productExceptSelf(nums):
    n = len(nums)
    ans = [1] * n
    left = 1
    for i in range(n):
        ans[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= right
        right *= nums[i]
    return ans
```
O(n) time, O(1) extra space (the output does not count).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Load balancing algorithms; Caching strategies (explain each aloud in 1 minute)
- [ ] DSA (Hashing patterns): Group Anagrams, Top K Frequent Elements, Product of Array Except Self
<!-- extras-tasks:end -->
- [ ] Study EC2, ASG, ALB/NLB, S3 and the database choices
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: SQS queue with a DLQ
- [ ] AIF-C01 Domain 1: the ML lifecycle and the SageMaker services along it
- [ ] Learn the precision, recall, F1 and accuracy formulas and when to use each
- [ ] Answer the 5 self-check questions
- [ ] P1: ECR module with scan on push and a lifecycle policy
- [ ] P1: RDS module (private, encrypted, password in Secrets Manager)
- [ ] P1: enable the pgvector extension

## Resources

- AIF-C01 Domain 1 tasks: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01-domain1.html
- pgvector: https://github.com/pgvector/pgvector
- Elastic Load Balancing features: https://aws.amazon.com/elasticloadbalancing/features/
