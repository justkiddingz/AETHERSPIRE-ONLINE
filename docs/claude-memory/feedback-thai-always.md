---
name: feedback-thai-always
description: "Everything the user sees must be in Thai - messages, status lines, AND tool-call descriptions; user complained 5 times"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 5fb0d186-60c8-4b83-8442-048cdeddec32
  modified: 2026-12-02T02:55:30.771Z
---

Write EVERYTHING the user can see in Thai: progress notes between tool calls, short status lines, final summaries, error
explanations, AND the `description` field of Bash/PowerShell tool calls (the user sees those while I work). Also short
interjections like "Ok, now ..." must be Thai. Code, file names and identifiers can stay English.

**Why:** the user reads Thai. 2026-12-01: drifted into English, user said twice "ตอบฉันเป็นภาษาไทย". 2026-12-02: user asked again
("ตอบกลับเป็นภาษาไทย ... สิ่งที่กำลังทำอยู่ก็ res ออกมาเป็นภาษาไทย") and then once more because tool-call descriptions and a few
status lines ("Ok, now the wolf's body.", "Uploaded both...") were still English.

2026-12-03: after a long tool-heavy stretch (icons + ring work, with "say what you're doing" status prompts) the whole
final summary came out in English - user: "ตอบฉันเป็นภาษาไทยสิ".

**How to apply:** before every tool call, write its description in Thai (e.g. "ดูสถานะ git"); before sending any text, check it is
Thai - especially after long tool-heavy stretches and when the system asks for a short status update. The FINAL summary of a long turn is the highest-risk moment.
