=== d01 ===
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

=== d02 ===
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

=== d03 ===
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

=== d04 ===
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

=== d05 ===
**The idea.** A **sliding window** is a range `[l, r]` over an array or string. You **grow** it by moving `r` to the right one step at a time, and **shrink** it by moving `l` when the window breaks a rule (too many repeats, too big a sum). Each index enters and leaves the window at most once, so the whole scan is O(n). Keep what you need about the window in a counter or map.

**Spot it when**
- "Longest/shortest **contiguous** subarray/substring such that …"
- "Maximum sum of a subarray of size k."
- "At most k distinct / k replacements / no repeats."

**Walkthrough (Longest Substring Without Repeating, s = "abcabcbb").** r=0..2: window "abc", best 3. r=3: 'a' was seen at 0 (inside the window) → l = 1 → window "bca". r=4: 'b' at 1 → l = 2 → "cab". r=5: 'c' at 2 → l = 3 → "abc". r=6: 'b' at 4 → l = 5 → "cb". r=7: 'b' at 6 → l = 7 → "b". Best = 3.

**Template — variable-size window**
```python
from collections import defaultdict
count = defaultdict(int)
l = best = 0
for r, x in enumerate(s):
    count[x] += 1
    while WINDOW_IS_INVALID(count):
        count[s[l]] -= 1
        l += 1
    best = max(best, r - l + 1)
```

**Complexity.** O(n) time; O(k) space for the window state (k = alphabet or distinct items).

**Common mistakes**
- Jumping `l` backwards (in the "last seen" version, only move l if `last[ch] >= l`).
- Using sliding window when numbers can be **negative** and you need a sum — the window rule stops being monotonic; use prefix sums instead.
- Updating `best` before fixing the window.

**Practice**

**1. [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)** — *Hint:* track the lowest price so far; at each day, profit = price − lowest.
<details><summary>Solution</summary>

```python
def maxProfit(prices):
    low, best = float("inf"), 0
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best
```
O(n) time, O(1) space.
</details>

**2. [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)** — *Hint:* remember the last index of each character; move l past a repeat.
<details><summary>Solution</summary>

```python
def lengthOfLongestSubstring(s):
    last, l, best = {}, 0, 0
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            l = last[ch] + 1
        last[ch] = r
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(min(n, alphabet)) space.
</details>

**3. [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/)** — *Hint:* a window is valid if `length − (count of its most common char) ≤ k`.
<details><summary>Solution</summary>

```python
from collections import defaultdict
def characterReplacement(s, k):
    count = defaultdict(int)
    l = best = maxf = 0
    for r, ch in enumerate(s):
        count[ch] += 1
        maxf = max(maxf, count[ch])
        while (r - l + 1) - maxf > k:
            count[s[l]] -= 1
            l += 1
        best = max(best, r - l + 1)
    return best
```
O(n) time, O(26) space. (`maxf` may be stale when shrinking; that is fine because the answer only grows when maxf grows.)
</details>

=== d06 ===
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

=== d07 ===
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
