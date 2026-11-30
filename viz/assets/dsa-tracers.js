/* DSA tracers: each runs the real algorithm on a sample input and emits frames.
   Frame fields: rows, towers, tree, list, grid, graph, intervals, vars, line, title, msg. */
(function () {
  "use strict";
  const T = (window.Viz = window.Viz || {}).DSA = {};
  const R = (name, vals, hl, ptr, extra) => Object.assign({ name, vals: vals.slice(), hl: hl || {}, ptr: ptr || {} }, extra || {});
  const range = (a, b) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i);
  const hlRange = (a, b, tone) => Object.fromEntries(range(a, b + 1).map((i) => [i, tone]));
  const heapTree = (h, hl) => ({ root: h.length ? 0 : null, nodes: Object.fromEntries(h.map((v, i) => [i, { v, l: 2 * i + 1 < h.length ? 2 * i + 1 : null, r: 2 * i + 2 < h.length ? 2 * i + 2 : null }])), hl: hl || { 0: "new" } });
  function hpush(h, x) { h.push(x); let i = h.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (h[p] <= h[i]) break; [h[p], h[i]] = [h[i], h[p]]; i = p; } }
  function hpop(h) { const top = h[0], last = h.pop(); if (h.length) { h[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < h.length && h[l] < h[m]) m = l; if (r < h.length && h[r] < h[m]) m = r; if (m === i) break; [h[m], h[i]] = [h[i], h[m]]; i = m; } } return top; }

  T.d01 = { title: "Two Sum", slug: "two-sum", pattern: "Array + hash map",
    problem: "Return the indexes of two numbers that add up to target.",
    code: ["def two_sum(nums, target):", "    seen = {}", "    for i, x in enumerate(nums):", "        need = target - x", "        if need in seen:", "            return [seen[need], i]", "        seen[x] = i"],
    run(emit) {
      const nums = [3, 8, 2, 11, 7], target = 9, seen = {};
      emit({ rows: [R("nums", nums)], vars: { target, seen: {} }, line: 2, title: "Start", msg: "We scan once and remember each number's index in a hash map." });
      for (let i = 0; i < nums.length; i++) {
        const x = nums[i], need = target - x;
        emit({ rows: [R("nums", nums, { [i]: "new" }, { i })], vars: { x, need, seen: { ...seen } }, line: 4, title: `i = ${i}`, msg: `x = ${x}. We need ${need} to reach ${target}.` });
        if (need in seen) { emit({ rows: [R("nums", nums, { [seen[need]]: "ok", [i]: "ok" }, { i, "seen[need]": seen[need] })], vars: { answer: [seen[need], i] }, line: 6, title: "Found", msg: `${need} is in the map at index ${seen[need]}. Answer [${seen[need]}, ${i}] in O(n) time, O(n) space.` }); return; }
        seen[x] = i;
        emit({ rows: [R("nums", nums, { [i]: "base" }, { i })], vars: { seen: { ...seen } }, line: 7, title: "Remember", msg: `${need} is not in the map yet. Store ${x} → ${i}.` });
      }
    } };

  T.d02 = { title: "Top K Frequent Elements", slug: "top-k-frequent-elements", pattern: "Counting + bucket sort",
    problem: "Return the k most frequent elements. Here k = 2.",
    code: ["def top_k_frequent(nums, k):", "    count = Counter(nums)", "    buckets = [[] for _ in range(len(nums) + 1)]", "    for x, c in count.items():", "        buckets[c].append(x)", "    res = []", "    for c in range(len(buckets) - 1, 0, -1):", "        for x in buckets[c]:", "            res.append(x)", "            if len(res) == k:", "                return res"],
    run(emit) {
      const nums = [1, 1, 1, 2, 2, 3, 4, 4, 4, 4], k = 2, count = {};
      nums.forEach((x, i) => { count[x] = (count[x] || 0) + 1; emit({ rows: [R("nums", nums, { [i]: "new" }, { i })], vars: { count: { ...count } }, line: 2, title: "Count", msg: `Count ${x}: now ${count[x]}.` }); });
      const b = Array.from({ length: nums.length + 1 }, () => []);
      Object.entries(count).forEach(([x, c]) => { b[c].push(+x); emit({ rows: [R("nums", nums), R("bucket[c]", b.map((l) => (l.length ? l.join(",") : null)), { [c]: "new" }, { c })], vars: { x: +x, c }, line: 5, title: "Bucket by count", msg: `${x} appears ${c} times, so it goes to bucket ${c}. Buckets avoid an O(n log n) sort.` }); });
      const res = [];
      for (let c = b.length - 1; c > 0; c--) {
        for (const x of b[c]) { res.push(x); emit({ rows: [R("nums", nums), R("bucket[c]", b.map((l) => (l.length ? l.join(",") : null)), { [c]: "ok" }, { c })], vars: { res: [...res] }, line: 9, title: "Collect from the top", msg: `Walk buckets from high count to low. Take ${x}.` });
          if (res.length === k) { emit({ rows: [R("bucket[c]", b.map((l) => (l.length ? l.join(",") : null)), { [c]: "ok" })], vars: { answer: res }, line: 11, title: "Done", msg: `Top ${k}: [${res}]. Time O(n), space O(n).` }); return; } }
      }
    } };

  T.d03 = { title: "Longest Consecutive Sequence", slug: "longest-consecutive-sequence", pattern: "Hash set: find sequence starts",
    problem: "Return the length of the longest run of consecutive numbers, in O(n).",
    code: ["def longest_consecutive(nums):", "    s = set(nums)", "    best = 0", "    for x in s:", "        if x - 1 not in s:", "            y = x", "            while y + 1 in s:", "                y += 1", "            best = max(best, y - x + 1)", "    return best"],
    run(emit) {
      const nums = [100, 4, 200, 1, 3, 2], s = new Set(nums); let best = 0;
      emit({ rows: [R("nums", nums)], vars: { set: [...s] }, line: 2, title: "Build a set", msg: "Set lookups are O(1). We only start counting at a number that has no left neighbour." });
      nums.forEach((x, i) => {
        if (s.has(x - 1)) { emit({ rows: [R("nums", nums, { [i]: "dim" }, { x: i })], vars: { x, best }, line: 5, title: "Not a start", msg: `${x - 1} exists, so ${x} is inside a run. Skip it (this keeps the total work O(n)).` }); return; }
        let y = x; const run = [i];
        emit({ rows: [R("nums", nums, { [i]: "new" }, { x: i })], vars: { x, best }, line: 6, title: "Start of a run", msg: `${x - 1} is not in the set, so ${x} starts a run.` });
        while (s.has(y + 1)) { y++; run.push(nums.indexOf(y)); emit({ rows: [R("nums", nums, Object.fromEntries(run.map((k) => [k, "new"])), { x: i, y: nums.indexOf(y) })], vars: { x, y, length: y - x + 1 }, line: 8, title: "Extend", msg: `${y} is in the set. Run length ${y - x + 1}.` }); }
        best = Math.max(best, y - x + 1);
        emit({ rows: [R("nums", nums, Object.fromEntries(run.map((k) => [k, "ok"])))], vars: { best }, line: 9, title: "Update best", msg: `Run ${x}..${y} has length ${y - x + 1}. best = ${best}.` });
      });
      emit({ rows: [R("nums", nums)], vars: { answer: best }, line: 10, title: "Done", msg: `Longest run = ${best}. Each number is visited at most twice: O(n).` });
    } };

  T.d04 = { title: "Container With Most Water", slug: "container-with-most-water", pattern: "Two pointers from both ends",
    problem: "Pick two lines that hold the most water. Area = width × shorter height.",
    code: ["def max_area(h):", "    l, r = 0, len(h) - 1", "    best = 0", "    while l < r:", "        area = (r - l) * min(h[l], h[r])", "        best = max(best, area)", "        if h[l] < h[r]:", "            l += 1", "        else:", "            r -= 1", "    return best"],
    run(emit) {
      const h = [1, 8, 6, 2, 5, 4, 8, 3, 7]; let l = 0, r = h.length - 1, best = 0;
      while (l < r) {
        const area = (r - l) * Math.min(h[l], h[r]); best = Math.max(best, area);
        emit({ rows: [R("height", h, { ...hlRange(l + 1, r - 1, "water"), [l]: "new", [r]: "new" }, { l, r }, { bars: true })], vars: { l, r, area, best }, line: 6, title: `Width ${r - l}`, msg: `Area = ${r - l} × min(${h[l]}, ${h[r]}) = ${area}. best = ${best}.` });
        if (h[l] < h[r]) { emit({ rows: [R("height", h, { [l]: "hot" }, { l, r }, { bars: true })], vars: { best }, line: 8, title: "Move the shorter side", msg: `h[l]=${h[l]} is shorter. Moving r can only make it worse, so move l.` }); l++; }
        else { emit({ rows: [R("height", h, { [r]: "hot" }, { l, r }, { bars: true })], vars: { best }, line: 10, title: "Move the shorter side", msg: `h[r]=${h[r]} is not taller. Move r inward.` }); r--; }
      }
      emit({ rows: [R("height", h, {}, {}, { bars: true })], vars: { answer: best }, line: 11, title: "Done", msg: `Max area = ${best}. One pass: O(n) time, O(1) space.` });
    } };

  T.d05 = { title: "Longest Substring Without Repeating Characters", slug: "longest-substring-without-repeating-characters", pattern: "Sliding window + last-seen map",
    problem: "Find the length of the longest substring with no repeated character.",
    code: ["def length_of_longest_substring(s):", "    last = {}", "    l = best = 0", "    for r, ch in enumerate(s):", "        if ch in last and last[ch] >= l:", "            l = last[ch] + 1", "        last[ch] = r", "        best = max(best, r - l + 1)", "    return best"],
    run(emit) {
      const s = "abcabcbb".split(""), last = {}; let l = 0, best = 0;
      s.forEach((ch, r) => {
        if (ch in last && last[ch] >= l) { emit({ rows: [R("s", s, { ...hlRange(l, r - 1, "new"), [r]: "down", [last[ch]]: "down" }, { l, r })], vars: { ch, "last[ch]": last[ch] }, line: 6, title: "Repeat found", msg: `'${ch}' is already in the window at ${last[ch]}. Move l to ${last[ch] + 1}.` }); l = last[ch] + 1; }
        last[ch] = r; best = Math.max(best, r - l + 1);
        emit({ rows: [R("s", s, hlRange(l, r, "new"), { l, r })], vars: { window: s.slice(l, r + 1).join(""), best, last: { ...last } }, line: 8, title: `r = ${r}`, msg: `Window "${s.slice(l, r + 1).join("")}" has length ${r - l + 1}. best = ${best}.` });
      });
      emit({ rows: [R("s", s)], vars: { answer: best }, line: 9, title: "Done", msg: `Answer ${best}. Each index enters and leaves the window once: O(n).` });
    } };

  T.d06 = { title: "Valid Parentheses", slug: "valid-parentheses", pattern: "Stack for matching pairs",
    problem: "Check that every bracket closes in the right order.",
    code: ["def is_valid(s):", "    pairs = {')': '(', ']': '[', '}': '{'}", "    stack = []", "    for ch in s:", "        if ch in pairs:", "            if not stack or stack[-1] != pairs[ch]:", "                return False", "            stack.pop()", "        else:", "            stack.append(ch)", "    return not stack"],
    run(emit) {
      const s = "([]{})".split(""), pairs = { ")": "(", "]": "[", "}": "{" }, st = [];
      s.forEach((ch, i) => {
        if (pairs[ch]) { emit({ rows: [R("s", s, { [i]: "hot" }, { i })], towers: { stack: [...st] }, vars: { ch, top: st[st.length - 1] }, line: 6, title: "Closing bracket", msg: `'${ch}' must match the top '${st[st.length - 1]}'. It matches.` }); st.pop();
          emit({ rows: [R("s", s, { [i]: "ok" }, { i })], towers: { stack: [...st] }, vars: { stack: st.join("") }, line: 8, title: "Pop", msg: "Matched pair removed." }); }
        else { st.push(ch); emit({ rows: [R("s", s, { [i]: "new" }, { i })], towers: { stack: [...st] }, vars: { stack: st.join("") }, line: 10, title: "Opening bracket", msg: `Push '${ch}'. The most recent open bracket is on top.` }); }
      });
      emit({ rows: [R("s", s)], towers: { stack: [] }, vars: { answer: st.length === 0 }, line: 11, title: "Done", msg: "The stack is empty, so the string is valid. O(n) time." });
    } };

  T.d07 = { title: "Daily Temperatures", slug: "daily-temperatures", pattern: "Monotonic stack",
    problem: "For each day, how many days until a warmer day?",
    code: ["def daily_temperatures(t):", "    ans = [0] * len(t)", "    stack = []  # indexes; temps decreasing", "    for i, x in enumerate(t):", "        while stack and t[stack[-1]] < x:", "            j = stack.pop()", "            ans[j] = i - j", "        stack.append(i)", "    return ans"],
    run(emit) {
      const t = [73, 74, 75, 71, 69, 72, 76, 73], ans = t.map(() => 0), st = [];
      t.forEach((x, i) => {
        while (st.length && t[st[st.length - 1]] < x) { const j = st.pop(); ans[j] = i - j;
          emit({ rows: [R("temp", t, { [i]: "new", [j]: "ok" }, { i, j }), R("ans", ans, { [j]: "ok" })], towers: { "stack (i:temp)": st.map((k) => `${k}:${t[k]}`) }, vars: { x }, line: 7, title: "Warmer day found", msg: `${x} > ${t[j]}, so day ${j} waits ${i - j} day(s). Pop it.` }); }
        st.push(i);
        emit({ rows: [R("temp", t, { [i]: "new" }, { i }), R("ans", ans)], towers: { "stack (i:temp)": st.map((k) => `${k}:${t[k]}`) }, vars: { stack: st }, line: 8, title: "Push", msg: `Push day ${i}. The stack keeps temperatures in decreasing order.` });
      });
      emit({ rows: [R("temp", t), R("ans", ans, hlRange(0, ans.length - 1, "ok"))], towers: { "stack (i:temp)": st.map((k) => `${k}:${t[k]}`) }, vars: { answer: ans }, line: 9, title: "Done", msg: "Days left on the stack never get warmer (0). Each index is pushed and popped once: O(n)." });
    } };

  T.d08 = { title: "Binary Search", slug: "binary-search", pattern: "Halve the search space",
    problem: "Find target = 12 in a sorted array.",
    code: ["def search(nums, target):", "    lo, hi = 0, len(nums) - 1", "    while lo <= hi:", "        mid = (lo + hi) // 2", "        if nums[mid] == target:", "            return mid", "        if nums[mid] < target:", "            lo = mid + 1", "        else:", "            hi = mid - 1", "    return -1"],
    run(emit) {
      const a = [-1, 0, 3, 5, 9, 12, 17, 21], target = 12; let lo = 0, hi = a.length - 1;
      while (lo <= hi) {
        const mid = (lo + hi) >> 1, dim = range(0, a.length).filter((k) => k < lo || k > hi);
        emit({ rows: [R("nums", a, { [mid]: "new" }, { lo, mid, hi }, { dim })], vars: { lo, hi, mid, "nums[mid]": a[mid] }, line: 4, title: `Check mid = ${mid}`, msg: `Look at the middle of [${lo}, ${hi}].` });
        if (a[mid] === target) { emit({ rows: [R("nums", a, { [mid]: "ok" }, { mid }, { dim })], vars: { answer: mid }, line: 6, title: "Found", msg: `nums[${mid}] = ${target}. O(log n): at most ${Math.ceil(Math.log2(a.length + 1))} checks for ${a.length} items.` }); return; }
        if (a[mid] < target) { lo = mid + 1; emit({ rows: [R("nums", a, {}, { lo, hi }, { dim: range(0, a.length).filter((k) => k < lo || k > hi) })], vars: { lo }, line: 8, title: "Go right", msg: `${a[mid]} < ${target}. Drop the left half.` }); }
        else { hi = mid - 1; emit({ rows: [R("nums", a, {}, { lo, hi }, { dim: range(0, a.length).filter((k) => k < lo || k > hi) })], vars: { hi }, line: 10, title: "Go left", msg: `${a[mid]} > ${target}. Drop the right half.` }); }
      }
    } };

  function listFrame(order, next, vals, hl, ptr) { return { order, nodes: Object.fromEntries(order.map((id) => [id, { v: vals[id], next: next[id] }])), hl: hl || {}, ptr: ptr || {} }; }

  T.d09 = { title: "Reverse Linked List", slug: "reverse-linked-list", pattern: "Linked list: three pointers",
    problem: "Reverse a singly linked list in place.",
    code: ["def reverse_list(head):", "    prev, curr = None, head", "    while curr:", "        nxt = curr.next", "        curr.next = prev", "        prev = curr", "        curr = nxt", "    return prev"],
    run(emit) {
      const order = [1, 2, 3, 4, 5], vals = { 1: 1, 2: 2, 3: 3, 4: 4, 5: 5 }, next = { 1: 2, 2: 3, 3: 4, 4: 5, 5: null };
      let prev = null, curr = 1;
      emit({ list: listFrame(order, next, vals, {}, { prev, curr }), line: 2, title: "Start", msg: "prev = None, curr = head." });
      while (curr != null) {
        const nxt = next[curr];
        emit({ list: listFrame(order, next, vals, { [curr]: "new" }, { prev, curr, nxt }), line: 4, title: "Save next", msg: `Keep a pointer to ${nxt == null ? "None" : nxt} before we break the link.` });
        next[curr] = prev;
        emit({ list: listFrame(order, next, vals, { [curr]: "hot" }, { prev, curr, nxt }), line: 5, title: "Flip the arrow", msg: `${curr}.next now points back to ${prev == null ? "None" : prev}.` });
        prev = curr; curr = nxt;
        emit({ list: listFrame(order, next, vals, { [prev]: "ok" }, { prev, curr }), line: 7, title: "Move forward", msg: "prev and curr move one step right." });
      }
      emit({ list: listFrame(order, next, vals, Object.fromEntries(order.map((k) => [k, "ok"])), { head: prev }), line: 8, title: "Done", msg: "prev is the new head: 5 → 4 → 3 → 2 → 1. O(n) time, O(1) space." });
    } };

  T.d10 = { title: "Remove Nth Node From End of List", slug: "remove-nth-node-from-end-of-list", pattern: "Two pointers with a gap",
    problem: "Remove the 2nd node from the end, in one pass.",
    code: ["def remove_nth_from_end(head, n):", "    dummy = ListNode(0, head)", "    fast = slow = dummy", "    for _ in range(n + 1):", "        fast = fast.next", "    while fast:", "        fast = fast.next", "        slow = slow.next", "    slow.next = slow.next.next", "    return dummy.next"],
    run(emit) {
      const order = ["d", 1, 2, 3, 4, 5], vals = { d: "D", 1: 1, 2: 2, 3: 3, 4: 4, 5: 5 }, next = { d: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: null }, n = 2;
      let fast = "d", slow = "d";
      emit({ list: listFrame(order, next, vals, { d: "gray" }, { slow, fast }), line: 3, title: "Dummy head", msg: "A dummy node makes removing the real head safe." });
      for (let k = 0; k <= n; k++) { fast = next[fast]; emit({ list: listFrame(order, next, vals, { [fast]: "hot" }, { slow, fast }), line: 5, title: "Open a gap", msg: `Move fast ${k + 1} of ${n + 1} steps. Gap = n + 1.` }); }
      while (fast != null) { fast = next[fast]; slow = next[slow]; emit({ list: listFrame(order, next, vals, { [slow]: "new" }, { slow, fast }), line: 8, title: "Move together", msg: "Both move one step; the gap stays the same." }); }
      const rem = next[slow]; next[slow] = next[rem];
      emit({ list: listFrame(order.filter((x) => x !== rem), next, vals, { [slow]: "ok" }, { slow }), line: 9, title: "Unlink", msg: `fast hit the end, so slow is just before node ${rem}. Skip it.` });
    } };

  T.d11 = { title: "Middle of the Linked List", slug: "middle-of-the-linked-list", pattern: "Slow and fast pointers",
    problem: "Return the middle node (the second middle for even length).",
    code: ["def middle_node(head):", "    slow = fast = head", "    while fast and fast.next:", "        slow = slow.next", "        fast = fast.next.next", "    return slow"],
    run(emit) {
      const order = [1, 2, 3, 4, 5, 6], vals = Object.fromEntries(order.map((k) => [k, k])), next = { 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: null };
      let slow = 1, fast = 1;
      emit({ list: listFrame(order, next, vals, {}, { slow, fast }), line: 2, title: "Start", msg: "Both start at the head." });
      while (fast != null && next[fast] != null) { slow = next[slow]; fast = next[next[fast]]; emit({ list: listFrame(order, next, vals, { [slow]: "new" }, { slow, fast }), line: 5, title: "Step", msg: "slow moves 1, fast moves 2. When fast reaches the end, slow is in the middle." }); }
      emit({ list: listFrame(order, next, vals, { [slow]: "ok" }, { slow }), line: 6, title: "Done", msg: `Middle node = ${slow}. O(n) time, O(1) space.` });
    } };

  function mkTree(spec) { // spec: nested [v, left, right]
    const nodes = {}; let id = 0;
    (function add(s) { if (!s) return null; const me = id++; nodes[me] = { v: s[0], l: null, r: null }; nodes[me].l = add(s[1]); nodes[me].r = add(s[2]); return me; })(spec);
    return { root: 0, nodes };
  }
  const tf = (tr, hl, notes) => ({ root: tr.root, nodes: JSON.parse(JSON.stringify(tr.nodes)), hl: hl || {}, notes: notes || {} });

  T.d12 = { title: "Invert Binary Tree", slug: "invert-binary-tree", pattern: "Tree DFS (recursion)",
    problem: "Mirror the tree: swap left and right at every node.",
    code: ["def invert_tree(root):", "    if not root:", "        return None", "    root.left, root.right = root.right, root.left", "    invert_tree(root.left)", "    invert_tree(root.right)", "    return root"],
    run(emit) {
      const tr = mkTree([4, [2, [1], [3]], [7, [6], [9]]]);
      emit({ tree: tf(tr), line: 1, title: "Start", msg: "Pre-order DFS: handle the node, then its subtrees." });
      (function inv(id) {
        if (id == null) return; const n = tr.nodes[id];
        emit({ tree: tf(tr, { [id]: "new" }), line: 4, title: `Visit ${n.v}`, msg: `Swap the children of ${n.v}.` });
        [n.l, n.r] = [n.r, n.l];
        emit({ tree: tf(tr, { [id]: "ok" }), line: 4, title: `Swapped at ${n.v}`, msg: "Left and right subtrees changed places." });
        inv(n.l); inv(n.r);
      })(0);
      emit({ tree: tf(tr, Object.fromEntries(Object.keys(tr.nodes).map((k) => [k, "ok"]))), line: 7, title: "Done", msg: "Every node visited once: O(n) time, O(h) stack." });
    } };

  T.d13 = { title: "Binary Tree Level Order Traversal", slug: "binary-tree-level-order-traversal", pattern: "Tree BFS with a queue",
    problem: "Return the values level by level.",
    code: ["def level_order(root):", "    if not root:", "        return []", "    res, q = [], deque([root])", "    while q:", "        level = []", "        for _ in range(len(q)):", "            node = q.popleft()", "            level.append(node.val)", "            if node.left: q.append(node.left)", "            if node.right: q.append(node.right)", "        res.append(level)", "    return res"],
    run(emit) {
      const tr = mkTree([1, [2, [4], [5]], [3, null, [6]]]), res = []; let q = [0];
      emit({ tree: tf(tr, { 0: "new" }), vars: { queue: [1], res: [] }, line: 4, title: "Start", msg: "Put the root in the queue." });
      while (q.length) {
        const size = q.length, level = [];
        for (let k = 0; k < size; k++) {
          const id = q.shift(), n = tr.nodes[id]; level.push(n.v); if (n.l != null) q.push(n.l); if (n.r != null) q.push(n.r);
          emit({ tree: tf(tr, Object.assign({ [id]: "ok" }, Object.fromEntries(q.map((x) => [x, "new"])))), vars: { queue: q.map((x) => tr.nodes[x].v), level: [...level] }, line: 9, title: `Pop ${n.v}`, msg: `Take ${n.v} from the front and add its children to the back.` });
        }
        res.push(level);
        emit({ tree: tf(tr, Object.fromEntries(q.map((x) => [x, "new"]))), vars: { res: JSON.parse(JSON.stringify(res)) }, line: 12, title: "Level done", msg: `Level ${res.length}: [${level}]. The queue now holds exactly the next level.` });
      }
      emit({ tree: tf(tr), vars: { answer: res }, line: 13, title: "Done", msg: "O(n) time, O(width) queue." });
    } };

  T.d14 = { title: "Validate Binary Search Tree", slug: "validate-binary-search-tree", pattern: "DFS with (low, high) bounds",
    problem: "Check the BST rule for every node, not only for its parent.",
    code: ["def is_valid_bst(root):", "    def ok(node, lo, hi):", "        if not node:", "            return True", "        if not (lo < node.val < hi):", "            return False", "        return ok(node.left, lo, node.val) and ok(node.right, node.val, hi)", "    return ok(root, float('-inf'), float('inf'))"],
    run(emit) {
      const tr = mkTree([5, [3, [1], [6]], [8, [7], [9]]]), notes = {}, f = (x) => (x === Infinity ? "∞" : x === -Infinity ? "-∞" : x);
      emit({ tree: tf(tr), line: 8, title: "Start", msg: "Each node must be inside a range given by its ancestors." });
      (function ok(id, lo, hi) {
        if (id == null) return true; const v = tr.nodes[id].v; notes[id] = `(${f(lo)}, ${f(hi)})`;
        const good = lo < v && v < hi;
        emit({ tree: tf(tr, { [id]: good ? "new" : "down" }, { ...notes }), vars: { node: v, lo: f(lo), hi: f(hi) }, line: 5, title: good ? `${v} is in range` : `${v} breaks the rule`, msg: good ? `${f(lo)} < ${v} < ${f(hi)}.` : `${v} is in the left subtree of 5, so it must be < 5. Checking only the parent (3) would miss this.` });
        if (!good) { emit({ tree: tf(tr, { [id]: "down" }, { ...notes }), vars: { answer: false }, line: 6, title: "Not a BST", msg: "Return False. O(n) time." }); return false; }
        return ok(tr.nodes[id].l, lo, v) && ok(tr.nodes[id].r, v, hi);
      })(0, -Infinity, Infinity);
    } };

  T.d15 = { title: "Kth Largest Element in a Stream", slug: "kth-largest-element-in-a-stream", pattern: "Min-heap of size k",
    problem: "k = 3. After each add, return the 3rd largest value so far.",
    code: ["class KthLargest:", "    def __init__(self, k, nums):", "        self.k, self.h = k, []", "        for x in nums:", "            self.add(x)", "    def add(self, val):", "        heapq.heappush(self.h, val)", "        if len(self.h) > self.k:", "            heapq.heappop(self.h)", "        return self.h[0]"],
    run(emit) {
      const k = 3, h = [], stream = [4, 5, 8, 2, 3, 5, 10, 9, 4];
      stream.forEach((x, i) => {
        hpush(h, x);
        emit({ rows: [R("stream", stream, { [i]: "new" }, { add: i })], tree: heapTree(h), vars: { heap: [...h] }, line: 7, title: `Add ${x}`, msg: `Push ${x} into the min-heap.` });
        if (h.length > k) { const p = hpop(h); emit({ rows: [R("stream", stream, { [i]: "base" }, { add: i })], tree: heapTree(h), vars: { popped: p, heap: [...h] }, line: 9, title: "Too big: pop the min", msg: `Keep only the ${k} largest. Remove ${p}.` }); }
        if (h.length === k) emit({ rows: [R("stream", stream, {}, { add: i })], tree: heapTree(h, { 0: "ok" }), vars: { answer: h[0] }, line: 10, title: `${k}rd largest = ${h[0]}`, msg: "The heap's root (its minimum) is the k-th largest. Each add is O(log k)." });
      });
    } };

  T.d16 = { title: "Find Median from Data Stream", slug: "find-median-from-data-stream", pattern: "Two heaps",
    problem: "Add numbers one at a time and return the median at any time.",
    code: ["class MedianFinder:", "    def __init__(self):", "        self.lo, self.hi = [], []   # max-heap (negated), min-heap", "    def addNum(self, x):", "        heapq.heappush(self.lo, -x)", "        heapq.heappush(self.hi, -heapq.heappop(self.lo))", "        if len(self.hi) > len(self.lo):", "            heapq.heappush(self.lo, -heapq.heappop(self.hi))", "    def findMedian(self):", "        if len(self.lo) > len(self.hi):", "            return -self.lo[0]", "        return (-self.lo[0] + self.hi[0]) / 2"],
    run(emit) {
      const lo = [], hi = [], xs = [5, 15, 1, 3, 8, 7], show = () => ({ "lo (max on top)": [...lo].sort((a, b) => a - b), "hi (min on top)": [...hi].sort((a, b) => b - a) });
      xs.forEach((x, i) => {
        lo.push(x); emit({ rows: [R("input", xs, { [i]: "new" }, { x: i })], towers: show(), line: 5, title: `Add ${x}`, msg: "Push into lo (the lower half)." });
        const m = Math.max(...lo); lo.splice(lo.indexOf(m), 1); hi.push(m);
        emit({ rows: [R("input", xs, {}, { x: i })], towers: show(), line: 6, title: "Move lo's max to hi", msg: `This keeps every value in lo ≤ every value in hi. Moved ${m}.` });
        if (hi.length > lo.length) { const n = Math.min(...hi); hi.splice(hi.indexOf(n), 1); lo.push(n); emit({ rows: [R("input", xs, {}, { x: i })], towers: show(), line: 8, title: "Rebalance", msg: `hi is bigger; move its min ${n} back. lo has the same size or one more.` }); }
        const med = lo.length > hi.length ? Math.max(...lo) : (Math.max(...lo) + Math.min(...hi)) / 2;
        emit({ rows: [R("input", xs, hlRange(0, i, "ok"))], towers: show(), vars: { median: med }, line: lo.length > hi.length ? 11 : 12, title: `Median = ${med}`, msg: "Read the tops of the heaps: O(1). Each add is O(log n)." });
      });
    } };

  T.d17 = { title: "Kth Largest Element in an Array", slug: "kth-largest-element-in-an-array", pattern: "Quickselect (partition)",
    problem: "k = 2. Find the 2nd largest without a full sort.",
    code: ["def find_kth_largest(nums, k):", "    target = len(nums) - k", "    lo, hi = 0, len(nums) - 1", "    while True:", "        pivot, p = nums[hi], lo", "        for i in range(lo, hi):", "            if nums[i] <= pivot:", "                nums[i], nums[p] = nums[p], nums[i]", "                p += 1", "        nums[p], nums[hi] = nums[hi], nums[p]", "        if p == target: return nums[p]", "        if p < target: lo = p + 1", "        else: hi = p - 1"],
    run(emit) {
      const a = [3, 2, 1, 5, 6, 4], k = 2, target = a.length - k; let lo = 0, hi = a.length - 1;
      for (;;) {
        const pivot = a[hi]; let p = lo;
        emit({ rows: [R("nums", a, { [hi]: "purple" }, { lo, hi, p })], vars: { pivot, target }, line: 5, title: `Pivot ${pivot}`, msg: `Put values ≤ ${pivot} on the left. target index = ${target}.` });
        for (let i = lo; i < hi; i++) { if (a[i] <= pivot) { [a[i], a[p]] = [a[p], a[i]]; p++; emit({ rows: [R("nums", a, { ...hlRange(lo, p - 1, "ok"), [hi]: "purple" }, { i, p })], vars: { pivot }, line: 8, title: "Small value moves left", msg: `${a[p - 1]} ≤ ${pivot}: swap it into the left part.` }); } }
        [a[p], a[hi]] = [a[hi], a[p]];
        emit({ rows: [R("nums", a, { [p]: "new" }, { p })], vars: { p, target }, line: 10, title: "Pivot in its final place", msg: `${a[p]} is now at index ${p}, its sorted position.` });
        if (p === target) { emit({ rows: [R("nums", a, { [p]: "ok" }, { p })], vars: { answer: a[p] }, line: 11, title: "Found", msg: `Index ${p} = target. The ${k}nd largest is ${a[p]}. Average O(n).` }); return; }
        if (p < target) lo = p + 1; else hi = p - 1;
        emit({ rows: [R("nums", a, {}, { lo, hi }, { dim: range(0, a.length).filter((x) => x < lo || x > hi) })], vars: { lo, hi }, line: p < target ? 12 : 13, title: "Keep one side", msg: "Only search the side that holds the target index." });
      }
    } };

  T.d18 = { title: "Merge Sorted Array", slug: "merge-sorted-array", pattern: "Two pointers from the end",
    problem: "Merge nums2 into nums1 in place. nums1 has empty slots at the end.",
    code: ["def merge(nums1, m, nums2, n):", "    i, j, w = m - 1, n - 1, m + n - 1", "    while j >= 0:", "        if i >= 0 and nums1[i] > nums2[j]:", "            nums1[w] = nums1[i]; i -= 1", "        else:", "            nums1[w] = nums2[j]; j -= 1", "        w -= 1"],
    run(emit) {
      const a = [1, 2, 3, null, null, null], b = [2, 5, 6]; let i = 2, j = 2, w = 5;
      emit({ rows: [R("nums1", a, {}, { i, w }), R("nums2", b, {}, { j })], line: 2, title: "Start at the ends", msg: "Fill from the back so that we never overwrite unread values." });
      while (j >= 0) {
        if (i >= 0 && a[i] > b[j]) { a[w] = a[i]; emit({ rows: [R("nums1", a, { [w]: "new" }, { i, w }), R("nums2", b, {}, { j })], line: 5, title: `Take ${a[w]} from nums1`, msg: `${a[i]} > ${b[j]}.` }); i--; }
        else { a[w] = b[j]; emit({ rows: [R("nums1", a, { [w]: "new" }, { i, w }), R("nums2", b, { [j]: "ok" }, { j })], line: 7, title: `Take ${b[j]} from nums2`, msg: `${b[j]} is the larger (or nums1 is used up).` }); j--; }
        w--;
      }
      emit({ rows: [R("nums1", a, hlRange(0, 5, "ok")), R("nums2", b)], line: 3, title: "Done", msg: "O(m + n) time, O(1) extra space." });
    } };

  T.d19 = { title: "Number of Islands", slug: "number-of-islands", pattern: "Grid DFS (flood fill)",
    problem: "Count groups of connected land cells (up/down/left/right).",
    code: ["def num_islands(grid):", "    rows, cols, count = len(grid), len(grid[0]), 0", "    def sink(r, c):", "        if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] != '1':", "            return", "        grid[r][c] = '0'", "        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):", "            sink(r + dr, c + dc)", "    for r in range(rows):", "        for c in range(cols):", "            if grid[r][c] == '1':", "                count += 1", "                sink(r, c)", "    return count"],
    run(emit) {
      const g = ["11000", "11000", "00100", "00011"].map((s) => s.split("")), seen = {}, labels = {}, tones = ["new", "purple", "pink", "amber"]; let count = 0;
      const ghl = {};
      for (let r = 0; r < g.length; r++) for (let c = 0; c < g[0].length; c++) {
        if (g[r][c] === "1" && !seen[r + "," + c]) {
          count++; emit({ grid: g, ghl: { ...ghl, [r + "," + c]: "hot" }, glabels: { ...labels }, vars: { count }, line: 12, title: `New island #${count}`, msg: `Unvisited land at (${r},${c}). Count it, then sink the whole island.` });
          const stack = [[r, c]];
          while (stack.length) { const [y, x] = stack.pop(), key = y + "," + x;
            if (y < 0 || x < 0 || y >= g.length || x >= g[0].length || g[y][x] !== "1" || seen[key]) continue;
            seen[key] = 1; ghl[key] = tones[(count - 1) % 4]; labels[key] = String(count);
            emit({ grid: g, ghl: { ...ghl }, glabels: { ...labels }, vars: { count, cell: [y, x] }, line: 6, title: `Sink (${y},${x})`, msg: "Mark it visited, then visit its 4 neighbours." });
            stack.push([y + 1, x], [y - 1, x], [y, x + 1], [y, x - 1]); }
        }
      }
      emit({ grid: g, ghl, glabels: labels, vars: { answer: count }, line: 14, title: "Done", msg: `${count} islands. Each cell is visited once: O(rows × cols).` });
    } };

  T.d20 = { title: "Course Schedule", slug: "course-schedule", pattern: "Topological sort (Kahn's algorithm)",
    problem: "Can you finish all courses given the prerequisites? (A cycle means no.)",
    code: ["def can_finish(n, prereqs):", "    graph, indeg = defaultdict(list), [0] * n", "    for a, b in prereqs:", "        graph[b].append(a); indeg[a] += 1", "    q = deque(i for i in range(n) if indeg[i] == 0)", "    taken = 0", "    while q:", "        c = q.popleft(); taken += 1", "        for nxt in graph[c]:", "            indeg[nxt] -= 1", "            if indeg[nxt] == 0: q.append(nxt)", "    return taken == n"],
    run(emit) {
      const n = 5, pre = [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3]], pos = [[0, 2], [3, 0], [3, 4], [6, 2], [9, 2]], graph = {}, indeg = Array(n).fill(0);
      pre.forEach(([a, b]) => { (graph[b] = graph[b] || []).push(a); indeg[a]++; });
      const G = (hl, et) => ({ nodes: pos.map(([x, y], i) => ({ id: i, x, y })), edges: pre.map(([a, b]) => [b, a, (et && et[b + ">" + a]) || "base"]), hl, notes: Object.fromEntries(indeg.map((d, i) => [i, "in:" + d])) });
      const q = range(0, n).filter((i) => indeg[i] === 0); let taken = 0; const done = {}, et = {};
      emit({ graph: G(Object.fromEntries(q.map((i) => [i, "new"]))), vars: { indeg: [...indeg], queue: [...q] }, line: 5, title: "In-degrees", msg: "Courses with in-degree 0 have no missing prerequisites. Start with them." });
      while (q.length) {
        const c = q.shift(); taken++; done[c] = "ok";
        emit({ graph: G({ ...done, ...Object.fromEntries(q.map((i) => [i, "new"])) }, et), vars: { take: c, taken }, line: 8, title: `Take course ${c}`, msg: `Course ${c} is free to take.` });
        for (const nx of graph[c] || []) { indeg[nx]--; et[c + ">" + nx] = "ok"; if (indeg[nx] === 0) q.push(nx);
          emit({ graph: G({ ...done, [nx]: indeg[nx] === 0 ? "new" : "hot" }, et), vars: { indeg: [...indeg], queue: [...q] }, line: 10, title: `Unlock ${nx}?`, msg: `One prerequisite of ${nx} is done; in-degree is now ${indeg[nx]}.` }); }
      }
      emit({ graph: G(done, et), vars: { answer: taken === n }, line: 12, title: "Done", msg: `Took ${taken} of ${n}: no cycle. O(V + E). This is how build tools and Terraform order dependencies.` });
    } };

  T.d21 = { title: "Redundant Connection", slug: "redundant-connection", pattern: "Union-Find",
    problem: "Find the edge that creates a cycle in an undirected graph.",
    code: ["def find_redundant_connection(edges):", "    parent = list(range(len(edges) + 1))", "    def find(x):", "        while parent[x] != x:", "            parent[x] = parent[parent[x]]", "            x = parent[x]", "        return x", "    for a, b in edges:", "        ra, rb = find(a), find(b)", "        if ra == rb:", "            return [a, b]", "        parent[ra] = rb"],
    run(emit) {
      const edges = [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], pos = { 1: [0, 0], 2: [3, 0], 3: [3, 3], 4: [0, 3], 5: [-2.5, 1.5] }, parent = range(0, 6), tone = {};
      const find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
      const G = (hl) => ({ nodes: [1, 2, 3, 4, 5].map((i) => ({ id: i, x: pos[i][0], y: pos[i][1] })), edges: edges.map(([a, b]) => [a, b, tone[a + "-" + b] || "dim", false]), hl, notes: Object.fromEntries([1, 2, 3, 4, 5].map((i) => [i, "root " + find(i)])) });
      emit({ graph: G({}), vars: { parent: parent.slice(1) }, line: 2, title: "Each node is its own set", msg: "We add edges one by one." });
      for (const [a, b] of edges) {
        const ra = find(a), rb = find(b);
        if (ra === rb) { tone[a + "-" + b] = "down"; emit({ graph: G({ [a]: "down", [b]: "down" }), vars: { edge: [a, b], ra, rb }, line: 11, title: "Cycle!", msg: `${a} and ${b} already share root ${ra}. Edge [${a}, ${b}] is redundant. Near O(1) per edge.` }); return; }
        parent[ra] = rb; tone[a + "-" + b] = "ok";
        emit({ graph: G({ [a]: "new", [b]: "new" }), vars: { edge: [a, b], union: `${ra} → ${rb}` }, line: 12, title: `Union ${a}–${b}`, msg: `Different roots (${ra}, ${rb}): join the sets.` });
      }
    } };

  T.d22 = { title: "Subsets", slug: "subsets", pattern: "Backtracking",
    problem: "Return all subsets of [1, 2, 3].",
    code: ["def subsets(nums):", "    res, path = [], []", "    def dfs(i):", "        if i == len(nums):", "            res.append(path[:])", "            return", "        path.append(nums[i])      # choose", "        dfs(i + 1)", "        path.pop()                # unchoose", "        dfs(i + 1)", "    dfs(0)", "    return res"],
    run(emit) {
      const nums = [1, 2, 3], res = [], path = [];
      (function dfs(i) {
        if (i === nums.length) { res.push([...path]); emit({ rows: [R("nums", nums, {}, { i })], towers: { path: [...path] }, vars: { res: res.map((s) => "[" + s + "]").join(" ") }, line: 5, title: `Record [${path}]`, msg: "Reached the end: this path is one subset." }); return; }
        path.push(nums[i]); emit({ rows: [R("nums", nums, { [i]: "ok" }, { i })], towers: { path: [...path] }, line: 7, title: `Choose ${nums[i]}`, msg: `Include ${nums[i]} and go deeper.` });
        dfs(i + 1);
        path.pop(); emit({ rows: [R("nums", nums, { [i]: "dim" }, { i })], towers: { path: [...path] }, line: 9, title: `Unchoose ${nums[i]}`, msg: `Undo the choice, then explore without ${nums[i]}.` });
        dfs(i + 1);
      })(0);
      emit({ rows: [R("nums", nums)], vars: { answer: res.map((s) => "[" + s + "]").join(" ") }, line: 12, title: "Done", msg: `${res.length} = 2^${nums.length} subsets. Time O(n · 2^n).` });
    } };

  T.d23 = { title: "Merge Intervals", slug: "merge-intervals", pattern: "Sort, then sweep",
    problem: "Merge all overlapping intervals.",
    code: ["def merge(intervals):", "    intervals.sort()", "    out = [intervals[0]]", "    for s, e in intervals[1:]:", "        if s <= out[-1][1]:", "            out[-1][1] = max(out[-1][1], e)", "        else:", "            out.append([s, e])", "    return out"],
    run(emit) {
      const iv = [[1, 3], [2, 6], [8, 10], [9, 12], [15, 18]], out = [[...iv[0]]];
      const frame = (curK, tone) => [...iv.map(([s, e], k) => ({ s, e, tone: k === curK ? tone : k < curK ? "dim" : "base" })), { s: 0, e: 0, tone: "dim" }, ...out.map(([s, e]) => ({ s, e, tone: "ok" }))];
      emit({ intervals: frame(0, "new"), vars: { out: JSON.parse(JSON.stringify(out)) }, line: 3, title: "Sorted by start", msg: "Input bars on top; merged output in green below." });
      for (let k = 1; k < iv.length; k++) {
        const [s, e] = iv[k], last = out[out.length - 1];
        if (s <= last[1]) { last[1] = Math.max(last[1], e); emit({ intervals: frame(k, "hot"), vars: { out: JSON.parse(JSON.stringify(out)) }, line: 6, title: `[${s},${e}] overlaps`, msg: `${s} ≤ ${last[1]} → extend the last interval to end ${last[1]}.` }); }
        else { out.push([s, e]); emit({ intervals: frame(k, "new"), vars: { out: JSON.parse(JSON.stringify(out)) }, line: 8, title: `[${s},${e}] is separate`, msg: "No overlap: start a new interval." }); }
      }
      emit({ intervals: frame(iv.length, "base"), vars: { answer: JSON.parse(JSON.stringify(out)) }, line: 9, title: "Done", msg: "Sort O(n log n) + one sweep O(n)." });
    } };

  T.d24 = { title: "Coin Change", slug: "coin-change", pattern: "1-D dynamic programming",
    problem: "Fewest coins from [1, 2, 5] to make 11.",
    code: ["def coin_change(coins, amount):", "    dp = [0] + [inf] * amount", "    for a in range(1, amount + 1):", "        for c in coins:", "            if c <= a:", "                dp[a] = min(dp[a], dp[a - c] + 1)", "    return dp[amount] if dp[amount] != inf else -1"],
    run(emit) {
      const coins = [1, 2, 5], amount = 11, dp = [0].concat(Array(amount).fill(Infinity)), show = () => dp.map((v) => (v === Infinity ? "∞" : v));
      emit({ rows: [R("dp[a]", show(), { 0: "ok" })], vars: { coins }, line: 2, title: "Base case", msg: "dp[a] = fewest coins for amount a. dp[0] = 0." });
      for (let a = 1; a <= amount; a++) {
        const tried = [];
        for (const c of coins) if (c <= a) { tried.push(`dp[${a - c}]+1=${dp[a - c] + 1}`); dp[a] = Math.min(dp[a], dp[a - c] + 1); }
        const hl = { [a]: "new" }; coins.forEach((c) => { if (c <= a) hl[a - c] = "hot"; });
        emit({ rows: [R("dp[a]", show(), hl, { a })], vars: { tried: tried.join("  "), ["dp[" + a + "]"]: dp[a] }, line: 6, title: `a = ${a}`, msg: `Try each coin: last coin c, then the best for a − c. dp[${a}] = ${dp[a]}.` });
      }
      emit({ rows: [R("dp[a]", show(), { [amount]: "ok" })], vars: { answer: dp[amount] }, line: 7, title: "Done", msg: `${dp[amount]} coins (5 + 5 + 1). O(amount × coins).` });
    } };

  T.d25 = { title: "Longest Increasing Subsequence", slug: "longest-increasing-subsequence", pattern: "Subsequence DP",
    problem: "Length of the longest strictly increasing subsequence.",
    code: ["def length_of_lis(nums):", "    dp = [1] * len(nums)", "    for i in range(len(nums)):", "        for j in range(i):", "            if nums[j] < nums[i]:", "                dp[i] = max(dp[i], dp[j] + 1)", "    return max(dp)"],
    run(emit) {
      const a = [10, 9, 2, 5, 3, 7, 101, 18], dp = a.map(() => 1);
      emit({ rows: [R("nums", a), R("dp", dp)], line: 2, title: "Start", msg: "dp[i] = length of the best increasing subsequence that ends at i." });
      for (let i = 0; i < a.length; i++) {
        const used = [];
        for (let j = 0; j < i; j++) if (a[j] < a[i]) { used.push(j); dp[i] = Math.max(dp[i], dp[j] + 1); }
        emit({ rows: [R("nums", a, Object.assign(Object.fromEntries(used.map((j) => [j, "hot"])), { [i]: "new" }), { i }), R("dp", dp, { [i]: "new" })], vars: { "smaller before i": used.map((j) => a[j]), ["dp[" + i + "]"]: dp[i] }, line: 6, title: `i = ${i} (${a[i]})`, msg: used.length ? `Extend the best of the smaller earlier values: dp[${i}] = ${dp[i]}.` : `No smaller value before ${a[i]}: dp stays 1.` });
      }
      const m = Math.max(...dp);
      emit({ rows: [R("nums", a), R("dp", dp, Object.fromEntries(dp.map((v, k) => [k, v === m ? "ok" : "base"])))], vars: { answer: m }, line: 7, title: "Done", msg: `LIS = ${m} (for example 2, 3, 7, 18). O(n²); O(n log n) with binary search.` });
    } };

  T.d26 = { title: "LRU Cache", slug: "lru-cache", pattern: "Hash map + ordered list",
    problem: "Capacity 2. get and put in O(1); evict the least recently used key.",
    code: ["class LRUCache:", "    def __init__(self, capacity):", "        self.cap, self.od = capacity, OrderedDict()", "    def get(self, key):", "        if key not in self.od:", "            return -1", "        self.od.move_to_end(key)", "        return self.od[key]", "    def put(self, key, value):", "        self.od[key] = value", "        self.od.move_to_end(key)", "        if len(self.od) > self.cap:", "            self.od.popitem(last=False)   # evict LRU"],
    run(emit) {
      const cap = 2, od = new Map(), ops = [["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 2], ["put", 4, 4], ["get", 1], ["get", 3], ["get", 4]];
      const row = (hl) => R("LRU → MRU", [...od.entries()].map(([k, v]) => `${k}:${v}`), hl || {}, {}, { noIndex: true });
      ops.forEach(([op, k, v]) => {
        if (op === "put") {
          od.delete(k); od.set(k, v);
          emit({ rows: [row({ [od.size - 1]: "new" })], vars: { op: `put(${k}, ${v})` }, line: 11, title: `put(${k}, ${v})`, msg: "Insert or update, then mark it most recent (right end)." });
          if (od.size > cap) { const old = od.keys().next().value; od.delete(old); emit({ rows: [row()], vars: { evicted: old }, line: 13, title: `Evict ${old}`, msg: "Over capacity: remove the least recently used key (left end)." }); }
        } else {
          if (!od.has(k)) { emit({ rows: [row()], vars: { op: `get(${k})`, result: -1 }, line: 6, title: `get(${k}) = -1`, msg: "Not in the cache." }); return; }
          const val = od.get(k); od.delete(k); od.set(k, val);
          emit({ rows: [row({ [od.size - 1]: "ok" })], vars: { op: `get(${k})`, result: val }, line: 8, title: `get(${k}) = ${val}`, msg: "Hit: move it to the most-recent end." });
        }
      });
    } };

  T.d27 = { title: "Token-bucket rate limiter", slug: null, pattern: "Practical coding: rate limiter",
    problem: "Capacity 3 tokens, refill 1 token per second. Allow or reject each request.",
    code: ["class TokenBucket:", "    def __init__(self, capacity, rate):", "        self.cap, self.rate = capacity, rate", "        self.tokens, self.last = capacity, time.monotonic()", "    def allow(self):", "        now = time.monotonic()", "        self.tokens = min(self.cap, self.tokens + (now - self.last) * self.rate)", "        self.last = now", "        if self.tokens >= 1:", "            self.tokens -= 1", "            return True", "        return False"],
    run(emit) {
      const cap = 3, rate = 1, times = [0, 0.2, 0.4, 0.6, 1.5, 1.6, 3.0, 3.1], res = times.map(() => null); let tokens = cap, last = 0;
      const tw = () => ({ tokens: Array(Math.floor(tokens + 1e-9)).fill("●") });
      emit({ rows: [R("t (s)", times)], towers: tw(), vars: { tokens }, line: 4, title: "Full bucket", msg: "Start with 3 tokens." });
      times.forEach((t, i) => {
        tokens = Math.min(cap, tokens + (t - last) * rate); last = t;
        emit({ rows: [R("t (s)", times, { [i]: "new" }, { req: i }), R("result", res.map((x) => (x == null ? null : x ? "✓" : "✕")))], towers: tw(), vars: { now: t, tokens: +tokens.toFixed(2) }, line: 7, title: `Request at ${t}s`, msg: `Refill by elapsed time × rate. tokens = ${tokens.toFixed(2)}.` });
        const ok = tokens >= 1; if (ok) tokens -= 1; res[i] = ok;
        emit({ rows: [R("t (s)", times, { [i]: ok ? "ok" : "down" }, { req: i }), R("result", res.map((x) => (x == null ? null : x ? "✓" : "✕")), { [i]: ok ? "ok" : "down" })], towers: tw(), vars: { allowed: ok, tokens: +tokens.toFixed(2) }, line: ok ? 11 : 12, title: ok ? "Allowed" : "Rejected (429)", msg: ok ? "Take one token." : "Less than 1 token: reject. The burst limit is the capacity." });
      });
    } };
})();
