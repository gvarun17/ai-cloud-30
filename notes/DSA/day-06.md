# Day 06 — Stacks

> [← Day 05](day-05.md) · [Day 06 plan](../daily-plan/day-06.md) · [Day 07 →](day-07.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d06-stacks.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d06-stacks.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** A **stack** is last-in, first-out (LIFO): push on top, pop from the top, both O(1). Use it when the **most recent unfinished thing** must be handled first: matching brackets, undo, nested structures, evaluating expressions. You can store extra data with each entry (for example the minimum so far) to answer queries in O(1).

**Spot it when**
- Matching pairs / nesting: `([]{})`, HTML tags, function calls.
- "Evaluate an expression", "simplify a path", "decode a string".
- "Get min/max in O(1) while pushing and popping".

**Walkthrough (Valid Parentheses, s = "([]{})").** `(` push → [(]. `[` push → [(, []. `]` matches top `[` → pop → [(]. `{` push → [(, {]. `}` matches `{` → pop → [(]. `)` matches `(` → pop → []. Empty at the end → valid. A mismatch or a pop from an empty stack → invalid.

**Template**
```python
stack = []
for token in items:
    if OPENS(token):
        stack.append(token)
    else:
        if not stack or not MATCHES(stack[-1], token):
            return False
        stack.pop()
return not stack
```

**Complexity.** O(n) time, O(n) space in the worst case.

**Common mistakes**
- Forgetting the final `not stack` check ("((" is invalid).
- Popping from an empty stack (check first).
- In RPN: the operand order for `-` and `/` (pop b, then a, compute a − b); `int(a / b)` for truncation toward zero in Python.

**Practice**

**1. [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/)** — *Hint:* map each closing bracket to its opening one.
<details><summary>Solution</summary>

```python
def isValid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for ch in s:
        if ch in pairs:
            if not st or st[-1] != pairs[ch]:
                return False
            st.pop()
        else:
            st.append(ch)
    return not st
```
O(n) time, O(n) space.
</details>

**2. [Min Stack](https://leetcode.com/problems/min-stack/)** — *Hint:* push pairs `(value, min_so_far)`.
<details><summary>Solution</summary>

```python
class MinStack:
    def __init__(self):
        self.st = []
    def push(self, val):
        m = min(val, self.st[-1][1]) if self.st else val
        self.st.append((val, m))
    def pop(self):
        self.st.pop()
    def top(self):
        return self.st[-1][0]
    def getMin(self):
        return self.st[-1][1]
```
All operations O(1).
</details>

**3. [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/)** — *Hint:* push numbers; on an operator, pop two, compute, push the result.
<details><summary>Solution</summary>

```python
def evalRPN(tokens):
    st = []
    for t in tokens:
        if t in "+-*/":
            b, a = st.pop(), st.pop()
            if t == "+": st.append(a + b)
            elif t == "-": st.append(a - b)
            elif t == "*": st.append(a * b)
            else: st.append(int(a / b))
        else:
            st.append(int(t))
    return st[0]
```
O(n) time, O(n) space.
</details>
