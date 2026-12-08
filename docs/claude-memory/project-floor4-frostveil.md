---
name: floor4-frostveil
description: "Floor 4 Frostveil Peaks (Lv 46-60) IN GAME 2026-12-07 (place v902); monsters not built yet; layout rules the user set (mountains outside the usable floor, bridge ends at map edge)"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T11:25:46.050Z
---

Floor 4 = **Frostveil Peaks** (snow, Lv 46-60, Place B). **In game 2026-12-07**: `ServerStorage.WorldGen.Floor4Build`
(= `tools/studio/Floor4Build.lua`) + `FrostKit` / `FrostLayout`; sources `scripts/frost_floor.py` -> `frost_export.py`.
28 planned packs / 84 spawn markers (tag PlannedSpawn); monsters themselves are not built.

User rules from this build:
- Usable floor size = the standard one; the big pointed mountains stand **outside** it (never shrink them onto the floor),
  and the sky bridge **ends exactly at the map edge** (the walk in gets longer). So Floor4 moved +76 and everything north +152.
- Camp uses the existing waystone / quest board / palisade, not new designs.
- The user loves the brick (Material Pavement) path look -> now used for the whole capital floor, see [[capital-city-plan]].
- Coplanar faces flicker in game (mountain snow tongues did): never lay one face on another in a kit mesh.

Added same day (v904): 40 night fireflies (`WorldGen.Floor4Night`) and light snowfall (`SnowfallClient`; any floor
folder with `SnowMin` / `SnowMax` attributes gets snow). Rope bridge lined up with the ruin gate.

Boss 4 arena "Moon Summit Altar" (concept 3) IN GAME 2026-12-07 (`Map.Floor4Boss`, ring r60 floor pattern); Rimefang not
built. Board plan = Yetling+Frostquill / Rime Elk+Rime Wraith / Shardback Tortoise+Glacier Brute (melee+ranged); which 6
species were kept (floors 4-7) was Claude's pick; user confirmed 2026-12-07 that floors 4-7 are 6 species / 3 ranges.

See [[monster-packs-floor4plus]], [[feedback-floor-scenery-standard]], [[bridges-end-at-map-edge]].

2026-12-07 evening (v916): FrozenKing statue replaced by **"Throne of Ice"** (user picked version 3 of
`scripts/frost_statues.py`; asset 80022815417223, scale 1.25, export `frost_statue_export.py`). Anti-climb collider =
one straight cylinder (r 3.9 m) round plinth + foot crystals; jump test from 8 sides OK. Backup
`ServerStorage.FrozenKing_before_v2_2026-12-07`.
