---
name: project-live-vs-studio-split
description: Dev tools/test settings exist only in Roblox Studio; real Roblox (early testers) gets release Config and a minimal starter kit (2026-12-06)
metadata:
  node_type: memory
  type: project
  originSessionId: a70e1c60-0265-4d0b-b57f-9a781939d6f4
  modified: 2026-12-06T15:19:07.590Z
---

User 2026-12-06 (friends added as early testers on a PRIVATE universe): everything for developers (DEV menu, hitboxes, test settings) must exist ONLY in Studio Play; real Roblox runs release values.

Implemented: `DevAuth.ALLOW_LIVE = false` (+ DevArena destroyed on live servers); end of `Shared.Config` switches Debug (hitboxes off, no cooldown cheat, ShowPosition off, **AntiTeleport ON**) and `Skins.UnlockAllForTesting=false` when `not RunService:IsStudio()`; `Shared.Items`: live StarterBag = 7 Lv1 weapons + 10 HP + 10 MP potions, StarterGold 0, no TestBoots, no 200-slot test bag (Studio keeps the big dev kit).

**Why:** friends tested an old (2-day-old) map: `save_place` only saves a version; the live game updates only when the user presses File > Publish to Roblox in Studio (cannot be done via MCP / Open Cloud from a live Studio).
**How to apply:** any new dev/test aid must be Studio-only (check `RunService:IsStudio()`); remind the user to Publish after changes they want testers to see. Still open: AntiTeleport has not been exercised since skills were added (risk of rubber-banding), `Config.SkillUnlockAll=true` still on live.
