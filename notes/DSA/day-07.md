# Day 07 — Monotonic stack + weekly review

> [← Day 06](day-06.md) · [Day 07 plan](../daily-plan/day-07.md) · [Day 08 →](day-08.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d07-monotonic-stack-weekly-review.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d07-monotonic-stack-weekly-review.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **monotonic stack** keeps its items in increasing or decreasing order. When a new item breaks the order, you **pop** items until the order is restored — and each popped item has just found its answer: "the next greater (or smaller) element is the new item". Each index is pushed once and popped once → O(n), instead of O(n²) for "look right until you find a bigger one".

**Spot it when**
- "Next greater / next smaller element", "how many days until warmer".
- "Largest rectangle in a histogram", "stock span", "remove k digits".

**Walkthrough (Daily Temperatures, t = [73,74,75,71,69,72,76,73]).** Stack holds indexes with **decreasing** temperatures.
- i0 73 → push [0]. i1 74 > 73 → pop 0, ans[0]=1; push [1]. i2 75 → pop 1, ans[1]=1; push [2].
- i3 71 → push [2,3]. i4 69 → push [2,3,4]. i5 72 → pop 4 (ans 1), pop 3 (ans 2); 75 > 72 stop; push [2,5].
- i6 76 → pop 5 (ans 1), pop 2 (ans 4); push [6]. i7 73 → push [6,7]. Left on the stack → 0.
- Answer [1,1,4,2,1,1,0,0].

**Template — next greater element**
```python
ans = [DEFAULT] * n
stack = []                       # indexes; values decreasing
for i, x in enumerate(a):
    while stack and a[stack[-1]] < x:
        j = stack.pop()
        ans[j] = RESULT(i, j)    # x is j's next greater
    stack.append(i)
```

**Complexity.** O(n) time (each index pushed and popped once), O(n) space.

**Common mistakes**
- Storing values instead of indexes when you need distances.
- `<` vs `<=`: decide whether equal values count as "greater".
- Forgetting the items left on the stack (they have no answer → default).

**Weekly review.** Pick the 2 problems from Days 1–6 that took you longest. Solve them again **without looking**, in under 20 minutes each, and say the complexity aloud.

**Practice**

**1. [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/)** — *Hint:* the template, with `RESULT = i − j`.
<details><summary>Solution</summary>

```python
def dailyTemperatures(t):
    ans, st = [0] * len(t), []
    for i, x in enumerate(t):
        while st and t[st[-1]] < x:
            j = st.pop()
            ans[j] = i - j
        st.append(i)
    return ans
```
O(n) time, O(n) space.
</details>

**2. Redo: your 2 hardest problems from Days 1–6** — timed, no notes. Add anything you forgot to `weak-answers.md`.
