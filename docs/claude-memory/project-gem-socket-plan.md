---
name: project-gem-socket-plan
description: "Gem + socket system decisions (user 2026-12-09, PLAN only, nothing built) - weapon/armor sockets only, % gems by tier, 30% drilling with 2 stones + Gold, Robux socket 100%, boss-stone socket 10%, removal destroys the gem"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T03:17:39.753Z
---

User decisions 2026-12-09 (discussion only, NOT built; numbers wait for the damage-rescale talk):
- **No sockets on necklace / ring.** Only TWO gem types, never mixed:
  - **Attack gem -> weapon only**: Phys / Magic dmg %, Crit rate, Crit damage, Attack speed, Armor pen.
  - **Defence gem -> armour only (helmet, armor, gloves, boots)**: HP %, DEF / Evasion / Ward %, Crit res, Status res, MP regen.
- Socket count (confirmed): Place A item = 1 normal + 1 extra = max 2; town-2 item = 2 normal + 1 extra = max 3. The extra socket comes from Robux OR the boss stone (one or the other, never both).
- Gems have tiers (by floor); effect grows with the tier. **No flat stats (no ATK flat)** - only small % stats.
- Combine 3 gems -> 1, the result is RANDOM.
- Normal sockets: 1 on items of Place A levels, 2 on town-2 (Place B) levels. Drilling: socket 1 and socket 2 each need their own drill stone + a "silver stone" + Gold (gold burn), **30% success**.
- **Robux socket**: +1 extra socket, 100% success, no stones, bound to that item. User chose to sell it as **light pay-to-win** (noticeable, not extreme, cheap price) - this overrides the old "no pay-to-win" line in design-decisions; Claude already warned about PvP.
- Extra socket can also come from a rare boss stone: very low drop rate, ~10% success, more Gold.
- ~~Gems can be removed for Gold only; the removed gem is destroyed.~~ **REVISED 2026-12-10: removal does NOT destroy the gem; it costs MORE Gold instead.** Reason (user): fear of item inflation, so gems must drop hard (rare), and Gold is the sink.
- Gold prices / monster gold drops: decide later, after all systems are discussed.

**Why:** more things for players to do + gold sink + light monetization.
**How to apply:** keep drill stones, combine and gems OUT of any Robux path (else paid-random-items rules apply, see [[feedback-robux-sales-rules]]); gem % must fit the per-floor stat budget ([[project-stats-pass-2026-12-09]]).

## Decisions 2026-12-10 (still PLAN only, nothing built)
- **Gem source = "Shiny" monsters**: a normal monster of each floor that randomly spawns with a sparkle / glitter effect on its body. Spawn chance ~5% of that floor's monsters, **max 3 alive per floor** (while 3 live, no more shiny spawn until one dies). Shiny drops MORE loot than normal ones.
- Shiny has a ~5% chance to drop a **mystery box** that rolls a gem of THAT floor's tier. The box also holds other stuff (monster materials, Gold, other enhance stones) so the gem is only one possible result = harder to get.
- Gems **NOT bound** (user wants a player market + trade system later). Drops must be slow / gradual (not easy). Removal = costs more Gold, gem survives.
- **Gems are Tier 1-7, one tier per floor**, each with its own name + effect, e.g. "Gem T1 (floor 1) xxx - attack speed +5%" (placeholder numbers; balance LAST, temp values first).
**How to apply:** build later in this order: data + socket UI with temp numbers -> shiny spawn + box -> balance. Trade makes inflation control (low drop, Gold sinks, 3->1 combine) more important; see [[feedback-robux-sales-rules]].

## BUILT 2026-12-10 (place v1191): gem ITEMS only
- 12 types x 7 tiers = 84 items `gem_<type>_t<n>` (Kind Material, rarity T1 Common, T2 Uncommon, T3-4 Magic, T5-6 Epic, T7 Legendary) generated at the end of `Shared.Items` (`Items.GemIds`, `def.Gem = {Type,Tier,Group,Stat,Value}`), placeholder % values. Types: Attack = Might (damage, merged phys+magic), Precision, Ruin, Swift, Pierce; Defence = Vitality, Bulwark, Mirage, Aegis, Resolve, Purity, Wellspring.
- Icons: Blender `Assets/Blender/scripts/gems_set.py` (+ `gems_icons.py` crop, `gems_sheets.py` sheets), ids in `Assets/Icons/Items/Gems/asset_ids.json`. Floor drop = billboard models `ReplicatedStorage.Assets.Loot.gem_*` (clone of the craft-orb style, glow tinted per type). DEV MENU "@drop:<id>" drops them; tested OK.
- NOT built yet: sockets / drilling / combine 3->1 / shiny monsters / mystery box / market. Run `PreloadListBuilder` after adding ids if the loading screen should preload the gem icons.

## BUILT 2026-12-10: SOCKET SYSTEM (blacksmith "Socket / Gems" page) - tested in Play, waiting for the user
- Mockups: `docs/asset_art/socket_mockup/`. Config `Config.Socket` (ALL TEST VALUES: drill 30% / 100 Gold, boss 10% / 300, Put 50, Take 200, Combine 80, Robux 49 placeholder). Rules module `Shared.Sockets`; server handlers in `InventoryService` (SocketDrill / SocketRobux / SocketPut / SocketTake / SocketCombine, distance check to blacksmith, stones + Gold consumed server-side).
- Data: socket state lives in item field `k` = `{n = drilled normal, x = extra open, s = {["1"]=gemId, ["2"]=.., X=..}}` (`g` is already the golden-affix key). Every place that copies an item must carry `k` (InventoryService Export x3, keepCraftMarks via `Sockets.Clean`, LootService drop inst).
- Only Gen gear. Weapon takes Attack gems, helmet / armor / gloves / boots take Defence gems. Normal sockets = 1 (floor <=3) / 2 (floor >=4) by item level.
- Stones: `socket_drill_stone`, `socket_silver_stone`, `socket_boss_stone` (PLACEHOLDER icons, no drop source yet). Drill 30% uses Drill + Silver stone + Gold (failed try consumes them, item never breaks). Boss stone 10% / Robux 100% open the extra socket (Robux = DEV only, no real purchase wired).
- Gem stats apply via `Items.GemMap` -> GearStats; HP/DEF gems are multipliers (`Gem_HPMult`, `Gem_DEFMult`); Mirage / Aegis / Wellspring = % of the gear total of Evasion / Ward / MP regen. Item tooltip has a SOCKETS section.
- Combine: 3 gems same tier + group -> random type of same tier + group. Take-out keeps the gem, costs Gold.
- Tested OK: drill, boss/extra, put, take, combine, bad-input rejections, tooltip, gem stats, no console errors. NOT yet checked: save/load round trip across sessions.
- Open: stone + gem sources (shiny monsters + mystery box), real stone icons, Robux product, balance, deleting a socketed item loses its gems (maybe warn), run `PreloadListBuilder`.

## Socket icons (2026-12-10, DRAFT in Blender, NOT in game yet - waiting for the user's OK)
- `Assets/Blender/scripts/socket_icons.py` (+ `socket_icons_crop.py`) -> `Assets/Icons/Items/Socket/game/*.png` (128 px), sheet `docs/asset_art/socket_icons_compare.png`. 3 stone items (stone_drill, stone_silver, stone_boss) + 6 sub-menu icons (ic_drill, ic_boss, ic_robux, ic_put, ic_take, ic_combine). After OK: upload, put ids in `Items.Defs.socket_*_stone.Icon` + BlacksmithClient MODES icons, floor drop models for the stones (like gem_* billboards), run PreloadListBuilder.
- Still missing in the socket system: stone/gem drop sources, socket sounds (drill / put / take / combine / fail), real Robux product, stone floor-drop models, warning before deleting a socketed item, save/load round-trip test.

## CORRECTION 2026-12-10 (user): there is NO Silver Stone
"silver" in the old plan meant MONEY (Gold). Drilling a normal socket = **Drill Stone + Gold only**; every normal hole uses the same Drill Stone. The extra hole = Boss Socket Stone or Robux. `socket_silver_stone` is removed from Items / InventoryService / BlacksmithClient (old bags lose it silently). Stone / gem DROP SOURCES are deferred: build them all at once later, DEV-spawn for tests until then. Icon set is now 2 stones (drill, boss) + 6 menu icons.

## Socket icons IN GAME + 50% (2026-12-10, place v1201)
- User approved the icon set: 8 Image assets uploaded (ids in `Assets/Icons/Items/Socket/asset_ids.json`), put into `Items.Defs.socket_drill_stone` / `socket_boss_stone` and the BlacksmithClient MODES list; PreloadListBuilder re-run.
- User order: **drill chance 50% (normal) and 50% (extra with Boss Stone)** (`Config.Socket.DrillChance` / `BossChance`, still test values; Robux stays 100%).

## 2026-12-10 later: stone 3D drop models + drop rule (place v1203)
- Floor-drop 3D models for both stones (user: they drop from bosses): Blender `socket_stones_export.py` -> GLB Model assets (drill 72961446335788, boss 74696026910044) -> `ReplicatedStorage.Assets.Loot.socket_drill_stone / socket_boss_stone` (Base + 5 coloured MeshParts, same layout as the mat_* loot models). Boss Socket Stone picture = same rock+drill as the Drill Stone in purple/gold (icon id 116306002290316); Put / Take / Combine icons redone (one cyan gem, same height for Put and Take).
- User rule: **everything you drop from the bag is private**: only you see it / pick it up, it vanishes after 60 s (`Config.Loot.DespawnTime`). Implemented: bag "Delete" is now **Drop** (UI words + `handlers.Delete` / `DeleteMany` call `DropHook`, no hard delete), LootService marks `PlayerDropped`, LootClient destroys other players' copies locally. Character deletion in the character menu keeps the word Delete.

## 2026-12-10 later 2: ONE drill button (place v1207)
- Blacksmith Socket / Gems menu: Drill + Extra drill + Robux merged into ONE button "Drill a socket" (user's choice). Window drills the next normal socket (Drill Stone + Gold); when all normal ones are open it drills the EXTRA socket, with a 2-way switch "Extra Drill Stone | Robux" (state `sockExtraBy` in BlacksmithClient). Boss Socket Stone was renamed **Extra Drill Stone** (item name only; ids socket_boss_stone / mode "Boss" unchanged).
- Sockets row always shows 3 diamonds: sockets the item can't have (Floor 1-3 items have no Socket 2) are drawn as crossed chains + padlock, caption "Floor 4+ items" (state "chained", display only, `diamond()` in BlacksmithClient).
- Backups of all old ServerStorage backups were saved to `backup file/Archive_Backups_2026-12-10.rbxm` and deleted from the place (254k -> 128k instances). Script backup: ServerStorage.ScriptBackups_2026-12-10.

## 2026-12-10 later 3: shared chain-lock pictures + simple drilling (place v1212)
- Rules (user): Floor 1-3 items = 1 normal hole + 1 Extra; Floor 4-7 = 2 normal + 1 Extra. Normal holes by stone in order (auto: just press DRILL on the chosen item). Extra = Extra Drill Stone (after the normals) OR Robux, and **Robux opens the Extra any time, no other hole needed** (server already allowed it; the old UI hid it). Menu: ONE "Drill a socket" button; ROBUX button sits beside the bottom DRILL button whenever the Extra is closed.
- Shared "locked" pictures (Blender `chain_lock_icons.py` + `chain_lock_crop.py`, files `Assets/Icons/Items/Lock/`): lock_chain 75490003490307 (crossed chains + gold padlock), lock_chain_robux 118847417097334 (chains + gold Robux hexagon). Used by: SkinClient `chainLock` (wardrobe skins + weapon skins), BlacksmithClient socket diamonds (chained = item can't have it, locked = Extra). Use them for any new locked slot. Inventory/Storage padlock badge (= item lock) and WarpMenu padlock were left as they are.
- BlacksmithClient is at the 200-local limit: new state goes into the `sockRB` table, not new locals.

## 2026-12-10 later 4: Socket page restyled like Affix / Enhance (place v1215)
- User: "look at the Enhance / Affix tabs as the example" -> Socket page copies their look (mockup docs/asset_art/blacksmith_window_mockup_v1.png): card right side shows the count you OWN ("1 owned" on Drill), chance bar + "NN% success" (same bar as the workbench), requirement rows with the stone / Gold picture, bottom = gold DRILL "[F] · 50%" + blue "100% SUCCESS" Robux button (only when the Extra is closed), red "Missing: ..." on a disabled DRILL.
- Not seen in game yet (Studio click injection failed): the chance bar and the blue Robux button on an item with undrilled sockets. Other differences the user may still see: Put / Take / Combine cards have no owned counts, no rarity badge on the item header.

## 2026-12-10 later 5: strict order + Robux-only Extra (place v1217)
- Holes go IN ORDER: Socket 1 = Drill Stone (rarity Magic) + Gold; Socket 2 (Floor 4-7 items) = **Greater Drill Stone** (was "Extra Drill Stone", id still `socket_boss_stone`, rarity Epic, config keys BossChance/BossGold); then the Extra hole = **Robux only** (100%, `SocketRobux`, server refuses it while a normal hole is still undrilled). No boss item is used any more. Server mode "Boss" is gone (only "Normal").
- UI: one DRILL button; at the Extra hole the DRILL button is hidden and the blue "100% SUCCESS" Robux button is the only one. Undrilled slot = dark grey plate, drilled-empty = bright blue "+", the slot the next drill opens has a blinking gold frame. Small captions / notes removed. Drop sources for the stones: not specified yet (user will do later).

## 2026-12-10 later 6: one item-info format + bigger tooltip font (place v1219)
- `Shared.ItemTooltip`: items without a stat block (gems, potions, EXP bottles, enhance stones, craft orbs, drill stones) now show an EFFECT section (stat rows with the thin lines) and a short HOW TO USE section (same coloured headers as BASE / PREFIX), built by `ItemTooltip.Info(id, def)` from the item fields - no more long Desc text. Weapons / gear keep their stat sections + one flavour line. Unknown items fall back to Desc.
- Tooltip text sizes +2 (name 23, rows 17, headers 17, lines 16), width 340 -> 400 (`ItemTooltip.WIDTH`, InventoryClient `TIP_W`, StorageClient tip). New item kinds with special info = add a branch in `ItemTooltip.Info`.

## 2026-12-10 later 7: socket dots on item icons (place v1221)
- Bag + vault item slots: round dots bottom-left (like the gold "+N" top-left), one per DRILLED socket (incl. opened Extra): hollow = empty, filled = the gem's type colour (`Sockets.TypeColor`, 12 types; approximate, not sampled from the icons). Code: `Sockets.PaintDots(holder, it, size)`, a `SocketDots` frame made in InventoryClient / StorageClient makeSlot. Blacksmith item chips do not show them yet. The "VS. WHAT YOU WEAR" block of the tooltip was removed (v1220).
- Dots tuned (v1224): size = slot-size x 0.72 (about 8 px in the bag), 4 px gap between dots, same 5 px gap to the left and bottom edge of the slot (`Sockets.PaintDots` sets the holder position itself).

## 2026-12-10 later 8: bigger menu text + STR/DEX/INT row (place v1228)
- `UiTextClient` standard is one step bigger: Small 15 / Body 17 / Header 19 / Title 22 (was 14/16/18/22); the "does not fit" shrink never goes below 14 (was 11) and UiTextKeep text under 14 is raised to 14 (steps back only if it no longer fits). Still small (box too narrow): the wardrobe slot captions (GLOVES / ARMOR) - needs bigger boxes, not a bigger font.
- Bag window STR / DEX / INT rows fill the whole panel width (name | value | amount box | + | MAX, right edge = panel edge - 12).

## 2026-12-10 later 9: text size band (place v1229) - REPLACES the 15/17/19 line above
- `UiTextClient` standard now: Small 17 / Body 18 / Header 20 / Title 22, text bigger than 22 stays as the script set it; shrink floor 16 (UiTextKeep text under 16 is raised to 16). Item tooltip: rows 19, headers 19, lines 18, name 22, width 430 (ItemTooltip.WIDTH, InventoryClient TIP_W, StorageClient tip).
- NOT yet seen in game: the Studio Play session hung after this publish (server up, client never joined); check the bag, tooltips, blacksmith, HUD for clipped / overlapping text first thing next session.
