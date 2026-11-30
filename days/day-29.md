# Day 29 — Mon 28 Dec — Full mock interviews · AIP-C01 final review · LinkedIn certs

> Week 4: Interview mode · AIP-C01 exam TOMORROW

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIP-C01 final review |
| 10:00–12:30 | Interview prep: 3 full mock interviews |
| 13:30–15:30 | Project: add certifications to LinkedIn |
| 16:00–17:00 | Light review only |
| 22:00 | Sleep |

---

## 1. Interview prep — 3 full mock interviews (back to back)

Ask a friend, use a mock-interview platform, or record yourself with a timer.

### Mock A — coding (45 minutes)
- 2 problems: 1 medium (arrays/hash maps or sliding window), 1 practical (parse a log file and report the top 5 error codes by count; or write a retry decorator with exponential backoff).
- Talk while you code. State the time and space complexity. Test with edge cases.

### Mock B — system design (45 minutes)
- Pick one you have not done aloud yet: "Design a multi-region rate limiter" or "Design an LLM gateway for 50 internal teams" (auth, quotas, routing, fallbacks, logging, cost per team).
- Use the 7-step method from Day 22.

### Mock C — behavioral + project deep dive (30 minutes)
- "Tell me about yourself" → 2 STAR stories → a P1 deep dive with follow-up questions → "Why this company?"

### After the mocks
- Write the 3 weakest moments in `weak-answers.md` with a better answer.

---

## 2. Certification — AIP-C01 final review

### Steps

1. Read `weak-answers.md` for AIP-C01 aloud.
2. Read the requirement → feature map from Days 22 and 27.
3. Quick facts to remember:
   - 65 scored + 10 unscored, 180 minutes, pass 750, compensatory scoring.
   - Domain weights: 31 / 26 / 20 / 12 / 11.
4. Exam plan: about 2.5 minutes per question. After 90 minutes you should be past question 35. Flag and move on; keep 15 minutes for flagged questions.
5. Test the OnVUE system check. **Stop by 17:00.**

---

## 3. Project — add certifications to LinkedIn

### Steps

1. Add **AIF-C01** and **AI-300** under Licenses & Certifications, with the credential links.
2. Fill the **skills** field for each one (this is what recruiter search reads): for example "Amazon Bedrock, RAG, Prompt Engineering, Responsible AI" and "Azure Machine Learning, MLflow, MLOps, GitHub Actions, Bicep, Microsoft Foundry".
3. Update the headline and the About section with the 3 projects.
4. Turn on "Open to work" for recruiters only, with your target titles and Pune.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Cost-aware architecture (unit economics)

- **What:** Measure cost per unit of value: per request, per customer, per 1,000 LLM answers. Design for the unit cost target.
- **When / trade-off:** Makes cost a design input, not a surprise. Needs tagging and good metrics.
- **Say it in an interview:** "P1 costs about $X per 1,000 questions; the biggest part is generation tokens."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d29-1-cost-aware-architecture-unit-economics.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d29-1-cost-aware-architecture-unit-economics.html)

### 4.2 Data lifecycle and tiering

- **What:** Hot, warm and cold data on different storage (memory/SSD → standard object storage → archive). Retention and deletion rules by policy.
- **When / trade-off:** Large savings and compliance. Retrieval from cold tiers is slow and can cost money.
- **Say it in an interview:** "Logs: 14 days hot in CloudWatch, 1 year in S3 IA, then Glacier."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d29-2-data-lifecycle-and-tiering.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d29-2-data-lifecycle-and-tiering.html)

---

## 5. DSA — Mock coding round

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- The coding practice today is Mock A (see section 1). No extra problems.

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Cost-aware architecture (unit economics); Data lifecycle and tiering (explain each aloud in 1 minute)
<!-- extras-tasks:end -->
- [ ] Mock A: coding (45 minutes)
- [ ] Mock B: system design (45 minutes)
- [ ] Mock C: behavioral + project deep dive (30 minutes)
- [ ] Write the 3 weakest moments with better answers
- [ ] AIP-C01: read weak answers and the feature map aloud
- [ ] AIP-C01: exam time plan; OnVUE system check
- [ ] LinkedIn: add AIF-C01 and AI-300 with skills
- [ ] LinkedIn: headline, About, Open to work
- [ ] Stop by 17:00, sleep by 22:00

## Resources

- LinkedIn certifications: https://www.linkedin.com/help/linkedin/answer/a567169
- Pearson VUE OnVUE (AWS): https://home.pearsonvue.com/aws/onvue
