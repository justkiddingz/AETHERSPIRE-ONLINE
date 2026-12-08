---
name: project-spear-skill-roster
description: "Spear (Spearmaster) 11-skill roster draft 2026-12-05: DEX+ATK buffs (two stats, each weaker), TWO dash skills allowed (agile line), melee AoE radius 11; numbers are drafts, nothing built yet"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T12:29:30.701Z
---

Roster agreed in discussion 2026-12-05 (nothing built yet; start with Gale Lunge via the Blender-first method, [[feedback-skill-build-method]]). Wind green, pointed straight lines ([[feedback-anim-vfx-standard]]).

**Theme (user):** DEX + ATK. Buffs give BOTH attack speed and damage, but each stat clearly weaker than the single-stat buffs of other classes (bow = attack speed, sword = damage), so it is not overpowered. Draft: Tailwind AS +18% / dmg +12% (20 s), Storm Avatar AS +25% / dmg +18% (25 s), Keen Point armor pen +15% / range +2 (15 s). Same buff cannot stack.

**Dash rule exception (user 2026-12-05):** the Spear may have TWO dash-at-target skills (Gale Lunge + Skyfall) because it is the agile ("พริ้ว") line; other weapons keep exactly one ([[design-class-skill-structure]]).

**Roster (drafts):** 1 Gale Lunge (single, dash 30) | 2 Cyclone Sweep (AoE r11, spin 3 turns) | 3 Pinning Thrust (single, several thrusts, stun 4 s) | 4 Razor Gale (cone length 11, rapid spear-afterimages, DoT 8 s) | 5 Rending Flurry (single, 6 stabs, DoT 10 s, needs a heavy spear-mesh VFX with real impact) | 6 Skyfall (AoE r11 at the landing point, leap to target 30, stun 5 s) | 7 Keen Point (buff) | 8 Tailwind (PARTY buff, my guess, unconfirmed) | 9 Storm Avatar (buff) | 10 Wind Vault (defense: jump toward the WASD direction 15, dodge +40% 3 s) | 11 Gale Wall (defense, dodge +80% 4 s, user OK).

**Range standard:** melee self-centred AoE radius 11, dash 30, basic 6 ([[design-range-standards]]). Open: Razor Gale cone angle (~90 suggested), numbers (MP / cooldown / damage / unlock Lv), party buff choice.

**Why:** user wants the spear to be a DEX+ATK hybrid without breaking balance. **How to apply:** build skills one at a time, user approves the Blender preview first; keep numbers in Config.

**Rework 2026-12-08:** the 11 skills are in game already; user picked rework style C "the wind itself" (each skill its own wind shape) + new basic 3-hit. All 12 previews are in Blender scene `SpearRework` (`Assets/Blender/scripts/spear_rework_all.py`, new basic moves in `SpearMoves/spear_basic_moves.lua`). User approved; IN GAME 2026-12-08 (v966): StarterPlayerScripts.SpearReworkClient replaces SpearSkillClient (disabled), backup ServerStorage.Backup_BeforeSpearRework_2026-12-08. Waiting for the user's in-game test; sounds still old. See [[feedback-rework-includes-basic-attack]].
