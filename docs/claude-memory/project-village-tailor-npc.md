---
name: village-tailor-npc
description: "First town (Dawnhollow) tailor NPC Pippa - built in Blender 2026-12-07, waiting for the user's approval before going into the game"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T09:11:43.583Z
---

2026-12-07: the Dawnhollow Tailor building had no shopkeeper. Built **Pippa (Tailor)** in Blender: scene `DawnTailor`,
`Assets/Blender/scripts/village_tailor.py` (model, hand props, 6 s idle), previews `Assets/Blender/VillageV2/Tailor/`.
**IN GAME 2026-12-07** (user approved): `Map.Village.NPCs.NPC_Tailor` with 5 shop props, at the user's spot
(-24.48, 4.68, -19.86, facing -138). Builder `tools/studio/VillageTailor.lua` (WorldGen.VillageTailor), asset
95383818990996, idle `Shared.NpcIdleTailor`. Talk window is still empty. Gotcha: an inserted asset can arrive turned -
use the anchor's full CFrame. Same pipeline as [[capital-city-plan]] shopkeepers.
