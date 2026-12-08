---
name: project-floor7-sanctum
description: "Floor 7 Aether Sanctum picks (user 2026-12-07): layout like concept A1 (angel guardians), mood like A3; boss = golden-winged angel with spear and shield"
metadata:
  type: project
---

2026-12-07, concepts in `Assets/Blender/scripts/sanctum_concepts.py` (renders `Floor7Sanctum/`):
- **Map:** the user likes the **A1** layout (colossal angel guardians, golden throne doors) with the **A3** atmosphere (blue day sky, white and golden foliage, golden light).
- **Boss wish:** a female angel with **golden wings, holding a spear and a shield**. Design options to be shown and picked before anything is sculpted.

See [[feedback-bosses-fantasy-not-animals]].

Later on 2026-12-07: **angel boss is on hold** ("map theme first"). Prop kit + camp built in Blender (`sanctum_kit.py`, sheet `Floor7Sanctum/Kit_all.png`), waiting for the user's feedback; then whole-floor layout, export, place in game (nothing in Studio yet).

First kit felt too plain for the last floor (user 2026-12-07). Trying a grand version with floating things as a Floor-7-only exception: `sanctum_v2_concept.py` -> `Floor7Sanctum/Concept_H.png`, awaiting approval.

2026-12-07 user approved the grand look ("beautiful, use this"). Asked: boss arena designed together and visibly connected, **Floor 7 ground flat and orderly** (exception to the elevation standard), camp at the bottom-left, Blender only for now. Simulation built: `sanctum_floor.py` -> `Floor7Sanctum/Floor_all.png` (arena + lake bridge + halo and world tree behind). Awaiting approval before export / game.

2026-12-07 **IN GAME** (place v936): `tools/studio/Floor7Build.lua` (also `ServerStorage.WorldGen`), data from `sanctum_export.py`, kit asset 103021282196934, golden air = `SanctumAirClient`, warp point Floor7 (needs Cleared_6). Walk / walls / night tested. Left: monsters (spawn markers only), angel boss.
