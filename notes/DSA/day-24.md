# Day 24 — Dynamic programming (1-D)

> [← Day 23](day-23.md) · [Day 24 plan](../daily-plan/day-24.md) · [Day 25 →](day-25.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d24-dynamic-programming-1-d.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d24-dynamic-programming-1-d.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** **Dynamic programming (DP)** solves a problem by combining answers to **smaller sub-problems** that repeat. Steps: (1) define the **state** in words ("dp[a] = fewest coins to make amount a"); (2) write the **transition** (how dp[a] comes from smaller states); (3) set the **base cases**; (4) choose the **order** (bottom-up so that smaller states are ready). Start with recursion + memoization if that is easier to see, then convert to a table. If dp[i] only needs the last one or two values, keep just those (O(1) space).

**Spot it when**
- "Number of ways", "minimum/maximum cost", "can you reach/make …", with choices at each step.
- A greedy choice fails on a counterexample (coins [1, 3, 4], amount 6: greedy 4+1+1 = 3 coins; best 3+3 = 2).

**Walkthrough (Coin Change, coins [1, 2, 5], amount 11).** dp[0] = 0. dp[1] = dp[0]+1 = 1. dp[2] = min(dp[1], dp[0]) + 1 = 1. dp[3] = min(dp[2], dp[1]) + 1 = 2. … dp[5] = dp[0] + 1 = 1. … dp[10] = dp[5] + 1 = 2. dp[11] = min(dp[10], dp[9], dp[6]) + 1 = min(2, 3, 2) + 1 = 3 (5 + 5 + 1).

**Template — 1-D bottom-up**
```python
dp = [BASE] + [INIT] * n
for i in range(1, n + 1):
    for choice in CHOICES:
        if FITS(i, choice):
            dp[i] = BEST(dp[i], dp[PREV(i, choice)] + COST)
return dp[n]
```

**Complexity.** Number of states × work per state. Coin Change: O(amount × coins) time, O(amount) space.

**Common mistakes**
- An unclear state definition → wrong transitions. Write the definition in a comment first.
- Wrong initial values (use infinity for "min" problems, 0 for "count" problems with dp[0] = 1).
- House Robber: forgetting that you may skip more than one house.

**Practice**

**1. [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/)** — *Hint:* ways(n) = ways(n−1) + ways(n−2) — Fibonacci.
<details><summary>Solution</summary>

```python
def climbStairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```
O(n) time, O(1) space.
</details>

**2. [House Robber](https://leetcode.com/problems/house-robber/)** — *Hint:* at house i: rob it (best up to i−2 + money) or skip it (best up to i−1).
<details><summary>Solution</summary>

```python
def rob(nums):
    prev2 = prev1 = 0
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
```
O(n) time, O(1) space.
</details>

**3. [Coin Change](https://leetcode.com/problems/coin-change/)** — *Hint:* the walkthrough above.
<details><summary>Solution</summary>

```python
def coinChange(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1
```
O(amount × coins).
</details>
