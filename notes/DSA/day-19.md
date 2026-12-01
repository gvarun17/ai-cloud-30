# Day 19 — Graphs: BFS and DFS on grids

> [← Day 18](day-18.md) · [Day 19 plan](../daily-plan/day-19.md) · [Day 20 →](day-20.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d19-graphs-bfs-and-dfs-on-grids.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
