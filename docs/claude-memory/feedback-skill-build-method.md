---
name: feedback-skill-build-method
description: "METHOD (not the look) for building a weapon's skill set - the Nightfang dual-dagger set (2026-12-03) is the standard the user approved; follow these steps for every other weapon"
metadata:
  type: feedback
---

User 2026-12-03 ("สกิล shadow เป็นมาตรฐานในการสร้างสกิลอื่น, จดไว้แค่วิธีการ"): the Nightfang dual-dagger skills are the standard for building skills of the other weapons.
Copy the METHOD only. Every weapon/skill keeps its own look, colour and shape (see [[feedback-anim-vfx-standard]], [[design-class-skill-structure]]).

**Roster:** 11 skills per weapon = 3 single-target damage (1 of them is THE dash-to-target skill, the other two do not dash), 3 AoE damage, 3 buff, 2 defense.
Slots: 1-3 damage, 4 buff, 5 defense. Unlock levels spread 1..45. Each skill: MP, cooldown, CastLock, Desc line in Config.

**Pipeline per skill (in this order):**
1. Design brief first (verb / hero shape / colour / hierarchy / timeline / readability), written in chat before building.
2. Moves are authored in Blender as code (`dagger_skills.py` pattern: `K(...)` keys on the real R15 rig + IK, one marker per skill, 0 IK warnings),
   timing standard prep 50% / release 10% / recovery 40%, strike = end of prep. Export lua -> splice the block into the weapon's `Shared.<Weapon>SkillMoves`.
3. SHOW the Blender preview to the user BEFORE importing (the dagger set skipped this once - don't).
4. Movement lives in `SwordMoves.Moves[name]`: `Travel` curve (studs), `Lift` (jump height), `Backward`, plus Config `LungeStop`, `ApproachRange`, `TrailColors`, `SpinTime/SpinCurve`.
   Dash look = cartoon ninja run (lean far forward, arms trailing back); dash range = the weapon's basic range (dagger Stab 26 = bow range).
5. FX meshes from a `*_fx_kit.py` (studs, +Z up), code in SkillFXClient inside its own `do ... end` / `;(function() ... end)()` (200-local limit).
6. Auto-approach: every Damage skill gets `ApproachRange` (default Range-2; AoE = radius-ish). Locked target + skill key = walk in, then cast.
   Held WASD must not fight it (ControlsClient reads player attribute `SkillApproach`/`ApproachPos`).
7. Test on `Workspace.DevArena` (Sparring Partner only, cobblestone floor) with the dev COOLDOWN toggle: for EVERY skill check cast, approach, walking/held keys, with and without a lock. Then a video for FX.
8. Sync: Config -> `tools/sheets/tables.json` (Skills tab rows, Progress, Before Publish) -> `tools/design/skills_data.py` text -> `python tools/design/board_excalidraw.py` must print 0 readability problems.

**Studio pitfalls:** Config Source limit 200000 chars (use multi_edit); no Edit-mode execute_luau while Play runs; multi_edit takes native JSON arrays; script_grep can't take Lua-pattern characters.
**Open for the dagger set:** Shadow Dance live-cast untested, signature sounds not made yet.
