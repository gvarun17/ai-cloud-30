# Day 10 — embeddings and vector databases

> [← Day 09](day-09.md) · [Day 10 plan](../daily-plan/day-10.md) · [Day 11 →](day-11.md) · [Interview prep index](README.md)

### What to know

**Embeddings**
- An embedding model maps text to a fixed-length vector (for example 1,024 numbers). Similar meaning → nearby vectors.
- **Similarity measures:** cosine similarity (angle; the most common), dot product (same as cosine when vectors are normalized), Euclidean (L2) distance.
- **Dimensions:** more dimensions can hold more detail, but use more storage and compute. Some models let you choose a smaller size (Matryoshka-style embeddings).
- Use the **same model** for documents and queries. If you change the model, re-embed everything.

**Nearest-neighbor search**
- Exact (flat) search compares the query with every vector. It is correct but slow at scale.
- **Approximate nearest neighbor (ANN)** trades a little recall for big speed:
  - **HNSW:** a multi-layer graph. Fast and accurate, uses more memory. Parameters: `m` (links per node), `ef_construction` (build quality), `ef_search` (query quality vs speed).
  - **IVF:** clusters vectors; searches only the closest clusters (`lists`, `probes`).
  - **Quantization (PQ, scalar, binary):** compresses vectors to save memory.

**Vector store options**

| Option | When |
| --- | --- |
| pgvector (RDS / Aurora Postgres) | You already run Postgres; you need SQL filters and joins; moderate scale |
| OpenSearch (Serverless or managed) | Hybrid keyword + vector search at scale; Bedrock Knowledge Bases default |
| Pinecone, Weaviate, Qdrant, Milvus | Dedicated vector DB, managed or self-hosted, very large scale |
| S3 Vectors | Low-cost storage of large vector sets with less frequent queries |
| In-memory (FAISS) | Prototypes, small static sets |

**Metadata filters**
- Store metadata with each chunk: source, date, team, access level.
- Filter at query time (`WHERE team = 'payments'`) for relevance **and** for access control.
- Pre-filtering with ANN can lower recall. Test it.

### Deep dive: how vector search finds "similar" text, and how to tune it

**Embeddings capture meaning.** An embedding model maps "How do I reset my password?" and "I forgot my login credentials" to vectors that point in similar directions, even though they share few words. Search = embed the query, find the vectors with the highest **cosine similarity** (the cosine of the angle between them; with normalized vectors, this equals the dot product).

**Why exact search does not scale.** Comparing the query with 10M vectors of 1,024 dimensions = 10 billion multiplications per query. ANN indexes avoid that.

**HNSW in plain words.** Picture several layers of a "small-world" graph: the top layer has few nodes with long links; lower layers are denser. Search enters at the top, greedily moves to the neighbour closest to the query, then drops a layer and repeats, until the bottom layer gives a short list of close candidates. Parameters: `m` (links per node — more links = better recall, more memory), `ef_construction` (build quality), and `ef_search` (how many candidates to explore per query — the main knob for recall vs latency at query time).

**Tuning with your eval set.** Recall@10 vs exact search on 200 real queries: `ef_search = 10` → 0.86 recall, 2 ms; `ef_search = 40` → 0.96, 4 ms; `ef_search = 100` → 0.99, 8 ms. Pick the cheapest setting that meets your retrieval target.

**Metadata filters.** Real RAG needs filters: tenant, team, document type, date, and **permissions**. In pgvector you can combine `WHERE tenant_id = $1` with `ORDER BY embedding <=> $2 LIMIT 10`; watch the plan — a very selective filter can make the ANN index return too few rows (increase `ef_search`, use iterative index scans, or partition by tenant).

**Choosing the store.** Already on Postgres with ≤ a few million vectors and SQL filters → **pgvector**. Hybrid keyword + vector search at large scale, or Bedrock Knowledge Bases' default → **OpenSearch**. Very large, multi-tenant, or a managed vector-only service → Pinecone/Weaviate/Qdrant. Cheap storage for huge, rarely queried sets → **S3 Vectors**.

**Model changes.** Vectors from two different embedding models are not comparable. Changing the model means re-embedding everything into a new index, then switching over.

### Questions to answer aloud

1. What is an embedding, and why does cosine similarity work for search?
2. HNSW vs IVF: trade-offs?
3. When would you choose pgvector over OpenSearch or Pinecone?
4. You change the embedding model. What must you do?
5. How do you make sure a user only retrieves documents they are allowed to see?

### Mini-lab (30 minutes)

In `psql`, run the same query with `SET hnsw.ef_search = 10;` and then `= 100;`. Compare the latency (`EXPLAIN ANALYZE`) and whether the top 5 results change.
