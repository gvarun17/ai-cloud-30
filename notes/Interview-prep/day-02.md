# Day 02 — compute, storage and databases

> [← Day 01](day-01.md) · [Day 02 plan](../daily-plan/day-02.md) · [Day 03 →](day-03.md) · [Interview prep index](README.md)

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

### Deep dive: choosing compute, storage and a database for a real service

Take a concrete service: an order API with 2,000 requests/second at peak, 50 GB of order data that grows 5 GB a month, product images, and a nightly report.

**Compute.** The API is stateless and steady with daily peaks, so containers on **ECS Fargate** (or EC2 in an ASG) behind an **ALB** fit well. Target-tracking auto scaling keeps CPU around 50%. Use **Savings Plans** for the base load and let peaks run on demand. The nightly report is a batch job: run it on **Spot** capacity (it can retry if interrupted) or as an ECS scheduled task. Lambda fits spiky, short, event-driven work (image thumbnails after upload), but not long jobs (15-minute limit) or very steady high traffic, where per-request pricing costs more than containers.

**Storage.** Images go to **S3** (never the database), served through CloudFront. Lifecycle rules move old images to Standard-IA after 90 days. Block Public Access stays on; CloudFront uses Origin Access Control.

**Database.** Orders are relational (orders, items, payments) and need transactions → **Aurora PostgreSQL** with Multi-AZ. Reads are 10× writes → add a reader replica and send read-only queries (order history pages) to the reader endpoint. If one access pattern explodes later (for example a "track my order" status lookup at 50,000 reads/s), put that data in **DynamoDB** or a **cache** (ElastiCache) instead of scaling Aurora further.

**Decoupling.** "Order placed" → **SNS** fan-out to SQS queues for email, inventory and analytics, each with a DLQ. The API returns in 50 ms instead of waiting for all of them.

**Why interviewers like this answer.** Each choice has a reason tied to a requirement (stateless → containers; relational + transactions → Aurora; large files → S3; spiky events → Lambda; async work → queues). Always say the trade-off you accepted: "Aurora costs more than RDS, but it gives faster failover and up to 15 low-lag readers."

### Questions to answer aloud

1. Your web app has traffic spikes at 09:00 every weekday. How do you scale?
2. RDS Multi-AZ vs read replica: which one gives HA, and which one gives read scale?
3. Design a DynamoDB key for an orders table that is queried by customer and by date.
4. When do you use SQS between two services? What is a DLQ for?
5. Cut S3 cost for logs that are read often for 30 days and rarely after that.
6. When is Lambda a bad choice?

### Mini-lab (30 minutes)

Create an SQS queue with a DLQ (maxReceiveCount = 3). Send a message, receive it 3 times without deleting it, and see it move to the DLQ.
