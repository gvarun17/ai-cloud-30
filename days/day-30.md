# Day 30 — Tue 29 Dec — AIP-C01 EXAM · Final polish and apply in volume · Summary post

> Week 4: Interview mode · Milestone: Cert 3 done

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–08:00 | Light review (feature map only) |
| 09:00–12:30 | **AIP-C01 exam (180 minutes)** |
| 14:30–16:30 | Rest |
| 18:00–19:00 | LinkedIn summary post + applications |

---

## 1. Certification — take the AIP-C01 exam

- Check in 30 minutes early.
- Read each scenario slowly. Find the deciding requirement before you read the options.
- Keep the time plan: past question 35 at 90 minutes; 15 minutes at the end for flagged questions.
- If you do not pass: read the score report (it shows performance by domain), add the weak domains to `weak-answers.md`, and book the retake (AWS requires a 14-day wait).

---

## 2. Interview prep — final polish and apply in volume

### Steps

1. Final check of the resume, LinkedIn and GitHub profile: all links work, all numbers are real.
2. Prepare: your salary range, your notice period/availability, and 4 questions to ask.
3. Send **15–20 more applications** (Cloud Engineer, Platform Engineer, DevOps/AI Platform, GenAI Engineer, MLOps Engineer).
4. For each application, send a short note to a recruiter or engineer at the company with one sentence about your most relevant project.
5. Plan follow-ups: 5–7 days after each application.

---

## 3. Project — summary post

### LinkedIn post (example structure)

1. "In 30 days I…" — 3 certifications (or 2 + exam taken), 3 deployed projects.
2. One line and one number for each project, with links.
3. The most useful thing you learned (for example: "evals matter more than the model choice").
4. "I'm looking for Cloud / Platform / AI engineering roles in Pune" + a call to action.

---

## Next month (after Day 30)

- Keep 1 hour a day for interview practice (1 system design, 2 coding problems, 1 behavioral story per week).
- Keep one project growing (for example multi-tenant P1, or the P2 copilot with write actions behind approval).
- Next certifications to consider: CKA (you have the platform background), or AWS Solutions Architect – Associate.

---


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Bloom filter

- **What:** A small bit array that answers "definitely not present" or "maybe present" for a set. No false negatives; some false positives.
- **When / trade-off:** Saves expensive lookups (DB reads, cache misses). It cannot list or delete items (counting variants can delete).
- **Say it in an interview:** "A Bloom filter in front of the DB skips lookups for keys that do not exist."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-1-bloom-filter.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-1-bloom-filter.html)

### 4.2 Write-ahead log (WAL)

- **What:** Before changing data, the system appends the change to a durable log. After a crash, it replays the log. Replication can also ship the log.
- **When / trade-off:** Gives durability and is the basis of replication in Postgres, Kafka and etcd.
- **Say it in an interview:** "Postgres replicas stream the WAL; that is why replication lag is measured in log position."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-2-write-ahead-log-wal.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-2-write-ahead-log-wal.html)

---

## 5. DSA — Exam day — no DSA today

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Rest your mind for the exam. Keep 2–3 problems a week after today.

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: Bloom filter; Write-ahead log (WAL) (explain each aloud in 1 minute)
<!-- extras-tasks:end -->
- [ ] Take the AIP-C01 exam
- [ ] If needed: read the score report and book the retake
- [ ] Final check of resume, LinkedIn and GitHub links and numbers
- [ ] Prepare salary range, availability and questions to ask
- [ ] Send 15–20 applications with a short note each
- [ ] Plan follow-ups
- [ ] Publish the 30-day summary post
- [ ] Plan next month

## Resources

- AWS retake policy: https://aws.amazon.com/certification/policies/during-testing/
