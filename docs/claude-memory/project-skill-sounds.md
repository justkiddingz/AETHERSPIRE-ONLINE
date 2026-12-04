---
name: project-skill-sounds
description: Skill sound system in game - one timeline file per skill, auto speed-up with Combat/Cast Speed (pitch held); dagger set done 2026-12-04
metadata:
  type: project
---
**Dagger: all 8 non-buff skills have sounds IN GAME (2026-12-04)**, buffs use the shared buff sound ([[feedback-buff-debuff-sound-tone]]).
- Made in `audio_research/scripts/dagger_skill_sounds_v1.py` with reusable foley layers `audio_research/scripts/foley.py`
  (swish, whoosh, suck, stab, slice_tex, smoke_puff, sizzle, bubble_pops, splash, dark_whoomp, zip_up, grain_burst).
- Each file = the skill's whole timeline from key press (hits at Config HitTimes/HitDelay). Config.Sounds `<SkillId>_Skill`
  (Role skill, Phase full); files `Assets/Audio/Dagger/<Id>_Skill.wav`.
- SoundClient `playSkillSound`: starts on SkillFX "<id>Cast", PlaybackSpeed = data.Speed (1/cast factor), PitchShiftSoundEffect
  Octave = max(0.5, 1/speed) -> pitch held up to x2 (user wanted the sound to auto-shorten with Combat Speed). Parented to caster root.
- Fresh Sounds lag ~0.35 s to load: preloaded templates (SkillSoundTemplates) cloned per play + catch-up TimePosition if not loaded.
  NOTE: the generic `play()` (hits etc.) still creates fresh Sounds - same lag may apply there.
- Not done yet: DoT tick sounds (Venom, Hemorrhage), other weapons' skill sounds. Test char has Gear_CombatSpeed 0.5 (test gear).
**How to apply:** next weapon = same pipeline (script per weapon reusing foley.py, preview, user listens, upload, `<Id>_Skill` entries).
