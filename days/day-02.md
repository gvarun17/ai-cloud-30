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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Load balancing algorithms

- **What:** Round robin (each server in turn), least connections (the server with fewest active requests), weighted (bigger servers get more), IP hash / consistent hashing (the same client goes to the same server).
- **When / trade-off:** Least connections fits long or uneven requests. Hashing gives stickiness for caches but can make hot spots.
- **Say it in an interview:** "For uneven request times I prefer least outstanding requests, which ALB supports."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-1-load-balancing-algorithms.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-1-load-balancing-algorithms.html)

### 4.2 Caching strategies

- **What:** Cache-aside: the app reads the cache, and on a miss reads the DB and fills the cache. Write-through: write the cache and the DB together. Write-back: write the cache now, the DB later.
- **When / trade-off:** Cache-aside is the default and simple. Write-through keeps the cache fresh but slows writes. Write-back is fast but can lose data. Always plan TTLs and invalidation.
- **Say it in an interview:** "I use cache-aside with a TTL, and delete the key on update to avoid stale reads."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d02-2-caching-strategies.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d02-2-caching-strategies.html)

---

## 5. DSA — Hashing patterns

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d02-hashing-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d02-hashing-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Group by a key (sorted string, character count tuple).
- Counting with `collections.Counter`; top-k with a heap or bucket sort.
- Prefix and suffix products avoid division.

**Practice**

| Problem | Level |
| --- | --- |
| [Group Anagrams](https://leetcode.com/problems/group-anagrams/) | Medium |
| [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | Medium |
| [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | Medium |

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
