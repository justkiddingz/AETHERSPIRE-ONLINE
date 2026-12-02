---
name: project-speed-stats-plan
description: "2026-12-03 decisions: three speed stats - Attack Speed (basic attacks, cap 200%), Combat Speed (physical skill speed, cap 50%), Cast Speed (magic skills, cap 100% = instant)"
metadata:
  node_type: memory
  type: project
  originSessionId: 4dea40ae-db42-4786-b65f-714cd70d61cc
  modified: 2026-12-02T18:36:38.583Z
---

Three separate stats (user 2026-12-03):
- **Attack Speed** = basic-attack speed (already in game). Cap +200% (`Config.Combat.AttackSpeedCap = 2.0`, applied in `CombatService.AttackSpeed` gear+passive part, and `Items.Compute`). User loved how +200% looks with stacked VFX. Timed buffs (Rapid Fire) stack on top.
- **Combat Speed** = physical skills come out faster. Cap +50%. NOT built yet.
- **Cast Speed** = magic (staff / grimoire / magic skills) cast faster. Cap 100% = press and it fires instantly. NOT built yet. Combat Speed must not affect magic.
- Skill timing is spread over per-skill HitTimes/handlers in SkillService plus client FX in SkillFXClient, so building the two skill stats needs a per-skill pass (mark weapons/skills as physical/magic in Config).
- Test gloves `gloves_test_haste` 1-4 (+50/100/150/200% Attack Speed) are handed out through `Items.TestBoots`; remove before publishing.

**Why:** user wants distinct physical vs magic speed stats and gave the caps.
**How to apply:** when building them, route skill time through one multiplier per stat, keep strike-time sync ([[feedback-anim-vfx-standard]]).
