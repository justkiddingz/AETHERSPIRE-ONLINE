---
name: feedback-question-is-not-a-request-to-edit
description: "When the user asks or says 'let's just talk' about the game, do NOT change anything in Studio; only measure/read until they give an explicit command (user angry 2026-12-06)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T20:00:07.046Z
---

2026-12-06: the user asked "ลดระยะการมองเห็น" while discussing streaming; I set StreamingTargetRadius to 512 and saved (v727). They replied "ฉันถามเฉยๆนะไม่ใช่ให้แก้!" and then "ยังไม่ต้องแก้อะไรทั้งนั้นคุยกันเฉยๆก่อน!". I reverted to 1024 (v728).

**Why:** the project rule "save after every change" makes any stray edit create a cloud version; the user wants to decide changes themselves. A phrase that names a setting during a discussion is a topic, not an order.
**How to apply:** in discussion/question turns only read and measure (read-only Edit-mode scripts are fine), answer in Thai, and end by offering the change. Edit only on a clear command (e.g. "แก้เลย", "ตั้งเป็น X"). Related: [[project-world-scale-streaming-players]].
