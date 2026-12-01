# Day 07 — AIF-C01 official practice question set

> [← Day 06](day-06.md) · [Day 07 plan](../../daily-plan/day-07.md) · [Day 08 →](day-08.md) · [AIF-C01 index](README.md)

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

### Steps

1. Open AWS Skill Builder → "AWS Certified AI Practitioner Official Practice Question Set" (free).
2. Do it in exam mode, with no notes.
3. For each wrong answer, write in `weak-answers.md`: the domain, the right answer, and why your answer was wrong.
4. Count your wrong answers by domain. The domain with the most errors is your focus on Days 8–10.

### Review: services that are easy to confuse

| Pair | Difference |
| --- | --- |
| Comprehend vs Textract | Comprehend understands text (sentiment, entities). Textract extracts text from documents. |
| Kendra vs Bedrock Knowledge Bases | Kendra is an enterprise search service. Knowledge Bases is managed RAG for an FM. |
| Clarify vs Model Monitor | Clarify finds bias and explains predictions. Model Monitor watches drift in production. |
| A2I vs Ground Truth | A2I: human review of predictions. Ground Truth: human labeling of training data. |
| Fine-tuning vs continued pre-training | Fine-tuning uses labeled examples. Continued pre-training uses unlabeled domain data. |
| Guardrails vs IAM | Guardrails control model content. IAM controls who can call the model. |
| Q Business vs Q Developer | Business: assistant over company data. Developer: coding assistant. |
