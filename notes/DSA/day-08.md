# Day 08 — Binary search

> [← Day 07](day-07.md) · [Day 08 plan](../daily-plan/day-08.md) · [Day 09 →](day-09.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d08-binary-search.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d08-binary-search.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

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
