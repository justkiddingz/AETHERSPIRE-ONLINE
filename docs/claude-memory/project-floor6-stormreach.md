---
name: project-floor6-stormreach
description: "Floor 6 Stormreach Ruins - user picked tone A+C mix (violet ruined citadel + copper storm engine); kit + camp in Blender 2026-12-07, not in game"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T13:22:11.760Z
---

2026-12-07: user chose "A mixed with C" for Floor 6 (Lv 76-90): navy-violet ruined gothic citadel + ancient lightning engine (copper / teal, cyan arcs). Sources: `Assets/Blender/scripts/storm_concepts.py` (scene M = approved mix), `storm_kit.py` (prop kit + storm-watcher camp), renders in `Assets/Blender/Floor6Storm/`. IN GAME 2026-12-07 (v930).

**Why / how to apply:** same order as floors 4-5: kit + camp -> user feedback -> whole-floor layout in Blender -> import with camp + monster spawn points -> boss arena. Conduit pipes must be short pieces that never wall off the road. Boss must be a fantasy being (old plan "Tempest Roc" is a bird - redesign), see [[feedback-bosses-fantasy-not-animals]].

User 2026-12-07: no mushrooms and no crystal clusters on Floor 6 - replaced by rune stones, a fallen great bell, a broken star globe, rain reeds.

In game: `tools/studio/Floor6Build.lua` (WorldGen.Floor6Build; layout `storm_floor.py` -> `storm_export.py`), base y = 3, warp (83, 5.5, 6693). Night lights first came out blown-out cyan - keep them at about half strength. Left: boss arena, monsters, boss design.

2026-12-07 later: **boss arena in game (v931)**, `tools/studio/Floor6BossBuild.lua`, asset 73009853124979, see [[project-boss6-picks]]. Left: boss model, monsters, monster-table rows still say Tempest Roc.
