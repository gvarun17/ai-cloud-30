# Day 12 — P1 golden set and evals in CI

> [Day 12 plan](../../../daily-plan/day-12.md) · [Project](../README.md)

### Lab steps

1. Create `evals/golden.jsonl` with **30 questions**. Each line:
   ```json
   {"id": "q01", "question": "...", "expected_sources": ["runbook-db.md"], "reference_answer": "...", "in_scope": true}
   ```
   Include 5 out-of-scope questions (`in_scope: false`).
2. Create `evals/run_evals.py`. For each question:
   - **Retrieval hit rate@5:** is any expected source in the top 5?
   - **MRR:** 1 / rank of the first expected source.
   - **Faithfulness (LLM-as-judge):** ask a judge model: "Is every claim in the answer supported by the context? Answer 1 or 0 with a reason."
   - **Refusal correctness:** for out-of-scope questions, the answer must be "I don't know."
   - Write `evals/report.json` and a Markdown summary.
3. Compare `RETRIEVAL_MODE=vector`, `hybrid` and `hybrid_rerank`. Put the table in the README.
4. Add a CI job that runs the evals on every pull request and **fails** if hit rate@5 < 0.8 or faithfulness < 0.85.
