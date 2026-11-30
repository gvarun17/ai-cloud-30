=== d22-1 ===
**The problem.** In a design interview you must size the system before you choose parts: how many servers, how much storage, can one database handle it? Interviewers expect quick, rounded estimates, not exact math.

**How it works — the method**
1. **Users → requests:** DAU × actions per user per day = requests/day.
2. **Requests/day → per second:** divide by ~100,000 (1 day = 86,400 s). Peak = 2–3× average (more for spiky products).
3. **Read/write split:** for example 10:1.
4. **Storage:** new items/day × size × retention (+ replication factor, + indexes ~30%).
5. **Bandwidth:** RPS × payload size.
6. **Servers:** peak RPS / RPS per server (measured or assumed), + headroom for one AZ failure.
7. **Memory for cache:** hot fraction of the data (often 20%) × item size.

**Useful numbers:** 1M/day ≈ 12/s · 100M/day ≈ 1,200/s · 1 KB × 1M = 1 GB · 1 year ≈ 3.2 × 10⁷ s.

**Worked example — a photo-sharing app.** 10M DAU; each user views 50 photos and uploads 0.2 a day; photo = 500 KB, thumbnail = 20 KB.
- Reads: 500M/day ≈ 6,000/s average, ~15,000/s peak. Writes: 2M uploads/day ≈ 23/s.
- Storage: 2M × 520 KB ≈ 1 TB/day ≈ 365 TB/year (S3 with lifecycle tiers, not a DB).
- Egress: 15,000/s × 20 KB (mostly thumbnails) ≈ 300 MB/s at peak → a CDN is required.
- Metadata DB: 2M rows/day, ~1 KB each = 2 GB/day — fine for one DB with read replicas or DynamoDB.

**On AWS / Azure**
- Translate the estimates into choices: S3/Blob for large objects, CloudFront/Front Door for egress, DynamoDB/Cosmos DB for very high key-value rates, Aurora/Azure SQL for relational data.
- Check service limits (for example Lambda concurrency, API Gateway RPS quotas) against your peaks.

**Trade-offs and common mistakes**
- Mistake: spending 10 minutes on precise math. Round to powers of 10 and move on.
- Mistake: forgetting peaks, replication (×3), or indexes.
- Mistake: not using the estimate — say what it implies ("1 TB/day means object storage, not a database").

**Interview Q&A**
- *Q: 50M DAU, each sending 20 messages a day. Writes per second?* A: 1B/day ≈ 12,000/s average, ~30,000/s peak — too much for one SQL primary, so partition (for example by conversation ID) or use a store built for high write rates.
- *Q: Why estimate at all?* A: The numbers decide the architecture: one box vs sharding, DB vs object storage, whether a CDN or cache is needed.

=== d22-2 ===
**The problem.** Teams pick a database first ("we use Postgres" or "we use DynamoDB") and fit the data later. The right model comes from **how the data is read and written**.

**How it works**
1. **List the access patterns** with their rates and latency needs. Example: get order by ID (high), list a customer's orders newest first (high), list orders by status for ops (low), monthly revenue report (rare).
2. **Relational (SQL) model:** normalize into tables, add indexes for the patterns, use joins and transactions. Best when patterns change often or ad-hoc queries are needed.
3. **NoSQL key-value/document model (DynamoDB):** design **keys** for each pattern; denormalize; often a **single-table design**:
   - `PK = CUSTOMER#42`, `SK = ORDER#2026-11-30#9001` → one query returns a customer's orders sorted by date.
   - `PK = ORDER#9001`, `SK = ITEM#1..n` → an order with its items.
   - A **GSI** on `status` for the ops pattern.
4. Send rare analytics to a warehouse (Redshift/Athena/Synapse), not the OLTP store.

**Worked example.** An orders system with 30,000 reads/s for "my orders" and 2,000 writes/s.
- SQL: `orders(customer_id, created_at)` index; read replicas for the read load; joins with items. Works well up to large scale; flexible.
- DynamoDB: the key design above; each page is one `Query` with predictable single-digit ms latency at any scale, no connection limits; but a new pattern ("orders by product") needs a new GSI or a stream to another store.

**On AWS / Azure**
- RDS/Aurora, DynamoDB (on-demand or provisioned, GSIs, Streams), DocumentDB; Azure SQL, Cosmos DB (choose the partition key carefully), Table Storage.
- Use DynamoDB Streams / CDC to feed search and analytics stores.

**Trade-offs and common mistakes**
- SQL: flexible and familiar; scaling writes needs work.
- NoSQL: massive scale and predictable latency; rigid for new queries; data duplication.
- Mistake: designing DynamoDB tables like SQL tables (one per entity, then "joins" in code).
- Mistake: a low-cardinality partition key (`status`) → hot partitions.

**Interview Q&A**
- *Q: SQL or NoSQL for this design?* A: I list the access patterns first. If they are known, simple and at very high scale, DynamoDB with keys per pattern; if they are relational, changing, or need transactions across entities, SQL.
- *Q: What is a single-table design?* A: Several entity types in one DynamoDB table, with generic PK/SK attributes shaped so that each access pattern is one Query, avoiding joins.

=== d23-1 ===
**The problem.** One region can fail (rarely, but it happens), and users far from your region have high latency. Active-active runs the full system in two or more regions, all serving traffic at once.

**How it works**
1. **Routing:** Route 53 latency-based routing or Global Accelerator sends each user to the nearest healthy region.
2. **Stateless tiers** run in each region (same image, same IaC).
3. **Data** is the hard part:
   - **Multi-writer:** DynamoDB global tables / Cosmos DB multi-region writes. Each region accepts writes; changes replicate in ~1 s; conflicts resolved by **last writer wins** (or custom logic).
   - **Single writer per key:** each user/tenant has a **home region** where their writes go; other regions serve reads. No conflicts.
   - **Single global writer:** Aurora Global Database — one writer region, readers elsewhere (failover promotes a reader). Simpler, but writes from far regions are slow.
4. **Failover:** health checks remove a failed region; the others already run and have the data, so RTO ≈ minutes or less; RPO ≈ the replication lag (~1 s).

**Worked example.** A global SaaS in eu-west-1 and us-east-1 with DynamoDB global tables.
- A user in Berlin writes a document in eu-west-1; it is in us-east-1 within ~1 s.
- The same document is edited in both regions within 1 s: last writer wins, so one edit is lost. Fix: route each document's writes to its home region, or use version checks (conditional writes) and merge.
- eu-west-1 has an outage: Route 53 health checks fail; EU users go to us-east-1 (with +80 ms latency) — no data restore needed.

**On AWS / Azure**
- DynamoDB global tables, Aurora Global Database, S3 Cross-Region Replication, Route 53/Global Accelerator, Application Recovery Controller.
- Cosmos DB multi-region writes, Azure Front Door, geo-replicated Azure SQL.

**Trade-offs and common mistakes**
- Cost about 2× and much more complexity (data conflicts, testing failovers, global uniqueness).
- Mistake: "active-active" stateless tiers in front of a single-region database — that is not active-active.
- Mistake: never testing failover. Do game days.

**Interview Q&A**
- *Q: How do you handle write conflicts in active-active?* A: Avoid them (home region per user or tenant), detect them (version numbers, conditional writes), or resolve them (LWW for low-value data, CRDTs for counters/sets, app merge logic).
- *Q: Active-active or warm standby?* A: Active-active for near-zero RTO and global latency; warm standby (Day 23 interview notes) when minutes of RTO are acceptable and cost matters.

=== d23-2 ===
**The problem.** Several nodes must agree on one value (who is the leader, what the next log entry is) even when some nodes fail or messages are delayed. If two nodes both believe they are the leader (**split brain**), data is corrupted.

**How it works — Raft, simplified**
1. Each node is a **follower**, **candidate** or **leader**. Time is divided into **terms** (1, 2, 3…).
2. Followers expect heartbeats from the leader. If none arrives within a random **election timeout** (for example 150–300 ms), a follower becomes a candidate, increases the term, votes for itself, and asks others for votes.
3. A node grants at most **one vote per term**, and only to a candidate whose log is at least as up to date as its own.
4. A candidate with votes from a **majority (quorum)** becomes leader and sends heartbeats.
5. **Log replication:** clients send writes to the leader; it appends them to its log, sends them to followers, and **commits** an entry once a majority has stored it. Committed entries are never lost.
6. With 2N+1 nodes the cluster tolerates N failures. A minority partition cannot elect a leader or commit writes, so split brain cannot happen.

**Worked example.** 5 etcd members across 3 AZs (2 + 2 + 1).
- One AZ with 2 members fails: 3 of 5 remain → a majority → a new leader is elected in under a second; Kubernetes keeps working.
- Two AZs fail: 1 of 5 remains → no quorum → no writes (reads may be stale). This is the C in CAP.
- Why not 4 members? A 4-node cluster also tolerates only 1 failure (it needs 3 for a majority) — even numbers add cost without resilience.

**On AWS / Azure**
- etcd (Kubernetes control plane — managed for you in EKS/AKS), ZooKeeper (older Kafka), Kafka KRaft, Consul, Aurora's storage quorum (4 of 6 copies for writes).
- DynamoDB conditional writes or lease tables are used for simple leader election in apps.

**Trade-offs and common mistakes**
- Each write needs a majority round trip — consensus clusters are for small, critical metadata, not bulk data.
- Spread members across AZs; keep latency between them low.
- Mistake: a 2-node cluster (it cannot survive any failure without risking split brain).

**Interview Q&A**
- *Q: Why do etcd clusters have 3 or 5 members?* A: A majority quorum: 3 tolerates 1 failure, 5 tolerates 2; even sizes add no tolerance.
- *Q: How does Raft prevent two leaders?* A: A leader needs a majority of votes in a term, and each node votes once per term; two majorities always overlap, so two leaders in one term are impossible. Old leaders step down when they see a higher term.

=== d24-1 ===
**The problem.** Users upload large files (videos, PDFs). If the files go through your API servers, the servers spend CPU, memory and bandwidth just moving bytes; request timeouts and API Gateway's 10 MB payload limit get in the way.

**How it works**
1. Store large objects in **object storage** (S3/Blob), and only metadata (owner, key, size, status) in the database.
2. **Presigned URLs:** the API (after checking the user's permission) signs a URL that allows **one operation** (PUT or GET) on **one object key** for a **short time** (for example 5–15 minutes). The client uses it directly with S3.
3. **Upload flow:** client → API "I want to upload" → API returns a presigned PUT URL (and records the pending upload) → the client PUTs the file to S3 (multipart for large files) → an **S3 event** triggers processing (virus scan, thumbnail, transcoding, RAG ingestion) → the DB status becomes READY.
4. **Download flow:** the API checks access and returns a presigned GET URL (or a CloudFront signed URL for cached delivery).

**Worked example.** 10,000 users each upload a 200 MB video per day = 2 TB/day.
- Through the API: 2 TB of traffic through your servers; long requests; the servers need much more bandwidth and memory.
- Presigned + direct to S3: your API handles 10,000 tiny requests; S3 takes the bytes; processing starts from events; you scale workers on the queue.

**On AWS / Azure**
- S3 presigned URLs (SDK `generate_presigned_url`), multipart upload, S3 event notifications → SQS/Lambda/EventBridge, CloudFront signed URLs/cookies; Transfer Acceleration for far clients.
- Azure Blob Storage SAS tokens (user delegation SAS), Event Grid on blob created.

**Trade-offs and common mistakes**
- Mistake: long expiry times or URLs for whole prefixes — a leaked URL is a leak of data.
- Mistake: trusting the client's file type/size — set `Content-Type`/size conditions in the signature (presigned POST policies) and validate after upload.
- Mistake: public buckets. Keep Block Public Access on.

**Interview Q&A**
- *Q: How do you let users upload 5 GB files?* A: Presigned multipart upload directly to S3, an event-driven processing pipeline, and status tracking in the DB.
- *Q: How do you secure downloads?* A: Authorize in the API, then issue a short-lived presigned or CloudFront signed URL for that one object.

=== d24-2 ===
**The problem.** "Find all tickets that mention 'timeout error'." A SQL `LIKE '%timeout%'` scans every row and cannot rank results by relevance. Search engines use an **inverted index**.

**How it works**
1. **Analyze** each document: split into tokens, lowercase, remove stop words, stem ("errors" → "error").
2. Build the **inverted index:** for each term, a **posting list** of the documents (and positions) that contain it.
   - `timeout → [1, 3, 9]`, `error → [3, 4, 9]`
3. **Query:** analyze the query the same way, look up each term's posting list, intersect (AND) or union (OR) them → candidates `[3, 9]`.
4. **Rank** with BM25: rare terms count more (IDF), more occurrences count more but with diminishing returns, shorter documents get a boost.
5. **Scale:** split the index into **shards** (parallel search) with **replicas** (availability + read throughput). The coordinator merges top results from each shard.
6. **Hybrid search** combines BM25 with vector search (Days 10–12) for RAG.

**Worked example.** 50M support tickets.
- `LIKE` scan: minutes.
- OpenSearch with 10 shards × 1 replica: the query "timeout error" touches two short posting lists on each shard, scores ~2,000 candidates, returns the top 10 in ~30 ms.
- Updates: the DB stays the source of truth; changes stream (CDC) into the index within seconds — eventually consistent.

**On AWS / Azure**
- Amazon OpenSearch Service / Serverless (BM25 + k-NN vectors), Kendra; Postgres full-text search (`tsvector`, GIN) for smaller scale.
- Azure AI Search (BM25 + vectors + semantic ranker).

**Trade-offs and common mistakes**
- Index updates are near-real-time, not instant (refresh interval ~1 s).
- Mistake: too many small shards (overhead) or too few huge shards (slow recovery). Aim for tens of GB per shard.
- Mistake: using the search index as the primary database.

**Interview Q&A**
- *Q: How does a search engine find documents so fast?* A: An inverted index maps terms to posting lists; queries intersect short lists instead of scanning documents; results are ranked with BM25.
- *Q: How do you keep search in sync with the DB?* A: CDC or an outbox → a stream → an indexer; re-index from the DB when mappings change.

=== d25-1 ===
**The problem.** A RAG system holds 20 million chunk embeddings of 1,024 dimensions. Exact search compares the query with every vector (20M × 1,024 multiplications per query) — too slow. Memory is also huge. How do you search vectors at scale?

**How it works**
1. **ANN indexes** trade a little recall for big speed:
   - **HNSW:** a multi-layer graph. Search starts at the top layer and greedily moves to closer neighbours, layer by layer. Very fast and accurate; memory-heavy. Tuning: `M` (links per node), `ef_construction`, `ef_search` (higher = better recall, slower).
   - **IVF:** cluster vectors into `nlist` cells (k-means); search only the `nprobe` closest cells.
2. **Compression:**
   - **Scalar quantization** (float32 → int8): 4× smaller.
   - **Product quantization (PQ):** split the vector into sub-vectors and store codes: 10–60× smaller, lower recall (often re-rank the top results with full vectors).
   - **Binary embeddings / smaller dimensions** (Matryoshka models: 1,024 → 256).
3. **Sharding:** split vectors across nodes (by tenant, or randomly); query all relevant shards in parallel and merge the top-k (scatter-gather).
4. **Filters:** metadata filters (tenant, date, ACL) combined with ANN; pre-filtering can hurt recall — use engines with filtered HNSW or partition by the filter field (tenant).

**Worked example.** 20M × 1,024 × 4 bytes = 82 GB of raw vectors; HNSW adds ~20–40% for links → ~110 GB of RAM.
- int8 quantization → ~28 GB; 256 dimensions → ~7 GB. Recall@10 measured on your eval set drops from 0.97 to 0.94 — acceptable with a reranker.
- 4 shards → each ~2–7 GB; p95 query latency ~20 ms.

**On AWS / Azure**
- OpenSearch k-NN (HNSW/IVF, FAISS/Lucene engines, quantization), Aurora/RDS pgvector (HNSW, `halfvec`), S3 Vectors for cheap large-scale storage, Bedrock Knowledge Bases on top.
- Azure AI Search vector indexes (HNSW, quantization), Cosmos DB vector search.

**Trade-offs and common mistakes**
- Recall vs latency vs memory — measure recall on **your** queries, not on benchmarks.
- Mistake: re-embedding with a new model in place — build a new index, dual-run, then switch.
- Mistake: ACL filtering after retrieval (users may see others' data in top-k counts or leaks).

**Interview Q&A**
- *Q: How do you scale vector search to 1B vectors?* A: Quantization (PQ/int8) or smaller dimensions, IVF-PQ or DiskANN-style disk indexes, sharding by tenant or ID with scatter-gather, and reranking the top candidates.
- *Q: HNSW `ef_search`: what does it change?* A: How many candidates are explored per query: higher gives better recall and higher latency.

=== d25-2 ===
**The problem.** 30 teams call LLM providers directly with their own API keys. Nobody knows total spend, PII may leak into prompts, a provider outage breaks many apps, and every team re-builds retries, logging and fallbacks.

**How it works**
An **LLM gateway** is an internal service that all LLM traffic goes through:
1. **Auth and identity:** teams call the gateway with their own credentials; provider keys stay in the gateway.
2. **Quotas and budgets:** tokens per minute and $ per month per team/app; reject or downgrade when exceeded.
3. **Routing:** choose a model per request — by policy (cheap model for classification, larger model for reasoning), by region (data residency), or by load.
4. **Reliability:** retries with backoff, **fallback** to another model/provider/region on 429/5xx, timeouts, circuit breakers.
5. **Safety:** PII masking/redaction before the prompt leaves, guardrails on input/output, prompt-injection filters, logging with redaction.
6. **Caching:** exact and semantic caching (next day), prompt caching where the provider supports it.
7. **Observability and cost:** log tokens, latency, model, team and cost for every call; dashboards and chargeback.
8. **One API:** an OpenAI-compatible or Converse-style API, so changing models does not change app code.

**Worked example.** Team A's chatbot spikes to 3× traffic at 10:00.
- The gateway sees Team A at 95% of its TPM quota, routes simple turns to a smaller model, and returns 429 for the rest with Retry-After.
- At 10:05 Provider 1 returns 429s across the board; the gateway fails over to the same model in another region (cross-region inference) or to Provider 2. Other teams see no impact.
- Month-end report: Team A spent $4,100, 70% on one prompt that resends a 6,000-token system prompt — the gateway's data shows that prompt caching would cut it by half.

**On AWS / Azure**
- Bedrock (one API for many models, cross-region inference, guardrails, application inference profiles for cost tracking) behind API Gateway + Lambda/ECS; open-source gateways such as LiteLLM or Envoy AI Gateway on EKS.
- Azure API Management **AI gateway** policies (token limits, semantic caching, load balancing across Azure OpenAI deployments).

**Trade-offs and common mistakes**
- The gateway is on every request path: keep it fast (single-digit ms overhead), stateless and multi-AZ.
- Mistake: logging full prompts with PII into plain logs.
- Mistake: one global quota — one team can starve all others.

**Interview Q&A**
- *Q: Design an LLM platform for 50 internal teams.* A: An LLM gateway with auth, per-team quotas, routing and fallbacks, guardrails and PII masking, caching, and full cost and quality observability; teams never hold provider keys.
- *Q: How do you control LLM cost?* A: Per-team budgets, model routing (small models first), prompt caching, semantic caching, max-token limits, batch for offline work, and showing cost per feature.

=== d26-1 ===
**The problem.** Many users ask the same or very similar questions ("how do I reset my password?"). Each LLM call costs money and takes 1–3 s. Long system prompts are resent on every call. Caching can cut cost and latency a lot — if it is safe.

**How it works**
1. **Exact cache:** key = hash(model + normalized prompt + parameters). Only identical prompts hit. Safe and simple; low hit rate for free text.
2. **Semantic cache:**
   - Embed the user question; search a vector index of past questions.
   - If similarity ≥ a strict threshold (for example cosine ≥ 0.95) **and** the context matches (same tenant, same user permissions, same document versions), return the stored answer.
   - Otherwise call the LLM and store the new question embedding + answer with a TTL.
3. **Provider prompt caching:** the provider stores the processed **prefix** of a long prompt (system prompt, tool definitions, a large document). Later calls with the same prefix are cheaper and faster. Put stable content first and variable content last.
4. **Invalidation:** TTLs, and clear entries when the source documents change.

**Worked example.** A support bot: 100,000 questions/day, $0.004 per answer, 2.5 s latency.
- Semantic cache hit rate 35% at threshold 0.95 → saves 35,000 calls (~$140/day) and those answers return in ~50 ms.
- The 5,000-token system prompt + tool definitions are cached by the provider → input cost for the prefix falls a lot and the time to first token drops.
- A bad example: a 0.85 threshold returned the "cancel subscription" answer for "change subscription" — wrong and harmful. Keep thresholds strict and test them on an eval set.

**On AWS / Azure**
- Bedrock prompt caching (supported models), ElastiCache (Valkey/Redis) or OpenSearch/MemoryDB vector search for semantic caching.
- Azure API Management semantic caching policies with Azure Managed Redis; Azure OpenAI prompt caching.

**Trade-offs and common mistakes**
- Semantic caches can return answers for a subtly different question — strict thresholds, per-tenant/per-permission scope, short TTLs, and evals.
- Mistake: caching personalized answers in a shared cache (data leak).
- Mistake: putting dynamic content (timestamps, user names) at the start of the prompt — it breaks the prefix cache.

**Interview Q&A**
- *Q: How do you cut LLM latency and cost for an FAQ bot?* A: Exact + semantic caching with strict thresholds and tenant scope, provider prompt caching for the stable prefix, and a smaller model for simple questions.
- *Q: What can go wrong with a semantic cache?* A: False hits (a different meaning with similar words), stale answers after the docs change, and cross-user data leaks.

=== d26-2 ===
**The problem.** An agent that can only read is safe but limited. An agent that can also act (delete instances, refund money, send emails) can cause real damage if it misunderstands, hallucinates, or is manipulated by prompt injection. You need human control at the right points without making the agent useless.

**How it works**
1. **Classify tools by risk:** read-only (get metrics, search docs) → run freely; reversible writes (create a ticket) → maybe auto with limits; irreversible or costly (delete, pay, email customers) → **require approval**.
2. **Interrupt before risky actions:** the agent proposes the action with its arguments and its reasoning/evidence, then **pauses**.
3. **Checkpoint the state** (messages, tool results, plan) so that the run can resume later — minutes or days — on any worker. In LangGraph: a checkpointer + `interrupt_before`/`interrupt()`; in Step Functions: a task token callback.
4. The **human** approves, edits the arguments, or rejects (with a reason the agent can read).
5. **Resume** from the checkpoint: run exactly the approved action, then continue.
6. Add guardrails anyway: least-privilege credentials, argument validation in code, rate limits, and an audit log of who approved what.

**Worked example.** An SRE agent finds a runaway instance costing ₹8,000/hour.
- It gathers evidence (CPU 100% for 6 h, no traffic, owner tag missing) with read tools.
- It proposes `stop_instance(i-0abc)` (not `terminate`), and pauses. Slack shows "Approve / Edit / Reject".
- The on-call engineer approves; the agent resumes and stops the instance; the audit log records the approver and the evidence.

**On AWS / Azure**
- LangGraph checkpointers (DynamoDB/Postgres/Redis), Bedrock Agents **user confirmation** and **return of control**, Bedrock AgentCore (runtime, identity, memory), Step Functions `.waitForTaskToken` with Slack/email approval.
- Azure Durable Functions external events; Foundry Agent Service with function tools that require approval.

**Trade-offs and common mistakes**
- Too many approvals → people click "approve" without reading. Approve only risky actions; batch low-risk ones.
- Mistake: the agent's credentials allow the action even without approval (the check is only in the prompt). Enforce it in code and IAM.
- Mistake: no timeout on pending approvals — runs wait forever.

**Interview Q&A**
- *Q: How do you make an ops agent safe?* A: Read-only by default, risk-tiered tools, human approval for destructive actions enforced in code, least-privilege IAM, checkpoints to pause and resume, limits on steps and tokens, and full audit logs.
- *Q: What is "return of control" in Bedrock Agents?* A: The agent returns the planned action and its parameters to your app instead of calling a Lambda, so your app can run checks or ask a human before executing it.

=== d27-1 ===
**The problem.** A checkout request passes through a gateway, 6 services, a queue and 2 databases. It takes 3 s. Each service's logs look normal. Which hop is slow? Without a way to follow one request across services, debugging is guesswork.

**How it works**
1. The first service (or the gateway) creates a **trace ID** for the request.
2. Each unit of work is a **span**: name, start time, duration, status, attributes (HTTP route, DB statement type), and its **parent span ID**.
3. The trace context is **propagated** in headers on every call — the W3C `traceparent` header (`00-<trace-id>-<span-id>-01`) — and in message attributes for queues.
4. Each service exports its spans (OpenTelemetry → a collector → a tracing backend). The backend assembles them into a tree/waterfall.
5. Add the **trace ID to every log line** (structured logging), so that you can jump from a slow span to the exact logs, and from an error log to its trace.
6. **Sampling** controls cost (Day 7): keep all errors and slow traces.

**Worked example.** p99 checkout latency rose from 400 ms to 3 s after a deploy.
- Open one slow trace: gateway 3,010 ms → orders 2,980 ms → payments 2,900 ms → `SELECT … FROM payment_methods` span 2,850 ms.
- Search logs for that trace ID: the query lost its index after a migration (`Seq Scan` on 40M rows).
- Fix: recreate the index. Time to find: 5 minutes instead of hours.

**On AWS / Azure**
- AWS X-Ray / CloudWatch Application Signals with ADOT (OpenTelemetry), trace IDs through API Gateway, Lambda, SQS (message attributes) and Step Functions.
- Azure Application Insights (OpenTelemetry), correlated with Log Analytics.

**Trade-offs and common mistakes**
- Instrumentation overhead and storage cost — sample wisely.
- Mistake: a service that does not forward the header breaks the trace into pieces. Use auto-instrumentation and check propagation across queues.
- Mistake: logs without the trace ID — you cannot join logs and traces.

**Interview Q&A**
- *Q: How do you debug latency in microservices?* A: Distributed tracing: find slow traces for the endpoint, look at the critical path in the waterfall, then use the trace ID to read the logs of the slow span.
- *Q: How is the trace context passed through a queue?* A: As message attributes/headers when publishing; the consumer extracts them and starts a span linked to the producer's span.

=== d27-2 ===
**The problem.** Your design says "survives an AZ failure", but nobody has tested it. Real outages reveal hidden dependencies (a single NAT gateway, a hard-coded endpoint, retries that are too aggressive). Chaos engineering finds these weaknesses on purpose, at a time you choose.

**How it works**
1. **Steady state:** pick a measurable signal of "working normally" (for example checkout success rate ≥ 99.5%, p95 < 500 ms).
2. **Hypothesis:** "If one AZ loses all its EC2 instances, the steady state holds."
3. **Plan the blast radius:** start in staging, then a small part of production; set **stop conditions** (a CloudWatch alarm that aborts the experiment automatically).
4. **Inject the fault:** terminate instances, add network latency or packet loss, throttle an API, fill a disk, kill pods, fail a dependency.
5. **Observe:** dashboards, traces, alerts. Did the system and the team behave as expected?
6. **Learn and fix**, then run the experiment again; automate regular runs (game days).

**Worked example.** Hypothesis: losing AZ-b keeps the error rate under 1%.
- AWS FIS stops all instances in AZ-b in staging; stop condition: error rate > 5% for 1 minute.
- Result: errors reach 0.4% for 30 s (good), but the app's DB connection pool took 90 s to drop dead connections, and one service had all its replicas in AZ-b (a topology spread constraint was missing).
- Fixes: a shorter TCP keepalive and pool validation; Kubernetes `topologySpreadConstraints`. A re-run shows 0.1% errors for 10 s.

**On AWS / Azure**
- AWS Fault Injection Service (EC2, ECS, EKS, RDS failover, network disruption, AZ power-interruption scenarios), Resilience Hub; Chaos Mesh / Litmus on Kubernetes.
- Azure Chaos Studio.

**Trade-offs and common mistakes**
- Risk of real impact — use stop conditions, start small, communicate with the business.
- Mistake: chaos without good observability — you learn nothing.
- Mistake: running experiments once. Systems change; repeat regularly.

**Interview Q&A**
- *Q: How do you know your system is resilient?* A: Define SLO-based steady states and run controlled fault-injection experiments (AZ loss, dependency failure, latency) with stop conditions, then fix what they reveal.
- *Q: What is the first chaos experiment you would run?* A: Kill one instance/pod of each service in staging, then a single dependency's latency, then a full AZ — increasing the blast radius step by step.

=== d28-1 ===
**The problem.** In a design review or interview, it is easy to focus on features and forget security, cost or operations. The AWS Well-Architected Framework is a checklist of six areas (pillars) that a good design must cover.

**The six pillars (with the questions to ask)**
1. **Operational excellence:** Can we deploy safely and often (IaC, CI/CD, small changes)? Do we have runbooks, dashboards, alarms and post-incident reviews?
2. **Security:** Least-privilege identity, traceability (logs), protection at every layer, data encrypted in transit and at rest, prepared incident response.
3. **Reliability:** Multi-AZ, automatic recovery, tested backups and DR, quotas, change management, scaling for demand.
4. **Performance efficiency:** Right resource types and sizes, caching, CDNs, measure and load test, use managed and serverless services where they fit.
5. **Cost optimization:** Pay only for what you use, rightsizing, Savings Plans/Spot, storage tiers, cost visibility per team and per unit.
6. **Sustainability:** Use resources efficiently (high utilization, Graviton, managed services), reduce data movement and storage, choose regions with care.

**How to use it — worked example: review of P1 (the RAG platform)**
- Ops: Terraform + CI/CD ✓; runbook for "eval score dropped" ✗ → add.
- Security: OIDC, private subnets, guardrails ✓; KMS customer-managed key for the docs bucket ✗ → add.
- Reliability: ECS across 2 AZs ✓; RDS is single-AZ ✗ → Multi-AZ in prod; Bedrock throttling → add retries + cross-region inference.
- Performance: p95 2.4 s; generation dominates → streaming + a smaller model for simple questions.
- Cost: NAT gateway is 40% of the bill → VPC endpoints.
- Sustainability: Graviton tasks; scale to fewer tasks at night.

**On AWS / Azure**
- AWS Well-Architected Tool (free reviews, lenses for Serverless, SaaS, GenAI, ML).
- Azure Well-Architected Framework: five pillars (reliability, security, cost optimization, operational excellence, performance efficiency) + Azure Advisor.

**Trade-offs and common mistakes**
- Pillars pull against each other (multi-region reliability vs cost). Make the trade-off explicit and tie it to business needs.
- Mistake: treating the review as a one-time document instead of a regular practice.

**Interview Q&A**
- *Q: How would you review an existing architecture?* A: Walk the six pillars with the team, list high-risk issues, prioritize by business impact, and track fixes — and repeat after big changes.
- *Q: Give a trade-off between two pillars.* A: Multi-region active-active improves reliability but roughly doubles cost and adds operational complexity; for many systems, multi-AZ plus warm standby is the better balance.

=== d28-2 ===
**The problem.** A year later, nobody remembers **why** the team chose pgvector over OpenSearch, or why the service is synchronous. New engineers repeat old debates or undo good decisions. Architecture Decision Records (ADRs) keep the reasons.

**How it works**
1. An ADR is a **short markdown file** (one page) in the repo: `docs/adr/0003-vector-store.md`.
2. Standard sections:
   - **Title and status:** Proposed / Accepted / Superseded by ADR-0009.
   - **Context:** the problem, constraints, requirements and forces (scale, budget, team skills, deadlines).
   - **Options considered:** 2–4 options with pros and cons.
   - **Decision:** what we chose, in one or two sentences.
   - **Consequences:** what becomes easier, what becomes harder, risks, and when to revisit.
3. ADRs are **immutable**: to change a decision, write a new ADR that supersedes the old one.
4. Review ADRs in pull requests like code.

**Worked example — ADR-0003: Vector store for P1**
- Context: 50k documents → ~1M chunks, filters by team and date, a small budget, Postgres already in use, one engineer.
- Options: (A) pgvector on the existing RDS; (B) OpenSearch Serverless; (C) a managed vector DB (Pinecone).
- Decision: A — pgvector with HNSW.
- Consequences: no new service to run; SQL filters and joins; hybrid search with Postgres full-text. Limits: memory on the RDS instance; revisit at 5M vectors or if p95 retrieval > 100 ms.

**On AWS / Azure**
- Tool-agnostic. Keep ADRs next to the code (or in a docs site). AWS Prescriptive Guidance and the Azure Well-Architected guidance both recommend ADRs.

**Trade-offs and common mistakes**
- Small cost (30 minutes per decision); high value in onboarding, audits and interviews.
- Mistake: ADRs only for big decisions after the fact — write them when the decision is made.
- Mistake: no "revisit when" condition.

**Interview Q&A**
- *Q: How do you document architecture decisions?* A: ADRs in the repo: context, options, decision and consequences, reviewed in PRs and superseded rather than edited.
- *Q: Tell me about a technical decision you made.* A: Use your ADR structure as the answer: the context, the options you weighed, why you chose one, and what you would revisit — it is a ready-made STAR answer.

=== d29-1 ===
**The problem.** "The AWS bill is ₹12 lakh a month" tells you nothing about whether the system is efficient. If traffic doubled and cost rose only 20%, that is good. Unit economics measures **cost per unit of business value** and makes cost a design input.

**How it works**
1. Choose the **unit**: cost per 1,000 requests, per active customer, per order, per 1,000 LLM answers, per GB processed.
2. **Allocate** costs to the product/feature: tags (`team`, `service`, `feature`), separate accounts, Kubernetes cost allocation (Kubecost/Split Cost Allocation Data), Bedrock application inference profiles.
3. **Compute** unit cost = allocated cost / units, per day or month; track the trend.
4. **Break it down** by component to find the biggest term.
5. **Design for a target:** "≤ ₹1 per 1,000 answers" drives choices (model size, caching, batch, storage tier).
6. Review in the same meetings as performance and reliability.

**Worked example — the RAG assistant (P1).** 30,000 answers/day.
- Monthly: generation $810, embeddings/retrieval $60, ECS + RDS $250, NAT + data transfer $120, logs $60 → $1,300 / 900k answers = **$1.44 per 1,000 answers**.
- Generation is 62%. Route 60% of simple questions to a smaller model (5× cheaper) and add a semantic cache (25% hits): generation → ~$300.
- Replace NAT for S3/ECR traffic with VPC endpoints: −$80.
- New unit cost ≈ **$0.80 per 1,000** — 44% lower, with the same eval scores.

**On AWS / Azure**
- Cost Explorer, Cost and Usage Report (CUR) + Athena, Cost Categories, Budgets, Cost Anomaly Detection, Compute Optimizer; Bedrock application inference profiles for per-app LLM cost.
- Azure Cost Management + tags, budgets, Advisor.

**Trade-offs and common mistakes**
- Allocation is never perfect (shared costs) — agree on a simple, consistent rule.
- Mistake: optimizing the biggest **line item** instead of the biggest **lever** for the unit.
- Mistake: cutting cost in ways that break quality — always check SLOs and evals after a change.

**Interview Q&A**
- *Q: How do you approach cloud cost optimization?* A: Make it visible per team and per unit, find the biggest drivers, apply levers (rightsizing, commitments, Spot, storage tiers, architecture changes, model routing), and track unit cost over time.
- *Q: What is the cost of your project?* A: Have a real number: cost per month and per unit, the biggest component, and what you did to reduce it.

=== d29-2 ===
**The problem.** Logs, backups, documents and data lakes grow forever. Storing everything on the fastest tier is expensive, and keeping data longer than needed is also a compliance risk. Data lifecycle management puts each piece of data on the right tier for the right time, and deletes it on schedule.

**How it works**
1. **Classify** data by how often it is read and how fast it must be available:
   - **Hot:** read often, needs ms access (recent logs for incidents, active user data).
   - **Warm:** read sometimes (last quarter's logs, older documents).
   - **Cold/archive:** rarely read, for compliance or history (minutes to hours to restore).
2. **Retention rules** from business and legal needs: for example logs 1 year, financial records 8 years, personal data only while needed.
3. **Automate** transitions and expiry with lifecycle policies — never manual cleanups.
4. **Protect** important data: versioning, Object Lock (WORM) for backups, backup copies in another account/region.
5. **Delete** on schedule (and honour deletion requests).

**Worked example — application logs, 2 TB/month.**
- Hot: CloudWatch Logs for 14 days (fast queries in incidents).
- Warm: export to S3 Standard-IA (query with Athena) until day 90.
- Cold: S3 Glacier Flexible Retrieval until day 365, then delete.
- Rough effect: instead of keeping 24 TB a year in the hot tier, ~1 TB stays hot and the rest is on tiers that cost a fraction — often a 70–90% saving on log storage, and expired data is gone automatically.

**On AWS / Azure**
- S3 storage classes + Lifecycle rules, S3 Intelligent-Tiering (automatic for unknown patterns), CloudWatch Logs retention settings, AWS Backup lifecycle (cold storage), S3 Object Lock, Glacier Deep Archive.
- Azure Blob access tiers (Hot, Cool, Cold, Archive) + lifecycle management, Log Analytics retention + archive.

**Trade-offs and common mistakes**
- Colder tiers have retrieval costs, minimum storage durations and delays — do not archive data you read weekly.
- Mistake: "infinite retention" set by default in log groups.
- Mistake: lifecycle on the bucket but not on old **versions** (noncurrent versions keep growing).

**Interview Q&A**
- *Q: How would you reduce storage cost for logs?* A: Short hot retention, export to object storage with tiered lifecycle rules, compress and partition for Athena, drop noisy debug logs at the source.
- *Q: When use Intelligent-Tiering?* A: When access patterns are unknown or change; it moves objects automatically for a small monitoring fee per object.

=== d30-1 ===
**The problem.** A service checks "does this key exist?" millions of times a second (for example a username, a malicious URL, or whether an SSTable has a key). Most answers are "no", but each check costs a DB or disk read. A Bloom filter answers most "no" cases from a small amount of memory.

**How it works**
1. A **bit array** of m bits, all 0, and **k hash functions**.
2. **Add** an item: compute its k hashes, set those k bits to 1.
3. **Check** an item: compute the k hashes.
   - If **any** of those bits is 0 → the item is **definitely not** in the set.
   - If **all** are 1 → the item is **probably** in the set (it may be a **false positive**, because other items set those bits).
4. No false negatives. You cannot delete items from a basic filter (a counting Bloom filter can).
5. Size: for n items and a false-positive rate p, m ≈ −n·ln(p)/(ln 2)² bits, k ≈ (m/n)·ln 2. Rule of thumb: ~10 bits per item gives ~1% false positives.

**Worked example.** 100 million known-bad URLs; the browser must check each visit.
- Store all URLs: several GB. Bloom filter at 1%: 100M × ~10 bits ≈ 120 MB, with k = 7 hashes.
- 99% of safe URLs get "definitely not" from memory in microseconds; ~1% of safe URLs are "maybe" and need a server check. Bad URLs are always "maybe" → checked → blocked.

**Where it is used**
- LSM databases (Cassandra, RocksDB, HBase) keep a Bloom filter per SSTable to skip files that cannot contain a key.
- Caches and CDNs (avoid caching one-hit wonders), duplicate detection in streams, and "username taken?" pre-checks.

**On AWS / Azure**
- Redis/Valkey Bloom filter support (Redis Stack / Valkey bloom module where available), DynamoDB and other databases use them internally; OpenSearch/Lucene and Parquet files use Bloom filters for fast lookups.

**Trade-offs and common mistakes**
- Mistake: using it when false positives are not acceptable without a backing check.
- Mistake: filling it beyond its planned n — the false-positive rate rises quickly. Rebuild or use scalable Bloom filters.

**Interview Q&A**
- *Q: How do you check if a username is taken among 500M users quickly?* A: A Bloom filter in memory answers most "available" cases instantly; on "maybe", check the DB (with a unique constraint as the real guarantee).
- *Q: Why can't a Bloom filter have false negatives?* A: Adding an item sets all its bits; bits are never cleared, so a member always finds all its bits set.

=== d30-2 ===
**The problem.** A database changes data pages in memory and writes them to disk later. If the server crashes in between, committed changes would be lost or pages would be half-written. Durability needs a cheaper, safer way to record changes first.

**How it works**
1. Before a change is applied to the data files, the database **appends a record** describing it to the **write-ahead log (WAL)**: a sequential, append-only file. Each record has a **log sequence number (LSN)**.
2. On commit, the WAL is **flushed to disk (fsync)**. Sequential appends are fast. Then the client gets "committed".
3. Changed data pages stay in memory and are written later in batches; a **checkpoint** records that all changes up to some LSN are in the data files.
4. **Crash recovery:** on restart, the database replays the WAL from the last checkpoint and redoes the committed changes. Nothing committed is lost.
5. **Replication:** replicas receive the WAL stream and apply it (Postgres streaming replication). Replication lag = how far the replica's applied LSN is behind the leader's.
6. **Point-in-time recovery (PITR):** base backup + archived WAL → restore to any second.

**Worked example.** `UPDATE accounts SET balance = 70 WHERE id = 7` commits at LSN 1042. Power fails 2 s later, before the page was written.
- On restart: the last checkpoint is at LSN 1000; replay 1001–1042; account 7 has balance 70. Durable.
- Replica: applied LSN 1040 at the crash → if promoted, it lacks 2 records (≈ the RPO of async replication).

**Where else it appears**
- Kafka's commit log, etcd/Raft logs, LSM-tree databases (WAL + memtable), file systems with journaling, and the event store in event sourcing — all "log first, then apply".

**On AWS / Azure**
- RDS/Aurora PITR (WAL/redo logs to S3), Aurora's storage layer is log-based ("the log is the database"); DynamoDB PITR; Azure SQL / PostgreSQL PITR.
- CDC tools (DMS, Debezium) read the WAL/binlog to stream changes to other systems.

**Trade-offs and common mistakes**
- Every commit waits for an fsync — group commit batches them; `synchronous_commit=off` trades durability for speed.
- Mistake: running out of disk because WAL is retained for a stuck replication slot or a dead CDC consumer.

**Interview Q&A**
- *Q: How does a database guarantee durability?* A: Write-ahead logging: the change is appended to the WAL and flushed before commit returns; data files are updated later; recovery replays the WAL.
- *Q: How does CDC work?* A: It reads the database's log (WAL/binlog) and turns each change into an event — no polling and no changes to app code.
