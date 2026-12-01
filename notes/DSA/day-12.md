# Day 12 — Trees: depth-first search

> [← Day 11](day-11.md) · [Day 12 plan](../daily-plan/day-12.md) · [Day 13 →](day-13.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d12-trees-depth-first-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d12-trees-depth-first-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A binary tree is recursive: a node + a left subtree + a right subtree. **Depth-first search (DFS)** solves a problem for each subtree and combines the results. Ask two questions: (1) What is the answer for an empty tree (base case)? (2) If I know the answers for the left and right subtrees, how do I get the answer for this node? Orders: **pre-order** (node, left, right), **in-order** (left, node, right — sorted for a BST), **post-order** (left, right, node — when the node needs its children's results).

**Spot it when**
- "Height/depth", "diameter", "path sum", "balanced?", "invert/mirror", "same tree?".
- Anything that can be defined on subtrees.

**Walkthrough (Max Depth of 3 → (9), (20 → 15, 7)).** depth(9) = 1 (both children empty → 0 + 1). depth(15)=1, depth(7)=1 → depth(20) = 1 + max(1,1) = 2. depth(3) = 1 + max(1, 2) = 3.

**Template**
```python
def dfs(node):
    if not node:
        return BASE
    left = dfs(node.left)
    right = dfs(node.right)
    return COMBINE(node, left, right)
```
For answers that are not the return value (like the diameter), keep a variable outside (`self.best` or `nonlocal best`) and update it at each node.

**Complexity.** O(n) time (each node once); O(h) space for the recursion stack (h = height: log n if balanced, n if skewed).

**Common mistakes**
- Missing the `None` base case.
- Diameter: returning the diameter instead of the height from the helper (return the height; update the best diameter separately).
- Very deep trees: Python's recursion limit (~1,000) — mention an iterative stack version.

**Practice**

**1. [Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/)** — *Hint:* swap the children, then invert both subtrees.
<details><summary>Solution</summary>

```python
def invertTree(root):
    if root:
        root.left, root.right = invertTree(root.right), invertTree(root.left)
    return root
```
O(n) time, O(h) space.
</details>

**2. [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/)**
<details><summary>Solution</summary>

```python
def maxDepth(root):
    return 0 if not root else 1 + max(maxDepth(root.left), maxDepth(root.right))
```
</details>

**3. [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/)** — *Hint:* at each node, the longest path through it = height(left) + height(right).
<details><summary>Solution</summary>

```python
def diameterOfBinaryTree(root):
    best = 0
    def height(node):
        nonlocal best
        if not node:
            return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)
        return 1 + max(l, r)
    height(root)
    return best
```
O(n) time, O(h) space.
</details>
