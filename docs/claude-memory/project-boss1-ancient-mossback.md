---
name: project-boss1-ancient-mossback
description: "Floor 1 boss is now the Ancient Mossback antler beetle (replaced Grovewarden stag) - in game place v1304, sounds + FX in, awaiting the user's test"
metadata:
  node_type: memory
  type: project
  originSessionId: 5c662b0a-72f5-4283-b16c-5507054cdb9c
  modified: 2026-12-10T18:02:01.463Z
---

User picked design D2 "Ancient Mossback" (antler beetle king, moss + flowers, hard wing cases + thin hind wings) and on 2026-12-11 asked to make sounds and put it in the game replacing Boss 1.

**What is in the game (place v1304, 2026-12-11):**
- Config.Bosses key is now `AncientMossback` (Name "Ancient Mossback", Visual "AncientMossback", Variant "Mossback", hitbox Size 16x11x22); `Workspace.Map.Floor1Boss.BossSpawn` attribute BossId = AncientMossback. Zone name "Floor 1 - Mossback's Arena", gate LockedText "Defeat the Ancient Mossback". Skill ids RootSwipe/SporeBreath/BloomBurst/ThornLines/Overgrowth are unchanged (= Antler Swipe / Spore Gust / Antler Slam / Charge Lines / Bloom Storm; damage patterns of the old boss).
- Model: Blender `Assets/Blender/scripts/boss1_beetle_export.py` -> `Assets/Blender/Boss1Rework/Export/` (GLB + parts json + clips lua). Template `ReplicatedStorage.Assets.Monsters.AncientMossback` (StudsPerMetre 2.0), clips `ReplicatedStorage.MonsterClips.AncientMossback`, mesh asset 113780747276476, clips carrier 84288625103618. `MonsterVisualClient.bakedSample` now binary-searches the frame list (clips have gaps).
- VFX: `StarterPlayerScripts.BossFXClient` rewritten (source copy `tools/studio/BossFXClient_Mossback.lua`). Sounds: `audio_research/scripts/boss1_mossback_sounds_v1.py` + `boss1_mossback_atlas.py`, atlas asset 108447738638345, `Config.Sounds.AncientMossback_* / Boss1_*`, played by a BossFX block at the end of `SoundClient`.
- Old Thornlord template / clips / source parked in `ServerStorage.Backup_Thornlord_2026-12-11`; old scripts in `ServerStorage.ScriptBackups_2026-12-11`.

**Why / how to apply:** user has not tested yet. Open items: listen to the sounds (never heard), check the Spore Gust cone origin vs the beetle's mouth (BossService MOUTH_FWD/UP = 12 / 2.5 guessed), the Storm sound timing vs the pod rain, mesh ids are not in `PreloadIds` (PreloadListBuilder skipped the new visual), arena wake ring / floor art still the old World Tree look. See [[project-grovewarden-boss-design]] and [[feedback-bosses-fantasy-not-animals]].
