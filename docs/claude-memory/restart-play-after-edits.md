---
name: restart-play-after-edits
description: "After finishing any change in Roblox Studio, start a fresh Play session so the user can test immediately"
metadata:
  node_type: memory
  type: feedback
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-11-30T13:38:12.962Z
---

After every change I make to the Aetherspire Studio place, finish by starting a fresh Play session (start_stop_play is_start=true) so the user lands straight in an updated test — they don't want to stop/re-enter Play themselves. If Studio is already in Play when I need to edit, stop it, edit, then start it again at the end.

**Why:** User (2026-11-30): "เวลาแก้อะไรแล้วช่วยสั่ง restart server ให้ด้วย ฉันขี้เกียจออกเข้าแมพใหม่ทุกครั้งเวลา test".
**How to apply:** Last tool call of each change = start Play (after my own verification run, which also stops Play). Publishing / restarting live servers is a separate, outward-facing action — only with explicit permission. Related: [[design-phase-no-dev]].
