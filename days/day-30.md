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

<!-- deep:interview:start -->
### Deep dive: applying in volume without losing quality

**The weekly rhythm after today.**
- **Monday–Friday:** 3–4 tailored applications a day. For each: adjust the summary and top bullets to the job's keywords, apply, and send one short message to a recruiter or engineer at the company with your most relevant project link.
- **Follow up** after 5–7 days, once, politely, with something new (a new demo, a certificate earned).
- **Keep skills warm:** 2 coding problems, 1 design question, 1 behavioral story each week.

**Track everything** (company, role, date, contact, status, next step, notes from calls). Patterns appear: which titles respond, which keywords matter, where you lose (screens vs technical rounds) — then adjust.

**When an interview is scheduled:** research the company's stack and products, prepare 2 project stories that match the role, review the job's key technologies on your day guides, prepare questions to ask, and confirm your salary range and notice period.

**Offer stage:** compare total compensation, role scope, team, learning, and stability. Negotiate politely with data (market ranges, competing offers), and get the final offer in writing.
<!-- deep:interview:end -->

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

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 Bloom filter

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-1-bloom-filter.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-1-bloom-filter.html)

**The problem.** A service checks "does this key exist?" millions of times a second (for example a username, a malicious URL, or whether an SSTable has a key). Most answers are "no", but each check costs a DB or disk read. A Bloom filter answers most "no" cases from a small amount of memory.

**How it works**
1. A **bit array** of m bits, all 0, and **k hash functions**.
2. **Add** an item: compute its k hashes, set those k bits to 1.
3. **Check** an item: compute the k hashes.
   - If **any** of those bits is 0 → the item is **definitely not** in the set.
   - If **all** are 1 → the item is **probably** in the set (it may be a **false positive**, because other items set those bits).
4. No false negatives. You cannot delete items from a basic filter (a counting Bloom filter can).
5. Size: for n items and a false-positive rate p, m ≈ −n·ln(p)/(ln 2)² bits, k ≈ (m/n)·ln 2. Rule of thumb: ~10 bits per item gives ~1% false positives.

**Worked example.** 100 million known-bad URLs; the browser must check each visit.
- Store all URLs: several GB. Bloom filter at 1%: 100M × ~10 bits ≈ 120 MB, with k = 7 hashes.
- 99% of safe URLs get "definitely not" from memory in microseconds; ~1% of safe URLs are "maybe" and need a server check. Bad URLs are always "maybe" → checked → blocked.

**Where it is used**
- LSM databases (Cassandra, RocksDB, HBase) keep a Bloom filter per SSTable to skip files that cannot contain a key.
- Caches and CDNs (avoid caching one-hit wonders), duplicate detection in streams, and "username taken?" pre-checks.

**On AWS / Azure**
- Redis/Valkey Bloom filter support (Redis Stack / Valkey bloom module where available), DynamoDB and other databases use them internally; OpenSearch/Lucene and Parquet files use Bloom filters for fast lookups.

**Trade-offs and common mistakes**
- Mistake: using it when false positives are not acceptable without a backing check.
- Mistake: filling it beyond its planned n — the false-positive rate rises quickly. Rebuild or use scalable Bloom filters.

**Interview Q&A**
- *Q: How do you check if a username is taken among 500M users quickly?* A: A Bloom filter in memory answers most "available" cases instantly; on "maybe", check the DB (with a unique constraint as the real guarantee).
- *Q: Why can't a Bloom filter have false negatives?* A: Adding an item sets all its bits; bits are never cleared, so a member always finds all its bits set.

### 4.2 Write-ahead log (WAL)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d30-2-write-ahead-log-wal.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d30-2-write-ahead-log-wal.html)

**The problem.** A database changes data pages in memory and writes them to disk later. If the server crashes in between, committed changes would be lost or pages would be half-written. Durability needs a cheaper, safer way to record changes first.

**How it works**
1. Before a change is applied to the data files, the database **appends a record** describing it to the **write-ahead log (WAL)**: a sequential, append-only file. Each record has a **log sequence number (LSN)**.
2. On commit, the WAL is **flushed to disk (fsync)**. Sequential appends are fast. Then the client gets "committed".
3. Changed data pages stay in memory and are written later in batches; a **checkpoint** records that all changes up to some LSN are in the data files.
4. **Crash recovery:** on restart, the database replays the WAL from the last checkpoint and redoes the committed changes. Nothing committed is lost.
5. **Replication:** replicas receive the WAL stream and apply it (Postgres streaming replication). Replication lag = how far the replica's applied LSN is behind the leader's.
6. **Point-in-time recovery (PITR):** base backup + archived WAL → restore to any second.

**Worked example.** `UPDATE accounts SET balance = 70 WHERE id = 7` commits at LSN 1042. Power fails 2 s later, before the page was written.
- On restart: the last checkpoint is at LSN 1000; replay 1001–1042; account 7 has balance 70. Durable.
- Replica: applied LSN 1040 at the crash → if promoted, it lacks 2 records (≈ the RPO of async replication).

**Where else it appears**
- Kafka's commit log, etcd/Raft logs, LSM-tree databases (WAL + memtable), file systems with journaling, and the event store in event sourcing — all "log first, then apply".

**On AWS / Azure**
- RDS/Aurora PITR (WAL/redo logs to S3), Aurora's storage layer is log-based ("the log is the database"); DynamoDB PITR; Azure SQL / PostgreSQL PITR.
- CDC tools (DMS, Debezium) read the WAL/binlog to stream changes to other systems.

**Trade-offs and common mistakes**
- Every commit waits for an fsync — group commit batches them; `synchronous_commit=off` trades durability for speed.
- Mistake: running out of disk because WAL is retained for a stuck replication slot or a dead CDC consumer.

**Interview Q&A**
- *Q: How does a database guarantee durability?* A: Write-ahead logging: the change is appended to the WAL and flushed before commit returns; data files are updated later; recovery replays the WAL.
- *Q: How does CDC work?* A: It reads the database's log (WAL/binlog) and turns each change into an event — no polling and no changes to app code.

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
