---
name: feedback-thai-always
description: "Every user-facing message (status lines, summaries, explanations) must be in Thai - user complained twice"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 5fb0d186-60c8-4b83-8442-048cdeddec32
  modified: 2026-12-01T09:53:36.969Z
---

Write EVERY message to the user in Thai: progress notes between tool calls, final summaries, error explanations. Code, file names and identifiers can stay English.

**Why:** the user reads Thai; on 2026-12-01 I drifted into English during a long session (status lines + two final summaries) and the user said twice "ตอบฉันเป็นภาษาไทย" / "ทำไมไม่ขึ้นเป็นภาษาไทยฉันอ่านไม่เข้าใจ".

**How to apply:** before sending any text, check it is Thai — especially after long tool-heavy stretches and when the system asks for a short status update.
