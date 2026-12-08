---
name: village-tailor-npc
description: "Tailor shops (Pippa in the village, Vivienne in the capital) - NPC models + the look-change shop for Gold (2026-12-09)"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T13:31:13.404Z
---

2026-12-07: built **Pippa (Tailor)** in Blender: scene `DawnTailor`, `Assets/Blender/scripts/village_tailor.py`, previews
`Assets/Blender/VillageV2/Tailor/`. In game: `Map.Village.NPCs.NPC_Tailor` at the user's spot (-24.48, 4.68, -19.86, facing -138),
builder `tools/studio/VillageTailor.lua`, asset 95383818990996, idle `Shared.NpcIdleTailor`. Gotcha: an inserted asset can arrive
turned - use the anchor's full CFrame. Same pipeline as [[capital-city-plan]] shopkeepers.

**Shop built 2026-12-09 (place v1024), waiting for the user's verdict:** NPC roles `Tailor` (Pippa) and `Boutique` (Vivienne) open
`TailorClient` = creation-screen choices (hair, face, eyes, skin, top, bottom + colours) with a 3D preview. Price `Config.Tailor.Price`
= **1 Gold per purchase, test value** (user will raise it). Server only: `DataService.TailorLook / TailorBuy` (price, Gold,
distance, clamped look). Backup `ServerStorage.Backup_BeforeTailor_2026-12-09`.

**User UI feedback:** show the money-bag icon (`Config.Loot.GoldIcon`) wherever Gold is shown; a purchase confirm button is gold,
not red (red = delete / reset only; `ConfirmDialog.Show` takes `{ Price=, OkColor= }`). See [[project-ui-ring-gauge-style]].
