# Day 03 — Strings and sets

> [← Day 02](day-02.md) · [Day 03 plan](../daily-plan/day-03.md) · [Day 04 →](day-04.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d03-strings-and-sets.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d03-strings-and-sets.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** Strings are sequences, so many array tricks apply. Two useful tools today: **two indexes from both ends** (palindromes) and a **set to find where a sequence starts** (only start counting at an item whose predecessor is missing — this keeps the total work O(n)). In Python, strings are immutable: build results in a list and `''.join()` them, because `s += c` in a loop can be O(n²).

**Spot it when**
- "Palindrome" → compare from both ends.
- "Longest consecutive …" without sorting → set + sequence starts.
- "Common prefix" → compare column by column, or sort and compare first and last.

**Walkthrough (Longest Consecutive, nums = [100, 4, 200, 1, 3, 2]).** Set = {100, 4, 200, 1, 3, 2}. 100: 99 not in set → start; 101 missing → length 1. 4: 3 is in set → not a start, skip. 200: start, length 1. 1: 0 missing → start; 2, 3, 4 present → length 4. 3 and 2: not starts. Best = 4. Every number is touched at most twice.

**Template — sequence starts**
```python
s = set(nums)
best = 0
for x in s:
    if x - 1 not in s:          # x starts a run
        y = x
        while y + 1 in s:
            y += 1
        best = max(best, y - x + 1)
```

**Complexity.** O(n) time, O(n) space. Sorting first gives O(n log n).

**Common mistakes**
- Iterating over `nums` instead of the set when there are many duplicates (still correct, but slower).
- Palindrome checks that forget to skip non-alphanumeric characters or to lowercase.
- Building strings with `+=` in a loop.

**Practice**

**1. [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/)** — *Hint:* two pointers; skip non-alphanumeric characters; compare lowercase.
<details><summary>Solution</summary>

```python
def isPalindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        if not s[l].isalnum():
            l += 1
        elif not s[r].isalnum():
            r -= 1
        else:
            if s[l].lower() != s[r].lower():
                return False
            l += 1; r -= 1
    return True
```
O(n) time, O(1) space.
</details>

**2. [Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/)** — *Hint:* after sorting, the common prefix of all strings = the common prefix of the first and last strings.
<details><summary>Solution</summary>

```python
def longestCommonPrefix(strs):
    if not strs:
        return ""
    a, b = min(strs), max(strs)
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[:i]
```
O(n · L) time (min/max compare strings), O(1) extra space.
</details>

**3. [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/)** — *Hint:* the template above.
<details><summary>Solution</summary>

Use the template above. O(n) time, O(n) space.
</details>
