=== d22 ===
**The idea.** **Backtracking** builds candidates one choice at a time and explores all of them with recursion: **choose** → **explore** (recurse) → **unchoose** (undo), then try the next choice. It is a depth-first walk of a decision tree. **Prune** branches that cannot lead to a valid answer to save time. The output size is often exponential (2ⁿ subsets, n! permutations), so state that complexity clearly.

**Spot it when**
- "All subsets / combinations / permutations", "all valid …", "N-Queens", "Sudoku", "word search".
- The question asks for **every** solution, not the best one (for the best one, DP may be better).

**Walkthrough (Subsets of [1, 2, 3]).** At index 0: choose 1 → at index 1: choose 2 → choose 3 → record [1,2,3]; unchoose 3 → record [1,2]; unchoose 2 → choose 3 → [1,3]; unchoose → [1]; unchoose 1 → choose 2 → [2,3], [2]; choose 3 → [3]; → []. 8 subsets.

**Template**
```python
res, path = [], []
def dfs(i):                       # or dfs(start) for combinations
    if DONE(i):
        res.append(path[:])       # copy!
        return
    for choice in CHOICES(i):
        if not VALID(choice):     # prune
            continue
        path.append(choice)
        dfs(NEXT(i, choice))
        path.pop()                # undo
dfs(0)
```

**Complexity.** Subsets O(n · 2ⁿ); permutations O(n · n!); combination sum depends on the target (exponential).

**Common mistakes**
- Appending `path` instead of `path[:]` (all results end up as the same, finally empty, list).
- Forgetting to undo (`pop`) → wrong paths.
- Duplicates: sort first and skip equal values at the same level (`if j > start and nums[j] == nums[j-1]: continue`).

**Practice**

**1. [Subsets](https://leetcode.com/problems/subsets/)** — *Hint:* at each index: include or exclude.
<details><summary>Solution</summary>

```python
def subsets(nums):
    res, path = [], []
    def dfs(i):
        if i == len(nums):
            res.append(path[:]); return
        path.append(nums[i]); dfs(i + 1); path.pop()
        dfs(i + 1)
    dfs(0)
    return res
```
O(n · 2ⁿ).
</details>

**2. [Combination Sum](https://leetcode.com/problems/combination-sum/)** — *Hint:* loop from `start`; the same number can be reused (recurse with j, not j + 1); stop when the remainder < 0.
<details><summary>Solution</summary>

```python
def combinationSum(candidates, target):
    candidates.sort()
    res, path = [], []
    def dfs(start, remain):
        if remain == 0:
            res.append(path[:]); return
        for j in range(start, len(candidates)):
            c = candidates[j]
            if c > remain:
                break                      # prune (sorted)
            path.append(c); dfs(j, remain - c); path.pop()
    dfs(0, target)
    return res
```
</details>

**3. [Permutations](https://leetcode.com/problems/permutations/)** — *Hint:* track which items are already used.
<details><summary>Solution</summary>

```python
def permute(nums):
    res, path, used = [], [], [False] * len(nums)
    def dfs():
        if len(path) == len(nums):
            res.append(path[:]); return
        for i, x in enumerate(nums):
            if not used[i]:
                used[i] = True; path.append(x)
                dfs()
                path.pop(); used[i] = False
    dfs()
    return res
```
O(n · n!).
</details>

=== d23 ===
**The idea.** Interval problems become simple after **sorting by start time**: then overlapping intervals are next to each other. Two intervals [a, b] and [c, d] (with a ≤ c) overlap if `c ≤ b`. To **merge**, extend the current end to `max(b, d)`. To **remove the fewest intervals** so that none overlap, sort by **end time** and greedily keep the interval that ends first.

**Spot it when**
- "Merge overlapping…", "insert an interval", "meeting rooms", "minimum arrows/removals", calendar and booking problems.

**Walkthrough (Merge Intervals [[1,3],[2,6],[8,10],[9,12],[15,18]]).** Sorted already. out = [[1,3]]. [2,6]: 2 ≤ 3 → merge → [1,6]. [8,10]: 8 > 6 → new. [9,12]: 9 ≤ 10 → [8,12]. [15,18]: new. Result [[1,6],[8,12],[15,18]].

**Template — merge**
```python
intervals.sort()
out = []
for s, e in intervals:
    if out and s <= out[-1][1]:
        out[-1][1] = max(out[-1][1], e)
    else:
        out.append([s, e])
```

**Complexity.** O(n log n) for the sort + O(n) sweep.

**Common mistakes**
- Not sorting first.
- `out[-1][1] = e` instead of `max(…)` (a short interval inside a long one shrinks it).
- Touching intervals ([1,2] and [2,3]): decide whether they overlap (`<=`) or not (`<`) as the problem says.

**Practice**

**1. [Merge Intervals](https://leetcode.com/problems/merge-intervals/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above; return `out`. O(n log n).
</details>

**2. [Insert Interval](https://leetcode.com/problems/insert-interval/)** — *Hint:* the list is sorted: add all intervals that end before the new one, merge all that overlap it, then add the rest.
<details><summary>Solution</summary>

```python
def insert(intervals, new):
    res, i, n = [], 0, len(intervals)
    s, e = new
    while i < n and intervals[i][1] < s:
        res.append(intervals[i]); i += 1
    while i < n and intervals[i][0] <= e:
        s, e = min(s, intervals[i][0]), max(e, intervals[i][1]); i += 1
    res.append([s, e])
    return res + intervals[i:]
```
O(n).
</details>

**3. [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/)** — *Hint:* sort by end; keep an interval if it starts at or after the last kept end; count the rest.
<details><summary>Solution</summary>

```python
def eraseOverlapIntervals(intervals):
    intervals.sort(key=lambda x: x[1])
    end, removed = float("-inf"), 0
    for s, e in intervals:
        if s >= end:
            end = e
        else:
            removed += 1
    return removed
```
O(n log n). Ending earliest leaves the most room for the rest.
</details>

=== d24 ===
**The idea.** **Dynamic programming (DP)** solves a problem by combining answers to **smaller sub-problems** that repeat. Steps: (1) define the **state** in words ("dp[a] = fewest coins to make amount a"); (2) write the **transition** (how dp[a] comes from smaller states); (3) set the **base cases**; (4) choose the **order** (bottom-up so that smaller states are ready). Start with recursion + memoization if that is easier to see, then convert to a table. If dp[i] only needs the last one or two values, keep just those (O(1) space).

**Spot it when**
- "Number of ways", "minimum/maximum cost", "can you reach/make …", with choices at each step.
- A greedy choice fails on a counterexample (coins [1, 3, 4], amount 6: greedy 4+1+1 = 3 coins; best 3+3 = 2).

**Walkthrough (Coin Change, coins [1, 2, 5], amount 11).** dp[0] = 0. dp[1] = dp[0]+1 = 1. dp[2] = min(dp[1], dp[0]) + 1 = 1. dp[3] = min(dp[2], dp[1]) + 1 = 2. … dp[5] = dp[0] + 1 = 1. … dp[10] = dp[5] + 1 = 2. dp[11] = min(dp[10], dp[9], dp[6]) + 1 = min(2, 3, 2) + 1 = 3 (5 + 5 + 1).

**Template — 1-D bottom-up**
```python
dp = [BASE] + [INIT] * n
for i in range(1, n + 1):
    for choice in CHOICES:
        if FITS(i, choice):
            dp[i] = BEST(dp[i], dp[PREV(i, choice)] + COST)
return dp[n]
```

**Complexity.** Number of states × work per state. Coin Change: O(amount × coins) time, O(amount) space.

**Common mistakes**
- An unclear state definition → wrong transitions. Write the definition in a comment first.
- Wrong initial values (use infinity for "min" problems, 0 for "count" problems with dp[0] = 1).
- House Robber: forgetting that you may skip more than one house.

**Practice**

**1. [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/)** — *Hint:* ways(n) = ways(n−1) + ways(n−2) — Fibonacci.
<details><summary>Solution</summary>

```python
def climbStairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```
O(n) time, O(1) space.
</details>

**2. [House Robber](https://leetcode.com/problems/house-robber/)** — *Hint:* at house i: rob it (best up to i−2 + money) or skip it (best up to i−1).
<details><summary>Solution</summary>

```python
def rob(nums):
    prev2 = prev1 = 0
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
```
O(n) time, O(1) space.
</details>

**3. [Coin Change](https://leetcode.com/problems/coin-change/)** — *Hint:* the walkthrough above.
<details><summary>Solution</summary>

```python
def coinChange(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1
```
O(amount × coins).
</details>

=== d25 ===
**The idea.** More DP shapes:
- **Subsequence DP:** dp[i] = the best answer for a subsequence that **ends at** i; look back at all j < i. LIS is the classic (O(n²); O(n log n) with a "tails" array + binary search).
- **Prefix/segmentation DP:** dp[i] = can the first i characters be split into valid words? dp[i] is true if some j < i has dp[j] true and `s[j:i]` is a word.
- **Grid DP:** dp[r][c] from the cell above and the cell to the left.

**Spot it when**
- "Longest increasing / common subsequence", "can this string be segmented", "number of paths in a grid", "edit distance".

**Walkthrough (LIS, [10, 9, 2, 5, 3, 7, 101, 18]).** dp starts all 1. 5: smaller before it is 2 → dp=2. 3: 2 → dp=2. 7: 2, 5, 3 → max dp 2 + 1 = 3. 101: max before = 3 → 4. 18: 4 as well. Answer 4 (2, 3, 7, 18).

**Templates**
```python
# LIS O(n^2)
dp = [1] * n
for i in range(n):
    for j in range(i):
        if a[j] < a[i]:
            dp[i] = max(dp[i], dp[j] + 1)

# LIS O(n log n): tails[k] = smallest tail of an increasing subsequence of length k+1
import bisect
tails = []
for x in a:
    i = bisect.bisect_left(tails, x)
    if i == len(tails): tails.append(x)
    else: tails[i] = x
# len(tails) is the answer
```

**Complexity.** LIS O(n²) or O(n log n); Word Break O(n² × check) (use a set of words, and limit j by the max word length); Unique Paths O(R × C), or O(C) space with one row.

**Common mistakes**
- LIS: returning dp[-1] instead of max(dp).
- Word Break: forgetting dp[0] = True.
- Grid DP: the first row/column base cases.

**Practice**

**1. [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/)** — *Hint:* either template; explain both.
<details><summary>Solution</summary>

Use the O(n log n) "tails" template; return `len(tails)`.
</details>

**2. [Word Break](https://leetcode.com/problems/word-break/)** — *Hint:* dp[i] = s[:i] can be segmented.
<details><summary>Solution</summary>

```python
def wordBreak(s, wordDict):
    words, L = set(wordDict), max(map(len, wordDict))
    dp = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - L), i):
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[-1]
```
O(n × L) checks.
</details>

**3. [Unique Paths](https://leetcode.com/problems/unique-paths/)** — *Hint:* one row: `row[c] += row[c-1]`.
<details><summary>Solution</summary>

```python
def uniquePaths(m, n):
    row = [1] * n
    for _ in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
    return row[-1]
```
O(m × n) time, O(n) space. (Math: C(m+n−2, m−1).)
</details>

=== d26 ===
**The idea.** "Design-style" coding questions ask you to build a small data structure with fast operations. They are common in platform interviews because they look like real systems.
- **Trie (prefix tree):** each node has children by character and an end-of-word flag. Insert/search/prefix in O(length of word). Used for autocomplete and routing tables.
- **LRU cache:** O(1) `get` and `put` with eviction of the least recently used key = a **hash map** (key → node) + a **doubly linked list** ordered by use (move to front on access, evict from the back). In Python, `OrderedDict` gives both.
- **Time-based key-value store:** for each key keep a list of (timestamp, value) in increasing time order; `get(key, t)` = binary search for the last timestamp ≤ t.

**Spot it when**
- "Design a data structure that supports … in O(1)/O(log n)".
- Prefix search / autocomplete → trie. "Evict the oldest/least used" → map + linked list. "Value at time t" → sorted list + binary search.

**Walkthrough (LRU, capacity 2).** put(1,1), put(2,2) → order 1, 2. get(1) → 1 becomes most recent → order 2, 1. put(3,3) → over capacity → evict 2 → order 1, 3. get(2) → -1. put(4,4) → evict 1 → order 3, 4.

**Templates**
```python
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity):
        self.cap, self.od = capacity, OrderedDict()
    def get(self, key):
        if key not in self.od:
            return -1
        self.od.move_to_end(key)
        return self.od[key]
    def put(self, key, value):
        self.od[key] = value
        self.od.move_to_end(key)
        if len(self.od) > self.cap:
            self.od.popitem(last=False)
```
Be ready to also write the version with your own doubly linked list (interviewers often ask for it).

**Complexity.** LRU O(1) per operation; trie O(L) per operation; time map O(log n) for get.

**Common mistakes**
- LRU: forgetting to move a key to the front on **get** (not only on put).
- Trie: confusing "a word ends here" with "a prefix exists".
- Time map: returning a value with timestamp > t.

**Practice**

**1. [Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/)**
<details><summary>Solution</summary>

```python
class Trie:
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True
    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node
    def search(self, word):
        node = self._walk(word)
        return bool(node and node.get("$"))
    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```
O(L) per operation.
</details>

**2. [LRU Cache](https://leetcode.com/problems/lru-cache/)** — *Hint:* the template; then practice the doubly-linked-list version.
<details><summary>Solution</summary>

The `OrderedDict` template above. O(1) per operation.
</details>

**3. [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/)** — *Hint:* timestamps arrive in increasing order, so each key's list is already sorted.
<details><summary>Solution</summary>

```python
import bisect
from collections import defaultdict
class TimeMap:
    def __init__(self):
        self.times, self.vals = defaultdict(list), defaultdict(list)
    def set(self, key, value, timestamp):
        self.times[key].append(timestamp); self.vals[key].append(value)
    def get(self, key, timestamp):
        i = bisect.bisect_right(self.times[key], timestamp)
        return self.vals[key][i - 1] if i else ""
```
set O(1), get O(log n).
</details>

=== d27 ===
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
