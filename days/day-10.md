# Day 10 — Wed 9 Dec — Embeddings and vector DBs · AIF-C01 final review · P1 /ask endpoint

> Week 2: LLMs + RAG · AIF-C01 exam TOMORROW · Milestone: P1 RAG works end to end

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIF-C01 final review |
| 10:00–12:30 | Interview prep: embeddings and vector databases |
| 13:30–15:30 | Project: P1 /ask endpoint |
| 16:00–17:00 | Light review only |
| 22:00 | Sleep |

---

## 1. Interview prep — embeddings and vector databases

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

### Questions to answer aloud

1. What is an embedding, and why does cosine similarity work for search?
2. HNSW vs IVF: trade-offs?
3. When would you choose pgvector over OpenSearch or Pinecone?
4. You change the embedding model. What must you do?
5. How do you make sure a user only retrieves documents they are allowed to see?

### Mini-lab (30 minutes)

In `psql`, run the same query with `SET hnsw.ef_search = 10;` and then `= 100;`. Compare the latency (`EXPLAIN ANALYZE`) and whether the top 5 results change.

---

## 2. Certification — AIF-C01 final review

### Steps

1. Read every row of `weak-answers.md` for AIF-C01. Say the right answer aloud.
2. Re-read the scenario-pattern tables from Days 7, 8 and 9.
3. Memorize the AI service table from Day 1 (which service for which need).
4. Do 20 practice questions only from your weakest domain.
5. **Stop studying by 17:00.** Prepare your ID and test the online exam system check (Pearson VUE OnVUE) if you test from home.

### Exam-day rules

- Read the last line of the question first: it says what is asked ("MOST cost-effective", "LEAST operational overhead").
- Remove the 2 clearly wrong options, then choose between the last 2.
- Flag hard questions, move on, and come back.
- There is no penalty for a wrong answer. Never leave a question blank.

---

## 3. Project — P1 /ask endpoint with RAG and citations

### Lab steps

1. Create `app/rag.py`:
   ```python
   def retrieve(conn, query_vec, k=5):
       sql = """
         SELECT id, doc_key, chunk_no, content, 1 - (embedding <=> %s::vector) AS score
         FROM chunks ORDER BY embedding <=> %s::vector LIMIT %s
       """
       with conn.cursor() as cur:
           cur.execute(sql, (query_vec, query_vec, k))
           return cur.fetchall()

   SYSTEM = (
     "Answer only from the context. If the context does not contain the answer, say "
     "'I don't know based on the documents.' Cite sources as [doc_key#chunk_no]."
   )

   def build_prompt(question, rows):
       ctx = "\n\n".join(f"<doc id='{r[1]}#{r[2]}'>\n{r[3]}\n</doc>" for r in rows)
       return f"<context>\n{ctx}\n</context>\n\nQuestion: {question}"
   ```
2. Add `POST /ask` with the body `{"question": "..."}`:
   - Embed the question → `retrieve` → `build_prompt` → `chat()` from Day 8.
   - Return `{"answer", "sources": [{"doc", "score"}], "usage": {...}}`.
3. Log the retrieval scores and the latency of each step (embed, search, generate).
4. Test with 5 questions that **are** in your docs and 2 that are **not**. The 2 must get "I don't know."
5. Deploy through the pipeline. Mark the milestone in the README.

---

## Tasks

- [ ] Study embeddings, similarity measures, HNSW/IVF, vector store options, metadata filters
- [ ] Answer the 5 interview questions aloud
- [ ] Mini-lab: compare `ef_search` 10 vs 100
- [ ] AIF-C01: read all weak answers aloud
- [ ] AIF-C01: 20 questions from the weakest domain
- [ ] AIF-C01: ID ready and online-exam system check done
- [ ] P1: `/ask` endpoint with retrieval, a grounded prompt and citations
- [ ] P1: 5 in-scope and 2 out-of-scope test questions pass
- [ ] Stop by 17:00, sleep by 22:00

## Resources

- pgvector HNSW options: https://github.com/pgvector/pgvector#hnsw
- Pearson VUE OnVUE system test: https://home.pearsonvue.com/aws/onvue
- AIF-C01 exam guide: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html
