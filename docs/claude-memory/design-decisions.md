---
name: design-decisions
description: "Aetherspire Online design decisions the user has locked (world, boss, combat, stats, loot, auto hunt, monetization)"
metadata:
  node_type: memory
  type: project
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-12-01T04:50:17.800Z
---

Locked by user on 2026-11-30:

World / server
- Barrier opens per player (per-character progression).
- Random matchmaking, ignore level. 12 players per server.
- Boss respawn: 15 minutes. Players below the level requirement CANNOT enter/fight the boss (gate the boss arena).
- Players can walk back freely to earlier floors; cannot enter floors they don't qualify for.
- Floor 0 = village (start + respawn point). Village has teleport to floors already cleared. Death: no penalty, respawn at village.
- Floor themes: SAO-inspired feel but must avoid SAO names/IP; nature, snow, lava, rain, desert, etc.

- Map layout (user sketch 2026-11-30): linear chain of areas joined by bridges, going "up": Village(Floor 0) -> bridge -> Floor 1 farm area -> bridge -> Floor 1 boss arena -> ... next floor. Village is in the SAME map, seamless (walk out of village straight into Floor 1).
- 2026-12-01: I proposed switching to a hub + separate floor-island zones; user REJECTED it — keep the linear chain. Towns may later be inserted between floors along the chain (shift later floors / Config.Floors MaxZ when that happens).
- Boss HP is FIXED (no scaling by player count); more players = faster kill.
- Floor names/themes approved: 0 Dawnhollow Village, 1 Verdant Glade (Grovewarden), 2 Mistfen Marsh (Bogmaw), 3 Sunscar Dunes (Sandcoil), 4 Frostveil Peaks (Rimefang), 5 Cinder Depths (Magmaw), 6 Stormreach Ruins (Tempest Roc), 7 Aether Sanctum (The Spire Sovereign). Floor 1 boss uses "Spore Breath" cone instead of fire.
- Dash (Q): cooldown 4s. CHANGED 2026-11-30: dash now HAS i-frames (~0.37 s) so players can dodge through attacks/boss telegraphs.
- Sword skills: 1 Power Slash (360° spin), 2 Flame Wave (instant forward fire wave, no charge — user wants fast skill chaining), 3 Leap Slam (jump + ground slam, lava rocks), 4 Parry (2 s invulnerable guard, counter 3 hits if struck). All 2.5x damage for now. Effects all fire/red tone.
- Boss arena sits on the main path: players who already cleared it walk through freely (gates stay open for them; boss doesn't target passers-by).
- Return home: warp pedestal (on floors) teleports back to village; village has pedestal to warp to cleared floors.
- Each floor sits slightly higher than the last (gentle climb up the spire).

Combat
- WASD movement + mouse click to select target; ring under selected monster.
- EXP: normal monster = any hit gives 100% EXP. Boss = need >=10% damage. Party system deferred.
- Boss: shared HP. Loot is personal per participant; better-item chance scales with % damage. Boss fight is manual only (auto hunt disabled).
- Boss/monster SKILLS cannot be evaded/blocked — must physically dodge. Their basic attacks can be evaded/blocked.
- Block: sword only (sword+shield later). Everyone dashes with Q; agile weapons may get double-dash skills later.
- Target dies: manual -> stop; auto hunt -> next target. 4 skills per weapon at launch.
- MP: passive regen + MP potions (HP potions too). MP is used.
- Monster anti-kite counter: mainly dash, a few energy projectiles.

Stats / items
- STR / DEX / INT, 3 points per level. Core stats give NO bonuses at all — they exist ONLY as item equip requirements. All power (attack, HP, MP, crit...) comes from gear/level.
- Stat reset costs Gold. 8 gear slots locked. Affixes mostly flat, % only crit & attack speed.
- Items require level AND stat requirements.
- Monster loot: personal, drops on the ground with an effect + owner name shown; others see it but can't pick up.
- Enhancement (+1..+10) later. No player trading for now. Inventory 40 slots, expandable with Gold.

Auto hunt / monetization
- Auto Sell: Robux only. Accept Roblox ~20 min idle kick.
- 1 free character slot (more with Robux). Monetization: cosmetics (skins, wings), maybe temporary EXP boost. No pay-to-win.
- PvP uses same stats as PvE. Endgame: gear hunting/builds -> PvP, future patches.
- Mobile: ignore for now; get PC Roblox working first.

Related: [[game-brief-summary]], [[design-phase-no-dev]], [[asset-pipeline-split]].

Items / crafting / passive tree (user 2026-12-02, REPLACES the older item rules above where they differ)
- Weapons planned (8): Greatsword, Bow, Crossbow, Spear, Sword & Shield, Staff, Daggers (twin short blades), Summoner (orbs floating round you are the weapon).
- Item system = POE2-style: weapon base stats ONLY flat ATK, attack speed, crit chance, req Lv, req STR/DEX/INT. Armor base by stat: STR Defense / DEX Evasion / INT Aether Ward (proposal).
- Affixes: up to 3 prefix (damage / elements / conversion) + 3 suffix (speed / crit / defence / attributes). Elements roll as PREFIXES on drops.
- Rarity = number of affixes: Normal 0 / Magic 1-2 / Rare 3-6 (NO Unique, 2026-12-03 - see [[design-items-plan]]). (Old Common/Uncommon/Rare/Epic/Legendary + "affixes mostly flat" rule are replaced.)
- Affix value range is set by ITEM LEVEL brackets (e.g. attack speed Lv 1-8: 3-5%, Lv 9-15: 5-7%), proposed 2 brackets per floor; rarity does NOT change the ranges.
- Crafting exactly like POE2 mechanics (transmute/augment/regal/exalt/chaos/annul/divine, later corrupt/essence/omen) but with OUR OWN names (Aether theme, e.g. Spark Shard, Chaos Prism) - never POE names. Server-authoritative.
- Passive tree like POE2: 1 point / 2 levels (+1 per floor boss first kill proposed), start in the centre, 3 corners STR/DEX/INT each with offence+defence+speed, 5 elements (Physical, Fire, Thunder, Wind, Frost - 'Storm' renamed Thunder 2026-12-02, status Shock) via an element ring round the start + element pockets in every corner, weapon Mastery clusters (equidistant), element-conversion nodes, Keystones outside. Balance must be PROVEN with a computed table (points-to-stat per weapon) before building. Sketch: docs/passive_tree_sketch.png (illustrative only, random layout).
- STR/DEX/INT sources (user 2026-12-02): ring / gear affixes + level up + small ATTRIBUTE nodes on the tree's connecting paths where the player CHOOSES STR, DEX or INT when allocating (POE2 style).
- Craft currency names: the draft names are OK for now, but crafting is NOT to be built yet - finish the passive tree design first.
- Passive decisions (user 2026-12-02): 1 point / 2 levels + 1 per floor boss first kill = 57 points. Level up gives
  attribute points the player allocates FREELY into STR/DEX/INT = 2 points per level (user OK'd my recommendation 2026-12-02).
  STR/DEX/INT give NO bonuses (equip requirements only). Refund = one node at a time, paid in Gold (POE2 style).
- Element damage (user 2026-12-02): the WEAPON is the main source of base damage - flat ATK + flat element damage rolled
  as weapon prefixes ("+5-9 Fire damage"). % element (passive / other gear) only multiplies the element damage that
  already exists (or comes from conversion nodes). Other gear = secondary (% or small flat). Skill VFX stay fixed per
  skill; the damage NUMBERS show the elements (icons). Hit sound: normal = element = same sound, crit = heavier
  (synthesized, RO-like feel, never copied). DECIDED: Floor 1 monsters have NO element (plain, armour rises a little with level,
  armour cuts only physical); damage numbers = one number PER damage type with its icon; the TOTAL above a monster counts
  from the first hit until it dies (built 2026-12-02: Config.Elements, Config.MonsterArmor, Enemies.splitHit, HUDClient).
