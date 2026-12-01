# Day 20 — Graphs: topological sort and multi-source BFS

> [← Day 19](day-19.md) · [Day 20 plan](../daily-plan/day-20.md) · [Day 21 →](day-21.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d20-graphs-topological-sort-and-multi-source-bfs.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d20-graphs-topological-sort-and-multi-source-bfs.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
