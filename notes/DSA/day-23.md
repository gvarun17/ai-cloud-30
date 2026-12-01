# Day 23 — Intervals

> [← Day 22](day-22.md) · [Day 23 plan](../daily-plan/day-23.md) · [Day 24 →](day-24.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d23-intervals.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d23-intervals.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
