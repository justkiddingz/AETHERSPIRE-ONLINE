---
name: floor2-monster-rework
description: "Floor 2: all 8 new monsters IN GAME 2026-12-09 (v1043) with effects, sounds, icons, materials - waiting for the user's test"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T15:44:48.512Z
---

IN GAME 2026-12-09 (user: "ออกแบบ เสียงให้ครบถ้วนแล้วเอาเข้าเกมได้เลย", Floor 1 effects = standard). Place v1043, not published.
Bogtoad, Mire Leech, Mistwisp, Swamp Lurker, Bloatcap, Marsh Stalker, Bog Golem, Voltgill Eel (4 zones Lv16-30).
- Code: `Shared.F2Monsters` (poses + effects), `MonsterService` kinds "Line" (pull) / "Circle"+Windup / `Heal`, `MonsterVisualClient`, `SoundClient` "Heavy".
- Blender: `f2_rework_concepts.py` / `f2_rework_anim.py` (panel "F2 Monsters") / `f2_rework_export.py`.
- Damage numbers were Claude's picks (not on the board before). Skill build tests passed by attributes; effects/sounds not yet judged by the user.
- DEV "Unlimited HP" on = damage not "landed", so tongue pull and leech heal never happen for that account.
- Backup: `ServerStorage.Backup_BeforeF2Monsters_2026-12-09`. Boss 2 (Bogmaw) not built (bosses skipped for now).

Same pipeline as [[floor1-monster-rework]].
