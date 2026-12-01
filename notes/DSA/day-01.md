# Day 01 — Big-O and arrays + hash maps

> [Day 01 plan](../daily-plan/day-01.md) · [Day 02 →](day-02.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d01-big-o-and-arrays-hash-maps.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d01-big-o-and-arrays-hash-maps.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Big-O describes how the work grows as the input size *n* grows. O(n) doubles when *n* doubles; O(n²) grows four times. A **hash map** (Python `dict`) and a **hash set** (`set`) find, add and delete items in **O(1) on average**: the key is hashed straight to a bucket, with no search. The main trick of this week: **trade memory for time** — store what you have already seen, so you never search for it again.

**Spot it when**
- "Find a pair / a duplicate / a complement."
- "Have we seen this before?"
- A nested loop (O(n²)) compares every item with every other item → a set or map usually makes it O(n).

**Walkthrough (Two Sum, nums = [3, 8, 2, 11, 7], target = 9).** For each number x, the partner we need is `9 − x`. i=0: x=3, need 6, not seen → store 3→0. i=1: x=8, need 1 → store 8→1. i=2: x=2, need 7 → store 2→2. i=3: x=11, need −2 → store. i=4: x=7, need 2 → **2 is in the map at index 2** → answer [2, 4]. One pass.

**Template**
```python
seen = {}                      # value -> index (or a set if you only need membership)
for i, x in enumerate(nums):
    if WANTED(x) in seen:      # check before you add (avoids pairing x with itself)
        return ...
    seen[x] = i
```

**Complexity.** Time O(n), space O(n). The brute force (two loops) is O(n²) time, O(1) space — say this trade-off out loud.

**Common mistakes**
- Adding x to the map **before** checking → pairing an item with itself (target 6, x = 3).
- Forgetting that dict lookups are O(1) *average*; worst case O(n) with bad hashing (rarely matters in interviews, but good to mention).
- Sorting first and losing the original indexes.

**Practice**

**1. [Two Sum](https://leetcode.com/problems/two-sum/)** — *Hint:* store each value's index; look for `target − x`.
<details><summary>Solution</summary>

```python
def twoSum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
```
O(n) time, O(n) space.
</details>

**2. [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/)** — *Hint:* a set; if x is already in it, you found a duplicate.
<details><summary>Solution</summary>

```python
def containsDuplicate(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False          # or: return len(set(nums)) != len(nums)
```
O(n) time, O(n) space.
</details>

**3. [Valid Anagram](https://leetcode.com/problems/valid-anagram/)** — *Hint:* two strings are anagrams if every character appears the same number of times.
<details><summary>Solution</summary>

```python
from collections import Counter
def isAnagram(s, t):
    return len(s) == len(t) and Counter(s) == Counter(t)
```
O(n) time; O(1) space for a fixed alphabet (26 letters). Sorting both strings also works in O(n log n).
</details>
