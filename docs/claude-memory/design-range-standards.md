---
name: design-range-standards
description: "Locked range standards split by RANGED vs MELEE weapon type (ranged 30/30/15, melee 6/30/11), Q dash 10 - decided 2026-12-04"
metadata:
  node_type: memory
  type: project
  originSessionId: 6b342acd-bd0c-47be-a698-f5cd6362b219
  modified: 2026-12-04T16:15:41.974Z
---

Range standards (user 2026-12-04, shoulder camera). Reference value = `Config.Weapons.Bow.Range` = **30** studs; everything "30" is linked to it
in Config / `Shared.SwordMoves` (BOW_R, DEF_D = half) so changing it once moves all of them.

## RANGED weapons (Bow, Staff, Grimoire)
| What | Range |
|---|---|
| Basic attack | **30** |
| Attack skills (every damage skill) | **30** |
| Dodge-dash skills (Evasive Roll etc.) | **15** (half) |

## MELEE weapons (Axe/Greatsword, Sword&Shield, Daggers, Spear)
| What | Range |
|---|---|
| Basic attack | **6** (same for all 4) |
| Dash / leap-at-target skills (Dagger Shadow Stab, Nerve Strike, Hemorrhage...) | **30** |
| Skills that do NOT dash at the target (self-centred AoE: Dancing Blades, Venom Cyclone, Umbral Flash) | **11** (radius, = Umbral Flash) |
| Dodge-dash defense skills (Fade Step, Smoke Veil) | **15** (= ranged dodge, same distance) |

## Other
- **Q dash: ~10 studs** (Config.Dash Speed 46 x Duration 0.25, tuned by feel). It will become a ROLL in the future. Not linked to bow range.
- Lock-on (Caps Lock) reach = 30 (bow range), nearest target with line of sight; on kill the nearest in range is locked next.
- Bow Mirage Step (sidestep) stays 4 studs, separate.
- Status 2026-12-04: only Bow + Daggers have real skills; Staff/Grimoire/Axe/Sword&Shield/Spear have none yet -> follow this table when they are built.

Targeting rules that go with it: single-target skills have NO range check (locked > under crosshair > narrow cone > cast forward);
ground-placed AoE (Arrow Rain, Shockwave Arrow) are range-checked against the crosshair point and show "Out of range"; self-centred AoE are not checked.

**Why:** the user wants one consistent set of numbers per weapon type so they can look up / tune ranges by skill type.
**How to apply:** when adding a skill, pick its type from the table and link to `Config.Weapons.Bow.Range` instead of typing a number.
Related: [[design-class-skill-structure]], [[project-seven-weapons-classes]].
