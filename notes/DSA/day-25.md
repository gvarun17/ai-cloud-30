# Day 25 — Dynamic programming (more patterns)

> [← Day 24](day-24.md) · [Day 25 plan](../daily-plan/day-25.md) · [Day 26 →](day-26.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d25-dynamic-programming-more-patterns.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d25-dynamic-programming-more-patterns.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** More DP shapes:
- **Subsequence DP:** dp[i] = the best answer for a subsequence that **ends at** i; look back at all j < i. LIS is the classic (O(n²); O(n log n) with a "tails" array + binary search).
- **Prefix/segmentation DP:** dp[i] = can the first i characters be split into valid words? dp[i] is true if some j < i has dp[j] true and `s[j:i]` is a word.
- **Grid DP:** dp[r][c] from the cell above and the cell to the left.

**Spot it when**
- "Longest increasing / common subsequence", "can this string be segmented", "number of paths in a grid", "edit distance".

**Walkthrough (LIS, [10, 9, 2, 5, 3, 7, 101, 18]).** dp starts all 1. 5: smaller before it is 2 → dp=2. 3: 2 → dp=2. 7: 2, 5, 3 → max dp 2 + 1 = 3. 101: max before = 3 → 4. 18: 4 as well. Answer 4 (2, 3, 7, 18).

**Templates**
```python
# LIS O(n^2)
dp = [1] * n
for i in range(n):
    for j in range(i):
        if a[j] < a[i]:
            dp[i] = max(dp[i], dp[j] + 1)

# LIS O(n log n): tails[k] = smallest tail of an increasing subsequence of length k+1
import bisect
tails = []
for x in a:
    i = bisect.bisect_left(tails, x)
    if i == len(tails): tails.append(x)
    else: tails[i] = x
# len(tails) is the answer
```

**Complexity.** LIS O(n²) or O(n log n); Word Break O(n² × check) (use a set of words, and limit j by the max word length); Unique Paths O(R × C), or O(C) space with one row.

**Common mistakes**
- LIS: returning dp[-1] instead of max(dp).
- Word Break: forgetting dp[0] = True.
- Grid DP: the first row/column base cases.

**Practice**

**1. [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/)** — *Hint:* either template; explain both.
<details><summary>Solution</summary>

Use the O(n log n) "tails" template; return `len(tails)`.
</details>

**2. [Word Break](https://leetcode.com/problems/word-break/)** — *Hint:* dp[i] = s[:i] can be segmented.
<details><summary>Solution</summary>

```python
def wordBreak(s, wordDict):
    words, L = set(wordDict), max(map(len, wordDict))
    dp = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - L), i):
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[-1]
```
O(n × L) checks.
</details>

**3. [Unique Paths](https://leetcode.com/problems/unique-paths/)** — *Hint:* one row: `row[c] += row[c-1]`.
<details><summary>Solution</summary>

```python
def uniquePaths(m, n):
    row = [1] * n
    for _ in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
    return row[-1]
```
O(m × n) time, O(n) space. (Math: C(m+n−2, m−1).)
</details>
