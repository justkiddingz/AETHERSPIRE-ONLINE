---
name: project-affix-crafting-redesign-plan
description: "PLAN + approved orb look/names 2026-12-09 (not built; user 2026-12-07): weapon affixes become hard to get via crafting stones with a % chance (press, may fail); total stat count cut to a few simple ones"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T06:47:22.324Z
---

User 2026-12-07 (after cutting element stats): will change how weapon affixes are made - **crafting with stones that has a % success chance (press the stone, it either sticks or not), and make it hard**. Also **reduce the number of stats to a small set** so the system is easy to understand in the future. **NOT built yet - user said "ยังไม่ทำ จดไว้" (note only).**

**Decided 2026-12-09 (still not built):** affixes still drop on items exactly as now; the stat list is fine as it is (element stats already cut); the 11 craft stones stay as designed (design-items-plan); each stone use has a % success, **a failed stone is simply lost** (no other penalty). Normal use = stone + Gold. **Robux option: stone + a small Robux price (e.g. 29 R$) = 100% success** (stone still consumed). Claude warned: the RESULT is still random (which affix / value), so this is a paid random item -> odds table before purchase + PolicyService gate (see [[feedback-robux-sales-rules]]); stone drop rates are the brake on pay-to-win. User confirmed: **Robux works on ALL 11 stones**; the odds of every outcome + the affix list are always shown as numbers BEFORE any stone is used (for everyone, not only Robux), in a separate crafting menu at the **blacksmith NPC**; PolicyService gate still needed for the Robux button; stone drop rates / P2W strength checked later after all systems exist.

**Stone rarity (user 2026-12-09):** every craft orb is the PURPLE (Epic) rarity, except **Bloodsun Orb** (corrupt) and **Astral Orb** (number re-roll) = **Legendary**.

**Look + names APPROVED (user 2026-12-09):** anime-fantasy cel-shaded glass orbs (ink outline, painted highlights, pale milky inside in the orb's tone, NO stand), picture inside: green STAR = any affix, orange SUNRISE over clouds = prefix, violet MOON = suffix; stage shows the family (star 3/4/5 points, sun peeking/half/full, moon thin/half/nearly full). Script `Assets/Blender/scripts/craft_stones_anime.py` (shapes in `craft_stones_celestial.py`), Blender scene `CraftOrbs`. Rejected: v1 crystals, v2 carved faces, v3 glyph orbs, realistic glossy glass, gold stand ("รก"), black eclipse discs.
Names = [picture] + birth (add 1) / fall (remove 1) / shift (remove 1 + add 1) + Orb:
Starbirth / Dawnbirth / Moonbirth Orb · Starfall / Dawnfall / Moonfall Orb · Starshift / Dawnshift / Moonshift Orb · **Astral Orb** (re-roll numbers, was Aether Tear) · **Bloodsun Orb** (corrupt, was Corrupt Ember). Old names (Aether Seed, Void Shard, Chaos Prism...) are retired.

**BUILT 2026-12-09 (place v1078), TEST values, waiting for the user's test:** blacksmith window `BlacksmithClient` (layout from `docs/asset_art/blacksmith_window_mockup_v1.png`, user approved: left MENU one page per system - Enhance / Socket / Repair / Salvage = SOON; the player picks the ACTION and the orb follows it + bag count is automatic; only the item is put in by hand, stats + odds live). Rules + odds = `Shared.Crafting`; server = InventoryService "Craft"; numbers in `Config.Craft` (chance birth 60 / fall 70 / shift 50 / astral 50 / bloodsun 100%, Gold 100 + 20 x item level, corrupt 40 nothing / 35 numbers x1.1-1.3 / 25 golden extra affix; corrupted = it.c, golden key it.g, saved). Worn + locked items CAN be crafted (my default). Robux 100% button shown but inactive (RobuxSoon). Backup `ServerStorage.Backup_BeforeBlacksmith_2026-12-09`.

**Update 2026-12-09 later (v1086):** every orb is 100% success (luck = which affix + which number); Gold per craft fixed 1 (test); no Robux button (`Config.Craft.RobuxSoon = false`). The CHANCE bar look is KEPT for the Enhance (+) system (user likes it) - it only shows when chance < 100%. Monetization direction proposed (user agreed to start with 100%, rest not decided): choose-a-mod orbs earned in game (fuse normal orbs / boss), Robux = cosmetics + convenience + capped normal-orb bundles + season pass; Bloodsun never sold (user wants luck).

**Why:** keep the item system simple and understandable; affixes should be a rare, earned result of crafting.

**How to apply:** do not rework affixes / stats / crafting stones unasked. When the user starts this: it replaces the current drop-weight / craft-weight affix pools (`Shared.ItemSystem` CAT, W_DROP / W_CRAFT, board "Items" topic, `tools/design/items_excalidraw.py`) and probably prunes `Items.StatOrder` (28 affixes today after the element removal). Ask which stats survive before cutting. Related: [[feedback-skill-theme-not-element]], [[stats-plan-pending]].
