# Day 03 — networking fundamentals and Linux

> [← Day 02](day-02.md) · [Day 03 plan](../daily-plan/day-03.md) · [Day 04 →](day-04.md) · [Interview prep index](README.md)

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

### Deep dive: debugging "the site is slow / unreachable" from the network up

When an interviewer says "users cannot reach the site", walk the layers in order and name the tool for each.

**1. DNS.** `dig app.example.com` — does it resolve, to the right IP, with what TTL? A wrong record or a stale cached answer after a migration is common. Check from several resolvers (`dig @8.8.8.8`). In Route 53, check the record, health checks and routing policy.

**2. Reachability and TCP.** `curl -v https://app.example.com` shows the IP it connects to, the TCP connect time, and the TLS handshake. "Connection timed out" points to the network (security groups, NACLs, routes, a load balancer with no healthy targets). "Connection refused" means the host answered but nothing listens on that port. `nc -zv host 443` tests the port alone.

**3. TLS.** `openssl s_client -connect host:443 -servername host` shows the certificate chain, expiry dates and the name. Expired certificates and missing intermediate certificates break some clients but not others. SNI matters when one IP serves many names.

**4. HTTP and the load balancer.** A 502 from an ALB means the target sent an invalid response or closed the connection (app crash, wrong port, keep-alive timeout shorter than the ALB's). A 503 means no healthy targets. A 504 means the target did not answer in time. ALB access logs and target health show which.

**5. The host (Linux).** On the instance or container: `top`/`vmstat` (CPU, run queue), `free -h` (memory, swap), `df -h` and `df -i` (disk and inodes), `ss -tulpn` (is the app listening, on which address — `127.0.0.1` vs `0.0.0.0` is a common mistake in containers), `journalctl -u app` or container logs (errors), `dmesg -T | grep -i oom` (the kernel killed the process).

**Worked example.** After a deploy, users get 502s. `curl -v` to the ALB works for TLS; the ALB shows targets "unhealthy". On a task, `ss -tulpn` shows the app listening on `127.0.0.1:8000`. The new Dockerfile changed the bind address. Fix: bind to `0.0.0.0`. Total time to root cause: a few minutes, because you followed the layers instead of guessing.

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
