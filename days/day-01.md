# Day 01 — Mon 30 Nov — IAM and VPC · Book exams · P1 setup

> Week 1: Cloud core + platform · AIF-C01 exam in 10 days

## Time blocks

| Time | Block |
| --- | --- |
| 11:30–12:00 | Book the 3 exams |
| 12:00–13:00 | Read the AIF-C01 exam guide |
| 14:00–16:30 | Project: P1 setup |
| 16:30–18:00 | Interview prep: IAM and VPC |
| 20:00–21:00 | Certification: AI and ML basics |

---

## 1. Interview prep — IAM and VPC

### What to know

**IAM building blocks**
- **Users** are long-term identities for people. Avoid them for workloads.
- **Groups** hold users. Attach policies to groups, not to single users.
- **Roles** are identities that are assumed. They give temporary credentials through STS. Use roles for EC2, Lambda, ECS tasks, CI/CD (OIDC) and cross-account access.
- **Policies** are JSON documents with `Effect`, `Action`, `Resource` and optional `Condition`.

**Policy types (know all of these)**
- Identity-based policies attach to users, groups and roles.
- Resource-based policies attach to resources (S3 bucket policy, KMS key policy, SQS queue policy). They have a `Principal` element.
- Permission boundaries set the maximum permissions an identity can get.
- Service Control Policies (SCPs) in AWS Organizations set the maximum for a whole account. They never grant permissions.
- Session policies limit an assumed-role session.

**How AWS evaluates a request**
1. An explicit `Deny` anywhere wins.
2. Then SCPs, permission boundaries and session policies must all allow the action.
3. Then an identity-based or resource-based policy must allow it.
4. If nothing allows it, the default is an implicit deny.

**Least privilege in practice**
- Start with no permissions. Add actions from the real access pattern.
- Use IAM Access Analyzer to generate policies from CloudTrail activity.
- Use conditions: `aws:SourceIp`, `aws:PrincipalOrgID`, `aws:RequestedRegion`, `s3:prefix`.
- Use tags with ABAC (attribute-based access control) when teams grow.

**VPC building blocks**
- A **VPC** is a private network in one region with a CIDR block (for example `10.0.0.0/16`).
- A **subnet** lives in one Availability Zone. "Public" means its route table has a route to an Internet Gateway (IGW).
- A **NAT gateway** sits in a public subnet. It lets private subnets make outbound connections. It costs money every hour and per GB.
- **Route tables** decide where traffic goes. Each subnet has one route table.
- **VPC endpoints:** gateway endpoints (S3 and DynamoDB, free) and interface endpoints (PrivateLink, an ENI with a private IP, paid per hour).
- **Peering** connects two VPCs 1:1. It is not transitive.
- **Transit Gateway** is a hub that connects many VPCs and on-premises networks. Use it when you have more than a few VPCs.

**Security groups vs NACLs**

| | Security group | NACL |
| --- | --- | --- |
| Level | ENI / instance | Subnet |
| State | Stateful (return traffic allowed) | Stateless (allow both directions) |
| Rules | Allow only | Allow and deny |
| Order | All rules evaluated | Lowest rule number first |
| Typical use | Main control | Block a bad IP range at subnet level |

<!-- deep:interview:start -->
### Deep dive: follow one request through IAM and the VPC

Picture an ECS task in a private subnet that reads an object from S3. Two systems must say yes: the **network** (can the packets get there?) and **IAM** (is this identity allowed?).

**The network path.** The task's ENI has a private IP such as `10.0.11.25`. Its subnet's route table has no route to the internet gateway, so it is private. To reach S3, it has two options. (1) A route `0.0.0.0/0 → NAT gateway` in a public subnet: the NAT gateway changes the source IP to its own Elastic IP and sends the traffic out through the IGW. You pay per hour and per GB. (2) An **S3 gateway endpoint**: a route to the S3 prefix list goes to the endpoint, and traffic stays on the AWS network — free. On the way out, the task's **security group** must allow outbound 443. Security groups are stateful, so the reply is allowed back automatically. A **NACL** is stateless: it must allow outbound 443 **and** inbound ephemeral ports (1024–65535) for the reply. This is a classic interview trap.

**The identity path.** The task has a **task role**. The ECS agent gives the container temporary credentials from STS (they rotate automatically). The SDK signs the request with SigV4. S3 then evaluates: an **SCP** on the account (must not deny), the role's **identity policy** (must allow `s3:GetObject` on `arn:aws:s3:::docs-bucket/team-a/*`), the **bucket policy** (must not deny — and for cross-account access it must allow), the **VPC endpoint policy** (if used), and the **KMS key policy** if the object is encrypted with a customer-managed key. One explicit deny anywhere ends it.

**How to debug "AccessDenied" quickly.** Read the error message (AWS often names the policy type that denied: "explicit deny in a service control policy"). Check CloudTrail for the call: it shows the principal, the action and the error code. Use the IAM policy simulator for identity policies. Remember KMS: `s3:GetObject` succeeds only if the role can also `kms:Decrypt`.

**What a strong answer sounds like.** "First I check the network path: route table, SG, NACL, endpoint. Then the identity path: which principal, which policies apply, and whether there is an explicit deny — SCP, bucket policy, endpoint policy or KMS key policy."
<!-- deep:interview:end -->

### Questions to answer aloud

1. A Lambda function gets `AccessDenied` on `s3:GetObject`. The role has the permission. What else can block it? (Bucket policy deny, SCP, KMS key policy, VPC endpoint policy, permission boundary.)
2. What is the difference between an SCP and a permission boundary?
3. Why should CI/CD use OIDC and not IAM user access keys?
4. A private EC2 instance cannot reach the internet. List the checks in order.
5. When do you choose Transit Gateway over VPC peering?
6. Why is a NACL stateless a problem for ephemeral ports?

### Mini-lab (30 minutes)

1. In the IAM console, use the **policy simulator** to test a policy that allows `s3:GetObject` on one prefix only.
2. Add an explicit `Deny` for one object and run the simulator again. See that the deny wins.

---

## 2. Certification — book exams + AI and ML basics

### Book the exams

- **AIF-C01:** AWS Certification account → Schedule exam → Pearson VUE → Thu 10 Dec, morning slot.
- **AIP-C01:** same flow → Tue 29 Dec, morning slot.
- **AI-300:** Microsoft Learn → AI-300 exam page → Schedule with Pearson VUE → Thu 17 Dec, morning slot.

### AIF-C01 exam facts

- 65 questions (50 scored, 15 unscored). 90 minutes. Pass mark 700 out of 1,000.
- Domains: Fundamentals of AI and ML (20%), Fundamentals of GenAI (24%), Applications of Foundation Models (28%), Responsible AI (14%), Security, Compliance and Governance (14%).

### What to know — AI and ML basics

**AI, ML, deep learning, GenAI**
- AI is the broad goal: machines that do tasks that need human-like intelligence.
- ML is one way to do AI. The system learns patterns from data instead of hand-written rules.
- Deep learning is ML with neural networks of many layers. It works well on images, audio and text.
- Generative AI is deep learning that makes new content. Large foundation models make it possible.

**Types of learning**
- **Supervised:** labeled data. Classification predicts a category (spam / not spam). Regression predicts a number (house price).
- **Unsupervised:** no labels. Clustering (customer groups), dimensionality reduction, anomaly detection.
- **Reinforcement:** an agent acts, gets a reward or penalty, and learns a policy. Used in robotics, games and RLHF for LLMs.
- **Self-supervised:** the data makes its own labels (predict the next word). This is how LLMs pre-train.

**Data words**
- Structured (tables) vs unstructured (text, images, audio).
- Labeled vs unlabeled.
- Features (inputs) and label (target).
- Train / validation / test split. Train on the first, tune on the second, report on the third.

**Training vs inference**
- Training learns the model weights. It uses a lot of compute and runs as batch jobs.
- Inference uses the trained model. Real-time (low latency, one request), batch (large sets on a schedule), asynchronous (large payloads, queued).

**Fit problems**
- Overfitting: high training score, low test score. Fix: more data, regularization, simpler model, early stopping.
- Underfitting: low on both. Fix: more features, a more complex model, train longer.
- Bias = error from wrong assumptions (underfit). Variance = sensitivity to the training data (overfit).

**When NOT to use ML**
- Simple rules solve it.
- Too little or poor-quality data.
- You must explain every decision exactly, or the result must be deterministic.
- The cost is higher than the benefit.

**AWS AI services (ready to use, no ML skill needed)**

| Need | Service |
| --- | --- |
| Images and video | Rekognition |
| Text insights (sentiment, entities, PII) | Comprehend |
| Speech to text | Transcribe |
| Text to speech | Polly |
| Translation | Translate |
| Text and tables from documents | Textract |
| Chatbots | Lex |
| Enterprise search | Kendra |
| Recommendations | Personalize |
| Forecasting | Forecast |
| Foundation models by API | Bedrock |
| Build, train and deploy your own models | SageMaker |

<!-- deep:cert:start -->
### Deep dive: how AIF-C01 asks about AI and ML basics

AIF-C01 is not a math exam. It tests whether you can **match a business problem to the right type of AI and the right AWS service**, and whether you know the vocabulary. Most questions are short scenarios.

**Think in three questions for every scenario.**
1. *What kind of output is needed?* A category → classification. A number → regression. Groups with no labels → clustering. New text/images → generative AI. A ranked list of items → recommendation.
2. *Is there labeled data?* Yes → supervised. No → unsupervised (or self-supervised for foundation models). Learning from rewards → reinforcement learning.
3. *How much ML skill and control does the company want?* No ML team, common task → a ready-made AI service (Comprehend, Textract, Rekognition, Transcribe, Translate, Polly, Lex, Personalize, Forecast). Generative tasks → Bedrock. Custom models and full control → SageMaker.

**Worked example.** "A company wants to find unusual patterns in sensor data. There are no labels. Which approach?" → unsupervised learning, anomaly detection. "A bank wants to predict whether a loan will default, using 10 years of labeled loan data." → supervised classification. "A support team wants to extract the customer name and the order number from emails." → Comprehend (entity recognition) or an FM with a prompt — choose the **least effort** option the question asks for.

**Training vs inference shows up often.** Training = learning the weights (expensive, done once or periodically, batch). Inference = using the model to predict (every request, cost per call). Real-time inference needs a low-latency endpoint; batch inference scores large datasets on a schedule; asynchronous inference handles large payloads with a queue. If the question says "results needed overnight for millions of records", the answer is batch.

**When ML is the wrong tool.** If a fixed rule gives the right answer every time (tax rules, a fixed discount), or the result must be exactly explainable and deterministic, the exam expects "do not use ML".
<!-- deep:cert:end -->

### Self-check

1. A model predicts next month's sales. Which ML task is this?
2. Training accuracy 99%, test accuracy 70%. What is the problem? Two fixes?
3. You want customer groups and have no labels. Which learning type?
4. Which service extracts text and tables from scanned invoices?
5. Give one case where a rules-based system is better than ML.

<details><summary>Answers</summary>

1. Regression. 2. Overfitting; more data, regularization. 3. Unsupervised (clustering). 4. Textract. 5. A fixed tax calculation.
</details>

---

## 3. Project — P1 setup

Code is in [`projects/p1-rag-platform-aws`](../projects/p1-rag-platform-aws).

### Lab steps

1. Install Terraform 1.10 or later and the AWS CLI. Run `aws sts get-caller-identity` to check your credentials.
2. Create the public GitHub repo `rag-platform-aws`. Copy the `projects/p1-rag-platform-aws` folder into it.
3. Bootstrap (local state, one time):
   ```bash
   cd infra/bootstrap
   terraform init
   terraform apply -var="state_bucket_name=<unique>-tf-state" -var="alert_email=<you@example.com>"
   ```
4. Confirm the budget alert email from AWS.
5. Put the bucket name in `infra/envs/dev/main.tf`.
6. Create the VPC:
   ```bash
   cd ../envs/dev
   terraform fmt -recursive && terraform validate
   terraform init && terraform plan && terraform apply
   ```
7. In the console, check: 2 public subnets, 2 private subnets, 1 IGW, the S3 gateway endpoint, and no NAT gateway.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Vertical vs horizontal scaling

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d01-1-vertical-vs-horizontal-scaling.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d01-1-vertical-vs-horizontal-scaling.html)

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

### 4.2 Stateless services

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d01-2-stateless-services.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d01-2-stateless-services.html)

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

---

## 5. DSA — Big-O and arrays + hash maps

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d01-big-o-and-arrays-hash-maps.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d01-big-o-and-arrays-hash-maps.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Big-O describes how the work grows as the input size *n* grows. O(n) doubles when *n* doubles; O(n²) grows four times. A **hash map** (Python `dict`) and a **hash set** (`set`) find, add and delete items in **O(1) on average**: the key is hashed straight to a bucket, with no search. The main trick of this week: **trade memory for time** — store what you have already seen, so you never search for it again.

**Spot it when**
- "Find a pair / a duplicate / a complement."
- "Have we seen this before?"
- A nested loop (O(n²)) compares every item with every other item → a set or map usually makes it O(n).

**Walkthrough (Two Sum, nums = [3, 8, 2, 11, 7], target = 9).** For each number x, the partner we need is `9 − x`. i=0: x=3, need 6, not seen → store 3→0. i=1: x=8, need 1 → store 8→1. i=2: x=2, need 7 → store 2→2. i=3: x=11, need −2 → store. i=4: x=7, need 2 → **2 is in the map at index 2** → answer [2, 4]. One pass.

**Template**
```python
seen = {}                      # value -> index (or a set if you only need membership)
for i, x in enumerate(nums):
    if WANTED(x) in seen:      # check before you add (avoids pairing x with itself)
        return ...
    seen[x] = i
```

**Complexity.** Time O(n), space O(n). The brute force (two loops) is O(n²) time, O(1) space — say this trade-off out loud.

**Common mistakes**
- Adding x to the map **before** checking → pairing an item with itself (target 6, x = 3).
- Forgetting that dict lookups are O(1) *average*; worst case O(n) with bad hashing (rarely matters in interviews, but good to mention).
- Sorting first and losing the original indexes.

**Practice**

**1. [Two Sum](https://leetcode.com/problems/two-sum/)** — *Hint:* store each value's index; look for `target − x`.
<details><summary>Solution</summary>

```python
def twoSum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
```
O(n) time, O(n) space.
</details>

**2. [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/)** — *Hint:* a set; if x is already in it, you found a duplicate.
<details><summary>Solution</summary>

```python
def containsDuplicate(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False          # or: return len(set(nums)) != len(nums)
```
O(n) time, O(n) space.
</details>

**3. [Valid Anagram](https://leetcode.com/problems/valid-anagram/)** — *Hint:* two strings are anagrams if every character appears the same number of times.
<details><summary>Solution</summary>

```python
from collections import Counter
def isAnagram(s, t):
    return len(s) == len(t) and Counter(s) == Counter(t)
```
O(n) time; O(1) space for a fixed alphabet (26 letters). Sorting both strings also works in O(n log n).
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Vertical vs horizontal scaling; Stateless services (explain each aloud in 1 minute)
- [ ] DSA (Big-O and arrays + hash maps): Two Sum, Contains Duplicate, Valid Anagram
<!-- extras-tasks:end -->
- [ ] Book AIF-C01 (Thu 10 Dec), AI-300 (Thu 17 Dec), AIP-C01 (Tue 29 Dec)
- [ ] Read the AIF-C01 exam guide and note the 5 domain weights
- [ ] Study AI and ML basics and answer the 5 self-check questions
- [ ] Study IAM policy evaluation and VPC components
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: IAM policy simulator with an explicit deny
- [ ] P1: create the GitHub repo
- [ ] P1: bootstrap the state bucket and the budget alarm, and confirm the email
- [ ] P1: apply the dev VPC with Terraform
- [ ] Add weak answers to `weak-answers.md`

## Resources

- AIF-C01 exam guide: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html
- IAM policy evaluation logic: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
- VPC user guide: https://docs.aws.amazon.com/vpc/latest/userguide/
