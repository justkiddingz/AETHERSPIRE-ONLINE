---
name: project-save-system-spear-wipe-fix
description: "Root cause of vanishing spears (2026-12-05): old MIGRATION in InventoryService.Apply deleted every Spear item on each load; fixed + save-soon-after-change; user rule: data must save however the player disconnects"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T13:29:13.377Z
---

User 2026-12-05: spears given by the DEV menu vanished; "ไม่ว่าจะถูกตัดการเชื่อมต่อโดยวิธีใดๆก็ตามข้อมูลต้อง save อย่างถูกต้อง".

**Root cause (not the save system):** `InventoryService.Apply` still had the 2026-12-02 MIGRATION that removed every item whose def Weapon was "Sword" or "Spear" from bag, vault and weapon slot on EVERY character load. Spear became the 7th weapon on 2026-12-04, so all 21 spear items were wiped each login. Fixed: only "Sword" (legacy, 0 defs) is migrated now.

**Save hardening added:** `InventoryService.OnChanged` (called from publish) -> `DataService` saveSoon: 4 s debounced write after any bag/gold/equipment change, failed write retried after 10 s; live autosave min(Config 90, 45) s; Studio autosave 15 s. Existing: PlayerRemoving save, BindToClose waits for in-flight writes, session lock, save never overwrites if another server owns the account, failed load kicks.

**Verified in Studio (place v671):** give 3 spears -> in DataStore within 7 s; Stop Play + replay -> still there; give + Kick after 0.7 s -> saved. NOT testable here: real server crash / power loss (loses at most ~4 s of inventory changes, other state until next autosave).

**How to apply:** when adding a new weapon type or item category, grep Apply/migration code for old filters. Test persistence with Remotes.DevGive + Account:InvokeServer("Play","1") (character-select click is flaky). Related: [[feedback-skill-completeness-checklist]].
