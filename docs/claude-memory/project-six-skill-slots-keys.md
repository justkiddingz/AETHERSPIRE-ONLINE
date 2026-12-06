---
name: project-six-skill-slots-keys
description: "Hotbar is 6 slots (3 Damage, 2 Buff, 1 Defense); defense on Q, dash/roll on Left Ctrl (user 2026-12-05)"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T06:07:39.330Z
---

Skill bar = 6 slots: keys 1-3 Damage, 4-5 Buff, **Q = Defense** (setting `Skill6`). **Dash/roll moved Q -> Left Ctrl** (setting `Dash`). Buffs get TWO equipped skills now.

**Why:** user decision 2026-12-05 (more buff room, defense on an easy key). Saves from before are migrated in `PlayerSettings.Sanitize` (old Skill5 key -> Skill6, Dash Q -> LeftControl) and `LoadoutService.Apply` (5-entry loadout -> slot 5 empty, defense to slot 6).

**How to apply:** per-weapon skill sets still describe 3 buff skills / 2 defense; the player now equips 3/2/1. Board + `docs/SKILL_REFERENCE.md` + `tables.json` still say 5 slots (not updated yet). Dev "all skills" slots start at 7 (keys 6 7 8 9 0 -). See [[design-class-skill-structure]].
