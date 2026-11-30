# Day 12 — Fri 11 Dec — Advanced RAG · AI-300 start: Azure + MLOps infrastructure · P1 evals in CI

> Week 2: LLMs + RAG · AI-300 exam in 6 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AI-300 study guide, Azure basics, MLOps infrastructure |
| 09:30–12:30 | Interview prep: advanced RAG and failure modes |
| 13:30–16:00 | Project: P1 golden set + evals in CI |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — advanced RAG and failure modes

### What to know

**Retrieval improvements**
- **Hybrid search:** keyword (BM25) finds exact terms like error codes and names; vectors find meaning. Merge with RRF.
- **Reranking:** a cross-encoder reads the query and the chunk together. It is slower but much more accurate. Retrieve 20–50, rerank to 5.
- **Query rewriting:** turn "what about the second one?" into a standalone question using chat history.
- **Multi-query / HyDE:** make several versions of the query, or a hypothetical answer, and search with each.
- **Parent-child chunks:** search small chunks for precision, then return the bigger parent section for context.
- **Metadata filters:** date, product, team, access level.

**Failure modes and fixes**

| Failure | Symptom | Fix |
| --- | --- | --- |
| Wrong chunk retrieved | Answer is about a nearby topic | Hybrid search, reranking, better chunking, metadata filters |
| Right info split across chunks | Partial answer | Larger chunks, overlap, parent-child retrieval |
| Missing context | "I don't know" when the doc exists | Check ingestion and parsing (tables, PDFs), raise k |
| Lost in the middle | Model ignores chunks in the middle of a long context | Fewer, better-ranked chunks; put the best first |
| Stale data | Old answer after a doc update | Incremental re-indexing, delete handling, show doc dates |
| Hallucinated citation | Cites a source that does not say that | Faithfulness evals, citation check in code |
| Access leak | User sees a doc they should not | Filter by ACL at retrieval, not after |

**How to debug a bad answer (say this in interviews)**
1. Look at the retrieved chunks first. Was the right chunk in the top k?
2. If no → a retrieval problem (chunking, embedding, query, filters).
3. If yes → a generation problem (prompt, context order, model choice).
4. Add the case to the eval set so that it never comes back.

<!-- deep:interview:start -->
### Deep dive: a systematic way to improve a RAG system

When a RAG system gives poor answers, teams often change the model first. Strong engineers measure and fix the pipeline stage by stage.

**1. Build the golden set.** 50–200 real questions with the expected source documents (and reference answers for some). Include easy, hard, ambiguous and **out-of-scope** questions. This set is your test suite.

**2. Measure retrieval separately.** Hit rate@k and MRR. If the right chunk is not in the top 5, no prompt can fix the answer. Typical fixes, in order:
- better **chunking** (structure-aware, keep headings);
- **hybrid search** (BM25 + vectors with RRF) — big gains for IDs, error codes, product names;
- a **reranker** on the top 20–50;
- **query rewriting** for follow-up questions ("what about the second one?" → a full question);
- **metadata filters** (product, version, date).

**3. Then measure generation.** Faithfulness (claims supported by context), answer relevance, refusal correctness. Fixes: clearer instructions ("answer only from the context; cite IDs; say you don't know"), put the best chunks first, fewer but better chunks (avoid "lost in the middle"), a stronger model only if the prompt is not the issue.

**4. Make it a loop.** Every user-reported bad answer becomes a new golden-set item. CI runs the evals on every change and blocks regressions.

**Worked example.** Baseline: hit@5 = 0.62, faithfulness 0.81. Structure-aware chunking → hit@5 0.71. Hybrid search → 0.83 (error-code questions fixed). Reranker → 0.90. Prompt with citation rules → faithfulness 0.93. Total cost increase: a reranker call (~30 ms) per question. This kind of story — numbers per change — is exactly what interviewers want to hear about your project.
<!-- deep:interview:end -->

### Questions to answer aloud

1. Your RAG bot gives wrong answers for error codes like `ERR-4012`. Why, and what do you change?
2. How do you debug one bad RAG answer?
3. What is "lost in the middle," and how do you avoid it?
4. Where do you enforce document permissions in a RAG system?
5. How do you show that hybrid search + reranking is better than vector only?

---

## 2. Certification — AI-300: start

### Exam facts

- Exam AI-300: *Operationalizing Machine Learning and Generative AI Solutions*. It earns **Microsoft Certified: Machine Learning Operations Engineer Associate**.
- 120 minutes. Pass mark 700 out of 1,000. The price depends on your country.
- Microsoft Learn is open during the exam, but the timer does not stop.
- Skills measured:
  1. Design and implement MLOps infrastructure (15–20%)
  2. Implement machine learning model lifecycle and operations (25–30%)
  3. Design and implement GenAIOps infrastructure (20–25%)
  4. Implement generative AI quality assurance and observability (10–15%)
  5. Optimize generative AI systems and model performance (10–15%)
- Products in scope: Azure Machine Learning (SDK and CLI v2), Microsoft Foundry, GitHub Actions, Bicep, Azure CLI, MLflow.

### Azure for an AWS engineer (quick map)

| Azure | AWS equivalent |
| --- | --- |
| Tenant (Microsoft Entra ID) | Identity root (like IAM Identity Center + the org) |
| Management group | AWS Organizations OU |
| Subscription | AWS account |
| Resource group | No direct match (a folder for resources with a shared lifecycle) |
| Entra ID user / group | IAM Identity Center user / group |
| Service principal / app registration | IAM role for an app |
| **Managed identity** (system- or user-assigned) | IAM role attached to a resource |
| Azure RBAC role assignment (scope + role + principal) | IAM policy attachment |
| Key Vault | Secrets Manager + KMS |
| Storage account (Blob) | S3 |
| Container Registry (ACR) | ECR |
| Azure Monitor / Log Analytics / Application Insights | CloudWatch / CloudWatch Logs / X-Ray |
| Bicep / ARM | CloudFormation |

### Domain 1 — Design and implement MLOps infrastructure (15–20%)

**Azure Machine Learning workspace**
- The top-level resource for ML work. It links to: a **storage account** (default datastore), a **Key Vault**, **Application Insights**, and a **Container Registry**.
- **Compute:**
  - **Compute instance:** a personal dev VM (notebooks). Set auto-shutdown on idle.
  - **Compute cluster:** auto-scaling nodes for training jobs. Set **min nodes = 0** so that it costs nothing when idle.
  - **Serverless compute:** Azure ML manages the compute for a job.
  - **Kubernetes compute (attached AKS / Arc):** run jobs or endpoints on your own cluster.
- **Datastores:** connections to Blob, ADLS Gen2, Azure Files. Use identity-based access (no account keys).
- **Data assets:** versioned references to data (`uri_file`, `uri_folder`, `mltable`).
- **Environments:** a Docker image + conda/pip dependencies. Curated (built-in) or custom. Versioned.
- **Registries:** share models, environments and components across workspaces (dev → test → prod).

**Infrastructure as code**
- **Bicep:** a declarative language that compiles to ARM templates. `az deployment group create -g <rg> -f main.bicep`.
- **Azure CLI ML extension (v2):** `az ml workspace create`, `az ml compute create`, `az ml job create -f job.yml`.
- YAML files describe jobs, environments, endpoints and deployments.

**Security**
- Managed identities for the workspace and compute.
- RBAC roles: AzureML Data Scientist, AzureML Compute Operator, Contributor, Reader.
- Network isolation: managed virtual network (allow internet outbound, or allow only approved outbound), private endpoints for the workspace.

<!-- deep:cert:start -->
### Deep dive: what Azure Machine Learning is, in AWS terms

You know AWS well, so learn Azure ML by mapping it.

| Azure ML | Closest AWS idea |
| --- | --- |
| Workspace | A SageMaker domain/project: the home for all ML assets |
| Compute instance | A SageMaker notebook / Studio instance |
| Compute cluster (min 0) | SageMaker training compute that scales to zero |
| Serverless compute | SageMaker managed training without choosing a cluster |
| Datastore | A registered link to S3 (here: Blob/ADLS) |
| Data asset (`uri_file`, `uri_folder`, `mltable`) | A versioned dataset reference |
| Environment | A container image + dependencies (versioned) |
| Job (command, sweep, pipeline) | Training jobs, tuning jobs, SageMaker Pipelines |
| Component | A reusable pipeline step |
| Model registry | SageMaker Model Registry |
| Managed online endpoint | SageMaker real-time endpoint |
| Batch endpoint | Batch transform |
| Registry (shared) | Cross-account model/artifact sharing |
| MLflow tracking (built in) | SageMaker managed MLflow / Experiments |

**What the workspace needs.** When you create a workspace, Azure creates or links a **storage account** (default datastore and artifacts), a **Key Vault** (secrets, connection keys), **Application Insights** (monitoring of endpoints) and a **Container Registry** (environment images). Exam questions often ask which of these is used for what.

**Identity and access.** Azure uses **Microsoft Entra ID** identities and **Azure RBAC** role assignments (role + principal + scope). Give compute and endpoints **managed identities**, and grant them roles on storage and Key Vault — the same idea as an IAM role on an EC2 instance. Built-in roles: AzureML Data Scientist (run jobs, deploy), AzureML Compute Operator, Reader, Contributor.

**Infrastructure as code.** The exam names **Bicep** (declarative, compiles to ARM) and the **Azure CLI ML extension (v2)**, where jobs, environments and endpoints are YAML files: `az ml job create -f train.yml`. This feels like Terraform + kubectl-style YAML — use that intuition.

**Worked example.** A team wants training to cost nothing when idle, run on GPUs only for jobs, and keep secrets out of code: a compute cluster with min nodes 0 and a GPU SKU, environments in ACR, credentials in Key Vault accessed through the workspace's managed identity, and everything deployed from Bicep in a GitHub Actions workflow.
<!-- deep:cert:end -->

### Self-check

1. Which 4 Azure resources does an Azure ML workspace depend on?
2. How do you make a compute cluster cost nothing when no jobs run?
3. What is the Azure equivalent of an IAM role attached to an EC2 instance?
4. How do you share a model between a dev workspace and a prod workspace?
5. Which language do you use for Azure IaC in this exam?

<details><summary>Answers</summary>

1. Storage account, Key Vault, Application Insights, Container Registry. 2. Min nodes = 0 (with an idle scale-down time). 3. A managed identity. 4. An Azure ML registry. 5. Bicep.
</details>

---

## 3. Project — P1 golden set and evals in CI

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

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 CAP and PACELC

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

### 4.2 Consistency models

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

---

## 5. DSA — Trees: depth-first search

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d12-trees-depth-first-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d12-trees-depth-first-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A binary tree is recursive: a node + a left subtree + a right subtree. **Depth-first search (DFS)** solves a problem for each subtree and combines the results. Ask two questions: (1) What is the answer for an empty tree (base case)? (2) If I know the answers for the left and right subtrees, how do I get the answer for this node? Orders: **pre-order** (node, left, right), **in-order** (left, node, right — sorted for a BST), **post-order** (left, right, node — when the node needs its children's results).

**Spot it when**
- "Height/depth", "diameter", "path sum", "balanced?", "invert/mirror", "same tree?".
- Anything that can be defined on subtrees.

**Walkthrough (Max Depth of 3 → (9), (20 → 15, 7)).** depth(9) = 1 (both children empty → 0 + 1). depth(15)=1, depth(7)=1 → depth(20) = 1 + max(1,1) = 2. depth(3) = 1 + max(1, 2) = 3.

**Template**
```python
def dfs(node):
    if not node:
        return BASE
    left = dfs(node.left)
    right = dfs(node.right)
    return COMBINE(node, left, right)
```
For answers that are not the return value (like the diameter), keep a variable outside (`self.best` or `nonlocal best`) and update it at each node.

**Complexity.** O(n) time (each node once); O(h) space for the recursion stack (h = height: log n if balanced, n if skewed).

**Common mistakes**
- Missing the `None` base case.
- Diameter: returning the diameter instead of the height from the helper (return the height; update the best diameter separately).
- Very deep trees: Python's recursion limit (~1,000) — mention an iterative stack version.

**Practice**

**1. [Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/)** — *Hint:* swap the children, then invert both subtrees.
<details><summary>Solution</summary>

```python
def invertTree(root):
    if root:
        root.left, root.right = invertTree(root.right), invertTree(root.left)
    return root
```
O(n) time, O(h) space.
</details>

**2. [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/)**
<details><summary>Solution</summary>

```python
def maxDepth(root):
    return 0 if not root else 1 + max(maxDepth(root.left), maxDepth(root.right))
```
</details>

**3. [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/)** — *Hint:* at each node, the longest path through it = height(left) + height(right).
<details><summary>Solution</summary>

```python
def diameterOfBinaryTree(root):
    best = 0
    def height(node):
        nonlocal best
        if not node:
            return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)
        return 1 + max(l, r)
    height(root)
    return best
```
O(n) time, O(h) space.
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: CAP and PACELC; Consistency models (explain each aloud in 1 minute)
- [ ] DSA (Trees: depth-first search): Invert Binary Tree, Maximum Depth of Binary Tree, Diameter of Binary Tree
<!-- extras-tasks:end -->
- [ ] Study retrieval improvements and the failure-mode table
- [ ] Practice "how to debug a bad RAG answer"
- [ ] Answer the 5 interview questions aloud
- [ ] AI-300: read the official study guide and note the 5 domain weights
- [ ] AI-300: learn the Azure-for-AWS map
- [ ] AI-300 Domain 1: workspace, compute, datastores, environments, registries, Bicep, CLI v2
- [ ] Create a free Azure account and a resource group `rg-mlops-dev`
- [ ] Answer the 5 self-check questions
- [ ] P1: 30-question golden set
- [ ] P1: eval script (hit rate, MRR, faithfulness, refusal)
- [ ] P1: comparison table of 3 retrieval modes in the README
- [ ] P1: CI gate on eval scores

## Resources

- AI-300 study guide: https://learn.microsoft.com/credentials/certifications/resources/study-guides/ai-300
- Azure ML workspace concepts: https://learn.microsoft.com/azure/machine-learning/concept-workspace
- Azure ML CLI v2: https://learn.microsoft.com/azure/machine-learning/how-to-configure-cli
