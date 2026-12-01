# Day 03 — CDN and edge caching · DNS-based global routing

> [← Day 02](day-02.md) · [Day 03 plan](../daily-plan/day-03.md) · [Day 04 →](day-04.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. CDN and edge caching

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

## 2. DNS-based global routing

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
