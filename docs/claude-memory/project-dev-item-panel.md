---
name: project-dev-item-panel
description: "Temporary DEV button + left window listing every icon/item in the game (click = give to bag, drop test gold/sack bags); must be removed before publishing"
metadata:
  node_type: memory
  type: project
  originSessionId: 1484b332-69dd-44d4-910c-23ad7ed1ea9c
  modified: 2026-12-03T11:35:24.409Z
---

Since 2026-12-03 the game has a TEMPORARY dev tool: red "DEV" button at the left (below "Floor 0" label) opens a window with tabs Gear / Use / Material / Loot / Monster showing every icon in the game. Click an item = it goes into the bag (stackables +5, gear x1 rolled); Loot tab drops a real test gold pouch / item sack at your feet (shows the 3D drop models); Monster tab is view-only.

Where: Studio `StarterPlayer.StarterPlayerScripts.DevItemPanelClient` (Studio-only, returns outside Studio) + a "DevGive" RemoteEvent block inside `ServerScriptService.Modules.LootService` (Studio-only, next to TestHooks.GiveItems).

**Why:** the user asked so they can inspect all icons without me conjuring items by script each time.

**How to apply:** when new items/icons are added, they show up automatically (it reads `Items.Defs`, `Config.Loot` icons, `Config.MonsterIcons`). Do not hand-spawn items for the user any more; point them to the DEV button. Remove the script and the DevGive block before publishing (add to the pre-publish list with TestHooks.GiveItems, Debug flags, test gloves). See [[progress-log-on-command]].

2026-12-09: DEV MENU Loot page has **"Reset my items"** (red RESET, asks first): DevGive "@reset" -> `InventoryService.DevResetToStarter` = `Apply(player, nil)` (new-character starter kit; in Studio that is the Studio kit with gear + 1000 Gold; the account vault is kept). Remove with the rest of the DEV pieces before publishing.
