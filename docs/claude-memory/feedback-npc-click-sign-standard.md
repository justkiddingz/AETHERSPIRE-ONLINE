---
name: feedback-npc-click-sign-standard
description: "Every NPC's name sign (hologram) must be clickable: click -> character walks to the NPC -> its window opens (vault, shop, ...)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 1484b332-69dd-44d4-910c-23ad7ed1ea9c
  modified: 2026-12-03T12:25:41.238Z
---

User 2026-12-03: clicking an NPC's name sign must behave the same for EVERY NPC: click the sign -> the character walks (pathfinding) to the NPC -> the NPC's window opens (Vault Keeper = storage window). Remember this as the standard.

**Why:** the Vault Keeper's sign did not react at first (its clickable copy was missing after load), unlike Doran/Lisette.

**How to apply:** new NPCs = model in `Workspace.Map.Village.NPCs`, tag `TownNPC`, `Root.NameHologram`, attrs NpcName/NpcRole. `NpcInteractClient` clones the sign into PlayerGui (`walkAndTalk` -> `openMenu`); roles with their own window go in `CUSTOM_ROLES` (RoleOpened/RoleClosed/CloseRequest events). A 2 s sweep re-adds any missing sign. Test with a real mouse click on the sign from ~18 studs away. Related: [[project-storage-npc]].
