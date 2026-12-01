# Day 15 — Heaps (priority queues)

> [← Day 14](day-14.md) · [Day 15 plan](../daily-plan/day-15.md) · [Day 16 →](day-16.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d15-heaps-priority-queues.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d15-heaps-priority-queues.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **heap** (priority queue) always gives you the smallest item (min-heap) in O(1), and push/pop in O(log n). It is stored as an array where node i has children 2i+1 and 2i+2; each parent is ≤ its children. Python's `heapq` is a min-heap; push `-x` to simulate a max-heap. Key trick for "k largest": keep a **min-heap of size k** — its root is the k-th largest, and anything smaller than the root can be ignored.

**Spot it when**
- "Top k", "k-th largest/smallest", "k closest", "merge k sorted lists".
- "Always process the smallest/largest/earliest next" (scheduling, Dijkstra).

**Walkthrough (Kth Largest in a Stream, k = 3, stream 4, 5, 8, 2, then 3, 5, 10, 9, 4).** After 4, 5, 8: heap [4, 5, 8] → 3rd largest = 4. Add 2: push, size 4 > 3 → pop 2 → root 4. Add 3: pop 3 → 4. Add 5: pop 4 → heap [5, 5, 8] → 5. Add 10: pop 5 → [5, 8, 10] → 5. Add 9: pop 5 → [8, 9, 10] → 8. Add 4: pop 4 → 8.

**Template — k largest with a size-k min-heap**
```python
import heapq
h = []
for x in nums:
    heapq.heappush(h, x)
    if len(h) > k:
        heapq.heappop(h)       # drop the smallest
# h[0] is the k-th largest; h holds the k largest
```

**Complexity.** O(n log k) time, O(k) space. `heapq.heapify` builds a heap from a list in O(n).

**Common mistakes**
- Using a max-heap of all n items (O(n log n) and O(n) memory) when k is small.
- Forgetting to negate for max-heaps (and negate back when reading).
- Pushing tuples whose second item is not comparable — add an index as a tie-breaker.

**Practice**

**1. [Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/)** — *Hint:* the template, kept as a class.
<details><summary>Solution</summary>

```python
import heapq
class KthLargest:
    def __init__(self, k, nums):
        self.k, self.h = k, []
        for x in nums:
            self.add(x)
    def add(self, val):
        heapq.heappush(self.h, val)
        if len(self.h) > self.k:
            heapq.heappop(self.h)
        return self.h[0]
```
Each add: O(log k).
</details>

**2. [Last Stone Weight](https://leetcode.com/problems/last-stone-weight/)** — *Hint:* a max-heap (negated values); smash the two largest.
<details><summary>Solution</summary>

```python
import heapq
def lastStoneWeight(stones):
    h = [-s for s in stones]
    heapq.heapify(h)
    while len(h) > 1:
        a, b = -heapq.heappop(h), -heapq.heappop(h)
        if a != b:
            heapq.heappush(h, -(a - b))
    return -h[0] if h else 0
```
O(n log n).
</details>

**3. [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)** — *Hint:* a max-heap of size k on the distance (push the negated distance).
<details><summary>Solution</summary>

```python
import heapq
def kClosest(points, k):
    h = []
    for x, y in points:
        heapq.heappush(h, (-(x * x + y * y), x, y))
        if len(h) > k:
            heapq.heappop(h)
    return [[x, y] for _, x, y in h]
```
O(n log k). (No square root is needed: comparing squared distances gives the same order.)
</details>
