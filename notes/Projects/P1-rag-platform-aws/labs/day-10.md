# Day 10 — P1 /ask endpoint with RAG and citations

> [Day 10 plan](../../../daily-plan/day-10.md) · [Project](../README.md)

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
