# Day 11 — P1 hybrid search and a reranker (light)

> [Day 11 plan](../../../daily-plan/day-11.md) · [Project](../README.md)

### Lab steps

1. **Keyword search** with Postgres full-text search on the `tsv` column:
   ```sql
   SELECT id, ts_rank_cd(tsv, plainto_tsquery('english', %s)) AS kw
   FROM chunks WHERE tsv @@ plainto_tsquery('english', %s)
   ORDER BY kw DESC LIMIT 20;
   ```
2. **Vector search:** top 20 from Day 10.
3. **Merge with Reciprocal Rank Fusion (RRF):** `score = Σ 1 / (60 + rank)` over both lists. Keep the top 10.
4. **Rerank** the top 10 to the top 5. Options: a Bedrock rerank model (`bedrock-agent-runtime` Rerank API) if it is in your region, or a small cross-encoder in the container.
5. Keep a flag `RETRIEVAL_MODE=vector|hybrid|hybrid_rerank` so that you can compare modes on Day 12.
