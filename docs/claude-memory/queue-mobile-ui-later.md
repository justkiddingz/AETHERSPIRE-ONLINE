---
name: queue-mobile-ui-later
description: Mobile/small-screen UI is postponed until the whole game is done; only the blacksmith window has a compact (tab) mode so far
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T06:58:29.267Z
---

User 2026-12-09: "มือถือค่อยมาออกแบบทีหลังตอนทุกอย่างเสร็จแล้ว" - design for phones LAST, after everything else is finished. Do not start mobile layouts for other windows unasked.

Already done (v1089): `BlacksmithClient` has `layout()`; when the 1290x740 window would scale below 0.8 it switches to a compact mode (window fills screen, tabs MENU / ORBS / BENCH / ITEMS, picking an item jumps to BENCH). Tested in Device Simulator on iPhone 17 Pro; the PC layout is unchanged.

**How to apply:** when the user starts the mobile pass, reuse the same method for every other window (bag, storage, passive, wardrobe, shops...): tabs instead of shrinking, text >= 12-13, buttons >= 44 px, tap instead of hover. Note: the DEV button covers the bench item slot on phones (dev only).
Related: [[feedback-ui-text-uniform-columns]]
