=== d08 ===
**The idea.** **Binary search** finds a target in a **sorted** space by checking the middle and throwing away the half that cannot contain the answer. Each step halves the space: 1 million items need at most ~20 checks (log₂ 10⁶ ≈ 20). It also works on any **monotonic condition**: "find the smallest x such that condition(x) is true" (binary search on the answer).

**Spot it when**
- The data is sorted, or rotated-sorted.
- "Minimum speed/capacity/time such that …" (the answer space is sorted: if speed s works, any faster speed works).
- O(log n) is required.

**Walkthrough (nums = [-1,0,3,5,9,12,17,21], target 12).** lo=0, hi=7 → mid=3 (5) < 12 → lo=4. mid=5 (12) = target → return 5. Two checks.

**Templates**
```python
# 1) Exact match
lo, hi = 0, len(a) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if a[mid] == target: return mid
    if a[mid] < target: lo = mid + 1
    else: hi = mid - 1
return -1

# 2) Smallest x in [lo, hi] where ok(x) is True (binary search on the answer)
while lo < hi:
    mid = (lo + hi) // 2
    if ok(mid): hi = mid        # mid works; maybe something smaller works too
    else: lo = mid + 1
return lo
```

**Complexity.** O(log n) time, O(1) space. Binary search on the answer: O(log(range) × cost of ok()).

**Common mistakes**
- Infinite loops: with `lo < hi`, use `hi = mid` and `lo = mid + 1` (never `lo = mid`).
- Mixing the two templates' loop conditions.
- In rotated arrays: not checking which half is sorted first.

**Practice**

**1. [Binary Search](https://leetcode.com/problems/binary-search/)** — *Hint:* template 1.
<details><summary>Solution</summary>

Template 1 above. O(log n).
</details>

**2. [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/)** — *Hint:* at each step, one half is sorted. If the target is inside the sorted half's range, go there; otherwise go to the other half.
<details><summary>Solution</summary>

```python
def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```
O(log n).
</details>

**3. [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/)** — *Hint:* binary search the speed k in [1, max(piles)]; `ok(k)` = total hours `Σ ceil(p / k) ≤ h`.
<details><summary>Solution</summary>

```python
def minEatingSpeed(piles, h):
    lo, hi = 1, max(piles)
    while lo < hi:
        k = (lo + hi) // 2
        hours = sum((p + k - 1) // k for p in piles)
        if hours <= h:
            hi = k
        else:
            lo = k + 1
    return lo
```
O(n log max(piles)).
</details>

=== d09 ===
**The idea.** A **linked list** is a chain of nodes; each node has a value and a pointer to the next node. You cannot jump to index i (O(n) to reach it), but you can insert or remove a node in O(1) once you hold the node before it. Almost every linked-list problem is solved by **careful pointer moves**: save the next node before you change a pointer, and use a **dummy head** to avoid special cases.

**Spot it when**
- "Reverse", "merge", "remove", "reorder" a list in place.
- "Cycle", "middle", "n-th from end" → fast/slow pointers (Days 10–11).

**Walkthrough (reverse 1→2→3).** prev=None, curr=1. Save nxt=2; point 1→None; prev=1; curr=2. Save nxt=3; point 2→1; prev=2; curr=3. Save nxt=None; point 3→2; prev=3; curr=None → stop. Return prev (3→2→1→None).

**Templates**
```python
# Reverse
prev, curr = None, head
while curr:
    nxt = curr.next
    curr.next = prev
    prev, curr = curr, nxt
return prev

# Build a new list with a dummy head
dummy = tail = ListNode()
...  tail.next = node; tail = tail.next
return dummy.next
```

**Complexity.** O(n) time, O(1) extra space for in-place work.

**Common mistakes**
- Changing `curr.next` before saving it → the rest of the list is lost.
- Not handling an empty list or a single node.
- Returning `head` after reversing (it is now the tail).
- Floyd's cycle check: comparing values instead of node identity.

**Practice**

**1. [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/)** — *Hint:* the reverse template (three pointers).
<details><summary>Solution</summary>

The reverse template above. O(n) time, O(1) space. Recursive version: O(n) stack space.
</details>

**2. [Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/)** — *Hint:* dummy head; attach the smaller node each time; attach the rest at the end.
<details><summary>Solution</summary>

```python
def mergeTwoLists(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
```
O(n + m) time, O(1) space.
</details>

**3. [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/)** — *Hint:* Floyd's algorithm: slow moves 1, fast moves 2; if there is a cycle, they meet.
<details><summary>Solution</summary>

```python
def hasCycle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False
```
O(n) time, O(1) space. (A set of visited nodes also works with O(n) space.)
</details>

=== d10 ===
**The idea (light day).** **Two pointers with a fixed gap.** To find the n-th node from the end in one pass, move a `fast` pointer n+1 steps ahead of `slow` (both start at a dummy node). Then move both together. When `fast` reaches the end (None), `slow` is just before the node to remove. The dummy makes removing the head safe.

**Walkthrough (1→2→3→4→5, n = 2).** dummy→1→…; fast moves 3 steps → node 3. Move both: (slow 1, fast 4), (2, 5), (3, None). slow = 3 → remove 3.next (4) → 1→2→3→5.

**Complexity.** O(L) time, one pass, O(1) space.

**Common mistakes:** a gap of n instead of n+1 (slow stops on the node itself, not before it); no dummy node → crash when removing the first node.

**Practice**

**1. [Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/)**
<details><summary>Solution</summary>

```python
def removeNthFromEnd(head, n):
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n + 1):
        fast = fast.next
    while fast:
        fast, slow = fast.next, slow.next
    slow.next = slow.next.next
    return dummy.next
```
</details>

=== d11 ===
**The idea (exam day — optional).** **Slow and fast pointers:** slow moves 1 step, fast moves 2. When fast reaches the end, slow has covered half the distance → the middle. The same idea detects cycles (Day 9) and finds the cycle start.

**Practice**

**1. [Middle of the Linked List](https://leetcode.com/problems/middle-of-the-linked-list/)** — *Hint:* loop while `fast and fast.next`.
<details><summary>Solution</summary>

```python
def middleNode(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow
```
O(n) time, O(1) space. For even length this returns the second middle.
</details>

=== d12 ===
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

=== d13 ===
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

=== d14 ===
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
