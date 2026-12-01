# Day 27 — Practical coding for DevOps/platform rounds

> [← Day 26](day-26.md) · [Day 27 plan](../daily-plan/day-27.md) · [Day 28 →](day-28.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d27-practical-coding-for-devops-platform-rounds.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d27-practical-coding-for-devops-platform-rounds.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Cloud, DevOps and platform interviews often replace puzzles with **practical coding**: parse a log, limit a rate, retry a call, call an API and handle errors. They grade: clean structure (small functions), correct handling of bad input, the use of the standard library, a small test, and how you talk about edge cases, performance and production concerns (memory for big files, time zones, concurrency).

**How to approach any practical task (say it out loud)**
1. Restate the input/output and ask about edge cases (empty file, malformed lines, huge input).
2. Write the simplest correct version with clear function names.
3. Stream large inputs line by line; do not load a 10 GB file into memory.
4. Add error handling and one or two tests.
5. Discuss what you would add in production: logging, metrics, config, concurrency, tests.

**Practice**

**1. Parse an access log: top 5 status codes and top 5 slowest paths.** Input lines like `2026-12-26T10:01:02Z GET /api/orders 200 123ms`.
<details><summary>Solution</summary>

```python
import sys, heapq
from collections import Counter

def parse(line):
    try:
        ts, method, path, status, dur = line.split()
        return path, int(status), int(dur.rstrip("ms"))
    except ValueError:
        return None                          # skip malformed lines

def analyze(lines, k=5):
    codes, slow = Counter(), []              # slow: min-heap of (duration, path), size k
    bad = 0
    for line in lines:
        rec = parse(line)
        if not rec:
            bad += 1; continue
        path, status, dur = rec
        codes[status] += 1
        heapq.heappush(slow, (dur, path))
        if len(slow) > k:
            heapq.heappop(slow)
    return codes.most_common(k), sorted(slow, reverse=True), bad

if __name__ == "__main__":
    with open(sys.argv[1]) as f:              # streams line by line
        print(analyze(f))
```
O(n log k) time, O(k + distinct codes) memory. Test with an empty file and a malformed line.
</details>

**2. Token-bucket rate limiter class with `allow(key)`** — capacity per key, refill rate per second.
<details><summary>Solution</summary>

```python
import time, threading

class RateLimiter:
    def __init__(self, capacity, rate, clock=time.monotonic):
        self.cap, self.rate, self.clock = capacity, rate, clock
        self.buckets = {}                     # key -> (tokens, last_time)
        self.lock = threading.Lock()

    def allow(self, key):
        now = self.clock()
        with self.lock:
            tokens, last = self.buckets.get(key, (self.cap, now))
            tokens = min(self.cap, tokens + (now - last) * self.rate)
            ok = tokens >= 1
            self.buckets[key] = (tokens - 1 if ok else tokens, now)
            return ok
```
O(1) per call. Mention: inject the clock for tests; old keys need expiry; for many servers, keep buckets in Redis with an atomic Lua script.
</details>

**3. A `retry` decorator with exponential backoff, jitter and max attempts.**
<details><summary>Solution</summary>

```python
import random, time, functools

def retry(attempts=4, base=0.1, cap=5.0, retry_on=(TimeoutError, ConnectionError)):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except retry_on:
                    if attempt == attempts - 1:
                        raise
                    time.sleep(random.uniform(0, min(cap, base * 2 ** attempt)))  # full jitter
        return wrapper
    return deco

@retry(attempts=3)
def call_api():
    ...
```
Mention: retry only idempotent calls and transient errors; log each attempt; respect `Retry-After`; a total deadline.
</details>
