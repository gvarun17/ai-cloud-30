# Day 22 — Backtracking

> [← Day 21](day-21.md) · [Day 22 plan](../daily-plan/day-22.md) · [Day 23 →](day-23.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d22-backtracking.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d22-backtracking.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Backtracking** builds candidates one choice at a time and explores all of them with recursion: **choose** → **explore** (recurse) → **unchoose** (undo), then try the next choice. It is a depth-first walk of a decision tree. **Prune** branches that cannot lead to a valid answer to save time. The output size is often exponential (2ⁿ subsets, n! permutations), so state that complexity clearly.

**Spot it when**
- "All subsets / combinations / permutations", "all valid …", "N-Queens", "Sudoku", "word search".
- The question asks for **every** solution, not the best one (for the best one, DP may be better).

**Walkthrough (Subsets of [1, 2, 3]).** At index 0: choose 1 → at index 1: choose 2 → choose 3 → record [1,2,3]; unchoose 3 → record [1,2]; unchoose 2 → choose 3 → [1,3]; unchoose → [1]; unchoose 1 → choose 2 → [2,3], [2]; choose 3 → [3]; → []. 8 subsets.

**Template**
```python
res, path = [], []
def dfs(i):                       # or dfs(start) for combinations
    if DONE(i):
        res.append(path[:])       # copy!
        return
    for choice in CHOICES(i):
        if not VALID(choice):     # prune
            continue
        path.append(choice)
        dfs(NEXT(i, choice))
        path.pop()                # undo
dfs(0)
```

**Complexity.** Subsets O(n · 2ⁿ); permutations O(n · n!); combination sum depends on the target (exponential).

**Common mistakes**
- Appending `path` instead of `path[:]` (all results end up as the same, finally empty, list).
- Forgetting to undo (`pop`) → wrong paths.
- Duplicates: sort first and skip equal values at the same level (`if j > start and nums[j] == nums[j-1]: continue`).

**Practice**

**1. [Subsets](https://leetcode.com/problems/subsets/)** — *Hint:* at each index: include or exclude.
<details><summary>Solution</summary>

```python
def subsets(nums):
    res, path = [], []
    def dfs(i):
        if i == len(nums):
            res.append(path[:]); return
        path.append(nums[i]); dfs(i + 1); path.pop()
        dfs(i + 1)
    dfs(0)
    return res
```
O(n · 2ⁿ).
</details>

**2. [Combination Sum](https://leetcode.com/problems/combination-sum/)** — *Hint:* loop from `start`; the same number can be reused (recurse with j, not j + 1); stop when the remainder < 0.
<details><summary>Solution</summary>

```python
def combinationSum(candidates, target):
    candidates.sort()
    res, path = [], []
    def dfs(start, remain):
        if remain == 0:
            res.append(path[:]); return
        for j in range(start, len(candidates)):
            c = candidates[j]
            if c > remain:
                break                      # prune (sorted)
            path.append(c); dfs(j, remain - c); path.pop()
    dfs(0, target)
    return res
```
</details>

**3. [Permutations](https://leetcode.com/problems/permutations/)** — *Hint:* track which items are already used.
<details><summary>Solution</summary>

```python
def permute(nums):
    res, path, used = [], [], [False] * len(nums)
    def dfs():
        if len(path) == len(nums):
            res.append(path[:]); return
        for i, x in enumerate(nums):
            if not used[i]:
                used[i] = True; path.append(x)
                dfs()
                path.pop(); used[i] = False
    dfs()
    return res
```
O(n · n!).
</details>
