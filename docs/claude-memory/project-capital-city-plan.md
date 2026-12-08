---
name: capital-city-plan
description: "Place B capital city (Aurelion) - Blender concept + kit approved direction; rules for when it goes into Studio (real Roblox water, not in game until told)"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T10:25:04.858Z
---

2026-12-07: Place B town = capital "Aurelion" (white stone, blue roofs, gold, Aether Spire). Built only in Blender
(`Assets/Blender/scripts/capital_concept.py`, `capital_npc.py`, `city_trees.py`, `capital_kit.py`; `Assets/Blender/Capital/`).

User's rules / decisions:
- **Water (canals, moat, any water surface) = real Roblox water like the first town**, not coloured meshes/parts.
- **IN GAME 2026-12-07** (user "put it in"): `Map.Town`, see `docs/MULTIPLACE_PLAN.md`; builder `tools/studio/CapitalBuild.lua`.
  See-through uses real shapes (attribute `FadeBoxes`), user complained bounding boxes fade too early.
- **Mounts rideable everywhere**, towns included (user 2026-12-07: the city is big; replaces the old no-riding-in-town rule).
- Piece-by-piece kit (not one big model), surfaces checked, performance kept.
- City trees only green / light green / pink / yellow in equal shares (no purple); nothing planted outside the wall.
- Warp pedestal on the main road near the city centre; first town's Shrine in the top-right garden.
- NPC buildings: smith, shop, vault, clothing boutique (future Robux cosmetics shop), house-sized World Market.
- Cloud props removed from the city but kept for later (`sky_cloud_kit.py`).
- 2026-12-07 later: capital is a **safe town** (`Config.SafeTown.Capital`); city music = **C "Aether Spire"** (user pick,
  `tools/audio/bgm_capital.py`). **No NPCs yet** - user: will sculpt them all together later. Mobile test not now.
- Zone name UI (user, latest): small zone name at the **top centre above the compass** (compass moved below it), same font /
  colour / dark outline as the big banner; entering a zone shows the name big upper-middle with a **slow fade in and out**.
  When the user says "outline" they mean the letters, not a box.
- Canals now start OUTSIDE the ring streets (user: the plaza walk looked cut; ground mesh v2 = asset 126176535432799).
- 5 capital shopkeepers in Blender (`capital_people.py` + `capital_people_props.py` + `capital_people_idles.py`, scene
  CapitalPeople). User **approved the hand props** (2026-12-07); **IN GAME 2026-12-07** (`Map.Town.NPCs`,
  builder `tools/studio/CapitalNPCs.lua`, idles `Shared.NpcIdlesCapital`, asset 96937477110475): each in front of their shop,
  the smith on the smithy floor. Vault keeper opens the real Storage; the other four menus are still empty.
- Shop doors must NOT glow (user 2026-12-07, "only shops with doors"): Shop, Boutique, Vault door glow off; the market
  counter lamp (no door) keeps its glow.
- NPC shops get night-only lights (user 2026-12-07: stand out at night, not too bright): `WorldGen.CapitalShopLights`,
  `Map.Town.ShopLights`, brightness 0.45-0.8 per shop (1.15 blew out the white market wall).
- North-east garden arena = damage-test ring (user 2026-12-07): 4 straw dummies facing the centre, radius 22,
  `WorldGen.CapitalTrainingRing` / `Map.Town.TrainingRing` (also adds the arena's missing floor collider).
- Ground look (user 2026-12-07, in game v902): **brick paving over the whole city floor** (no Blender square tiles), warm
  brick streets with clear pale border lines, rounded junctions, borders **curve into the plaza circle** (never cross it),
  nothing stands on a line; lawns stepped round houses; lawn trees have **no stone bed** + a few small bushes; street lamps
  only beside streets and few (20). Modules `WorldGen.CapitalPaving` / `CapitalTrees` (= `tools/studio/*.lua`).
- Headgear rule (user saw hair coming through hats): cut hair above the hat rim (`hair(..., hat=)`), hats rounded and wide
  enough for hair (about 0.83 half width vs head 0.6); check heads close-up from several angles before showing.
