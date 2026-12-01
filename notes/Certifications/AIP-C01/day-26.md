# Day 26 — AIP-C01 weak domains

> [← Day 25](day-25.md) · [Day 26 plan](../../daily-plan/day-26.md) · [Day 27 →](day-27.md) · [AIP-C01 index](README.md)

### Deep dive: last-mile study for the weakest domains

**A 2-hour plan for today.**
1. **30 min — reread** the deep dive for your weakest domain (Domain 1: Days 19–20; Domain 2: Day 21; Domain 3: Day 23; Domains 4–5: Day 24).
2. **60 min — 25 questions** for that domain, untimed but with the full method: qualifier → constraints → predict → eliminate → choose. Read each scenario slowly; the exam punishes skimming.
3. **30 min — write** the 10 features you got wrong as flash cards: front = scenario in one line, back = feature + why.

**Common traps to rehearse.**
- "Reduce latency" when the real cause is a long prompt → prompt caching / shorter context, not provisioned throughput.
- "Least development effort for RAG" → Knowledge Bases `RetrieveAndGenerate`, not a custom pipeline.
- "Run approval before an action" → user confirmation / return of control / Step Functions task token — pick by who must execute the action.
- "Use the same safety rules for a non-Bedrock model" → ApplyGuardrail.
- "Track cost per application" → application inference profiles + tags.
- "Large offline workload" → batch inference.

### Steps

1. Take your 2 weakest domains from practice exam 1.
2. Re-read the day notes for them (Domain 1: Days 19–20; Domain 2: Days 21–22; Domain 3: Day 23; Domains 4–5: Day 24).
3. Do 25 questions for each weak domain.
4. **Read long scenario questions slowly.** This exam punishes skimming. For each question:
   - Underline the requirement words: "least operational overhead", "most cost-effective", "lowest latency", "must not leave the VPC".
   - Name the deciding requirement before you look at the options.
   - Remove options that break any requirement.
