---
name: stats-plan-pending
description: "Planned 13-stat combat system (STR/DEX/INT reqs + ATK, Phys/Magic %, crit, AS, CDR, DEF, crit res, HP) saved to the Sheet tab \"Stats (แผน)\", not built yet"
metadata:
  node_type: memory
  type: project
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-01T11:30:44.380Z
---

2026-12-01: the user proposed a 13-stat system and asked to park it in the Google Sheet (tab "Stats (แผน)") to build later. My suggestions are included there: DEF diminishing formula DEF/(DEF+K), caps (crit 75%, CDR 40%, AS +100%), damage formula.

Open points to settle when building it:
- It conflicts with the locked rule "affixes mostly flat, % only crit & attack speed" (see [[design-decisions]]). Update that rule then.
- Crit Resistance does nothing until monsters/bosses can crit (or PvP).
- No MP stat.

The user confirmed **magic weapons will definitely come** (not made yet), so keep Magic Damage %.

**How to apply:** when the user asks to build stats/items, read the sheet tab first, then resolve the open points above with them.

**Move Speed** (user, 2026-12-01): this will become a stat later, raised by armor. Noted in the Sheet "Stats (แผน)".
- The base is already wired: `Config.Player.WalkSpeed` × player attribute `MoveSpeedMult` (see `baseMoveSpeed` in SkillFXClient).
- Walking while doing a basic attack (any weapon) = -30% of your own speed (`Config.Player.AttackMoveSlow`).
