# Day 23 — Multi-region active-active · Leader election and consensus

> [← Day 22](day-22.md) · [Day 23 plan](../daily-plan/day-23.md) · [Day 24 →](day-24.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Multi-region active-active

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-1-multi-region-active-active.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-1-multi-region-active-active.html)

**The problem.** One region can fail (rarely, but it happens), and users far from your region have high latency. Active-active runs the full system in two or more regions, all serving traffic at once.

**How it works**
1. **Routing:** Route 53 latency-based routing or Global Accelerator sends each user to the nearest healthy region.
2. **Stateless tiers** run in each region (same image, same IaC).
3. **Data** is the hard part:
   - **Multi-writer:** DynamoDB global tables / Cosmos DB multi-region writes. Each region accepts writes; changes replicate in ~1 s; conflicts resolved by **last writer wins** (or custom logic).
   - **Single writer per key:** each user/tenant has a **home region** where their writes go; other regions serve reads. No conflicts.
   - **Single global writer:** Aurora Global Database — one writer region, readers elsewhere (failover promotes a reader). Simpler, but writes from far regions are slow.
4. **Failover:** health checks remove a failed region; the others already run and have the data, so RTO ≈ minutes or less; RPO ≈ the replication lag (~1 s).

**Worked example.** A global SaaS in eu-west-1 and us-east-1 with DynamoDB global tables.
- A user in Berlin writes a document in eu-west-1; it is in us-east-1 within ~1 s.
- The same document is edited in both regions within 1 s: last writer wins, so one edit is lost. Fix: route each document's writes to its home region, or use version checks (conditional writes) and merge.
- eu-west-1 has an outage: Route 53 health checks fail; EU users go to us-east-1 (with +80 ms latency) — no data restore needed.

**On AWS / Azure**
- DynamoDB global tables, Aurora Global Database, S3 Cross-Region Replication, Route 53/Global Accelerator, Application Recovery Controller.
- Cosmos DB multi-region writes, Azure Front Door, geo-replicated Azure SQL.

**Trade-offs and common mistakes**
- Cost about 2× and much more complexity (data conflicts, testing failovers, global uniqueness).
- Mistake: "active-active" stateless tiers in front of a single-region database — that is not active-active.
- Mistake: never testing failover. Do game days.

**Interview Q&A**
- *Q: How do you handle write conflicts in active-active?* A: Avoid them (home region per user or tenant), detect them (version numbers, conditional writes), or resolve them (LWW for low-value data, CRDTs for counters/sets, app merge logic).
- *Q: Active-active or warm standby?* A: Active-active for near-zero RTO and global latency; warm standby (Day 23 interview notes) when minutes of RTO are acceptable and cost matters.

## 2. Leader election and consensus

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d23-2-leader-election-and-consensus.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d23-2-leader-election-and-consensus.html)

**The problem.** Several nodes must agree on one value (who is the leader, what the next log entry is) even when some nodes fail or messages are delayed. If two nodes both believe they are the leader (**split brain**), data is corrupted.

**How it works — Raft, simplified**
1. Each node is a **follower**, **candidate** or **leader**. Time is divided into **terms** (1, 2, 3…).
2. Followers expect heartbeats from the leader. If none arrives within a random **election timeout** (for example 150–300 ms), a follower becomes a candidate, increases the term, votes for itself, and asks others for votes.
3. A node grants at most **one vote per term**, and only to a candidate whose log is at least as up to date as its own.
4. A candidate with votes from a **majority (quorum)** becomes leader and sends heartbeats.
5. **Log replication:** clients send writes to the leader; it appends them to its log, sends them to followers, and **commits** an entry once a majority has stored it. Committed entries are never lost.
6. With 2N+1 nodes the cluster tolerates N failures. A minority partition cannot elect a leader or commit writes, so split brain cannot happen.

**Worked example.** 5 etcd members across 3 AZs (2 + 2 + 1).
- One AZ with 2 members fails: 3 of 5 remain → a majority → a new leader is elected in under a second; Kubernetes keeps working.
- Two AZs fail: 1 of 5 remains → no quorum → no writes (reads may be stale). This is the C in CAP.
- Why not 4 members? A 4-node cluster also tolerates only 1 failure (it needs 3 for a majority) — even numbers add cost without resilience.

**On AWS / Azure**
- etcd (Kubernetes control plane — managed for you in EKS/AKS), ZooKeeper (older Kafka), Kafka KRaft, Consul, Aurora's storage quorum (4 of 6 copies for writes).
- DynamoDB conditional writes or lease tables are used for simple leader election in apps.

**Trade-offs and common mistakes**
- Each write needs a majority round trip — consensus clusters are for small, critical metadata, not bulk data.
- Spread members across AZs; keep latency between them low.
- Mistake: a 2-node cluster (it cannot survive any failure without risking split brain).

**Interview Q&A**
- *Q: Why do etcd clusters have 3 or 5 members?* A: A majority quorum: 3 tolerates 1 failure, 5 tolerates 2; even sizes add no tolerance.
- *Q: How does Raft prevent two leaders?* A: A leader needs a majority of votes in a term, and each node votes once per term; two majorities always overlap, so two leaders in one term are impossible. Old leaders step down when they see a higher term.
