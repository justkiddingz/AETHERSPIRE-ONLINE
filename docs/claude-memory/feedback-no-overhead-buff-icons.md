---
name: feedback-no-overhead-buff-icons
description: No buff icons above player heads; buffs only in the HUD buff bar; overhead skill FX must clear the HP nameplate
metadata:
  node_type: memory
  type: feedback
  originSessionId: d98326b6-7b84-40b6-984f-a744f39634a2
  modified: 2026-12-04T04:58:38.263Z
---

User 2026-12-04: buff icons above the player's head are clutter. Show buffs only in the HUD (top-left / bottom-left buff bar).
StatusIconClient player row is switched off (`if false then`); enemy debuff icons stay.
Overhead FX (e.g. the Hawk Eye emblem) must float ABOVE the HP nameplate (head + 2.6): the hawk sits at feet + 10.6.

**Why:** the icons and the emblem overlapped the HP bar and looked messy.
**How to apply:** never add new overhead badges for player buffs; put overhead buff crests high enough to clear the nameplate. See [[project-bow-skills-new-set]].
