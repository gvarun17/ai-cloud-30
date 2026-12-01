# Day 09 — Linked lists

> [← Day 08](day-08.md) · [Day 09 plan](../daily-plan/day-09.md) · [Day 10 →](day-10.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d09-linked-lists.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d09-linked-lists.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
