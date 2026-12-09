---
name: project-stats-pass-2026-12-09
description: "Stats decisions 2026-12-09 - char crit 0, CDR cap 100% = half cooldown, monsters always hit (Evasion/Accuracy = PvP only), monster crit by floor, Ward refill shield, HP/MP regen gear live"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T02:54:52.876Z
---

User decisions 2026-12-09 (in game, place v1063):
- Character base crit 0% (`Config.Combat.CritChance`); crit comes from weapon base + gear + passive + buffs.
- CDR: cooldown = base / (1 + CDR), cap 100% = half the cooldown, never 0 (`Config.Caps.CDR = 1`). 50% CDR = /1.5 (user first expected linear; open whether to switch to base x (1 - CDR/2)).
- Walk speed 10 is official.
- **Monsters always hit**: no Evasion / Accuracy roll vs monsters. Evasion, Accuracy, Ward break = PvP stats (dimmed in panel). Skill dodges (Mirage Step, Evasive Roll, roll i-frames) still work.
- Monster crit by floor (`Config.MonsterCrit`): 8% + 3%/floor (F1 11% -> F7 29%), bosses +5%, x1.5, minus player Crit resistance (live). User wanted it high because players stack Crit res; Crit res has NO cap (gear max ~25-28%).
- Aether Ward (INT armour) = shield of Ward points after the skill shield, refills 5%/s after 5 s out of combat; lavender bar under the overhead HP bar for everyone.
- HP regen + MP regen gear stats live (added to base 1/s). Regen never shows an effect; effects only for potions, campfires, towns.

**Why:** user wants stats to mean something; PvP focus later for evasion/accuracy.
**How to apply:** keep these rules when balancing; next topic = damage-number rescale (user wants 100k+ DPS at Lv80+ with full gear), see [[progress]].
