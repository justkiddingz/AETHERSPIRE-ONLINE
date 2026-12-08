---
name: floor5-cinder-depths
description: Floor 5 Cinder Depths - IN GAME 2026-12-07 (v921); layout, lava stream + damage, what is left
metadata:
  type: project
---
Floor 5 "Cinder Depths" is in the game (2026-12-07). A+B concept mix; forge-theme camp (middle of the map, right-hand side); one winding lava stream lower right -> upper left with one bridge on the road; small pools / falls; 7 small volcanoes ON the floor (user wanted the giant volcano beside the map shrunk and placed inside - "shrink the lava" meant that mountain); lava glows = Neon skin over the Terrain lava; ForgeGate zone in the north; 28 monster packs = 84 PlannedSpawn markers (61-65 / 66-70 / 71-75), no monsters yet. Terrain CrackedLava burns 5% max HP per second (`Config.Lava`, `ServerScriptService.Modules.LavaService`). Map is 76 studs longer at each end, everything north moved +152 (Map attr F5Shift); backup `ServerStorage.Floor5_before_cinder`.

Sources: `Assets/Blender/scripts/cinder_kit.py` / `cinder_floor.py` / `cinder_export.py`, `tools/studio/Floor5Build.lua`, `LavaService.lua`.

**How to apply:** change the layout in cinder_floor.py -> export -> upload kit + layout -> `require(WorldGen.Floor5Build:Clone()).Build()` (never Shift again). Rules: [[roads-clear-and-hazard-streams]], [[anticlimb-check-every-prop]]. Left: user feedback, boss arena, monsters.
