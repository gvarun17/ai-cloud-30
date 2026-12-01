# Day 21 — Union-Find (disjoint set)

> [← Day 20](day-20.md) · [Day 21 plan](../daily-plan/day-21.md) · [Day 22 →](day-22.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d21-union-find-disjoint-set.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d21-union-find-disjoint-set.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
