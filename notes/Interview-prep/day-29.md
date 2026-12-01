# Day 29 — 3 full mock interviews (back to back)

> [← Day 28](day-28.md) · [Day 29 plan](../daily-plan/day-29.md) · [Day 30 →](day-30.md) · [Interview prep index](README.md)

Ask a friend, use a mock-interview platform, or record yourself with a timer.

### Deep dive: how to run a useful mock interview

**Set it up like the real thing.** A timer, a shared editor or whiteboard tool, camera on, no notes. If you practise alone, record video and watch it back at 1.5× speed.

**Coding mock.** Before coding, restate the problem, ask about edge cases, and give a brute-force idea with its complexity; then improve. While coding, narrate. After coding, test with a normal case, an edge case (empty input, one element, duplicates) and state the final complexity. Grade yourself on: correctness, communication, complexity analysis, testing.

**Design mock.** Use the 7-step method; draw 5–8 boxes; put numbers on the board; spend most time on the deep dive the interviewer chooses; end with trade-offs. Grade: requirements clarity, estimates, sensible components, depth, trade-offs.

**Behavioral mock.** Two STAR stories + "tell me about yourself" + a project deep dive. Grade: specific actions, numbers, ownership, length (under 2 minutes per story).

**After each mock.** Write the 3 weakest moments and a better answer for each in `weak-answers.md`. One focused improvement per mock beats vague "do better".

### Mock A — coding (45 minutes)
- 2 problems: 1 medium (arrays/hash maps or sliding window), 1 practical (parse a log file and report the top 5 error codes by count; or write a retry decorator with exponential backoff).
- Talk while you code. State the time and space complexity. Test with edge cases.

### Mock B — system design (45 minutes)
- Pick one you have not done aloud yet: "Design a multi-region rate limiter" or "Design an LLM gateway for 50 internal teams" (auth, quotas, routing, fallbacks, logging, cost per team).
- Use the 7-step method from Day 22.

### Mock C — behavioral + project deep dive (30 minutes)
- "Tell me about yourself" → 2 STAR stories → a P1 deep dive with follow-up questions → "Why this company?"

### After the mocks
- Write the 3 weakest moments in `weak-answers.md` with a better answer.
