# Day 18 — Exam day — one warm-up only (optional)

> [← Day 17](day-17.md) · [Day 18 plan](../daily-plan/day-18.md) · [Day 19 →](day-19.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d18-exam-day-one-warm-up-only-optional.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea (exam day — optional).** **Merge from the back.** When the output is stored in one of the inputs (nums1 has empty space at the end), fill from the end with the larger of the two last values. You never overwrite a value you still need.

**Practice**

**1. [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/)**
<details><summary>Solution</summary>

```python
def merge(nums1, m, nums2, n):
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[w] = nums1[i]; i -= 1
        else:
            nums1[w] = nums2[j]; j -= 1
        w -= 1
```
O(m + n) time, O(1) space.
</details>
