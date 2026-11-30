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


---


---


---


---

<!-- extras:start -->

## 4. System design and architecture — 2 concepts

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

### 4.1 CDN and edge caching

- **What:** A CDN keeps copies of content at edge locations near users. The cache key (path, headers, query strings) and the TTL decide what is cached.
- **When / trade-off:** Large latency and cost savings for static and cacheable content. Risk: stale content and cache-key mistakes that leak private data.
- **Say it in an interview:** "Version static file names so that deploys never need a cache invalidation."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d03-1-cdn-and-edge-caching.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d03-1-cdn-and-edge-caching.html)

### 4.2 DNS-based global routing

- **What:** DNS answers differ by user location, latency or health (Route 53 latency, geolocation, failover policies). This is a simple form of global server load balancing.
- **When / trade-off:** Cheap and simple, but DNS caching (TTL) slows failover. Anycast (Global Accelerator) fails over faster.
- **Say it in an interview:** "For fast regional failover I add Global Accelerator; DNS alone depends on client TTLs."
- **Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d03-2-dns-based-global-routing.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d03-2-dns-based-global-routing.html)

---

## 5. DSA — Strings and sets

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d03-strings-and-sets.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d03-strings-and-sets.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**Key ideas**

- Two indexes from both ends for palindromes; skip non-alphanumeric characters.
- Use a set to find sequence starts (a number whose n-1 is not in the set).
- Python strings are immutable: build with a list and `''.join()`.

**Practice**

| Problem | Level |
| --- | --- |
| [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) | Easy |
| [Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/) | Easy |
| [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/) | Medium |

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
