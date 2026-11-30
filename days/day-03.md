# Day 03 — Wed 2 Dec — Networking and Linux · AIF-C01 Domain 2 · P1 FastAPI + Docker

> Week 1: Cloud core + platform · AIF-C01 exam in 8 days

## Time blocks

| Time | Block |
| --- | --- |
| 07:00–09:00 | Certification: AIF-C01 Domain 2 |
| 09:30–12:30 | Interview prep: networking and Linux |
| 13:30–16:00 | Project: P1 FastAPI app + Dockerfile |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Review wrong answers |

---

## 1. Interview prep — networking fundamentals and Linux

### What to know

**"What happens when you type a URL?" (practice a 3-minute answer)**
1. The browser parses the URL and checks its cache and HSTS list.
2. DNS: browser cache → OS cache → resolver → root → TLD → authoritative server. The answer is an A/AAAA record (or a CNAME chain).
3. TCP three-way handshake: SYN, SYN-ACK, ACK.
4. TLS handshake (TLS 1.3): ClientHello with the supported ciphers and a key share; ServerHello with the certificate; the client checks the certificate chain and the hostname; both sides make session keys.
5. HTTP request: method, path, headers, cookies. HTTP/2 multiplexes many requests on one connection. HTTP/3 runs on QUIC (UDP).
6. On the server side: CDN edge → load balancer → app server → cache/DB.
7. The response comes back. The browser parses HTML, gets CSS/JS/images, and renders the page.

**DNS records**
- A / AAAA (IPv4 / IPv6), CNAME (alias to another name, not allowed at the zone apex), ALIAS (Route 53 alias to AWS resources, allowed at the apex), MX, TXT, NS, SOA.
- TTL controls caching. Lower the TTL before a migration.

**Route 53 routing policies**
- Simple, weighted (canary), latency-based, failover (with health checks), geolocation, geoproximity, multivalue answer.

**CloudFront**
- A CDN with edge caches. Origins: S3 (use Origin Access Control), ALB, or custom.
- Cache behaviors by path. Cache key and TTLs. Invalidations cost money, so version your file names instead.
- Supports AWS WAF, signed URLs and cookies, and Lambda@Edge / CloudFront Functions.

**TCP vs UDP**
- TCP: connection, ordered, reliable, flow and congestion control.
- UDP: no connection, no guarantee, low overhead (DNS, video, QUIC).

**Linux troubleshooting commands**

| Question | Command |
| --- | --- |
| What uses the CPU or memory? | `top`, `htop`, `free -h`, `vmstat 1` |
| Which process listens on a port? | `ss -tulpn` |
| Is the disk full? | `df -h`, `du -sh /* 2>/dev/null`, `df -i` (inodes) |
| What do the logs say? | `journalctl -u <service> -f`, `/var/log/` |
| Is the network path OK? | `ping`, `traceroute`/`mtr`, `curl -v`, `nc -zv host port` |
| DNS? | `dig +short name`, `dig name @8.8.8.8` |
| TLS? | `openssl s_client -connect host:443 -servername host` |
| Disk I/O? | `iostat -x 1`, `iotop` |
| Why did a process die? | `dmesg -T \| grep -i oom` |

<!-- deep:interview:start -->
### Deep dive: debugging "the site is slow / unreachable" from the network up

When an interviewer says "users cannot reach the site", walk the layers in order and name the tool for each.

**1. DNS.** `dig app.example.com` — does it resolve, to the right IP, with what TTL? A wrong record or a stale cached answer after a migration is common. Check from several resolvers (`dig @8.8.8.8`). In Route 53, check the record, health checks and routing policy.

**2. Reachability and TCP.** `curl -v https://app.example.com` shows the IP it connects to, the TCP connect time, and the TLS handshake. "Connection timed out" points to the network (security groups, NACLs, routes, a load balancer with no healthy targets). "Connection refused" means the host answered but nothing listens on that port. `nc -zv host 443` tests the port alone.

**3. TLS.** `openssl s_client -connect host:443 -servername host` shows the certificate chain, expiry dates and the name. Expired certificates and missing intermediate certificates break some clients but not others. SNI matters when one IP serves many names.

**4. HTTP and the load balancer.** A 502 from an ALB means the target sent an invalid response or closed the connection (app crash, wrong port, keep-alive timeout shorter than the ALB's). A 503 means no healthy targets. A 504 means the target did not answer in time. ALB access logs and target health show which.

**5. The host (Linux).** On the instance or container: `top`/`vmstat` (CPU, run queue), `free -h` (memory, swap), `df -h` and `df -i` (disk and inodes), `ss -tulpn` (is the app listening, on which address — `127.0.0.1` vs `0.0.0.0` is a common mistake in containers), `journalctl -u app` or container logs (errors), `dmesg -T | grep -i oom` (the kernel killed the process).

**Worked example.** After a deploy, users get 502s. `curl -v` to the ALB works for TLS; the ALB shows targets "unhealthy". On a task, `ss -tulpn` shows the app listening on `127.0.0.1:8000`. The new Dockerfile changed the bind address. Fix: bind to `0.0.0.0`. Total time to root cause: a few minutes, because you followed the layers instead of guessing.
<!-- deep:interview:end -->

### Questions to answer aloud

1. Explain "what happens when you type a URL" in 3 minutes.
2. A site works by IP but not by name. What do you check?
3. Users in one region see old content after a deploy. Why? How do you fix it?
4. A server has free disk space by `df -h` but cannot create files. Why?
5. CNAME vs Route 53 alias record?
6. Which Route 53 policy do you use for a 10% canary?

### Mini-lab (30 minutes)

```bash
dig +trace example.com
curl -v https://example.com -o /dev/null
openssl s_client -connect example.com:443 -servername example.com </dev/null | openssl x509 -noout -dates -subject -issuer
ss -tulpn
```

Write one line for each: what it shows and when you use it.

---

## 2. Certification — AIF-C01 Domain 2: Fundamentals of GenAI (24%)

### What to know

**Core ideas**
- **Token:** a piece of text (about ¾ of a word in English). Models read and write tokens. Cost and limits are counted in tokens.
- **Embedding:** a vector of numbers that represents meaning. Similar meaning → vectors close together.
- **Transformer:** the neural network architecture behind LLMs. Self-attention lets each token look at all other tokens.
- **Foundation model (FM):** a large model pre-trained on broad data. You adapt it to many tasks.
- **LLM:** a foundation model for text.
- **Context window:** the maximum number of tokens (prompt + response) that the model handles at one time.
- **Multimodal:** handles more than one input type (text and images).
- **Diffusion model:** makes images by removing noise step by step.

**Inference parameters**
- **Temperature:** higher = more random and creative; lower = more focused and repeatable.
- **Top-p:** sample only from the smallest set of tokens whose probabilities add up to p.
- **Top-k:** sample only from the k most likely tokens.
- **Max tokens:** limits the response length (and cost).
- **Stop sequences:** stop generation when this text appears.

**FM lifecycle**
Data selection → model selection → pre-training → fine-tuning → evaluation → deployment → feedback.

**Benefits of GenAI:** adaptability, speed of content creation, simple interface (natural language), personalization.

**Limits and risks of GenAI**
- **Hallucination:** confident but wrong output.
- Non-determinism: the same prompt can give different answers.
- Knowledge cutoff: no knowledge after the training data.
- Interpretability: hard to explain why the model gave an answer.
- Bias, toxicity, IP and privacy risks.
- Cost and latency at scale.

**AWS GenAI services**
- **Amazon Bedrock:** managed FMs from several providers through one API. Knowledge Bases (managed RAG), Agents, Guardrails, model evaluation, fine-tuning.
- **SageMaker JumpStart:** deploy and fine-tune open models on SageMaker infrastructure.
- **Amazon Q Business:** a GenAI assistant over company data. **Amazon Q Developer:** a coding assistant.
- **PartyRock:** a no-code Bedrock playground for learning.

**Cost factors:** tokens in and out, model size, on-demand vs provisioned throughput, latency needs, regional availability.

<!-- deep:cert:start -->
### Deep dive: how a foundation model turns a prompt into an answer

Domain 2 checks that you understand what an FM does well, what it does badly, and which knobs change its behavior.

**From prompt to tokens.** The model splits text into **tokens**. Prices, limits and latency are all in tokens: a 10-page document can be 5,000 tokens. The **context window** (for example 200k tokens) must hold the system prompt, the conversation, any retrieved documents and the answer.

**From tokens to meaning.** Each token becomes an **embedding** vector. The transformer's **self-attention** lets every token weigh every other token ("bank" next to "river" vs next to "loan"). Embeddings are also used on their own: to compare meaning (semantic search, RAG, clustering, recommendations).

**From meaning to output.** The model predicts a probability for every possible next token, picks one, adds it, and repeats. **Temperature** reshapes the probabilities: near 0 → almost always the most likely token (consistent, good for extraction and classification); higher → more variety (good for brainstorming). **Top-p** keeps only the most likely tokens whose probabilities add up to p. **Max tokens** caps the length and the cost. **Stop sequences** end the output early.

**Why hallucinations happen.** The model produces **likely** text, not **verified** text. If the fact is not in its training data or its context, it still writes something fluent. Exam answers that reduce hallucinations: RAG with trusted sources, lower temperature, instructions to say "I don't know", grounding checks (Guardrails), and human review for high-risk output.

**Choosing a model (exam pattern).** The "best" model is the **smallest/cheapest that meets the requirement**: modality (text, image, multimodal), context length, latency, language, cost, and whether it can be customized. Multimodal models handle text + images; diffusion models generate images; embedding models produce vectors, not text.

**Worked example.** "A company needs product descriptions with consistent style and wants the same output for the same input." → Bedrock text model, low temperature, a prompt template with examples (few-shot). "It must also follow the brand voice precisely across thousands of products." → consider fine-tuning after prompt engineering.
<!-- deep:cert:end -->

### Self-check

1. You want the same answer for the same prompt every time. Which parameter do you change, and how?
2. What is a hallucination, and name one way to reduce it.
3. What does an embedding represent?
4. Which AWS service gives API access to models from several providers?
5. Why are costs counted in tokens?

<details><summary>Answers</summary>

1. Lower the temperature (close to 0). 2. Confident wrong output; use RAG with trusted sources (or lower temperature, or ask for citations). 3. The meaning of text as a vector. 4. Amazon Bedrock. 5. Models process tokens, and compute grows with the number of tokens.
</details>

---

## 3. Project — P1: FastAPI app and multi-stage Dockerfile

### Lab steps

1. Create `app/` in the P1 repo:
   ```
   app/
     main.py
     requirements.txt
     tests/test_health.py
   Dockerfile
   .dockerignore
   ```
2. `app/main.py`:
   ```python
   from fastapi import FastAPI
   import os

   app = FastAPI(title="rag-platform")

   @app.get("/healthz")
   def healthz():
       return {"status": "ok", "version": os.getenv("APP_VERSION", "dev")}
   ```
3. `app/tests/test_health.py` with `fastapi.testclient.TestClient` that checks status 200.
4. Multi-stage `Dockerfile`:
   ```dockerfile
   FROM python:3.12-slim AS build
   WORKDIR /app
   COPY app/requirements.txt .
   RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

   FROM python:3.12-slim
   RUN useradd -r -u 10001 appuser
   WORKDIR /app
   COPY --from=build /install /usr/local
   COPY app/ .
   USER appuser
   EXPOSE 8000
   HEALTHCHECK CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/healthz')"
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```
5. Build and run it: `docker build -t rag-platform:dev . && docker run -p 8000:8000 rag-platform:dev`. Then `curl localhost:8000/healthz`.
6. Check the image size (`docker images`). Note it in the README.

---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 CDN and edge caching

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d03-1-cdn-and-edge-caching.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d03-1-cdn-and-edge-caching.html)

**The problem.** Your servers are in us-east-1. A user in Pune downloads a 2 MB JavaScript file. Each round trip is about 250 ms, and the download needs many round trips, so the page is slow. Every user also hits your origin for the same file.

**How it works**
1. A **CDN** has hundreds of edge locations (PoPs) close to users.
2. DNS sends the user to a nearby edge.
3. **Cache hit:** the edge has the file and returns it in a few ms.
4. **Cache miss:** the edge fetches it from the origin (S3 or your ALB), returns it, and keeps a copy until the **TTL** ends.
5. The **cache key** decides what counts as "the same" object: usually the path, plus any headers, cookies or query strings that you choose to include.
6. TLS terminates at the edge, and the edge keeps warm connections to the origin, so even uncached (dynamic) requests are faster.

**Worked example.** 1 million page views a day, each loading 3 MB of static files.
- No CDN: 3 TB/day leaves your origin, and every user waits for long-distance round trips.
- CDN with a 98% hit rate: the origin serves 60 GB/day; users get files from about 20 ms away.
- Deploy: name files with a content hash (`app.4f2a.js`). A new deploy creates `app.9c1b.js`, so there is no need to invalidate anything and no risk of stale files.

**On AWS / Azure**
- CloudFront with an S3 origin (use Origin Access Control, so S3 is not public) or an ALB origin; cache policies; AWS WAF; CloudFront Functions / Lambda@Edge.
- Azure Front Door / Azure CDN.

**Trade-offs and common mistakes**
- Stale content: long TTLs + no versioning = users see old files after a deploy.
- **Data leak:** caching a personal response (for example `/api/me`) under a key without the user's identity. Mark personal responses `Cache-Control: private, no-store`.
- Invalidations cost money and take time. Version file names instead.
- Too many values in the cache key (all headers, all cookies) → the hit rate falls to near 0.

**Interview Q&A**
- *Q: After a deploy, some users see the old site. Why?* A: The edges or browsers cached `index.html` or unversioned assets. Fix: version asset names, give `index.html` a short TTL, and invalidate it on deploy.
- *Q: Can a CDN help an API?* A: Yes: TLS at the edge, connection reuse, WAF and DDoS protection, and caching of public GET responses with short TTLs.

### 4.2 DNS-based global routing

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d03-2-dns-based-global-routing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d03-2-dns-based-global-routing.html)

**The problem.** You run in two regions. You want users to reach the closest healthy region, and to move them automatically when a region fails.

**How it works**
1. The client asks DNS for `api.example.com`.
2. **Route 53** chooses the answer by policy:
   - **Latency-based:** the region with the lowest measured latency for that user.
   - **Geolocation:** by country or continent (also for legal reasons).
   - **Weighted:** split by percentage (10% canary).
   - **Failover:** primary/secondary, based on health checks.
3. **Health checks** test each region's endpoint from many places. If a region fails, Route 53 stops returning it.
4. Clients and resolvers **cache** the answer for the record's **TTL** (for example 60 s). Some clients ignore TTLs and cache longer.
5. **Anycast** (AWS Global Accelerator, Azure Front Door) gives one IP address announced from many locations. Traffic enters the AWS network at the nearest edge and fails over in seconds, without depending on DNS caches.

**Worked example.** TTL = 60 s, health check interval = 10 s, failure threshold = 3.
- Detect: about 30 s. DNS caches expire: up to 60 s more. So most users move in about 90 s; some clients that ignore TTLs take longer.
- With Global Accelerator: failover in about 30 s, and no client cache problem.

**On AWS / Azure**
- Route 53 routing policies + health checks; Global Accelerator; Route 53 Application Recovery Controller for planned failovers.
- Azure Traffic Manager (DNS-based), Azure Front Door (anycast + L7).

**Trade-offs and common mistakes**
- DNS failover is cheap and simple but slow and uneven because of caching.
- Mistake: a very low TTL (5 s) everywhere — more DNS queries and cost, and some resolvers ignore it anyway.
- Mistake: health checks that pass while the app is broken (they check only a static page).
- Mistake: failover to a region that cannot take the full load or has stale data.

**Interview Q&A**
- *Q: How fast does DNS failover work?* A: Detection time plus TTL, plus clients that cache too long — often 1–3 minutes. For faster and more even failover I add anycast (Global Accelerator).
- *Q: Latency vs geolocation routing?* A: Latency gives the best speed. Geolocation is for rules: data residency, local content, or legal limits.

---

## 5. DSA — Strings and sets

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d03-strings-and-sets.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d03-strings-and-sets.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Strings are sequences, so many array tricks apply. Two useful tools today: **two indexes from both ends** (palindromes) and a **set to find where a sequence starts** (only start counting at an item whose predecessor is missing — this keeps the total work O(n)). In Python, strings are immutable: build results in a list and `''.join()` them, because `s += c` in a loop can be O(n²).

**Spot it when**
- "Palindrome" → compare from both ends.
- "Longest consecutive …" without sorting → set + sequence starts.
- "Common prefix" → compare column by column, or sort and compare first and last.

**Walkthrough (Longest Consecutive, nums = [100, 4, 200, 1, 3, 2]).** Set = {100, 4, 200, 1, 3, 2}. 100: 99 not in set → start; 101 missing → length 1. 4: 3 is in set → not a start, skip. 200: start, length 1. 1: 0 missing → start; 2, 3, 4 present → length 4. 3 and 2: not starts. Best = 4. Every number is touched at most twice.

**Template — sequence starts**
```python
s = set(nums)
best = 0
for x in s:
    if x - 1 not in s:          # x starts a run
        y = x
        while y + 1 in s:
            y += 1
        best = max(best, y - x + 1)
```

**Complexity.** O(n) time, O(n) space. Sorting first gives O(n log n).

**Common mistakes**
- Iterating over `nums` instead of the set when there are many duplicates (still correct, but slower).
- Palindrome checks that forget to skip non-alphanumeric characters or to lowercase.
- Building strings with `+=` in a loop.

**Practice**

**1. [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/)** — *Hint:* two pointers; skip non-alphanumeric characters; compare lowercase.
<details><summary>Solution</summary>

```python
def isPalindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        if not s[l].isalnum():
            l += 1
        elif not s[r].isalnum():
            r -= 1
        else:
            if s[l].lower() != s[r].lower():
                return False
            l += 1; r -= 1
    return True
```
O(n) time, O(1) space.
</details>

**2. [Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/)** — *Hint:* after sorting, the common prefix of all strings = the common prefix of the first and last strings.
<details><summary>Solution</summary>

```python
def longestCommonPrefix(strs):
    if not strs:
        return ""
    a, b = min(strs), max(strs)
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[:i]
```
O(n · L) time (min/max compare strings), O(1) extra space.
</details>

**3. [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/)** — *Hint:* the template above.
<details><summary>Solution</summary>

Use the template above. O(n) time, O(n) space.
</details>

<!-- extras:end -->

---

## Tasks

<!-- extras-tasks:start -->
- [ ] Design concepts: CDN and edge caching; DNS-based global routing (explain each aloud in 1 minute)
- [ ] DSA (Strings and sets): Valid Palindrome, Longest Common Prefix, Longest Consecutive Sequence
<!-- extras-tasks:end -->
- [ ] Practice the "what happens when you type a URL" answer (3 minutes, recorded)
- [ ] Study DNS records, Route 53 policies and CloudFront caching
- [ ] Learn the Linux troubleshooting command table
- [ ] Answer the 6 interview questions aloud
- [ ] Mini-lab: dig, curl -v, openssl s_client, ss
- [ ] AIF-C01 Domain 2: tokens, embeddings, transformers, inference parameters
- [ ] AIF-C01 Domain 2: limits and risks of GenAI, AWS GenAI services
- [ ] Answer the 5 self-check questions
- [ ] P1: FastAPI app with /healthz and a test
- [ ] P1: multi-stage Dockerfile, non-root user, image runs locally

## Resources

- AIF-C01 Domain 2 tasks: https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01-domain2.html
- Bedrock inference parameters: https://docs.aws.amazon.com/bedrock/latest/userguide/inference-parameters.html
- Route 53 routing policies: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html
