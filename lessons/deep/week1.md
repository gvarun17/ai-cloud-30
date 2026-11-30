=== d01 interview ===
### Deep dive: follow one request through IAM and the VPC

Picture an ECS task in a private subnet that reads an object from S3. Two systems must say yes: the **network** (can the packets get there?) and **IAM** (is this identity allowed?).

**The network path.** The task's ENI has a private IP such as `10.0.11.25`. Its subnet's route table has no route to the internet gateway, so it is private. To reach S3, it has two options. (1) A route `0.0.0.0/0 → NAT gateway` in a public subnet: the NAT gateway changes the source IP to its own Elastic IP and sends the traffic out through the IGW. You pay per hour and per GB. (2) An **S3 gateway endpoint**: a route to the S3 prefix list goes to the endpoint, and traffic stays on the AWS network — free. On the way out, the task's **security group** must allow outbound 443. Security groups are stateful, so the reply is allowed back automatically. A **NACL** is stateless: it must allow outbound 443 **and** inbound ephemeral ports (1024–65535) for the reply. This is a classic interview trap.

**The identity path.** The task has a **task role**. The ECS agent gives the container temporary credentials from STS (they rotate automatically). The SDK signs the request with SigV4. S3 then evaluates: an **SCP** on the account (must not deny), the role's **identity policy** (must allow `s3:GetObject` on `arn:aws:s3:::docs-bucket/team-a/*`), the **bucket policy** (must not deny — and for cross-account access it must allow), the **VPC endpoint policy** (if used), and the **KMS key policy** if the object is encrypted with a customer-managed key. One explicit deny anywhere ends it.

**How to debug "AccessDenied" quickly.** Read the error message (AWS often names the policy type that denied: "explicit deny in a service control policy"). Check CloudTrail for the call: it shows the principal, the action and the error code. Use the IAM policy simulator for identity policies. Remember KMS: `s3:GetObject` succeeds only if the role can also `kms:Decrypt`.

**What a strong answer sounds like.** "First I check the network path: route table, SG, NACL, endpoint. Then the identity path: which principal, which policies apply, and whether there is an explicit deny — SCP, bucket policy, endpoint policy or KMS key policy."

=== d01 cert ===
### Deep dive: how AIF-C01 asks about AI and ML basics

AIF-C01 is not a math exam. It tests whether you can **match a business problem to the right type of AI and the right AWS service**, and whether you know the vocabulary. Most questions are short scenarios.

**Think in three questions for every scenario.**
1. *What kind of output is needed?* A category → classification. A number → regression. Groups with no labels → clustering. New text/images → generative AI. A ranked list of items → recommendation.
2. *Is there labeled data?* Yes → supervised. No → unsupervised (or self-supervised for foundation models). Learning from rewards → reinforcement learning.
3. *How much ML skill and control does the company want?* No ML team, common task → a ready-made AI service (Comprehend, Textract, Rekognition, Transcribe, Translate, Polly, Lex, Personalize, Forecast). Generative tasks → Bedrock. Custom models and full control → SageMaker.

**Worked example.** "A company wants to find unusual patterns in sensor data. There are no labels. Which approach?" → unsupervised learning, anomaly detection. "A bank wants to predict whether a loan will default, using 10 years of labeled loan data." → supervised classification. "A support team wants to extract the customer name and the order number from emails." → Comprehend (entity recognition) or an FM with a prompt — choose the **least effort** option the question asks for.

**Training vs inference shows up often.** Training = learning the weights (expensive, done once or periodically, batch). Inference = using the model to predict (every request, cost per call). Real-time inference needs a low-latency endpoint; batch inference scores large datasets on a schedule; asynchronous inference handles large payloads with a queue. If the question says "results needed overnight for millions of records", the answer is batch.

**When ML is the wrong tool.** If a fixed rule gives the right answer every time (tax rules, a fixed discount), or the result must be exactly explainable and deterministic, the exam expects "do not use ML".

=== d02 interview ===
### Deep dive: choosing compute, storage and a database for a real service

Take a concrete service: an order API with 2,000 requests/second at peak, 50 GB of order data that grows 5 GB a month, product images, and a nightly report.

**Compute.** The API is stateless and steady with daily peaks, so containers on **ECS Fargate** (or EC2 in an ASG) behind an **ALB** fit well. Target-tracking auto scaling keeps CPU around 50%. Use **Savings Plans** for the base load and let peaks run on demand. The nightly report is a batch job: run it on **Spot** capacity (it can retry if interrupted) or as an ECS scheduled task. Lambda fits spiky, short, event-driven work (image thumbnails after upload), but not long jobs (15-minute limit) or very steady high traffic, where per-request pricing costs more than containers.

**Storage.** Images go to **S3** (never the database), served through CloudFront. Lifecycle rules move old images to Standard-IA after 90 days. Block Public Access stays on; CloudFront uses Origin Access Control.

**Database.** Orders are relational (orders, items, payments) and need transactions → **Aurora PostgreSQL** with Multi-AZ. Reads are 10× writes → add a reader replica and send read-only queries (order history pages) to the reader endpoint. If one access pattern explodes later (for example a "track my order" status lookup at 50,000 reads/s), put that data in **DynamoDB** or a **cache** (ElastiCache) instead of scaling Aurora further.

**Decoupling.** "Order placed" → **SNS** fan-out to SQS queues for email, inventory and analytics, each with a DLQ. The API returns in 50 ms instead of waiting for all of them.

**Why interviewers like this answer.** Each choice has a reason tied to a requirement (stateless → containers; relational + transactions → Aurora; large files → S3; spiky events → Lambda; async work → queues). Always say the trade-off you accepted: "Aurora costs more than RDS, but it gives faster failover and up to 15 low-lag readers."

=== d02 cert ===
### Deep dive: the ML lifecycle on AWS, step by step

Domain 1 questions often describe **one stage** of an ML project and ask which service or concept fits. Learn the lifecycle as a story.

**1. Business problem and success metric.** "Reduce churn by 10%" becomes "predict which customers will cancel in the next 30 days" — a binary classification. Decide the metric now: if missing a churner is costly, **recall** matters most.

**2. Data collection and preparation.** Data comes from S3, databases and logs. **AWS Glue** or **SageMaker Data Wrangler** clean and transform it. If labels are missing, **SageMaker Ground Truth** lets humans (your team or a workforce) label data, and can use active learning to label the easy items automatically. Features that several models reuse go into **SageMaker Feature Store** (online for low-latency inference, offline for training).

**3. Training and tuning.** A **training job** runs your algorithm on managed instances; **automatic model tuning** (hyperparameter optimization) tries many settings. **SageMaker Canvas** gives business users no-code models; **JumpStart** gives pre-trained models to start from.

**4. Evaluation.** Use the held-out test set. For classification: the confusion matrix, precision, recall, F1, AUC. For regression: MAE, RMSE, R². **SageMaker Clarify** checks bias before and after training and explains which features drove predictions.

**5. Deployment.** Real-time endpoints (low latency), serverless inference (spiky, can tolerate cold starts), asynchronous inference (large payloads, minutes), batch transform (whole datasets). **Model Registry** stores versions and approval status; **SageMaker Pipelines** automates the steps (MLOps).

**6. Monitoring.** **Model Monitor** detects data drift and quality drops in production; when drift appears, retrain with new data.

**Worked metric example.** 1,000 customers; 100 really churn. The model flags 120; 80 of them really churn. Precision = 80/120 = 67%. Recall = 80/100 = 80%. Accuracy can look high (e.g. 94%) even for a weak model when classes are imbalanced — the exam likes this trap.

=== d03 interview ===
### Deep dive: debugging "the site is slow / unreachable" from the network up

When an interviewer says "users cannot reach the site", walk the layers in order and name the tool for each.

**1. DNS.** `dig app.example.com` — does it resolve, to the right IP, with what TTL? A wrong record or a stale cached answer after a migration is common. Check from several resolvers (`dig @8.8.8.8`). In Route 53, check the record, health checks and routing policy.

**2. Reachability and TCP.** `curl -v https://app.example.com` shows the IP it connects to, the TCP connect time, and the TLS handshake. "Connection timed out" points to the network (security groups, NACLs, routes, a load balancer with no healthy targets). "Connection refused" means the host answered but nothing listens on that port. `nc -zv host 443` tests the port alone.

**3. TLS.** `openssl s_client -connect host:443 -servername host` shows the certificate chain, expiry dates and the name. Expired certificates and missing intermediate certificates break some clients but not others. SNI matters when one IP serves many names.

**4. HTTP and the load balancer.** A 502 from an ALB means the target sent an invalid response or closed the connection (app crash, wrong port, keep-alive timeout shorter than the ALB's). A 503 means no healthy targets. A 504 means the target did not answer in time. ALB access logs and target health show which.

**5. The host (Linux).** On the instance or container: `top`/`vmstat` (CPU, run queue), `free -h` (memory, swap), `df -h` and `df -i` (disk and inodes), `ss -tulpn` (is the app listening, on which address — `127.0.0.1` vs `0.0.0.0` is a common mistake in containers), `journalctl -u app` or container logs (errors), `dmesg -T | grep -i oom` (the kernel killed the process).

**Worked example.** After a deploy, users get 502s. `curl -v` to the ALB works for TLS; the ALB shows targets "unhealthy". On a task, `ss -tulpn` shows the app listening on `127.0.0.1:8000`. The new Dockerfile changed the bind address. Fix: bind to `0.0.0.0`. Total time to root cause: a few minutes, because you followed the layers instead of guessing.

=== d03 cert ===
### Deep dive: how a foundation model turns a prompt into an answer

Domain 2 checks that you understand what an FM does well, what it does badly, and which knobs change its behavior.

**From prompt to tokens.** The model splits text into **tokens**. Prices, limits and latency are all in tokens: a 10-page document can be 5,000 tokens. The **context window** (for example 200k tokens) must hold the system prompt, the conversation, any retrieved documents and the answer.

**From tokens to meaning.** Each token becomes an **embedding** vector. The transformer's **self-attention** lets every token weigh every other token ("bank" next to "river" vs next to "loan"). Embeddings are also used on their own: to compare meaning (semantic search, RAG, clustering, recommendations).

**From meaning to output.** The model predicts a probability for every possible next token, picks one, adds it, and repeats. **Temperature** reshapes the probabilities: near 0 → almost always the most likely token (consistent, good for extraction and classification); higher → more variety (good for brainstorming). **Top-p** keeps only the most likely tokens whose probabilities add up to p. **Max tokens** caps the length and the cost. **Stop sequences** end the output early.

**Why hallucinations happen.** The model produces **likely** text, not **verified** text. If the fact is not in its training data or its context, it still writes something fluent. Exam answers that reduce hallucinations: RAG with trusted sources, lower temperature, instructions to say "I don't know", grounding checks (Guardrails), and human review for high-risk output.

**Choosing a model (exam pattern).** The "best" model is the **smallest/cheapest that meets the requirement**: modality (text, image, multimodal), context length, latency, language, cost, and whether it can be customized. Multimodal models handle text + images; diffusion models generate images; embedding models produce vectors, not text.

**Worked example.** "A company needs product descriptions with consistent style and wants the same output for the same input." → Bedrock text model, low temperature, a prompt template with examples (few-shot). "It must also follow the brand voice precisely across thousands of products." → consider fine-tuning after prompt engineering.

=== d04 interview ===
### Deep dive: what really happens in `terraform plan` and `docker build`

**Terraform.** `terraform plan` does three things. (1) **Refresh:** it asks the cloud APIs for the current state of every resource in the state file. (2) **Diff:** it compares three things — your code (desired), the state file (what Terraform thinks exists), and the refreshed real state. (3) **Plan:** it shows creates (+), updates in place (~), and **replacements (-/+)**. Replacements happen when you change an attribute the API cannot update (for example an RDS `identifier`, a subnet's CIDR) — always read them carefully; `prevent_destroy` and `create_before_destroy` protect critical resources.

State is the reason for **remote backends and locking**: if two people apply with different local state files, Terraform can create duplicates or delete things it thinks are gone. With an S3 backend, the state is shared, versioned (you can recover an older state) and locked during apply. Split state by **environment and layer** (network, data, apps): a small state is faster to plan and limits the blast radius of mistakes.

**Drift workflow.** Someone changed a security group in the console. `terraform plan` shows Terraform wants to change it back. Decide: is the console change right? Then put it in code (and `import` new resources). Is it wrong? Then apply to revert it. Prevent repeats with read-only console access in prod and SCPs.

**Docker.** `docker build` reads the Dockerfile step by step. Each instruction creates a **layer**; if the instruction and its inputs did not change, Docker reuses the cached layer. That is why you `COPY requirements.txt` and `pip install` **before** `COPY . .`: changing app code does not reinstall dependencies. **Multi-stage builds** compile or install in a big "build" image, then copy only the results into a small "runtime" image — a Python image can drop from ~1 GB to ~150 MB.

**Worked example.** A team's image is 1.4 GB and builds take 12 minutes on every commit. Fixes: a `.dockerignore` (exclude `.git`, tests, data); dependency files copied first (cache hits → 1-minute builds); a slim or distroless base; multi-stage to drop compilers; a non-root `USER`. Result: 180 MB, 90-second builds, fewer CVEs in the scan.

=== d04 cert ===
### Deep dive: choosing between prompting, RAG, fine-tuning and agents

Domain 3 is 28% of AIF-C01. Most questions describe a goal and ask for the **cheapest, simplest approach that works**. Learn this decision order.

**Step 1 — Prompt engineering (always first).** Clear instructions, a role, examples (few-shot), an output format, constraints. No training cost; changes are instant. Fits: format and tone, classification, extraction, summarization of text you pass in.

**Step 2 — RAG (when the model lacks your knowledge).** If answers must come from company documents, data that changes, or must cite sources, add retrieval. **Bedrock Knowledge Bases** does it managed: connect S3 (or other sources), it chunks, embeds (with an embedding model) and stores vectors (OpenSearch Serverless, Aurora pgvector, and others). At query time it retrieves relevant chunks and adds them to the prompt. No model weights change, so updating knowledge = re-syncing documents.

**Step 3 — Fine-tuning (when behavior, not knowledge, must change).** Labeled prompt/response pairs teach a consistent style, format or a narrow task. It costs training time and usually provisioned throughput to serve. It does **not** reliably add up-to-date facts.

**Step 4 — Continued pre-training (when the language of a domain is unusual).** Large amounts of **unlabeled** domain text (legal, medical) teach the model the vocabulary. The most expensive option of the four.

**Agents (when the task needs actions).** If the assistant must look up an order, call an API, or complete multi-step tasks, use **Agents for Amazon Bedrock**: the FM plans steps and calls action groups (Lambda functions described by OpenAPI schemas) and Knowledge Bases.

**Worked examples.** "Answer employee questions from HR policies updated monthly" → RAG. "Generate support replies in the company's exact tone and format" → prompt templates, then fine-tuning if needed. "Let customers check order status and request returns in chat" → an agent with action groups. "Summaries must be checked against a reference" → evaluate with ROUGE / Bedrock model evaluation.

**Prompt attacks to recognize.** Prompt injection ("ignore previous instructions…"), jailbreaking (role-play to bypass rules), prompt leaking (revealing the system prompt), and poisoning (bad data in training or the RAG index). Defenses: Guardrails, input validation, least-privilege tools, and keeping instructions separate from user data.

=== d05 interview ===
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

=== d05 cert ===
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

=== d06 interview ===
### Deep dive: designing a secure pipeline from commit to production

Here is the pipeline you should be able to describe, with the reason for each stage.

**On every pull request:** unit tests and linting (fast feedback), **SAST** (CodeQL/Semgrep: insecure code patterns), **dependency scanning** (known CVEs in libraries), **secret scanning** (gitleaks: a key committed by mistake), **IaC scanning** (Checkov/tfsec: an open security group, an unencrypted bucket), and `terraform plan` posted as a comment. A reviewer approves; branch protection blocks merges that fail checks.

**On merge to main:** build the image **once**, tag it with the commit SHA, scan it (Trivy/Inspector), generate an **SBOM**, **sign** it (cosign/Notation), push to ECR with immutable tags. Authenticate to AWS with **OIDC**: GitHub issues a short-lived token; STS exchanges it for temporary credentials of a role whose trust policy allows only this repo and branch. No stored keys.

**Deploy:** dev automatically → staging automatically with integration tests → prod with a manual approval (GitHub environment protection) or automated checks. In production use **progressive delivery**: canary 5% → watch error rate and latency against the SLO for 10 minutes → 50% → 100%, with **automatic rollback** on alarm (CodeDeploy, Argo Rollouts). Admission control in the cluster can require signed images from your registry only.

**Secrets:** the app reads them at runtime from Secrets Manager/SSM through its task role — never baked into images or stored in plain environment files in git.

**Worked incident: a leaked key.** Within 15 minutes: deactivate the key (do not delete yet — keep it for investigation), check CloudTrail for what it did (look for new users, keys, instances in unusual regions), remove anything created, rotate any secrets it could read, then remove the key from git history and **replace the pattern**: move that workload to OIDC/roles so that there is no key to leak.

**Shared responsibility in one line:** AWS secures the infrastructure of the cloud; you secure your identities, data, configuration and code in it — and the line moves toward AWS as you use more managed services.

=== d06 cert ===
### Deep dive: responsible AI and governance as the exam frames them

Domains 4 and 5 are 28% of the exam together. The questions are practical: a risk is described, and you choose the AWS tool or practice that addresses it.

**Bias and fairness.** Bias usually comes from the **data**: a hiring model trained on past hires repeats past patterns; a voice model trained mostly on one accent works worse for others. Detect it **before training** (data imbalance) and **after training** (different error rates across groups) with **SageMaker Clarify**. Fix it with more representative data, re-sampling, and monitoring in production (**Model Monitor** with Clarify bias drift).

**Explainability and transparency.** Regulated decisions (loans, insurance) need explanations. Clarify gives feature importance (SHAP) per prediction. Simpler models (linear, trees) are easier to explain than deep networks — a real trade-off with accuracy. Document intended use, limits and evaluation results in **SageMaker Model Cards**; AWS publishes **AI Service Cards** for its own services.

**Human oversight.** **Amazon A2I** sends low-confidence predictions (for example a Textract field with confidence < 80%) to human reviewers, and records their decisions.

**Safety for GenAI.** **Guardrails for Amazon Bedrock**: content filters (hate, violence, sexual, misconduct, prompt attacks), denied topics, word filters, PII masking/blocking, and **contextual grounding** checks to catch answers not supported by the source.

**Security and privacy.** Encrypt data with **KMS**, keep traffic private with **VPC endpoints (PrivateLink)**, use least-privilege **IAM**, find PII in training data with **Macie**, and know that Bedrock does not use your prompts to train the base models. Watch for threats: prompt injection, data poisoning, model inversion/extraction.

**Governance and compliance.** **CloudTrail** (who called which API), **AWS Config** (configuration history and rules), **Audit Manager** (collect evidence for audits), **Artifact** (AWS's compliance reports), **Trusted Advisor** and **Inspector**. Data governance means knowing data **lineage** (where training data came from), retention, residency and access logging.

**Worked example.** "A bank's model rejects more applicants from one region; regulators ask why." → Clarify to measure bias and explain features, Model Cards to document, A2I for human review of borderline cases, CloudTrail/Config/Audit Manager for evidence.

=== d07 interview ===
### Deep dive: turning SLOs into alerts, and finding 30% in cloud savings

**SLOs in practice.** Start from the user: "checkout succeeds quickly". SLI = good requests / all requests, where good = HTTP status < 500 and latency < 300 ms. SLO = 99.9% over 30 days. Error budget = 0.1% = about 43 minutes of full outage, or many more minutes of partial failure. Decisions follow from the budget: if half is used in the first week, slow down risky releases.

**Burn-rate alerts.** Alerting on "CPU > 80%" pages people for things users do not feel. Alert on how fast the error budget burns instead. A burn rate of 1 uses the budget exactly in 30 days. A **fast-burn** alert (burn rate ~14 over 1 hour, confirmed over 5 minutes) catches outages — it would use 2% of the budget per hour. A **slow-burn** alert (burn rate ~6 over 6 hours) catches smaller ongoing problems. Both are symptom-based and actionable, with a runbook link. Non-urgent signals become tickets.

**Using the three signals together.** The burn-rate alert fires (metrics). You open a slow **trace** for checkout and see 2 s spent in the payments call. You jump to the **logs** for that trace ID and see "connection pool exhausted". Metrics told you *that*, traces told you *where*, logs told you *why*.

**Finding 30% savings — a method, not a guess.**
1. **Visibility:** Cost Explorer by service, then by tag (team/service). Without tags, you cannot assign cost.
2. **Biggest items first.** Typical findings: idle or oversized instances (Compute Optimizer), dev environments running nights and weekends, NAT gateway data processing (fix with VPC endpoints for S3/ECR/DynamoDB), cross-AZ chatter, gp2 volumes (→ gp3, ~20% cheaper), unattached EBS volumes and old snapshots, CloudWatch Logs with infinite retention, no Savings Plans for the steady base.
3. **Commitments last:** buy Savings Plans after rightsizing, or you commit to waste.
4. **Unit cost:** show cost per 1,000 orders before and after, so the savings are real and not just less traffic.

**Worked example.** A ₹10 lakh/month bill: dev schedules (−8%), rightsizing (−9%), NAT → endpoints (−5%), gp3 + snapshot cleanup (−3%), log retention (−3%), Savings Plans on the remaining base (−10% of what is left) → about 33% total, with no user impact.

=== d07 cert ===
### Deep dive: how to review a practice exam so that your score really goes up

Taking practice exams helps only if the review is deep. Use this method today.

**1. Review every question, not only the wrong ones.** For a right answer you guessed, write it down as if it were wrong. For each question, explain in one sentence why the right option is right **and** why each wrong option is wrong. Wrong options are often real services used for a different job — learning them teaches you a second question for free.

**2. Classify each mistake.** *Knowledge gap* (you did not know what Clarify does) → study that topic. *Misread* (you missed "LEAST operational overhead") → slow down and underline requirement words. *Confusion between two services* → add the pair to your comparison table. *Overthinking* (you picked a complex custom solution when a managed service was enough) → remember AWS exams favour managed services when the question says "least effort".

**3. Count by domain.** Compare your errors with the domain weights: an error rate of 40% in Domain 3 (28% of the exam) costs far more than 40% in Domain 5 (14%). Spend Days 8–10 in that order.

**4. Learn the question patterns.** Requirement words decide the answer:
- "least operational overhead / no ML expertise" → managed AI service or Bedrock;
- "custom model / full control" → SageMaker;
- "company data / up to date / cite sources" → RAG / Knowledge Bases;
- "consistent output" → lower temperature;
- "harmful content / PII in responses" → Guardrails;
- "explain predictions / detect bias" → Clarify;
- "human review" → A2I;
- "audit / compliance reports" → CloudTrail / Artifact / Audit Manager.

**5. Re-test.** On Day 9, take a new set. Your target is 80%+. If one domain stays weak, read the official exam guide's task statements for it and do 20 targeted questions.
