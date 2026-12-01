# Day 04 — Two pointers

> [← Day 03](day-03.md) · [Day 04 plan](../daily-plan/day-04.md) · [Day 05 →](day-05.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d04-two-pointers.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d04-two-pointers.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Two pointers** move through the data from two places at once — usually from **both ends inward**, or both from the left at different speeds. On a **sorted** array, each comparison tells you which pointer to move, so you skip whole groups of pairs and reach O(n) instead of O(n²).

**Spot it when**
- The input is **sorted** (or you may sort it) and you look for a pair/triple with a target sum.
- "Maximize/minimize something between two positions" (container with most water).
- In-place operations: remove duplicates, reverse, partition.

**Walkthrough (Container With Most Water, h = [1,8,6,2,5,4,8,3,7]).** l=0, r=8: area = 8 × min(1,7) = 8. The left wall (1) is shorter: moving r inward can never help, because the width shrinks and the height is still capped by 1. So move l. l=1, r=8: 7 × min(8,7) = 49 (best). Now h[r]=7 is shorter → move r. Continue until l meets r. The best stays 49. Each step discards one wall forever → O(n).

**Template — pair sum on a sorted array**
```python
l, r = 0, len(a) - 1
while l < r:
    s = a[l] + a[r]
    if s == target:
        return [l, r]
    if s < target:
        l += 1          # need a bigger sum
    else:
        r -= 1          # need a smaller sum
```

**Complexity.** O(n) time, O(1) space (plus O(n log n) if you must sort first).

**Common mistakes**
- Using two pointers on an **unsorted** array for a pair sum (use a hash map instead, Day 1).
- In 3Sum: not skipping duplicates → repeated triplets.
- Moving the taller wall in the container problem.

**Practice**

**1. [Two Sum II – Input Array Is Sorted](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/)** — *Hint:* the template above; the answer is 1-indexed.
<details><summary>Solution</summary>

```python
def twoSum(numbers, target):
    l, r = 0, len(numbers) - 1
    while l < r:
        s = numbers[l] + numbers[r]
        if s == target:
            return [l + 1, r + 1]
        if s < target:
            l += 1
        else:
            r -= 1
```
O(n) time, O(1) space.
</details>

**2. [3Sum](https://leetcode.com/problems/3sum/)** — *Hint:* sort; fix `nums[i]`; two pointers on the rest for `−nums[i]`; skip duplicates for i and after each match.
<details><summary>Solution</summary>

```python
def threeSum(nums):
    nums.sort()
    res = []
    for i in range(len(nums) - 2):
        if i and nums[i] == nums[i - 1]:
            continue
        l, r = i + 1, len(nums) - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s < 0:
                l += 1
            elif s > 0:
                r -= 1
            else:
                res.append([nums[i], nums[l], nums[r]])
                l += 1
                while l < r and nums[l] == nums[l - 1]:
                    l += 1
    return res
```
O(n²) time, O(1) extra space (excluding the sort and output).
</details>

**3. [Container With Most Water](https://leetcode.com/problems/container-with-most-water/)** — *Hint:* start at both ends; always move the shorter wall.
<details><summary>Solution</summary>

```python
def maxArea(h):
    l, r, best = 0, len(h) - 1, 0
    while l < r:
        best = max(best, (r - l) * min(h[l], h[r]))
        if h[l] < h[r]:
            l += 1
        else:
            r -= 1
    return best
```
O(n) time, O(1) space.
</details>
