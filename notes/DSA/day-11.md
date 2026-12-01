# Day 11 — Exam day — one warm-up only (optional)

> [← Day 10](day-10.md) · [Day 11 plan](../daily-plan/day-11.md) · [Day 12 →](day-12.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d11-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
