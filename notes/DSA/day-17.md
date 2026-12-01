# Day 17 — Heaps (light day before the exam)

> [← Day 16](day-16.md) · [Day 17 plan](../daily-plan/day-17.md) · [Day 18 →](day-18.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d17-heaps-light-day-before-the-exam.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d17-heaps-light-day-before-the-exam.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (light day before the exam).** **Quickselect** finds the k-th largest without sorting everything. Partition the array around a pivot (like quicksort): smaller values left, larger right. The pivot lands at its final sorted index p. If p is the target index, you are done; otherwise continue in **one** side only. Average O(n) (n + n/2 + n/4 …), worst case O(n²) with bad pivots — use a random pivot. A size-k heap (Day 15) is the safe O(n log k) alternative.

**Practice**

**1. [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)** — *Hint:* target index = n − k in ascending order.
<details><summary>Solution</summary>

```python
import random
def findKthLargest(nums, k):
    target = len(nums) - k
    lo, hi = 0, len(nums) - 1
    while True:
        r = random.randint(lo, hi)
        nums[r], nums[hi] = nums[hi], nums[r]
        pivot, p = nums[hi], lo
        for i in range(lo, hi):
            if nums[i] <= pivot:
                nums[i], nums[p] = nums[p], nums[i]
                p += 1
        nums[p], nums[hi] = nums[hi], nums[p]
        if p == target:
            return nums[p]
        if p < target:
            lo = p + 1
        else:
            hi = p - 1
```
Average O(n), O(1) space. Simpler: `heapq.nlargest(k, nums)[-1]` in O(n log k).
</details>
