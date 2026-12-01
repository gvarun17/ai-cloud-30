# Day 10 — Linked lists (light day before the exam)

> [← Day 09](day-09.md) · [Day 10 plan](../daily-plan/day-10.md) · [Day 11 →](day-11.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d10-linked-lists-light-day-before-the-exam.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d10-linked-lists-light-day-before-the-exam.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
