---
name: project-grimoire-skill-roster
description: "Grimoire 11 skills (2026-12-07): book summons shadows (A hunter = single, B giant = AoE), purple-black, attacks are multi-beat combos; party buff open; nothing built"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-08T18:21:39.428Z
---

User 2026-12-07: Grimoire theme = a book that summons shadows to attack (shadow A for single-target, shadow B for AoE, so few models); damage is normal magic. Purple (decided earlier). User liked the roster ("ดูดีนะ"):

- Shadow A "hunter" (thin, torn hood, long claws): 1 Shadow Swap (the warp skill), 2 Gnawing Shade (DoT 6 s), 3 Shadow Bind (stun 4 s)
- Shadow B "giant" (half body out of the ground, huge arms), r15: 4 Giant's Fist, 5 Devouring Mire (DoT), 6 Night Clap (stun 3 s)
- Buff: 7 Dark Pact (magic damage), 8 Twin Shade (small shadow repeats hits), 9 Soul Harvest (MP)
- Defense: 10 Giant's Embrace (shield), 11 Umbral Veil (dodge)

**User requirement:** attacks must not be plain - e.g. the shadow claws three times; every attack is a multi-beat combo with a finisher (total damage split over the beats).
**Open:** party buff (I proposed Soul Harvest: MP regen + small lifesteal, alternative Dark Pact); shadow looks (offer 3 Blender concepts each).
**How to apply:** mage rules from [[project-staff-skill-roster]] (cast bar, locked while casting, warp not dash, r15, harder hits / longer cast / more MP); build one skill at a time per [[feedback-skill-build-method]].

**REWORK 2026-12-09:** user: keep the same skills but make them cooler; BOTH shadows look uncool. New concepts (3 + 3: `grim_shadow_concepts_v2.py` -> `Assets/Blender/GrimShadows2/GrimShadows_v2_choose.png`) shown. User: use the new ones, one shadow per move (all 6 used). Full preview built (`scripts/grim_rework_all.py` -> `Assets/Blender/GrimRework/grim_rework_preview.blend`, tab GrimRework): Basic/Bind/Pact/Harvest A1, Gnaw/Twin A2, Swap/Veil A3, Fist/Clap B1, Embrace B2, Mire B3. Waiting for the user's approval before porting (sounds last). User feedback applied: NO shadow on the basic attack ("too much") and NO shadow on buffs 7/8/9 (aura + screen-facing emblem only); head/arms must lean with the torso (neck looked detached).

**Update 2026-12-07 (built, in game, v955+):** all 11 skills with VFX; shadows = A3 blade dancer (hunter) + B2 horned giant; Soul Harvest = party buff (caster only until parties exist); the 3 giant skills are placed circles (Claude's choice, user not yet asked). User loved it ([[feedback-grimoire-skill-bar-rework]]). Left: user test feedback, sounds, skill-bar icons, tables/board. Code mirror: tools/studio/Grimoire*.lua.

**2026-12-09: rework IN GAME (v1056), waiting for the user's test.** Client effects = `GrimoireSkillClient.Stage` module (mirror `tools/studio/GrimoireStage.lua`), meshes `Assets.FX.GrimKit2` (`grim_game_kit2.py`), sounds `grim_moves2_sounds.py` (asset 136972734764812, put straight in at the user's request), backup `ServerStorage.Backup_GrimRework_2026-12-09`. Party-buff behaviour is deferred by the user ("later").
