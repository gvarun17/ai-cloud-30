# Day 14 — Binary search trees

> [← Day 13](day-13.md) · [Day 14 plan](../daily-plan/day-14.md) · [Day 15 →](day-15.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d14-binary-search-trees.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d14-binary-search-trees.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** In a **binary search tree (BST)**, every value in a node's left subtree is smaller and every value in its right subtree is larger — for **all** descendants, not only the direct children. So: an **in-order traversal gives sorted values**, and search/insert can go to one side at each step (O(h)). To **validate** a BST, pass down the allowed range `(low, high)`: going left, the high bound becomes the node's value; going right, the low bound becomes the node's value.

**Spot it when**
- "Validate BST", "k-th smallest", "lowest common ancestor in a BST", "range sum", "closest value".

**Walkthrough (5 → (3 → 1, 6), (8 → 7, 9)).** Root 5 in (−∞, ∞) ✓. 3 in (−∞, 5) ✓. 1 in (−∞, 3) ✓. 6 in (3, 5) ✗ — 6 is greater than the root 5, but it is in the left subtree. A check that only compares 6 with its parent 3 would miss this.

**Template**
```python
def valid(node, lo=float("-inf"), hi=float("inf")):
    if not node:
        return True
    if not (lo < node.val < hi):
        return False
    return valid(node.left, lo, node.val) and valid(node.right, node.val, hi)
```

**Complexity.** O(n) to validate; O(h) for search/insert/LCA in a BST (log n if balanced).

**Common mistakes**
- Comparing only with the parent.
- Using `<=` when duplicates are not allowed (or the reverse).
- For k-th smallest: recursion that does not stop early.

**Practice**

**1. [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/)** — *Hint:* the template.
<details><summary>Solution</summary>

The template above. O(n) time, O(h) space.
</details>

**2. [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)** — *Hint:* iterative in-order traversal; stop at the k-th node.
<details><summary>Solution</summary>

```python
def kthSmallest(root, k):
    st, node = [], root
    while st or node:
        while node:
            st.append(node); node = node.left
        node = st.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
```
O(h + k) time, O(h) space.
</details>

**3. [Lowest Common Ancestor of a BST](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/)** — *Hint:* if both values are smaller, go left; if both are larger, go right; otherwise you are at the split point.
<details><summary>Solution</summary>

```python
def lowestCommonAncestor(root, p, q):
    node = root
    while node:
        if p.val < node.val and q.val < node.val:
            node = node.left
        elif p.val > node.val and q.val > node.val:
            node = node.right
        else:
            return node
```
O(h) time, O(1) space.
</details>
