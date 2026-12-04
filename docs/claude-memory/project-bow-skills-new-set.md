---
name: project-bow-skills-new-set
description: "Bow skills are being rebuilt ONE at a time (user 2026-12-04, after daggers); S1 Somersault Volley approved; where the code lives"
metadata:
  type: project
---

User 2026-12-04 chose bow before spear; roster = the board draft (topic 11, Bow), dagger METHOD ([[feedback-skill-build-method]]).
User wants ONE skill at a time: Blender preview -> game + VFX -> wait for OK -> next ("ลองทำแค่ s1 อย่างเดียวก่อน").

- S1 **Somersault Volley** (approved "เยี่ยมแบบนี้แหล่ะ"): THE bow dash skill - sprint in, back-flip away, 3 shots in the air
  (HitTimes 0.38/0.44/0.50), big energy-orb arrows, shot 3 biggest. Renamed from "Piercing Shot" (user: name didn't fit a dash).
- Code: Blender `bow_skills.py` -> `Shared.BowSkillMoves` (move BowFlipShot; Travel/Retreat/Lift in SwordMoves BOW_RUN);
  Config `bowSkill(...)` block after the daggers (Config.SkillsLive.Bow = true, old bow skills marked `Retired`, Loadout skips them);
  server `Modules.BowSkills`; VFX `StarterPlayerScripts.BowSkillClient`. travelMove in SkillFXClient supports `Retreat` + `NoBladeTrail`.
- A1 **Arrow Rain** in game (pose OK'd; sky shot = string hand at RIGHT jaw, never along the line from the left shoulder -> hand crossed behind the back). Rain 4.5 s, tick 0.5 s (server loop); user wants per-arrow WATER RIPPLES and an archery-looking area edge (arrowheads), NOT magic circles/thorns. Awaiting user verdict.
- DEV toggle "All skills on bar" (DevAllSkills) added for testing.
- BASIC attack VFX v4 approved 2026-12-04 ("โอเคแบบนี้แหล่ะ"): S1 arrow at ~0.5x (finisher 0.68x) in S1's dark navy colours, tracer trail, bow-tip scope while drawing, arrowhead star flash, fat pierce needles/streaks, finisher ground ripple; NO target scope, NO broken-arrow shards (code kept, off).
- D1 **Evasive Roll** APPROVED 2026-12-04 ("แบบนี้ดีแล้ว"): low tucked BACKWARD roll (not S1's high flip), back = HALF the bow Range (user rule; SwordMoves BOW_RUN.BowRoll reads Config.Weapons.Bow.Range/2), IFrames 1.5 s from HitDelay 0.14, NO buff (same as dagger evades - user confirmed), loadout slot 5. VFX: blue ribbons tracing the roll, flare+ripple at the push-off spot, landing ripple+dust, sky Highlight outline for the iframes.
- Next in board order: B1 Hawk Eye, then S2, A2... Wait for the user's go before each. Sounds: none yet, one at a time ([[feedback-sounds-one-at-a-time]]).

2026-12-04 B1 Hawk Eye IN GAME (awaiting user OK): move BowHawk (raise bow upright over the head - user lowered it twice; NOT a wing-from-back effect, user rejected that), emblem = hawk silhouette only (slim body, big upswept wings, no backing disc / no spiky rays) asset 100011757186384 -> Assets.FX.HawkEyeEmblem (Hawk + Aura), hawk_emblem.py. In game: sky-blue hawk (white vanished on the sky) + blue/deep outline layers, misty particles round it, 3 turning rings like Arrow Rain (user asked). Buff: CritBonus 0.2 + RangeMult 1.2 (attrs RangeMult/RangeMultUntil used by CombatService.weaponOf, BowSkills reach(), CombatClient, SkillFXClient approachRange), BwHawkUntil = sky eyes + buff bar 🦅. Loadout slot 4.

2026-12-04 S2 Pinning Shot IN GAME (Blender pose approved "ใช่แบบนี้เลย"; VFX awaiting user look): move BowPin = deep canted crouch, FIVE rapid shots
(user: "ยิงหลายๆครั้ง ลูกออกหลายรอบตามๆกัน", not one fan release) HitTimes 0.30/0.38/0.46/0.54/0.62, each arrow stakes a ring spot round the
target's feet, last one stuns 1.5 s; stakes stay for the stun then shatter. DamageMult 1.4, MP 12, CD 12, loadout slot 3. Preview arrows: pin_preview.py.
Board plan order after S2: A2 Barbed Volley, B2 Rapid Nock, D2 Mirage Step, S3 Serrated Arrow, A3 Thunderflash Volley, B3 Sniper's Focus.
S2 update (2026-12-04): leg lock = light VINES coiling up the legs (pin_vines.py -> asset 112733832262456 -> Assets.FX.PinVines, 5 growth
bands), user liked it. Arrows = S1 arrow via shared BowSkillClient.flyArrow(from,to,P,through,onArrive,deco); Pinning uses P=0.6 + deco
"PinArrowVine" (arrow_vine.py -> asset 110542879637694: 2 vine spirals that spin + POINTED faceted tip replacing the round head, user asked).
Stun 5 s. Awaiting the user's in-game look.

**A2 Barbed Volley (2026-12-04, in game, awaiting user feedback):** user chose AoE 120 deg fan + "วนยิง 3 รอบ".
Move BowBarbed (bow_skills.py, 1.75 s): 3 sweeps L->R / R->L / L->R, 7 S1 arrows each (P 0.55), shots from Config ShotTimes
{0.30,0.64,0.98} + 0.04 s. Studio Shared.BowSkillMoves builds BowBarbed from 13 sweep poses (sweeps repeat) instead of the
full export. Server BowSkills.BarbedVolley: axis fixed at cast, cone ConeAngle 120 / Range 22, 3 volleys (HitTimes 0.42/0.76/1.10),
DamageMult 1.5 split, bleed status "Barbed" (NOT "Bleeding" = dagger aura) 0.25 x 8 s. Client: barb stubs stuck in each hit
monster (max 3), flash every 1 s tick, crumble when "Barbed" ends. Not on the default loadout (DEV all-skills bar to test).

**B2 Rapid Nock (2026-12-04, in game, awaiting user OK):** move BowRapid (reach over right shoulder, pull 2 light arrows, nock at 0.52),
+30% attack speed 15 s, MP 12, CD 25. Emblem = twin arrows (3 slanted feather strokes each) + speed lines inside the Hawk Eye frame
(asset 117966971950410 -> Assets.FX.RapidNockEmblem; in game the arrows are light blue with a DEEP navy outline copy behind, otherwise they vanish on the sky).
Bowstring glows sky blue during the buff (BwRapidString sleeve on WeaponVisual.String; user said "นายลืมปะ" when I forgot it), double nock flash on basic shots. Board updated.

**D2 Mirage Step (2026-12-04, in game, awaiting user OK):** user chose a SIDESTEP (not a 2nd roll): move BowMirage (bow_skills.py, glide 4 studs LEFT,
bow stays on target; SwordMoves BOW_RUN.BowMirage Sideways=true -> SkillFXClient travelMove to the left). Mirage = frozen clone of the archer
(solid deep blue SmoothPlastic + Highlight; Neon = shapeless blob, ForceField = too faint "เงาจางเกินไป") on the old spot; MonsterService.SetDecoy:
monsters targeting the caster chase/attack it (4 s, first hit shatters it). NOT invulnerable (user: would dodge boss skills) -> EvadeChance 0.4 /
EvadeUntil 4 s rolled in PlayerService.DamagePlayer ("MISS" number, DamageNumbers.Miss.Text); DamagePlayer arg 5 `undodgeable` for future boss signatures.
Blender preview ghost: mirage_preview.py. Test note: user_keyboard_input blacks out the Studio 3D view (click the world to restore).
**D2 revised (user 2026-12-04):** no invulnerability, no evasion buff (removed EvadeChance/buff icon; PlayerService still has the generic
EvadeUntil/EvadeChance roll + `undodgeable` arg + "Miss" damage number, unused). Dash = long side dash to the LOCKED target's left flank
(v2 user: "ใกล้กว่าระยะยิงนิดเดียว" = lands bowRange - FlankRangeMargin 3 = 23 studs from it, FlankMax 32, SideNoTarget 10; SkillFXClient Sideways branch), then faces the target. PvP rule for later (PvP not built):
players who had the archer locked get their lock moved onto the mirage (they can re-click the real archer).

**S3 Serrated Arrow (2026-12-04, in game, awaiting user OK):** Blender move BowSerrated (bow_skills.py, deep draw + hold + recoil, COMBO idx 8)
+ preview serrated_preview.py (approved; Blender preview range must be set to the move's frames 768-1164 or the user sees an old move).
Game: Config SerratedArrow (DamageMult 2.4, DotDamage 0.35 x 5 s status "Serrated", MP 16, CD 12, Range 26), BOW_RUN.BowSerrated recoil skid,
Assets.FX.SerratedHead (Studio-built saw head deco), BowSkillClient S3 block: 1.5x S1 arrow + saw head, stuck short arrow (~4 studs)
follows the target, jerks on each "Serrated" DamageNumber tick, snaps at the end. Monsters don't physically rock back (monsters only get stunned).
Test note: character-select PLAY clicks stopped registering -> test via Remotes.Account:InvokeServer("Play", 1) + hide CharacterMenu.

## A3 Shockwave Arrow (2026-12-04, in game; replaces lightning "Thunderflash Volley")
- Blender: bow_skills.py BowShock (Strike 0.50, aim ~35 deg up) + shock_preview.py; block = Assets/Blender/BowSkills/shock_block.lua.
- Config ShockwaveArrow: Order 6, Lv 30, HitDelay 0.5, FlightTime 0.45, Radius 9.5, DamageMult 1.8, StunDuration 5.
- Server BowSkills.handlers: landing point = target (else 16 ahead), damage+stun all enemies in Radius after flight; sets model attr StunStyle="BowArrows".
- StunFXClient skips its yellow stars when StunStyle is set; BowSkillClient draws 3 small circling arrows instead.
- User: ground wave should last ~1 s (NOT the whole stun) - "คลื่นจบไวเกิน" fixed by slowing the rings.

## B3 Sniper's Focus (2026-12-04, in game, awaiting user OK) - LAST of the 11 bow skills
- User chose my option 1 "sniper stance" (Hawk Eye already = crit chance + range): BwSniperUntil 20 s; standing STILL (horiz speed < 1.5)
  = +50% crit damage (Enemies.SniperState + crit roll in Enemies.Damage) and basic arrows PIERCE (CombatService.shootArrow: enemies on the
  line 12 studs past the target, 2.5 wide, 60% dmg); moving = 40% of the crit bonus, no pierce. Config SnipersFocus (Order 9, Lv 35, MP 18, CD 40).
- Move BowSniper (bow_skills.py, kneel right knee, level aim, Strike 0.56) -> Shared.BowSkillMoves (block sniper_block.lua).
- Emblem = scope reticle (sniper_emblem.py) -> asset 87581751738661 -> Assets.FX.SniperFocusEmblem (Reticle + Aura) in the standard frame.
- BowSkillClient B3 block: aim line from the eye, emblem, feet ring (bright = still), crit streak (target attrs SniperCritAt/SniperCritBy).
- HUD icon 120196269006358 (bow_buff_icons_3d.py renders all 3 bow buffs). Sounds: none yet.
