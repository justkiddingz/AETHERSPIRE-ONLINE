---
name: project-dev-item-panel
description: "DEV MENU (one DEV button, left side): Tools (arena, own cooldowns, own skins, position) + every item/icon; developers only, server-checked by DevAuth; toggles are PER PLAYER"
metadata:
  type: project
---

Since 2026-12-04 (user: "ปุ่มโซน dev ทำเป็น menu เฉพาะ dev ไปเลย ... เช็คสิทให้ถูกต้อง") all dev tools sit in ONE window:
`StarterPlayerScripts.DevMenuClient` - red DEV button left -> "DEV MENU" (WindowFrame, WindowGroup "Dev").
Tabs: **Tools** (Test arena go/back, Skill cooldowns, All skins unlocked, Position readout) + Gear / Use / Material / Loot / Monster
(click item = into bag via DevGive; Loot = drop test gold/sack). Old separate scripts parked in `ServerStorage.AssetPreview.OldDevScripts`.

**Auth:** `ServerScriptService.Modules.DevAuth` (server only). IsDev = Studio (ALLOW_LIVE=false -> live servers OFF) AND (UserId in
DEV_USER_IDS {3891890328} or place owner / group rank 255). Server sets attribute IsDev (client only uses it to SHOW the button);
every dev remote (DevGive in LootService, DevSkins in SkinService, DevCooldown in DevCooldownService) and the chat test commands
(/gold /item /lv in PlayerService) re-check DevAuth.IsDev(player) on the server.

**Per player (user 2026-12-04: toggles must affect only me):** attributes DevNoCooldown (read by SkillService cast cooldown) and
DevAllSkins (SkinService unlockAll(player)); defaults from Config.Debug.NoSkillCooldowns / Config.Skins.UnlockAllForTesting, given only
to devs. The old global Config zeroing of cooldowns was removed. Still GLOBAL test settings: Config.SkillUnlockAll, HP/MP 9999.

**How to apply:** new dev tools go in the Tools tab, server side always behind DevAuth.IsDev, effects per player. Don't hand-spawn items
for the user; point to the DEV menu. Before publishing: remove DevMenuClient, DevPosClient, DevCooldownService, DevGive/DevSkins blocks,
Workspace.DevArena (or keep ALLOW_LIVE=false). See [[progress]].
