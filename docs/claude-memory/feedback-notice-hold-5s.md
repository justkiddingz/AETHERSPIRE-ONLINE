---
name: feedback-notice-hold-5s
description: "Every centre-screen notice/warning stays at least 5 s (user 2026-12-11: they vanished before they could be read)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 11451d6a-6d21-49ef-81a0-d97510dc9b1b
  modified: 2026-12-11T04:29:34.118Z
---

Every centre-screen notice (server Notify, boss Say warnings, client "Out of range" etc.) stays on screen 5 s before fading.

**Why:** user 2026-12-11: warnings disappeared too fast to read (were 2.5 s / 1.6 s).

**How to apply:** all go through `HUDClient` `showNotice` (NOTIFY_HOLD = 5, NOTIFY_MAX = 5, same text only restarts its timer). Any new on-screen message system must use it or hold >= 5 s too; never add a shorter one.
