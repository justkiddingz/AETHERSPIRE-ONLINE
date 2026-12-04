# Sound workflow (Aetherspire Online) - how every game sound is made, from code to in game

Written 2026-12-04 so work can continue on another machine. Research behind it: `docs/audio/GAME_AUDIO_RESEARCH.md`.
Tool folder: `audio_research/` (see its `README.md`). Standard for skill sounds: `.claude/skills/anim-vfx-standard/` section 4b.

## User rules (must follow)
- **The user listens and picks. Never choose a "best" sound yourself and never put a sound in the game before the user said OK.**
- One sound / one skill at a time: make it, open the preview, wait for OK, then the next (`feedback-sounds-one-at-a-time.md`).
- Not shrill: everything warm (LPF 4-7 kHz, high shelf down). No notes / chords / bells / drums / metal / UI clicks / sci-fi.
  Sounds are **organic foley** (air, cloth, bubbles, sand, breath...) shaped by the physics of the action.
- Loudness is checked against the sounds already in game (`Assets/Audio/HitRef` = the real `CombatHit_*` hits; `Combat/Hit_Normal` is OLD and unused).
- Python packages only inside `audio_research/.venv` (never global). No downloads / license accepting for the user. No Surge XT.

## 1. Set up the tools (new machine, once)
```
cd audio_research
py -3 -m venv .venv                      # any Python 3.12+; the original machine used 3.15
.venv/Scripts/python.exe -m pip install -r requirements.txt     # pedalboard, soundfile, numpy, scipy, pillow
.venv/Scripts/python.exe scripts/make_sources.py               # rebuilds sources/procedural/*.wav (also in git)
```

## 2. Files
| File | Job |
|---|---|
| `scripts/dsp.py` | helpers: filters (bp/lp/hp, moving band-pass/low-pass), env_ar, tape pitch `resample_pitch`, variable speed `stretch_pitch`, granular `grains`, `place`, `fit`, save/load (48 kHz 24-bit) |
| `scripts/make_sources.py` | 10 procedural raw sources -> `sources/procedural/` (wind, breath in/out, cloth swish, water bubbles, sand pour, paper flutter, fire crackle, hand rub, wood creak) |
| `scripts/foley.py` | **reusable layers** for skills: `swish` (blade), `whoosh` (body dash/leap), `suck` (air pulled in / shadow gathering), `stab`, `slice_tex`, `smoke_puff`, `sizzle` (poison), `bubble_pops`, `splash`, `dark_whoomp` (shadow burst), `zip_up` (stun accent), `grain_burst` |
| `scripts/buff_sound_v6..v11.py` | buff sound rounds (history of what the user rejected / liked) |
| `scripts/dagger_skill_sounds_v1.py` | **template for a weapon's skill set**: one file per skill laid on the skill's real timeline |
| `scripts/preview.py` | listening page: waveform, spectrogram, stats, keys 1-8, volume slider (default 20 %), WAV export |
| `output/<round>/` | generated sounds + `recipes.json` (never used as raw source) |

## 3. Make a skill set for a new weapon (the method that worked for the daggers)
1. Copy `dagger_skill_sounds_v1.py` -> `<weapon>_skill_sounds_v1.py`.
2. For every non-buff skill read its timing from Studio: `Config.Skills.<Id>.HitDelay` / `HitTimes` (t = 0 at key press),
   the move length, dash / jump / stun / DoT. Buff skills do NOT get their own sound (shared buff sound, below).
3. Write a short design line per skill (the weapon's identity: dagger = thin fast air cuts, shadow = air sucked in + dark
   whoomps, poison = hiss + bubbles). Each skill = `skill(slot, id, title, total_s, [(layer, time_s, gain)...], design, timing)`.
   Impacts land exactly on the hit times; swishes peak on the contact. Max 2-3 layers per moment. The generic hit thud
   already plays on every damage number, so the skill file carries the identity + a light impact accent only.
4. Master (already in the script): HPF 80, LPF 7k, shelf -3 dB @3k, comp 3:1, small room 10 %, peak -3 dBFS, limiter,
   **re-cap the peak to -1.5 dBFS after pedalboard's Limiter** (it adds make-up gain).
5. Run and open the preview for the user:
   ```
   .venv/Scripts/python.exe scripts/<weapon>_skill_sounds_v1.py
   .venv/Scripts/python.exe scripts/preview.py output/<weapon>_skills_v1 --open
   ```
6. User feedback -> new version (`_v2`...), keep old rounds. Repeat until OK.

## 4. Put an approved sound in the game
1. Copy the WAV to `Assets/Audio/<Weapon>/<SkillId>_Skill.wav` (buffs: `Assets/Audio/Buff/`). The folder must be an approved
   upload folder in Studio (Assistant Settings -> MCP Permissions).
2. Upload with the Studio MCP `open_cloud_invoke`: `POST /assets/v1/assets`, assetType `Audio`, creator userId `3891890328`,
   then poll the returned operation until it has the asset id.
3. Add to `ReplicatedStorage.Shared.Config.Sounds`:
   `<SkillId>_Skill = { Id = "rbxassetid://<id>", Volume = 0.7-0.8, Role = "skill", Phase = "full" }` (comment: what it is, source = procedural).
   That is all: `SoundClient` plays it automatically on the skill's `"<SkillId>Cast"` SkillFX event.
4. Rebuild the loading-screen list if ids were added in code (not needed for Config.Sounds, it is read live):
   Edit mode `require(game.ServerStorage.PreloadListBuilder:Clone()).Build()`.
5. Test in Play (cast the skill, check sync), start a fresh Play for the user, remind Ctrl+S.
6. **Moderation**: new audio is "Reviewing" for a while and silent until approved. Check:
   `GET /assets/v1/assets/<id>?readMask=moderationResult` -> `Approved` / `Reviewing` / `Rejected`.
7. Update `tools/design/skills_data.py` (COMMON_SOUND / skill rows) and the board (`python tools/design/board_excalidraw.py`).

## 5. How it plays in game (SoundClient, StarterPlayerScripts)
- **Skill sounds** `playSkillSound(key, caster, speed)`: SkillService fires `<id>Cast` with `Speed = 1 / castFactor`
  (Combat Speed for physical skills, Cast Speed for magic). The sound gets `PlaybackSpeed = speed` and a
  `PitchShiftSoundEffect` with `Octave = max(0.5, 1/speed)` -> **the sound shortens with the skill automatically and keeps
  its pitch up to x2 speed** (Roblox's minimum octave is 0.5). Parented to the caster's HumanoidRootPart, roll-off 15-120.
- Fresh Sounds take ~0.35 s to load, so skill sounds are cloned from preloaded templates (`SkillSoundTemplates`); if a clone
  is still loading it starts at `TimePosition = elapsed * speed` (catch-up, stays in sync).
- **Buff sound** (every class, every buff skill): `Config.HitSoundVariants.Buff = {"Buff_Activate", "Buff_Activate_2"}`
  played at random, max 2 of the same in a row, 0.3 s debounce per caster.
  Buff with a `Move` -> plays on the skill id event; buff without -> on `<id>Cast` after `HitDelay / Speed`.
- The loading screen (`ReplicatedFirst.LoadingScreen`) preloads every Config.Sounds / Config.Music id at start.

## 6. What exists (2026-12-04)
| Sound | File | Asset id | Notes |
|---|---|---|---|
| Buff_Activate | `Assets/Audio/Buff/Buff_Activate.wav` | 97765936129894 | v11 C "bubbles rising only" (user pick), Approved |
| Buff_Activate_2 | `Assets/Audio/Buff/Buff_Activate_2.wav` | 86185843855857 | v11 D "bubbles, denser", Approved |
| ShadowStab_Skill | `Assets/Audio/Dagger/ShadowStab_Skill.wav` | 100662246257881 | Approved |
| DancingBlades_Skill | `Assets/Audio/Dagger/DancingBlades_Skill.wav` | 99514034374943 | |
| FadeStep_Skill | `Assets/Audio/Dagger/FadeStep_Skill.wav` | 126358926972030 | |
| NerveStrike_Skill | `Assets/Audio/Dagger/NerveStrike_Skill.wav` | 105163564105870 | |
| VenomCyclone_Skill | `Assets/Audio/Dagger/VenomCyclone_Skill.wav` | 91600712355471 | |
| SmokeVeil_Skill | `Assets/Audio/Dagger/SmokeVeil_Skill.wav` | 84566756283134 | |
| Hemorrhage_Skill | `Assets/Audio/Dagger/Hemorrhage_Skill.wav` | 122594728868474 | |
| UmbralFlash_Skill | `Assets/Audio/Dagger/UmbralFlash_Skill.wav` | 81992430653127 | Approved |
| SomersaultVolley_Skill | `Assets/Audio/Bow/SomersaultVolley_Skill.wav` | 78419216187183 | Bow, Reviewing at upload |
| ArrowRain_Skill | `Assets/Audio/Bow/ArrowRain_Skill.wav` | 135936506423531 | |
| EvasiveRoll_Skill | `Assets/Audio/Bow/EvasiveRoll_Skill.wav` | 92777803931493 | |
| PinningShot_Skill | `Assets/Audio/Bow/PinningShot_Skill.wav` | 113106483690505 | |
| BarbedVolley_Skill | `Assets/Audio/Bow/BarbedVolley_Skill.wav` | 102627785856235 | |
| MirageStep_Skill | `Assets/Audio/Bow/MirageStep_Skill.wav` | 115363637007725 | |
| SerratedArrow_Skill | `Assets/Audio/Bow/SerratedArrow_Skill.wav` | 127669848415286 | |
| ShockwaveArrow_Skill | `Assets/Audio/Bow/ShockwaveArrow_Skill.wav` | 96287358027539 | |

Buff-sound history (what the user disliked): v6 shrill (centroid 9.6 kHz) -> v7 "too sharp" -> v8 too long / noisy wash ->
v9 short like the hits, #4 "glow + bubbles rising" liked -> v10 brighter light variants -> v11 removed the knock at the
start (cloth fwomp) -> user picked bubbles only (C) + denser bubbles (D).

## 7. Next
- Dagger DoT tick sounds (Venom Cyclone, Hemorrhage) - not made.
- Bow: 8 non-buff skill sounds DONE 2026-12-04 (`scripts/bow_skill_sounds_v1.py`, draw creak v2 = dry fibre ticks, v1 sounded like a fart). Arrow Rain's patter shortens with Combat Speed but the rain itself lasts 4.5 s.
- Skill sounds for the other 5 weapons (Axe/Greatsword, SwordShield, Spear, Staff, Grimoire), one weapon at a time.
- Debuff sound = low / dark (opposite of the buff). Not made.
- The generic `play()` (hits etc.) still creates fresh Sounds; may lag the same ~0.35 s on first use (the loading screen now preloads the ids, which should help).
