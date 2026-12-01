# Day 26 — Design-style coding: tries and caches

> [← Day 25](day-25.md) · [Day 26 plan](../daily-plan/day-26.md) · [Day 27 →](day-27.md) · [DSA index](README.md)

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/dsa/d26-design-style-coding-tries-and-caches.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/dsa/d26-design-style-coding-tries-and-caches.html) — watch the algorithm run step by step, with the code line.

Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.

**The idea.** "Design-style" coding questions ask you to build a small data structure with fast operations. They are common in platform interviews because they look like real systems.
- **Trie (prefix tree):** each node has children by character and an end-of-word flag. Insert/search/prefix in O(length of word). Used for autocomplete and routing tables.
- **LRU cache:** O(1) `get` and `put` with eviction of the least recently used key = a **hash map** (key → node) + a **doubly linked list** ordered by use (move to front on access, evict from the back). In Python, `OrderedDict` gives both.
- **Time-based key-value store:** for each key keep a list of (timestamp, value) in increasing time order; `get(key, t)` = binary search for the last timestamp ≤ t.

**Spot it when**
- "Design a data structure that supports … in O(1)/O(log n)".
- Prefix search / autocomplete → trie. "Evict the oldest/least used" → map + linked list. "Value at time t" → sorted list + binary search.

**Walkthrough (LRU, capacity 2).** put(1,1), put(2,2) → order 1, 2. get(1) → 1 becomes most recent → order 2, 1. put(3,3) → over capacity → evict 2 → order 1, 3. get(2) → -1. put(4,4) → evict 1 → order 3, 4.

**Templates**
```python
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity):
        self.cap, self.od = capacity, OrderedDict()
    def get(self, key):
        if key not in self.od:
            return -1
        self.od.move_to_end(key)
        return self.od[key]
    def put(self, key, value):
        self.od[key] = value
        self.od.move_to_end(key)
        if len(self.od) > self.cap:
            self.od.popitem(last=False)
```
Be ready to also write the version with your own doubly linked list (interviewers often ask for it).

**Complexity.** LRU O(1) per operation; trie O(L) per operation; time map O(log n) for get.

**Common mistakes**
- LRU: forgetting to move a key to the front on **get** (not only on put).
- Trie: confusing "a word ends here" with "a prefix exists".
- Time map: returning a value with timestamp > t.

**Practice**

**1. [Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/)**
<details><summary>Solution</summary>

```python
class Trie:
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True
    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node
    def search(self, word):
        node = self._walk(word)
        return bool(node and node.get("$"))
    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```
O(L) per operation.
</details>

**2. [LRU Cache](https://leetcode.com/problems/lru-cache/)** — *Hint:* the template; then practice the doubly-linked-list version.
<details><summary>Solution</summary>

The `OrderedDict` template above. O(1) per operation.
</details>

**3. [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/)** — *Hint:* timestamps arrive in increasing order, so each key's list is already sorted.
<details><summary>Solution</summary>

```python
import bisect
from collections import defaultdict
class TimeMap:
    def __init__(self):
        self.times, self.vals = defaultdict(list), defaultdict(list)
    def set(self, key, value, timestamp):
        self.times[key].append(timestamp); self.vals[key].append(value)
    def get(self, key, timestamp):
        i = bisect.bisect_right(self.times[key], timestamp)
        return self.vals[key][i - 1] if i else ""
```
set O(1), get O(log n).
</details>
