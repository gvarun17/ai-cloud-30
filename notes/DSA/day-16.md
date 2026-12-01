# Day 16 — Heaps for scheduling and streams

> [← Day 15](day-15.md) · [Day 16 plan](../daily-plan/day-16.md) · [Day 17 →](day-17.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d16-heaps-for-scheduling-and-streams.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d16-heaps-for-scheduling-and-streams.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Heaps also drive **greedy scheduling** (always handle the most frequent / most urgent item next) and **running statistics**. For a running median, keep **two heaps**: `lo` is a max-heap with the smaller half, `hi` is a min-heap with the larger half. Keep `len(lo) == len(hi)` or `len(lo) == len(hi) + 1`. The median is `lo`'s top (odd count) or the average of both tops (even count).

**Spot it when**
- "Median of a stream", "sliding window median".
- "Schedule tasks with cooldowns", "reorganize a string so that no two neighbours are equal", "meeting rooms" (heap of end times).

**Walkthrough (median, add 5, 15, 1, 3).** 5 → lo [5] → median 5. 15 → push to lo, move lo's max (15) to hi → lo [5], hi [15] → 10. 1 → lo [1, 5]→ move 5 to hi → hi bigger → move 5 back → lo [1, 5], hi [15] → 5. 3 → lo [1, 3, 5] → move 5 to hi → lo [1, 3], hi [5, 15] → (3 + 5)/2 = 4.

**Template — two heaps**
```python
import heapq
lo, hi = [], []                      # lo: max-heap (negated), hi: min-heap
def add(x):
    heapq.heappush(lo, -x)
    heapq.heappush(hi, -heapq.heappop(lo))     # keep lo's values <= hi's values
    if len(hi) > len(lo):
        heapq.heappush(lo, -heapq.heappop(hi))  # rebalance sizes
def median():
    return -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
```

**Complexity.** add O(log n), median O(1).

**Common mistakes**
- Mixing up the negation in `lo`.
- Rebalancing sizes without first keeping the order (all of lo ≤ all of hi).

**Practice**

**1. [Task Scheduler](https://leetcode.com/problems/task-scheduler/)** — *Hint:* the most frequent task decides the frame: (maxCount − 1) × (n + 1) + (number of tasks that have maxCount), but at least `len(tasks)`.
<details><summary>Solution</summary>

```python
from collections import Counter
def leastInterval(tasks, n):
    c = Counter(tasks).values()
    m = max(c)
    tied = sum(1 for v in c if v == m)
    return max(len(tasks), (m - 1) * (n + 1) + tied)
```
O(t) time. A heap + cooldown queue simulation also works and is good to explain.
</details>

**2. [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/)** — *Hint:* the two-heaps template, as a class.
<details><summary>Solution</summary>

The template above inside a `MedianFinder` class (`addNum`, `findMedian`). O(log n) per add, O(1) per median.
</details>
