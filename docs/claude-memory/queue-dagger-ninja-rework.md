---
name: queue-dagger-ninja-rework
description: "DONE 2026-12-09 (v1060): ninja dagger models, 2F idle, 11 skills, new sounds in game; waiting for the user test"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T18:28:42.284Z
---

User 2026-12-09 (sent while the Grimoire port was running): "when that is done, do the dagger next".
- Cooler than now, SAME theme.
- The blades must read as sharp NINJA blades (not the current weapon shape).
- Besides blades there should be SHURIKEN.
- Skills: add a few beats, depending on the skill; e.g. a single-target skill could have shadows from all directions lunging in to stab (user typed "เฝา", read as เงา - confirm if wrong).
- Basic attack moves are already OK: only add some VFX.

**How to apply:** follow `docs/SKILL_REWORK_PLAYBOOK.md` (concept of the new blade first, Blender preview of every skill, wait for OK, sounds last). Related: [[project-grimoire-skill-roster]].

2026-12-09: Grimoire done (v1056). Blade / shuriken concepts shown (`dagger_ninja_concepts.py`, `Assets/Blender/DaggerNinja/dagger_ninja_choose.png`: blades A kunai / B tanto / C hook, stars 1 / 2 / 3); waiting for the pick and whether the in-hand weapon model changes too.

2026-12-09 user picks: blade **B (shinobi tanto)** becomes the REAL dagger model (in hand) with a new hold + idle (not tied to skills); **A (kunai) + shuriken 3** are for the skills later. Preview built: `dagger_ninja_idles.py`, scene `Idle_NinjaPick` (1 crossed X, fwd grip / 2 crouch, reverse / 3 relaxed, reverse). Waiting for the idle pick; nothing in game yet. Reverse-grip idle needs the weld flipped back for attack moves.

2026-12-09 (later): user likes pose 2; asked for 2 variants with the RIGHT hand behind (blade visible from behind). Now 2 / 2B BACK BLADE / 2C TRAILING FANG. User feedback applied: handle longer (must clear the 0.85-stud hand both ends) and right hand NOT raised high (looks unnatural; keep at waist). Waiting for the pick.

User picked idle 2B (BACK BLADE). Before porting they asked to see the new blade on all 7 floors first: scripts ninja_dagger_lib.py (shared geometry) + dagger_ninja_floors.py -> DaggerNinja/ninja_floors.png. Waiting for their OK; nothing dagger in game yet.

2026-12-09: PORTED, place v1058: ninja tanto F1-F7 + icons + 2B idle (both hands forward grip, weld PALM*A(-90,0,0)); old dagger models deleted. class_weapons.dagger() + class_idles dag_pose are the new ones (skill preview must start from them). Bug fixed: blade must be CLOSED solids (loose quads were see-through in Roblox). NEXT: dagger skill rework preview in Blender (kunai A + shuriken Venom Wheel, more beats, basics = same moves + more VFX, sounds last).

User then asked: LEFT dagger = classic ninja reverse grip (forearm diagonally front-right, blade back past the elbow, down). Preview 2D REVERSE HIGH / 2E REVERSE LOW in Idle_NinjaPick, waiting for pick. Porting needs the left weld flipped in idle only (attacks stay forward grip), e.g. Motor6D GripMotor on WeaponVisual2.

2026-12-09 (later): user picked idle **2F** ("เท่มาก": right arm front, reverse grip, edge forward) and asked to see the skills.
Ninja skill preview built: `Assets/Blender/scripts/dagger_ninja_skills.py` (patches dagger_rework_all.py), scene `Idle_NinjaSkills`,
panel tab NinjaSkills. Waiting for the user's verdict; nothing in game (2F idle + skills port together after OK).
Before port: 5 small IK "out of reach" warnings (Stab[4], Stab[5], Cyclone[9], Hemo[7], Smoke[2]).
2026-12-09: user wants Nerve Strike to STAY behind the target (no snap back); server must move the player there when porting (check wall / water behind).

**2026-12-09 night: DONE and in game (v1060)** - skills approved in preview, ported with 2F idle and new sounds (`dagger_ninja_sounds_v1.py`), tested by Claude on the arena; waiting for the user's test.
