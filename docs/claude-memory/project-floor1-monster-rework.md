---
name: floor1-monster-rework
description: "Floor 1 monster rework IN GAME 2026-12-09 (v1031), waiting for the user's test"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T15:00:13.140Z
---

User 2026-12-09: rework normal monsters to look cooler fantasy, floor 1 first; then asked to put the set in game with small,
non-flashy attack effects and as little glow as possible (performance). **Done, v1031, waiting for the user's in-game test.**
- In game: `Assets.Monsters.F1<Name>.<Variant>` (8 kinds, 12-36 parts, only eyes Neon) + `Shared.F1Monsters`
  (poses ported from `f1_rework_anim.py`, death / charge poses, hit effects), hooked into `MonsterVisualClient`
  `newBaked`. Repo copy: `Assets/Blender/Floor1Rework/F1Monsters.module.luau`; mesh export `f1_rework_export.py`.
- Slime = design A (aether wing), my pick - the user never chose. Knight / dragon slimes not used.
- Stats and behaviour unchanged. `Config.MonstersEnabled = true` again.
- v1038 (user: "put the sounds in, new icons, remove old unused things"): 27 foley sounds in game
  (`docs/audio/SOUND_WORKFLOW.md` section 13), 8 new monster icons, old monster models / clips / code and the unused
  "Moss Slime" + "Hit" sound removed (backup `Backup_BeforeMonsterCleanup_2026-12-09`). Also fixed: material drops had
  stopped since v1031 because `Config.Loot.Materials` is keyed by the model name (`F1...`).
- Backup `ServerStorage.Backup_BeforeF1Monsters_2026-12-09`.

Same day (v1032): rest regen (all campfires 5%/s, towns 10%/s, `Config.Rest`, buff-bar "Rest" icon is a text glyph) and
skills changeable anywhere except boss fields (`Config.Zones[].Boss`), slot's skill must be off cooldown; the old
out-of-combat requirement was removed.
