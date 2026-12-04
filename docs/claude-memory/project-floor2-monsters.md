---
name: project-floor2-monsters
description: "Floor 2 (Mistfen Marsh) monster models - 8 built in Blender with JOINT CHAINS, idle only, awaiting user review"
metadata:
  node_type: memory
  type: project
  originSessionId: d98326b6-7b84-40b6-984f-a744f39634a2
  modified: 2026-12-04T05:35:59.931Z
---

2026-12-04 user: "ปั้น model monster ของ floor2 ... เพิ่มข้อต่อ ให้มันขยับแล้วดูสมูดขึ้น ... ปั้นแค่ท่า idle ก่อน แล้วเรียงให้ดูใน blender ทุกตัว"
(bow skills paused at A2 Barbed Volley - proposal given, not started).

Built (roster = board monster table, tools/design/monster_table_excalidraw.py FLOORS[2]), each its own scene + 3 variants:
Bogtoad (Moss/Peat/Mire), MireLeech (Bog/Blood/Oil), Mistwisp (Pale/Teal/Twilight), SwampLurker (Fen/Mud/Gloom),
Bloatcap (Toxic/Sulfur/Ash), MarshStalker (Slate/Reed/Night), BogGolem (Bogstone/Clay/Silt), VoltgillEel (Storm/Abyss/Amber).
Scripts Assets/Blender/scripts/f2_*.py on facet_lib.py + NEW facet_joints.py (chain() multi-segment limbs/tails/necks with
sleeves, PARENTS + assemble_j, wave(), idle_loop()). Lineup scene "Floor2_Lineup" = collection instances + labels + camera.
User 2026-12-04: "เก็บไว้ก่อน ... ฉันชอบ" - liked, PARKED; back to bow skills. Boss Bogmaw not built yet. Walk/Attack/Death + Roblox import not done.

**Gotcha:** variant names must be unique across ALL monster scenes in the .blend (objects are named <Variant>_<Part>;
a clash makes .001 names and breaks export_monster's "<FIRST>_Root" lookup).
**Open question for import:** deeper parent chains - check export_monster/MonsterVisualClient bake nested motion groups correctly.
