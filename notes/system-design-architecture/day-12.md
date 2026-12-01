# Day 12 — CAP and PACELC · Consistency models

> [← Day 11](day-11.md) · [Day 12 plan](../daily-plan/day-12.md) · [Day 13 →](day-13.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. CAP and PACELC

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d12-1-cap-and-pacelc.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d12-1-cap-and-pacelc.html)

**The problem.** Data is copied across nodes or regions. The network between them can fail (a **partition**). During that time, a node cannot know the latest value from the other side. It must choose: refuse the request (stay consistent) or answer with possibly old data (stay available).

**How it works**
- **CAP:** in a distributed system with a network **P**artition, you can have **C**onsistency (every read sees the latest write) **or** **A**vailability (every request gets a non-error answer), not both. Partitions will happen, so the real choice is C or A *during a partition*.
- **CP systems** refuse or block some requests during a partition (etcd, ZooKeeper, a single-leader SQL DB that will not accept writes on the minority side).
- **AP systems** keep answering and reconcile later (DynamoDB with eventual reads, Cassandra with low consistency levels, DNS).
- **PACELC** adds the normal case: **E**lse (no partition) you trade **L**atency vs **C**onsistency. Waiting for replicas to confirm is slower.

**Worked example.** Two regions, a bank balance and a "likes" counter. The link between regions fails for 2 minutes.
- Balance (CP): the minority region rejects withdrawals (503) to avoid overdrafts. Some users see errors; no money is lost.
- Likes (AP): both regions accept likes; when the link returns, the counts are merged (sum). Users never see errors; counts are briefly different.

**On AWS / Azure**
- DynamoDB: eventually consistent reads (default, AP-leaning) or strongly consistent reads (single region); global tables are multi-region, last-writer-wins.
- Aurora Global Database: one writer region (consistency) with replicas.
- Cosmos DB: five consistency levels (strong, bounded staleness, session, consistent prefix, eventual) — a clear PACELC example.

**Trade-offs and common mistakes**
- Mistake: "we choose CA" — not possible across a network that can partition.
- Mistake: one choice for the whole system. Choose per data type and per operation.
- Strong consistency across regions costs ~100 ms+ per write.

**Interview Q&A**
- *Q: Is your design CP or AP?* A: Per data: payments and inventory reservations are CP; feeds, counters, recommendations are AP. I explain what users see during a partition for each.
- *Q: What does PACELC add?* A: Even with no failure, stronger consistency costs latency. So it is a trade-off every day, not only during outages.

## 2. Consistency models

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d12-2-consistency-models.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d12-2-consistency-models.html)

**The problem.** "Consistent" means different things. Choosing the right model gives correct behavior where it matters and speed elsewhere. Interviewers want to see that you can name the model a feature needs.

**The models (strong → weak)**
1. **Linearizable (strong):** every read returns the latest completed write, as if there were one copy. Expensive across replicas.
2. **Sequential / consistent prefix:** everyone sees writes in the same order, but possibly behind.
3. **Causal:** if A causes B (a reply to a post), everyone sees A before B.
4. **Session guarantees** (per user):
   - **Read-your-writes:** you always see your own changes.
   - **Monotonic reads:** you never see data go "back in time".
5. **Eventual:** if writes stop, all replicas become the same eventually. No ordering promise in between.

**How to choose — worked example: a social app**
- Profile edits → read-your-writes: route the editor's reads to the leader for a few seconds.
- Comment threads → causal: a reply must not appear before the comment it replies to (use ordered streams per thread).
- Like counts → eventual: being off by a few for a second is fine.
- Username uniqueness → linearizable: use a conditional write on a single key in one strongly consistent store.
- Account balance → linearizable/serializable transactions.

**On AWS / Azure**
- DynamoDB: `ConsistentRead=true` for strong reads in one region; conditional writes and transactions for uniqueness and invariants.
- S3: strong read-after-write consistency for all operations.
- Cosmos DB's levels map almost directly to this list; "session" is its default.

**Trade-offs and common mistakes**
- Stronger = more latency, lower availability during failures, higher cost.
- Mistake: building uniqueness checks as "read, then write" on an eventually consistent store — race conditions. Use conditional writes.
- Mistake: assuming caches are consistent with the DB.

**Interview Q&A**
- *Q: What consistency does a shopping cart need?* A: Session (read-your-writes) for the user; eventual is fine across devices for a few seconds. Checkout and inventory reservation need strong guarantees.
- *Q: How do you guarantee unique usernames in DynamoDB?* A: A separate item keyed by the username, created with `attribute_not_exists`, inside a transaction with the user item.
