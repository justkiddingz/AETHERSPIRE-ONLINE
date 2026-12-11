---
name: design-boss-mechanics-ledger
description: "Boss DODGE-mechanic ledger floors 1-7 - which boss uses which mechanic, never reuse; plan ahead for later floors (user 2026-12-11)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 11451d6a-6d21-49ef-81a0-d97510dc9b1b
  modified: 2026-12-11T09:12:00.941Z
---

User 2026-12-11: boss skills must not feel like reskins of an earlier boss ("อย่าให้ซ้ำกับ floor1 มากนะเปลี่ยนแบบท่าด้วย"), and "นายต้องคิดเผื่อด้วยนะ" = when designing one boss, keep enough fresh mechanics for the later floors.
Rule from the user: bosses of floors 1-3 keep the Floor 1 damage AREA sizes (cone 90/48, circle r20, lines 7x66, safe circles r9, basic arc 100/15 studs); they differ in HOW the move reaches the player + cast speed + damage. Floors 4-7 may use new shapes.

**Correction (user, same day):** mechanics MAY repeat between bosses ("ซ้ำกันได้ไม่มีปัญหาเลย"), but EVERY floor's boss must have at least 1-2 mechanics no earlier boss had (its signature). And "kill the adds" is replaced by **CRYSTALS that pop up for players to break** (the user likes the idea; no summoned monsters).

**Why:** same dodge = same fight; the user wants each boss to be learned anew, and does not want later bosses to run out of ideas.
**How to apply:** before proposing a boss's skills, check this ledger; use only unused mechanics; update the ledger once the user approves a set.

USED
- F1 Ancient Mossback (in game): single front arc; single cone; circle round itself; parallel lines once; whole-arena wipe with FIXED safe circles; poison DoT.
- CRYSTALS to break: ONLY the floor 6 and floor 7 bosses (user 2026-12-11 later: "คริสตัลให้ตี เอาแค่บอส 6 กับ 7 ก็พอ"; earlier note said all Place B).
- F2 Mist Wing Queen (name OK'd; look E3 + draft-2 skills approved; Gale Pursuit status = DoT, "not too hard"; Blender preview `boss2_mantis_moves.py`): 2-hit basic (L then R); cone TWICE, 2nd aims where you moved; LEAP onto the target's spot + circle; lines in TWO waves (3 down, 2 across); safe circles that DRIFT.

- F3 boss LOOK picked 2026-12-11: winged SPHINX "Obsidian Eclipse" variant B2B (black basalt body + glowing gold cracks, ivory mask,
  eclipse disc behind the head with a lapis ring, black wings with LAPIS inner feathers + gold tips, sun-glaive, gold cobra tail).
  Scripts `boss3_concepts.py` -> `boss3_sphinx_variants.py` (VARIANTS["B2B"]); renders Boss3Rework/Boss3_B2_blue.png.
- F3 **ECLIPSE SPHINX** (name + skills approved 2026-12-11; jointed model `boss3_sphinx_final.py`): basic Glaive Sweep (single front arc);
  Eclipse Sweep = ROTATING cone (~270 deg); Sunfall Sequence = 4 numbered circles on players burst IN ORDER; Wing Gale = lines sliding in
  from the arena edge with a gap; Dying Sun (<60%) = arena wipe with SHRINKING safe circles; Mirage Court (<30%) = 3 sphinxes, arena split into
  3 x 120 deg slices covering EVERYTHING (no safe ground outside the red - user caught that loophole 2026-12-11), only the real
  one's slice (gold cracks glow, fakes see-through) hurts -> stand in a fake's slice; 2 rounds, they swap places in between.
  Rule for every "find the real one" mechanic: the warnings must cover the whole arena. Status = light Sunburn DoT. Areas = F1 sizes.

- F4 boss LOOK picked 2026-12-11: **MOON QUEEN IDOL** (round-2 concept B "Lunar Idol" -> variant B3): floating angular moon-white mask with
  angry brow, 3 stacked crescents, silver+ice spike crown, ragged navy veil, spiked collar; TWO floating clawed hands are the weapon (user
  removed the scythe). Rejected first: 5 humanoid concepts, glacier quadruped beasts, glacier-titan brutes ("ไม่เวิค"). Scripts
  `boss4_concepts2.py` -> `boss4_idol_variants.py` -> `boss4_moonqueen.py` (detail) -> `boss4_moonqueen_final.py` (jointed: Mask > Halo,
  VeilA > VeilB; HandR/L > HandR/L_Claw; Motes). Skills draft (being animated): Claw Rake basic (rake arc + stab line), Crescent Rend (X), Glacial Talons (DONUT), Moonfall Shove (KNOCKBACK to spiked edge), Lunar Eclipse <60% (hide behind ice PILLARS), Frozen Decree (DON'T MOVE), Halo Reaping <30% (crescent BOOMERANGS out and back; replaced Moon Shards crystals). Status Frostbite slow. IN GAME 2026-12-11 at the user's request ("ทำเสียงแล้วเอาเข้าเกมส์แล้ว เทสทุกเคส"); every hit / dodge case tested on the server. Pillars = a Blender model (`boss4_moonqueen_pillar.py`, ReplicatedStorage.Assets.MoonQueenPillar), user complained the first plain Part looked unmade: **every prop a skill spawns must be modelled in Blender, never a bare Part.**

RESERVED (draft plan, can change with the user)
- F3 (same areas): rotating SWEEP cone; delayed circles that burst in ORDER (memory); lines sweeping in from the walls; SHRINKING safe circles; real-vs-fake clones.
- F4 Frostveil (ice): DONUT (safe inside, run to the boss); KNOCKBACK toward the edge; hide behind ice PILLARS (line of sight); "don't move" freeze debuff.
- F5 Cinder (Cinder Sovereign): floor tiles turn to LAVA / arena shrinks; party STACK / SPREAD (no crystals here).
- F6 Stormreach (Engine Colossus): PULL / vacuum; TETHERS between players; "must keep moving" debuff; PHASE change.
- F7 Aether Sanctum (angel): GAZE (look away); final phase mixes earlier mechanics in new combos; multi-phase.

BOSS AMBIENT AURA (user 2026-12-11, for the in-game version): every boss carries a soft, subtle always-on effect on its body in its own theme
(e.g. light along the wings), and it gets a little more impressive floor by floor (F1 least, F7 most). Never loud enough to hide telegraphs.
- F1 Mossback: (retro-fit later) faint spore motes / moss glow.  F2 Mist Wing Queen: glowing wing veins + thin mist trailing from the wings,
  slow drifting petals, soft glow on the rune rings round the scythes.

Related: [[feedback-bosses-fantasy-not-animals]], [[project-boss-barrier-respawn]].
