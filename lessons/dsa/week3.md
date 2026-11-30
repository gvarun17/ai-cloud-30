=== d15 ===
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

=== d16 ===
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

=== d17 ===
**The idea (light day before the exam).** **Quickselect** finds the k-th largest without sorting everything. Partition the array around a pivot (like quicksort): smaller values left, larger right. The pivot lands at its final sorted index p. If p is the target index, you are done; otherwise continue in **one** side only. Average O(n) (n + n/2 + n/4 …), worst case O(n²) with bad pivots — use a random pivot. A size-k heap (Day 15) is the safe O(n log k) alternative.

**Practice**

**1. [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)** — *Hint:* target index = n − k in ascending order.
<details><summary>Solution</summary>

```python
import random
def findKthLargest(nums, k):
    target = len(nums) - k
    lo, hi = 0, len(nums) - 1
    while True:
        r = random.randint(lo, hi)
        nums[r], nums[hi] = nums[hi], nums[r]
        pivot, p = nums[hi], lo
        for i in range(lo, hi):
            if nums[i] <= pivot:
                nums[i], nums[p] = nums[p], nums[i]
                p += 1
        nums[p], nums[hi] = nums[hi], nums[p]
        if p == target:
            return nums[p]
        if p < target:
            lo = p + 1
        else:
            hi = p - 1
```
Average O(n), O(1) space. Simpler: `heapq.nlargest(k, nums)[-1]` in O(n log k).
</details>

=== d18 ===
**The idea (exam day — optional).** **Merge from the back.** When the output is stored in one of the inputs (nums1 has empty space at the end), fill from the end with the larger of the two last values. You never overwrite a value you still need.

**Practice**

**1. [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/)**
<details><summary>Solution</summary>

```python
def merge(nums1, m, nums2, n):
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[w] = nums1[i]; i -= 1
        else:
            nums1[w] = nums2[j]; j -= 1
        w -= 1
```
O(m + n) time, O(1) space.
</details>

=== d19 ===
**The idea.** A grid is a **graph**: each cell is a node, and its neighbours are the cells up, down, left and right. To find connected groups (islands), start a **DFS or BFS** from each unvisited land cell and mark everything reachable from it as visited. Each start = one new group. Every cell is visited a constant number of times → O(rows × cols).

**Spot it when**
- "Number of islands/regions/provinces", "area of the largest island", "flood fill", "surrounded regions".
- For general graphs: build an adjacency list first, then the same DFS/BFS with a `visited` set.

**Walkthrough (grid 11000 / 11000 / 00100 / 00011).** (0,0) is land and unvisited → island 1; DFS marks (0,0), (0,1), (1,0), (1,1). Next unvisited land (2,2) → island 2. (3,3) → island 3; DFS also marks (3,4). Answer 3.

**Template — grid DFS (iterative, avoids recursion limits)**
```python
def count_islands(grid):
    R, C = len(grid), len(grid[0])
    seen = set()
    def flood(r, c):
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != "1" or (r, c) in seen:
                continue
            seen.add((r, c))
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    count = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "1" and (r, c) not in seen:
                count += 1
                flood(r, c)
    return count
```

**Complexity.** O(R × C) time and space.

**Common mistakes**
- Marking visited **after** pushing many duplicates (fine for correctness with the check above, but mark early in BFS to save work).
- Recursion depth errors on large grids — use an explicit stack.
- Clone Graph: creating a node twice — keep a map old → new.

**Practice**

**1. [Number of Islands](https://leetcode.com/problems/number-of-islands/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above. O(R × C).
</details>

**2. [Max Area of Island](https://leetcode.com/problems/max-area-of-island/)** — *Hint:* the flood fill returns how many cells it marked.
<details><summary>Solution</summary>

```python
def maxAreaOfIsland(grid):
    R, C = len(grid), len(grid[0])
    def area(r, c):
        if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != 1:
            return 0
        grid[r][c] = 0                        # mark visited
        return 1 + area(r+1, c) + area(r-1, c) + area(r, c+1) + area(r, c-1)
    return max((area(r, c) for r in range(R) for c in range(C)), default=0)
```
O(R × C).
</details>

**3. [Clone Graph](https://leetcode.com/problems/clone-graph/)** — *Hint:* DFS with a dict from original node to its copy; create the copy before visiting neighbours.
<details><summary>Solution</summary>

```python
def cloneGraph(node):
    if not node:
        return None
    copies = {}
    def dfs(n):
        if n in copies:
            return copies[n]
        c = Node(n.val)
        copies[n] = c
        c.neighbors = [dfs(x) for x in n.neighbors]
        return c
    return dfs(node)
```
O(V + E).
</details>

=== d20 ===
**The idea.** **Topological sort** orders the nodes of a directed graph so that every edge goes from earlier to later — like taking prerequisite courses first, or building dependencies before the things that need them. **Kahn's algorithm:** count each node's **in-degree** (number of prerequisites); put all nodes with in-degree 0 in a queue; repeatedly take one, "complete" it, and reduce the in-degree of its dependents; when a dependent reaches 0, enqueue it. If you cannot process all nodes, there is a **cycle**. **Multi-source BFS** starts BFS from many sources at once (all rotten oranges) to measure the spread in "minutes".

**Spot it when**
- "Prerequisites", "build order", "can all tasks finish?", "dependency graph".
- "Minimum time for something to spread from several starting points".

**Walkthrough (5 courses; 1 and 2 need 0; 3 needs 1 and 2; 4 needs 3).** In-degrees [0,1,1,2,1]. Queue [0]. Take 0 → in-degree of 1 and 2 becomes 0 → queue [1, 2]. Take 1 → 3 has 1 left. Take 2 → 3 reaches 0 → queue [3]. Take 3 → 4 reaches 0. Take 4. Taken 5 of 5 → possible. Order 0, 1, 2, 3, 4.

**Template — Kahn's algorithm**
```python
from collections import defaultdict, deque
graph, indeg = defaultdict(list), [0] * n
for a, b in edges:                 # b must come before a
    graph[b].append(a); indeg[a] += 1
q = deque(i for i in range(n) if indeg[i] == 0)
order = []
while q:
    c = q.popleft(); order.append(c)
    for nxt in graph[c]:
        indeg[nxt] -= 1
        if indeg[nxt] == 0:
            q.append(nxt)
has_cycle = len(order) < n
```

**Complexity.** O(V + E) time and space.

**Common mistakes**
- Reversing the edge direction (`[a, b]` means "b before a").
- Forgetting isolated nodes with no edges (they start with in-degree 0).
- Multi-source BFS: counting minutes per node instead of per level.

**Practice**

**1. [Course Schedule](https://leetcode.com/problems/course-schedule/)** — *Hint:* Kahn's template; return `len(order) == n`.
<details><summary>Solution</summary>

The template above; `return not has_cycle`. O(V + E).
</details>

**2. [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)** — *Hint:* put all rotten oranges in the queue at minute 0; process level by level.
<details><summary>Solution</summary>

```python
from collections import deque
def orangesRotting(grid):
    R, C = len(grid), len(grid[0])
    q = deque((r, c) for r in range(R) for c in range(C) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    minutes = 0
    while q and fresh:
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                y, x = r + dr, c + dc
                if 0 <= y < R and 0 <= x < C and grid[y][x] == 1:
                    grid[y][x] = 2; fresh -= 1; q.append((y, x))
        minutes += 1
    return -1 if fresh else minutes
```
O(R × C).
</details>

**3. [Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/)** — *Hint:* reverse the flow: BFS/DFS **uphill** from each ocean's border cells; the answer is the cells reached from both.
<details><summary>Solution</summary>

```python
def pacificAtlantic(h):
    R, C = len(h), len(h[0])
    def reach(starts):
        seen, st = set(starts), list(starts)
        while st:
            r, c = st.pop()
            for y, x in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if 0 <= y < R and 0 <= x < C and (y, x) not in seen and h[y][x] >= h[r][c]:
                    seen.add((y, x)); st.append((y, x))
        return seen
    pac = reach([(0, c) for c in range(C)] + [(r, 0) for r in range(R)])
    atl = reach([(R-1, c) for c in range(C)] + [(r, C-1) for r in range(R)])
    return [list(p) for p in pac & atl]
```
O(R × C).
</details>

=== d21 ===
**The idea.** **Union-Find (disjoint set union)** keeps track of which items are in the same group, with two operations: `find(x)` → the group's representative (root), and `union(a, b)` → merge the two groups. With **path compression** (point nodes closer to the root while finding) and **union by rank/size** (attach the smaller tree under the larger), both are almost O(1). If `find(a) == find(b)` before you add edge (a, b), that edge creates a **cycle**.

**Spot it when**
- "Are these connected?", "number of connected components", "redundant connection", "accounts merge".
- Edges arrive one by one (online connectivity); Kruskal's minimum spanning tree.

**Walkthrough (edges [1,2], [2,3], [3,4], [1,4], [1,5]).** Union 1–2, 2–3, 3–4: all in one group. Edge [1,4]: find(1) == find(4) → already connected → this edge closes a cycle → answer [1,4].

**Template**
```python
parent = list(range(n))
size = [1] * n
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]     # path compression (halving)
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False                      # already connected (cycle)
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra; size[ra] += size[rb]
    return True
```

**Complexity.** Almost O(1) amortized per operation (inverse Ackermann); O(n) space.

**Common mistakes**
- `parent[a] = b` instead of linking the **roots**.
- 1-indexed nodes with a 0-indexed array (size n + 1).

**Practice**

**1. [Redundant Connection](https://leetcode.com/problems/redundant-connection/)** — *Hint:* the first edge for which `union` returns False.
<details><summary>Solution</summary>

```python
def findRedundantConnection(edges):
    parent = list(range(len(edges) + 1))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return [a, b]
        parent[ra] = rb
```
O(n · α(n)).
</details>

**2. Redo: one graph problem from Days 19–20** — solve it with BFS if you used DFS before (or the reverse), and compare.
