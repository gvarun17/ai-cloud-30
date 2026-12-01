# Day 17 — evaluating LLM and RAG systems

> [← Day 16](day-16.md) · [Day 17 plan](../daily-plan/day-17.md) · [Day 18 →](day-18.md) · [Interview prep index](README.md)

### What to know

**Why evals matter**
- LLM output is non-deterministic and changes when you change the prompt, the model or the data. Evals are your regression tests.
- Interviewers often ask: "How do you know it works?" and "How do you know your change made it better?"

**Retrieval metrics**
- **Hit rate@K / recall@K:** is a relevant chunk in the top K? What share of all relevant chunks is in the top K?
- **Precision@K:** what share of the top K is relevant?
- **MRR (mean reciprocal rank):** 1 / rank of the first relevant result, averaged.
- **nDCG:** rewards relevant results that are ranked higher.

**Answer metrics**
- **Faithfulness / groundedness:** every claim is supported by the context.
- **Answer relevance:** the answer addresses the question.
- **Correctness:** matches a reference answer (semantic similarity or a judge).
- **Context relevance / precision:** the retrieved context is on topic.
- **Refusal correctness:** says "I don't know" when the answer is not in the data.

**How to evaluate**
- **Golden dataset:** 50–200 real questions with expected sources and reference answers. Include hard and out-of-scope cases. Add every production bug to it.
- **LLM-as-a-judge:** a strong model scores answers with a clear rubric (score 1–5 with reasons). Check the judge against human labels on a sample. Watch for bias (judges prefer long answers and their own style).
- **Human review:** a sample each week; required for high-risk domains.
- **Tools:** RAGAS, DeepEval, Bedrock evaluations, Foundry evaluations, LangSmith, Langfuse.
- **In CI:** run evals on every PR; block the merge if scores drop below thresholds.
- **Online:** user feedback (thumbs up/down), sampled judge scores on production traffic, and A/B tests.

### Deep dive: building an evaluation harness you can defend in an interview

**1. Golden dataset.** Start with 50 real questions (from users, tickets, or written by experts), then grow to 200. For each: the question, the expected source document(s), a reference answer (short), and tags (topic, difficulty, in-scope or not). Store it in git as JSONL. Version it.

**2. Retrieval metrics (cheap, deterministic).**
- **Hit rate@k**: share of questions where an expected source is in the top k.
- **MRR**: average of 1/rank of the first correct source (rewards ranking it first).
- **Precision@k**: share of the top k that is relevant (matters when you stuff many chunks into the prompt).

**3. Answer metrics (need a judge).**
- **Faithfulness / groundedness**: every claim is supported by the retrieved context.
- **Answer relevance**: it addresses the question.
- **Correctness**: agrees with the reference answer.
- **Refusal correctness**: out-of-scope questions get "I don't know".

**4. LLM-as-a-judge, done carefully.** A clear rubric ("score 1 if any claim lacks support; quote the unsupported claim"), temperature 0, a strong judge model, structured output. **Calibrate:** label 50 answers by hand and check agreement with the judge. Known biases: favours longer answers, its own model family, and the first option in pairwise comparisons — randomize order and keep rubrics specific.

**5. Run it everywhere.** Locally while you change prompts; in **CI** on every PR (fail below thresholds); **nightly** on the full set; **online** on a sample of real traffic + user feedback (thumbs up/down with a reason).

**6. Close the loop.** Every bad answer from production → a new golden-set item → a fix → the CI gate prevents it from coming back.

**Worked example (what to say).** "Our CI gate requires hit@5 ≥ 0.85 and faithfulness ≥ 0.90 on 120 questions. A prompt change that made answers shorter dropped faithfulness to 0.84 because citations were cut — the gate blocked it, we fixed the prompt, and it passed at 0.92."

### Questions to answer aloud

1. How do you measure whether your RAG system improved?
2. Precision@K vs recall@K: which do you care about more for RAG, and why?
3. What are the risks of LLM-as-a-judge, and how do you reduce them?
4. How do you build a golden dataset when you have no users yet?
5. Your eval score dropped after a prompt change. What do you do?
