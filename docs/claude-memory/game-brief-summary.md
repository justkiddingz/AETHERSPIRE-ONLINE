---
name: game-brief-summary
description: "Condensed Aetherspire Online design brief (Roblox MMORPG) — core vision, systems and scope; read before any design/dev work"
metadata:
  node_type: memory
  type: project
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-11-30T11:06:55.742Z
---

User's design brief (given 2026-11-30, in Thai). Core points:

- Roblox MMORPG, Luau, dev on Windows PC. PC first, mobile later.
- Art: 3D stylized low poly + blocky (toy/LEGO-like, modular). Camera: top-down/isometric, follows player, no free rotate, zoom ok.
- World: ONE small continuous Main World split into 7 Floors (Lv 1-15, 16-30, 31-45, 46-60, 61-75, 76-90, 91-100). No loading/teleport between floors. Reach level + kill floor boss -> barrier opens -> walk on. Compact farm zones, many spawn points, no long walking.
- 10-12 players per server. World Boss Zone and PvP Zone may be separate places (future).
- Character creation: hair, face, hair/skin colour, 3D preview rotate/zoom, character select, multiple slots (free + Robux; numbers TBD). Modular gear swap without new models.
- Classless: weapon defines skill set. Launch weapons: Sword (melee, AoE, defensive) and Bow (ranged, crit/accuracy/aspd). Example skills — Sword: Power Slash, Whirlwind, Heavy Strike, Defensive Stance; Bow: Power Shot, Multi Shot, Piercing Arrow, Rapid Shot. Future weapons (Staff, Daggers, Greatsword, Spear) out of first scope but architecture must allow them.
- Combat: target-based semi-auto (Ragnarok-like). Auto basic attack after target; skills manual with cooldown. No combos/animation cancel/parry.
- Combat stats: Attack, Crit, Accuracy, Attack Speed, Max HP, Defense, Evasion. Avoid many sub-stats.
- Gear slots: Weapon, Helmet, Armor, Gloves, Boots, Ring x2, Necklace. Rarity Common/Uncommon(1 affix)/Rare(2)/Epic(3)/Legendary(unique). Simple affixes. Higher item level != always better.
- Monsters: mostly melee, respawn within 5s at fixed points, simple AI, no swarming. Counter to kiting bows via telegraphed ranged/dash skill on cooldown — NOT many ranged monsters.
- Bosses: AION2-style telegraphs (red = danger, white = safe), 3-4 skills each (Fire Breath 2.5s, Ground Explosion 3s, Flame Line 2s, Arena Wipe 4s — test values). Safe zones fit 10-12 players.
- Auto Hunt: toggle, radius, target filter, auto skill, auto potion threshold, auto loot, auto sell (possible Robux QoL, must not be pay-to-win). Server-authoritative everything.
- Deferred: open world, big town, quests, crafting, pets, guild, PvP (early), market, seasons, big passive tree, many modifiers, dungeons.
- Prototype (when allowed): Floor 1, Sword+Bow, 2-3 monsters, first boss with Fire Breath + Ground Explosion, barrier, basic auto hunt, 10-12 player test.

Related: [[design-decisions]], [[design-phase-no-dev]], [[asset-pipeline-split]].
