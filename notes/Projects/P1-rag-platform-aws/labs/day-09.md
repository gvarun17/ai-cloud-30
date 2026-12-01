# Day 09 — P1 ingestion job: S3 → chunk → embed → pgvector

> [Day 09 plan](../../../daily-plan/day-09.md) · [Project](../README.md)

### Lab steps

1. Create an S3 bucket `rag-docs-<suffix>` in Terraform (private, encrypted, versioned).
2. Create the table in Postgres:
   ```sql
   CREATE TABLE IF NOT EXISTS chunks (
     id          BIGSERIAL PRIMARY KEY,
     doc_key     TEXT NOT NULL,
     chunk_no    INT  NOT NULL,
     content     TEXT NOT NULL,
     embedding   VECTOR(1024) NOT NULL,   -- match your embedding model's dimension
     tsv         TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
     UNIQUE (doc_key, chunk_no)
   );
   CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);
   CREATE INDEX IF NOT EXISTS chunks_tsv_gin ON chunks USING gin (tsv);
   ```
3. Create `app/ingest.py`:
   - List the objects in the bucket (start with `.md` and `.txt`; add PDF later).
   - **Chunk:** about 800 tokens with 100 overlap. Split on headings and paragraphs first.
   - **Embed** each chunk with the embedding model (`bedrock-runtime.invoke_model`, Titan Text Embeddings V2, 1024 dimensions, normalized).
   - **Upsert** into `chunks` (`ON CONFLICT (doc_key, chunk_no) DO UPDATE`).
   - Log the number of docs, chunks, tokens and the cost.
4. Run it as an **ECS one-off task** (same image, command `python ingest.py`), or as a scheduled task with EventBridge.
5. Upload 20–30 documents: for example AWS docs pages or runbooks you write. Run the job. Check: `SELECT count(*) FROM chunks;`.
