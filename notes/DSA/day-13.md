# Day 13 — Trees: breadth-first search

> [← Day 12](day-12.md) · [Day 13 plan](../daily-plan/day-13.md) · [Day 14 →](day-14.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d13-trees-breadth-first-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d13-trees-breadth-first-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Breadth-first search (BFS)** visits a tree (or graph) **level by level** with a **queue**: take a node from the front, add its children to the back. To process one level at a time, read the queue size at the start of each level and pop exactly that many nodes. BFS also finds **shortest paths** in unweighted graphs.

**Spot it when**
- "Level order", "per level" (averages, right side view, zigzag), "minimum depth".
- "Shortest number of steps" in a grid/graph without weights.

**Walkthrough (1 → (2 → 4, 5), (3 → _, 6)).** Queue [1] → level [1], queue [2, 3]. Level: pop 2 (add 4, 5), pop 3 (add 6) → level [2, 3], queue [4, 5, 6]. Level [4, 5, 6]. Result [[1], [2, 3], [4, 5, 6]].

**Template**
```python
from collections import deque
q = deque([root]) if root else deque()
res = []
while q:
    level = []
    for _ in range(len(q)):          # exactly one level
        node = q.popleft()
        level.append(node.val)
        if node.left: q.append(node.left)
        if node.right: q.append(node.right)
    res.append(level)
```

**Complexity.** O(n) time; O(w) space where w is the widest level (up to n/2).

**Common mistakes**
- Using a Python list with `pop(0)` (O(n) each) — use `collections.deque`.
- Reading `len(q)` inside the loop instead of before it.
- Forgetting the empty-tree case.

**Practice**

**1. [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above. O(n) time, O(w) space.
</details>

**2. [Binary Tree Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/)** — *Hint:* BFS; the last node of each level is visible from the right.
<details><summary>Solution</summary>

```python
from collections import deque
def rightSideView(root):
    if not root:
        return []
    q, res = deque([root]), []
    while q:
        for i in range(len(q)):
            node = q.popleft()
            if i == 0:
                res.append(node.val)
            if node.right: q.append(node.right)   # right first
            if node.left: q.append(node.left)
    return res
```
O(n) time.
</details>

**3. [Same Tree](https://leetcode.com/problems/same-tree/)** — *Hint:* DFS both trees at the same time.
<details><summary>Solution</summary>

```python
def isSameTree(p, q):
    if not p or not q:
        return p is q
    return p.val == q.val and isSameTree(p.left, q.left) and isSameTree(p.right, q.right)
```
O(n) time, O(h) space.
</details>
