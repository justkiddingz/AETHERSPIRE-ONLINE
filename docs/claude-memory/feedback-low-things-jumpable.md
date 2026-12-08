---
name: feedback-low-things-jumpable
description: "User 2026-12-07: anything not taller than the character can be jumped onto, on every floor; walk-through props stay walk-through"
metadata:
  type: feedback
---

Anything solid that is not taller than the character (5.5 studs) must be jumpable / standable normally, on every floor. Props you can already walk through are not part of this rule: leave them walk-through.

**Why:** low planters had 14-stud invisible walls and the user could not hop on them.

**How to apply:** give a low solid prop a collider at its real height, never a tall wall; things taller than the character still follow [[feedback-anticlimb-check-every-prop]]. Tool for existing floors: `tools/studio/LowStandable.lua` (Run(floor, false) = report, true = apply, Restore).
