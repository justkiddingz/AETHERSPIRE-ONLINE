---
name: project-storage-npc
description: "Storage (vault) NPC + deposit system requested 2026-12-03: NPC model awaiting user approval, placement, security rules"
metadata:
  node_type: memory
  type: project
  originSessionId: 1484b332-69dd-44d4-910c-23ad7ed1ea9c
  modified: 2026-12-03T12:39:57.236Z
---

User 2026-12-03 asked for a storage/vault system: a new NPC (Vault Keeper "Bastian Lockwood", `Assets/Blender/scripts/town_npc_vault.py`, previews `docs/asset_art/vault_keeper_*.png`) and a UI with two grids (bag | storage) opened by talking to him. Storage starts at 40 slots (same as the bag). Must be bug-free and **impossible to dupe or hack** (server-authoritative).

**Rules from the user:**
- Show the sculpted NPC to the user BEFORE importing it into Roblox / building anything on it ("ปั้นเสร็จแล้วให้ฉันดูก่อน").
- Place the NPC where the user was standing + facing: position (30.62, ground y ~1.8, 10.58), facing direction (-0.976, 0, -0.218) (yaw ~77 deg, looking -X). Recorded 2026-12-03.

**Status 2026-12-03:** NPC approved + IN GAME as `Workspace.Map.Village.NPCs.NPC_Vault` (Bastian, role attr `Storage`, idle `NpcVault` added to `Shared.NpcIdles`, GLB asset 110554185613445, export script `town_npc_vault_export.py`). Storage system DONE 2026-12-03: server-authoritative in InventoryService (transfer, StorageDeposit/Withdraw/Move/Sort), UI StorageClient (two grids, type tabs, bag-style drag). Exploit tests passed.

**ACCOUNT-WIDE (user 2026-12-03): all characters of the account share ONE 40-slot vault.** Stored in the account record (`acc.Vault`: DataService load -> `InventoryService.LoadVault`, capture -> `ExportVault`), not in a character's Inventory; `Apply` points every character's `state.Storage` at the same table and renumbers uids; old per-character `Inventory.Storage` is migrated once. Rules: whole-number indices/amounts only (a NaN amount once corrupted a stack), distance + alive + out of combat (3 s) + 0.08 s cooldown, `Apply`'s "owned" checks for test gear / class weapons also look in the vault. Sign click -> walk -> open: [[feedback-npc-click-sign-standard]]. Test leftover: character slot 2 "VaultTest2" on the user's account (MaxSlots saved 2; `Config.Account.FreeSlots` back to 1).

**How to apply (original plan):** after approval: export GLB, upload, build Assets NPC like Doran/Lisette (RoundHead, hologram, E prompt, NpcInteractClient menu), then StorageService (server-side validation, one transfer at a time per player, atomic move, saved with DataService) + StorageClient UI. Related: [[feedback-npc-standard]] (docs/claude-memory), [[project-dev-item-panel]].
- VAULT GOLD (user 2026-12-09, in game v1127): the vault holds one account-wide Gold pile (acc.Vault.Gold) so alt characters can use it. InventoryService handler "StorageGold" ("In"/"Out", amount or nil = all), same vault gate (alive, out of combat, near the Vault Keeper); saved in the same account UpdateAsync as the characters (no dupe). StorageClient: Gold bar under the two columns.
