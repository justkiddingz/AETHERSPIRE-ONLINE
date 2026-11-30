---
name: progress
description: "Aetherspire Online build progress log — what exists in the Studio place, what is in progress, what's next. Read first when resuming work."
metadata:
  node_type: memory
  type: project
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-11-30T14:58:13.021Z
---

# Aetherspire Online — Progress (updated 2026-11-30, after bow work)

Studio place: "AETHERSPIRE ONLINE" placeId 125960142708655, universe 10779974869, owner userId 3891890328.
Everything is built directly in Studio via MCP (no Rojo/git). Prototype Phase 1 approved. See [[design-decisions]], [[game-brief-summary]], [[asset-pipeline-split]], [[restart-play-after-edits]], [[progress-log-on-command]].
Workflow rules: after each change → stop Play, edit, test, then start a fresh Play for the user. User must Ctrl+S (I don't save the place). Studio-only chat cmds: /lv N, /boss, /reset. T = swap Sword/Bow.

## DONE
**Map (graybox, Workspace.Map):** Village (Floor 0, z -45..45, y0) → bridge → Floor 1 Verdant Glade (z 85..225, y3, 12 spawns Slime/Boar) → bridge → Boss arena (0,6,315 r50, Grovewarden) → per-player Barrier → Floor 2 stub. Warp pads. Lv15 arena gate. Map still blocky (to beautify later).

**Server (ServerScriptService):** Main (Remotes: SetTarget, ChangeWeapon, Notify, DamageNumber, UseSkill, SkillFX, DashFX, AttackFX, FreeAttack, ArrowFX). Modules:
- PlayerService: level/EXP/HP/MP, regen, chat cmds, SetGuard / AddInvulnerability (parry, dash i-frames), DamagePlayer(player, amt, sourceModel).
- CombatService: server-authoritative attacks; sword 3-hit combo; free attack toward mouse; attack-speed system (AttackSpeed(), AddAttackSpeedBuff(); interval & windup ÷ mult; mult sent in AttackFX); bow = shootArrow → ArrowFX + damage on arrival; weapon draw/sheathe (5s), mountWeapon (template attr Hand="Left" → LeftHand), quiver on UpperTorso, BACK_OFFSET for sword/bow.
- MonsterService, BossService (Grovewarden 4000 HP, Ground Explosion telegraph, 15 min respawn), GateService.
- SkillService: aimDir (locked target > client mouse dir > facing), aimPoints (client mouse ground point), groundPoint raycast; handlers PowerSlash, ChargeSlash(=Flame Wave), LeapSlam, Parry, RapidFire, ArrowShower; onDashFx allows N dashes per cooldown window (charges) + i-frames.
- DebugDraw: TEMP hitbox drawing (Config.Debug.ShowHitboxes=true — turn OFF before publish).

**Shared:** Config (all numbers placeholder), Gates, SwordMoves (procedural Motor6D.Transform animation system; sword two-hand left-arm IK; per-weapon stance Sword/Bow with breathing; moves: SlashHorizontal, SlashRising, ChopOverhead, SpinSlash, ChargeSlash, LeapSlam, ParryGuard, Dash, BowShot, BowSky).
**Assets (ReplicatedStorage.Assets):** Weapons.Sword (Flint_Sword, RabiMaster9), Weapons.Bow ("small bent bow", RabiMaster9 bow pack 123930483180135; Grip up=limb, look=target; StringTop/Bottom attachments), Weapons.Quiver (parts + 4 arrows). FX.PowerSlash (cyan), PowerSlashFire, BasicSlashRed (no ring), ArrowSpikeBlue (blue small sword-VFX, used for arrows). ServerStorage.AssetPreview holds unused imports (sword pack, VFX samples, bow pack). ServerStorage.AnimRigs = AI anim rigs.

**Client:** CameraClient (iso, RMB rotate, zoom 18–45 default 38), CombatClient (click pick tolerance, hold-LMB free attack, chase, always face locked target in range, auto-face nearest monster within 25 when weapon drawn & idle & no lock, Q dash with charges per weapon, publishes DashCharges/DashMax/DashReadyAt/DashFired), HUDClient (bars, dash slot shows xN charges), SkillFXClient (hotbar per weapon keys 1-4, 0.6s input buffer, mouse aim + aimPoint sent with UseSkill, all VFX), SoundClient (licensed sfx, NO music).

**Sword (user happy):** walk 14, two-hand grip, combo 1→2→3 (3rd ×1.3), range 5, red slash wave each hit, sword on back when idle. Skills (all 2.5× dmg, fire/red VFX): 1 Power Slash (360° r10), 2 Flame Wave (instant forward wave 32), 3 Leap Slam (jump/slam, lava rocks), 4 Parry (2s invuln, 3-hit counter).
**Bow (user happy with look):** left hand, quiver + bow on back when idle, draw-to-cheek animation with glowing blue string + nocked bolt, animation speeds with attack speed. Range 20 (halved), interval 0.9, ArrowSpeed 130. Every arrow = blue "light spear" built from ALL sword-VFX particle layers streaming back + double helix + sword-style muzzle/impact bursts (Rapid Fire = ×1.5 bigger). User: "looks a bit magic but fine, keep". Skills (blue): 1 Rapid Fire (attack speed ×3 for 3s, MP12 CD10), 2 Arrow Shower (mouse/target point within 20, sky magic circle + star sparkles + dense arrow rain 5s, r8, 10 ticks = 2.5× total, MP20 CD12).
**Latest additions (after first bow log):**
- Auto-face: weapon drawn + no lock + standing still → turns to nearest monster within 25 (CombatClient autoFaceNearest).
- Stun system: Enemies.Stun(model, dur) / Enemies.IsStunned; MonsterService & BossService skip think while stunned (boss telegraph already counting still fires); model attr "Stunned" → StunFXClient (new LocalScript) shows 3 yellow stars over head. No stun resistance yet (later).
- Arrow Shower: each tick stuns 0.3s (Config StunDuration); ground lightning bolts (lightningBolt helper, deep-blue halo), vertical strikes from sky every ~5th bolt, faint storm cloud (puffs + smoke) with lightning flickering inside + sky light flashes, two counter-rotating outline magic rings under the cloud, star sparkles, ground disc + outline edge.
- Bow Range now 26 (Arrow Shower CastRange still 20).
- TESTING switch Config.Debug.NoSkillCooldowns = true → all skill Cooldown = 0 (original in OriginalCooldown). MP still consumed; dash cooldown unchanged.

**Dash:** shadow style (black afterimages/trail/smoke, LightEmission 0 for dark), i-frames ~0.37s, ~8-9 studs, CD 4; Bow has 2 independent charges, sword 1.

## PENDING / KNOWN
- BEFORE PUBLISH: set Config.Debug.ShowHitboxes = false AND Config.Debug.NoSkillCooldowns = false AND restore Config.Player HP/MP (TESTING 9999: real BaseHP 100, HPPerLevel 20, BaseMP 50, MPPerLevel 5).
- Blender lava rocks built (Assets/Blender/LavaRocks/LavaRocks.glb, script scripts/lava_rocks.py) but NOT uploaded: user must approve upload dir `C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender` in Studio Assistant Settings → MCP Permissions. In-game lava rocks are still CrackedLava blocks.
- Parry currently also blocks boss telegraph skills (conflicts with "boss skills must be dodged"); asked, no answer.
- SkillFXClient has dead code: _empoweredArrowCrescent, chargeFX (unused).
- Possible perf concern: arrow VFX heavy with many players / Rapid Fire.
- No DataStore saving. Next phases: map art, monster models, character creation, items/stats/inventory, auto hunt, more bow skills (only 2 of 4).
- Lesson: never put a `--` comment mid-line in Config (it broke bow attacks once); always playtest after Config edits.
