# Day 24 — Object storage and presigned URLs · Inverted index and search

> [← Day 23](day-23.md) · [Day 24 plan](../daily-plan/day-24.md) · [Day 25 →](day-25.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Object storage and presigned URLs

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d24-1-object-storage-and-presigned-urls.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d24-1-object-storage-and-presigned-urls.html)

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

## 2. Inverted index and search

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d24-2-inverted-index-and-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d24-2-inverted-index-and-search.html)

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
