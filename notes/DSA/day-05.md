# Day 05 — Sliding window

> [← Day 04](day-04.md) · [Day 05 plan](../daily-plan/day-05.md) · [Day 06 →](day-06.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d05-sliding-window.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d05-sliding-window.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **sliding window** is a range `[l, r]` over an array or string. You **grow** it by moving `r` to the right one step at a time, and **shrink** it by moving `l` when the window breaks a rule (too many repeats, too big a sum). Each index enters and leaves the window at most once, so the whole scan is O(n). Keep what you need about the window in a counter or map.

**Spot it when**
- "Longest/shortest **contiguous** subarray/substring such that …"
- "Maximum sum of a subarray of size k."
- "At most k distinct / k replacements / no repeats."

**Walkthrough (Longest Substring Without Repeating, s = "abcabcbb").** r=0..2: window "abc", best 3. r=3: 'a' was seen at 0 (inside the window) → l = 1 → window "bca". r=4: 'b' at 1 → l = 2 → "cab". r=5: 'c' at 2 → l = 3 → "abc". r=6: 'b' at 4 → l = 5 → "cb". r=7: 'b' at 6 → l = 7 → "b". Best = 3.

**Template — variable-size window**
```python
from collections import defaultdict
count = defaultdict(int)
l = best = 0
for r, x in enumerate(s):
    count[x] += 1
    while WINDOW_IS_INVALID(count):
        count[s[l]] -= 1
        l += 1
    best = max(best, r - l + 1)
```

**Complexity.** O(n) time; O(k) space for the window state (k = alphabet or distinct items).

**Common mistakes**
- Jumping `l` backwards (in the "last seen" version, only move l if `last[ch] >= l`).
- Using sliding window when numbers can be **negative** and you need a sum — the window rule stops being monotonic; use prefix sums instead.
- Updating `best` before fixing the window.

**Practice**

**1. [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)** — *Hint:* track the lowest price so far; at each day, profit = price − lowest.
<details><summary>Solution</summary>

```python
def maxProfit(prices):
    low, best = float("inf"), 0
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best
```
O(n) time, O(1) space.
</details>

**2. [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)** — *Hint:* remember the last index of each character; move l past a repeat.
<details><summary>Solution</summary>

```python
def lengthOfLongestSubstring(s):
    last, l, best = {}, 0, 0
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            l = last[ch] + 1
        last[ch] = r
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(min(n, alphabet)) space.
</details>

**3. [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/)** — *Hint:* a window is valid if `length − (count of its most common char) ≤ k`.
<details><summary>Solution</summary>

```python
from collections import defaultdict
def characterReplacement(s, k):
    count = defaultdict(int)
    l = best = maxf = 0
    for r, ch in enumerate(s):
        count[ch] += 1
        maxf = max(maxf, count[ch])
        while (r - l + 1) - maxf > k:
            count[s[l]] -= 1
            l += 1
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(26) space. (`maxf` may be stale when shrinking; that is fine because the answer only grows when maxf grows.)
</details>
