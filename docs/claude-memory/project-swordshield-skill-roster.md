---
name: project-swordshield-skill-roster
description: "Sword & Shield 11-skill roster (user 2026-12-05): holy gold-white, defense = shield value (not dodge), buff 2 = stun resist, buff 3 = HP buff designed to become a party buff"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-07T18:34:32.534Z
---

Roster agreed with the user 2026-12-05 (build ONE skill at a time, Blender preview first - see [[feedback-skill-build-method]]). Warrior theme (toughness / defense / endurance), holy gold-white, accent colour by skill type (DoT amber, stun pale blue-white, buff soft gold, defense silver).

Attack: 1 Shield Charge (single, THE dash skill) | 2 Radiant Smite (single, DoT 6 s) | 3 Shield Bash (single, long stun 4 s) | 4 Sanctified Cleave (AoE) | 5 Consecration (AoE, DoT 6 s) | 6 Bastion Slam (AoE, short stun 2 s).
Buff: 7 Bulwark Stance (armor up = takes less damage) | 8 stun-resist buff (replaces Crusader's Zeal: stun duration -20 %) | 9 Second Wind (heal HP + raise max HP; must be built so it can later hit the PARTY).
Defense (CHANGED by the user - these give SHIELD VALUE, an absorb pool like `Config.Skills.BulwarkBlock.ArmorBase`, NOT dodge): 10 stand still, rooted 8 s, shield 90 %, armor VFX around the body | 11 shield 30 % + hop backward HALF the bow's Evasive Roll distance (15 -> 7.5 studs), because the class is less agile.

**AoE shapes (user 2026-12-05):** 5 Consecration = sword cut into the ground as a FORWARD FAN of 45 degrees (like the bow's Barbed Volley sweep but narrow; suggested reach ~14 studs, unconfirmed) | 6 Bastion Slam = jump + slam as a full CIRCLE around the caster (AoE standard radius ~11) | 4 Sanctified Cleave stays a spin (suggest smaller radius ~7, no status).
**Central-stat wiring (checked 2026-12-05, see `docs/claude-memory/design-items-plan.md`):** shields use the existing `PlayerService.AddShield` pool (Shield / ShieldUntil; the planned INT stat "Ward" + counter "Ward Break" are the same concept, and DoT must pass through shields); armor buff = a temporary multiplier into `Items.DefReduction` (diminishing, cap 75 %, Armor pen counters it); stun resist = the planned "Status resistance" stat (cuts status DURATION, cap 50 %), applied inside `PlayerService.Stun`; HP buff goes through `maxHP()` in PlayerService.
**Stun resistance rule:** buff lowers stun duration by 20 %; total cap 50 % NOT counting stats from worn gear.
**REWORK in game 2026-12-08 (look "B = fortress of light", user-picked):** `SwsReworkClient` draws all 11 skills + the new basic combo with light running along the outlines (`Shared.LineLight`, family "Sws"); repo `tools/studio/SwsReworkClient.lua`, meshes `sws_rw_kit.py`. Old `SwsSkillClient` is disabled, backup `ServerStorage.Backup_BeforeSwsRework_2026-12-08`. Waiting for the user's test; sounds still the old set (sounds come last).

**Why:** user's design reply 2026-12-05 to the roster proposal.
**How to apply:** interpretation of "90 %" / "30 %" = shield pool as % of max HP (unconfirmed - ask if it matters). See [[project-party-buff-plan]], [[feedback-defense-is-dodge-not-invuln]] (this roster's defense skills are the exception: shield value instead of dodge).
