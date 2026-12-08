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
- Skill sounds: all weapons done except Grimoire (see section 8).
- Debuff sound = low / dark (opposite of the buff). Not made.
- The generic `play()` (hits etc.) still creates fresh Sounds; may lag the same ~0.35 s on first use (the loading screen now preloads the ids, which should help).
| ShieldCharge_Skill | `Assets/Audio/SwordShield/S1B_Stomp_ShieldCharge.wav` | 90084361786726 | SwordShield, heavy B set (user 2026-12-05), Reviewing at upload |
| RadiantSmite_Skill | `Assets/Audio/SwordShield/S2B_Warm_RadiantSmite.wav` | 138558747384703 | |
| ShieldBash_Skill | `Assets/Audio/SwordShield/S3B_Double_ShieldBash.wav` | 130060538003460 | |
| SanctifiedCleave_Skill | `Assets/Audio/SwordShield/S4B_Ring_SanctifiedCleave.wav` | 138520373276870 | |
| Consecration_Skill | `Assets/Audio/SwordShield/S5B_Dust_Consecration.wav` | 92140569033762 | |
| BastionSlam_Skill | `Assets/Audio/SwordShield/S6B_Quake_BastionSlam.wav` | 101731783836650 | |
| HoldTheLine_Skill | `Assets/Audio/SwordShield/D1B_Stone_HoldTheLine.wav` | 84857413840479 | |
| GuardedRetreat_Skill | `Assets/Audio/SwordShield/D2B_Scuff_GuardedRetreat.wav` | 101958630430557 | |
| SwordShield_Slash1 / Slash2 / Bash (basic combo) | `Assets/Audio/SwordShield/B1B / B2B / B3B` | 94254088053882 / 126034128141844 / 129249420712392 | impact at 0.20 s in file, started at StrikeAt - 0.18 s |
| GaleLunge_Skill | `Assets/Audio/Spear/S1B_GaleLunge.wav` | 78521553603186 | Spear, heavy B set (2026-12-05), Reviewing at upload |
| CycloneSweep_Skill | `Assets/Audio/Spear/S2B_CycloneSweep.wav` | 75869131306101 | |
| PinningThrust_Skill | `Assets/Audio/Spear/S3B_PinningThrust.wav` | 122681944335849 | |
| RazorGale_Skill | `Assets/Audio/Spear/S4B_RazorGale.wav` | 128144493408327 | |
| RendingFlurry_Skill | `Assets/Audio/Spear/S5B_RendingFlurry.wav` | 87678034405989 | |
| Skyfall_Skill | `Assets/Audio/Spear/S6B_Skyfall.wav` | 93929236758134 | |
| WindVault_Skill | `Assets/Audio/Spear/D1B_WindVault.wav` | 82009723481476 | |
| GaleWall_Skill | `Assets/Audio/Spear/D2B_GaleWall.wav` | 100636137924745 | |
| Spear_Thrust1 / 2 / 3 (basic combo) | `Assets/Audio/Spear/B1B / B2B / B3B` | 134411848781033 / 124522248252773 / 125025749117987 | impact 0.20 s in file, started at StrikeAt - 0.18 s |
| AetherOrb_Skill | `Assets/Audio/Staff/S1B_AetherOrb.wav` | 128267088896872 | Staff, heavy B set (2026-12-05), Reviewing at upload |
| RimeNeedle_Skill | `Assets/Audio/Staff/S2B_RimeNeedle.wav` | 120018173607694 | |
| IceShackle_Skill | `Assets/Audio/Staff/S3B_IceShackle.wav` | 104713728664999 | |
| ArcaneComet_Skill | `Assets/Audio/Staff/S4B_ArcaneComet.wav` | 76670227304516 | |
| Blizzard_Skill | `Assets/Audio/Staff/S5B_Blizzard.wav` | 125558388213816 | |
| GlacialSlam_Skill | `Assets/Audio/Staff/S6B_GlacialSlam.wav` | 126675908310303 | |
| FrostBarrier_Skill | `Assets/Audio/Staff/D1B_FrostBarrier.wav` | 123909418395366 | |
| BlinkAway_Skill | `Assets/Audio/Staff/D2B_BlinkAway.wav` | 71277503285348 | |
| Staff_OrbLight / OrbCurve / OrbBig (basic combo) | `Assets/Audio/Staff/B1B / B2B / B3B` | 90430392395316 / 102232250439583 / 126875104811196 | release 0.20 s in file, started at StrikeAt - 0.18 s |

## 8. Greatsword (2026-12-06) - all new
- Old Sword_* / Axe-era sounds deleted; archived in `Assets/Audio/_retired_greatsword/`. v1/v2 basic sets rejected (v2 shrill, tones did not match the real swings). **Rule: look at the real skill/swing in a video of the live game BEFORE writing sound; keep one voice for a weapon; LPF ~3.2 k for the Greatsword.**
- Basic combo = `scripts/greatsword_basic_sounds_v3.py` set A (Chop 85601755745176, Sweep 101450368514042, Slam 129034436827432). Impact at 0.20 s in each file (SoundClient lead 0.18 s before StrikeAt).
- Skills = `scripts/greatsword_skill_sounds_v3.py`: CinderCleave 137802466232684, SearingUppercut (Molten Twist, 2 twist beats only) 107798505387148, MagmaCrusher 131857698277924, FlameWave 88368691260693, PowerSlash (Volcanic Plunge) 125427361026577, LeapSlam 92307898650561, GreatParry_Skill 94271884260417 + GreatParry_Counter 135219312839632 (dash-in counter, event `GreatParryCounter`), SanguineBulwark 74946279784747. Buffs use the shared buff sound. wavs: `Assets/Audio/Greatsword/`.
- **User rule: produce ALL of a weapon's skill sounds in one go**, listen once, then put all in game.
- Done for: Daggers, Bow, SwordShield, Spear, Staff, Greatsword (all in `Config.Sounds`). Grimoire not started. Still missing: DoT tick sounds, debuff sound.

## 9. Mining (2026-12-07)
- `scripts/mining_sounds_v1.py`: user picked **H1 = pickaxe strike** (`Assets/Audio/Mine/MineHit.wav`, 118699492584737) and **H2 = ore breaking** (`Assets/Audio/Mine/MineBreak.wav`, 129175253531034). Both "Reviewing" at upload.
- `Config.Sounds.MineHit / MineBreak`; played by `MineClient` at the ore (not SoundClient): strike on every pickaxe landing (speed 0.95-1.05 at random), break when the ore is depleted.

## 10. All weapons remade for the rework themes (2026-12-08) - the current sounds
- User: "design all weapon sounds anew to match the themes and moves, put them in the game, I will test" (one-time go-ahead without the listening page; waiting for the in-game verdict).
- `scripts/rework_sounds_v1.py` (78 sounds, one voice per weapon; re-render one weapon with its name as argument, but run it with no argument before packing) -> `output/rework_v1/<Weapon>/`.
- `scripts/rework_atlas.py` -> `Assets/Audio/Rework/<Weapon>_Rework.wav` + `regions.json` + `asset_ids.json`: **one upload per weapon**; `Config.Sounds` entries carry `Start` / `Length` and `SoundClient` plays that PlaybackRegion. All 7 Approved.
- Every weapon (Grimoire too) now has 3 basic-attack sounds (`BASIC_KEYS` in `SoundClient`, strike at 0.20 s). Buffs still use the shared buff sound.
- Changing one sound = edit the script, run both scripts, upload that weapon's file again, update its id AND all its `Start` / `Length` rows in Config.
- **Old weapon sounds were removed (user 2026-12-08)**: from Config, from `SoundClient` (legacy placeholder sounds too) and their WAV files / listening rounds from the repo. Sections 6-8 are history; the files they name no longer exist (git history and `ServerStorage.Backup_BeforeReworkSounds_2026-12-08` still hold the old versions).

## 11. v1 REJECTED, v2 waiting for the user's ears (2026-12-08)
- User on section 10: the bow shot "still sounds like an instrument", "not like this any more", redo every sound. Cause: v1 layers used sine partials (thud, wood, chain, glass), a plucked-string model for the bowstring and high-Q ringing bands = notes / bells / drums / metal, which the rules at the top forbid. It also skipped the listening step.
- **Hard rule for any new layer: noise or foley sources only. No `np.sin` oscillators, no string models, moving-band Q about 2.5 or lower.** "Design all and put them in the game" still means: make them all, then let the user listen first, unless they say again to skip listening.
- v2: `scripts/rework_sounds_v2.py` (skills + Grimoire basics, tone-free) + `scripts/rework_listen_v2.py` (basics of the other 6 weapons = the recipes the user had picked before) -> `output/rework_v2/_listen/index.html`. **Not in the game yet** (the game still plays v1). After the user's OK: point `rework_atlas.py` at `rework_v2`, upload per weapon, update ids and Start / Length rows in Config.

## 12. v2 IN GAME (2026-12-08, place v1009)
- User: "put the sounds in". Uploaded one file per weapon (ids in `Assets/Audio/Rework/asset_ids.json`), `Config.Sounds` Start / Length rows updated, preload list rebuilt. Not tested in Play (user in a hurry). Pipeline: `rework_sounds_v2.py` -> `rework_listen_v2.py` -> `rework_atlas.py` -> upload -> Config.

## 13. Floor 1 monsters (2026-12-09, in game v1038+)
- `scripts/f1_monster_sounds_v1.py` (27 foley sounds: alert / attack / death per monster + Rotboar charge + spore / rock impact;
  no idle or hurt cries) -> listening page `output/f1_monsters_v1/index.html`; user: "put them in the game".
- `scripts/f1_monster_atlas.py` -> `Assets/Audio/Monsters/F1_Monsters.wav` (one upload, 100680522114319) + `regions.json`.
- `Config.Sounds["F1<Monster>_<What>"]`; played by the block at the end of `SoundClient` from the monster's attributes
  (AlertAt / AttackAt / ShotAt / Dead); melee blow sits at 0.45 s in the file. Projectile impact: `SoundClient.MonsterShotHit`.
- Changing one sound = edit the script, run both scripts, upload again, update the id and every Start / Length row.


## 14. Floor 2 monsters (2026-12-09, in game v1043)
28 sounds: `audio_research/scripts/f2_monster_sounds_v1.py` -> `f2_monster_atlas.py` -> `Assets/Audio/Monsters/F2_Monsters.wav`
(asset 112805713836701, `Config.Sounds.F2<Monster>_<Alert|Attack|Death|Heavy|Impact>`). Straight into the game at the user's request
(no listening page). Heavy files are timed from the start of the red warning, so change them if a wind-up time changes.
Not yet heard by the user (asset was still in moderation review at upload).

## 15. Ninja dagger (2026-12-09, in game v1060)
`audio_research/scripts/dagger_ninja_sounds_v1.py` (3 basic + 8 skills, foley only, matched to the new beats) -> listening page `output/dagger_ninja_v1/index.html` + `Assets/Audio/Rework/Daggers_Ninja.wav` / `regions_daggers_ninja.json` (asset 122014560287234). Straight into the game at the user's request; not yet judged.
