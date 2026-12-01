# Day 02 — Hashing patterns

> [← Day 01](day-01.md) · [Day 02 plan](../daily-plan/day-02.md) · [Day 03 →](day-03.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d02-hashing-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d02-hashing-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Many problems become easy once you **group** or **count** items with a hash map. Choose a good **key**: items that belong together must produce the same key (for anagrams, the sorted word or a 26-letter count tuple). For "top k" problems, counting is O(n), and **bucket sort** by frequency avoids a full O(n log n) sort: frequencies are between 1 and n, so make n+1 buckets.

**Spot it when**
- "Group …", "most frequent …", "top k …", "how many times …".
- A product/sum "except self" → think **prefix** and **suffix** values instead of division or nested loops.

**Walkthrough (Top K Frequent, nums = [1,1,1,2,2,3,4,4,4,4], k = 2).** Count: {1:3, 2:2, 3:1, 4:4}. Buckets by count: bucket[1]=[3], bucket[2]=[2], bucket[3]=[1], bucket[4]=[4]. Walk from the highest bucket: 4 → then 1 → we have k=2 → answer [4, 1].

**Template — counting + buckets**
```python
from collections import Counter
count = Counter(nums)
buckets = [[] for _ in range(len(nums) + 1)]
for x, c in count.items():
    buckets[c].append(x)
res = []
for c in range(len(buckets) - 1, 0, -1):
    for x in buckets[c]:
        res.append(x)
        if len(res) == k:
            return res
```

**Complexity.** O(n) time and space for counting + buckets. With a heap of size k: O(n log k). With a full sort: O(n log n).

**Common mistakes**
- Using a list as a dict key (not hashable) — convert to a `tuple`.
- For prefix/suffix products: an off-by-one at the ends; initialize with 1.
- Returning the counts instead of the elements.

**Practice**

**1. [Group Anagrams](https://leetcode.com/problems/group-anagrams/)** — *Hint:* the key is the sorted word (or a tuple of 26 counts).
<details><summary>Solution</summary>

```python
from collections import defaultdict
def groupAnagrams(strs):
    groups = defaultdict(list)
    for w in strs:
        key = [0] * 26
        for ch in w:
            key[ord(ch) - 97] += 1
        groups[tuple(key)].append(w)
    return list(groups.values())
```
O(n · L) time with the count key (L = word length); O(n · L log L) with `sorted(w)`.
</details>

**2. [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/)** — *Hint:* count, then bucket by count (the template above). Alternative: `heapq.nlargest(k, count, key=count.get)`.
<details><summary>Solution</summary>

Use the template above. O(n) time, O(n) space.
</details>

**3. [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/)** — *Hint:* answer[i] = (product of everything left of i) × (product of everything right of i). No division.
<details><summary>Solution</summary>

```python
def productExceptSelf(nums):
    n = len(nums)
    ans = [1] * n
    left = 1
    for i in range(n):
        ans[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= right
        right *= nums[i]
    return ans
```
O(n) time, O(1) extra space (the output does not count).
</details>
