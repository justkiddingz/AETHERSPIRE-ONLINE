---
name: feedback-skill-completeness-checklist
description: "Run this checklist BEFORE saying any weapon's skills are done - user 2026-12-05 scolded repeated forgetting (spear buff emblem over head, buff-bar icons, stiff CastLock, arena test)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T13:43:14.454Z
---

User 2026-12-05: "ทำไมนายถึงลืมบ่อยขนาดนี้? เช็คทุกสกิลทั้งหมดแล้วจดเป็นมาตรฐานไว้อีกรอบ". I shipped the Spear skills without the buff emblem over the head, without buff-bar icons, with long stiff CastLock, and earlier tested off the arena.

**Checklist per skill (all must be true before "done"; list gaps honestly):**
1. Config: Skills def (DisplayName, Desc, MPCost, Cooldown, UnlockLevel, Type, Move), Animations entry whose Move exists in SwordMoves, SkillsLive, DefaultLoadouts.
2. Server handler (SkillService / weapon module) + damage numbers + status.
3. Client VFX with real Blender meshes (5 stages), strike-synced; no leftovers from other weapons.
4. **Buff skills: emblem over the head (feet + 10.6, faces camera, 3 turning frame layers, no wings) + a rune/ring pulse at feet + BuffBarClient icon entry (img asset id, untilAttr)** - Staff/SwordShield/Dagger/Bow have it; Spear still missing.
5. **CastLock = last hit time + ~0.05** (no stiff walk-lock after the skill; basic attacks still allowed). Travelling skills use NoSpeedScale so the move is not shortened by Combat/Cast Speed.
6. Skill icon in the skill bar (3D render, asset-art-direction) + game icon.
7. Sound: signature per skill, but the USER picks each sound one at a time - list as pending, never invent.
8. Test on Workspace.DevArena with REAL key presses (UseSkill:FireServer does not run the client dash), measure with sampling, screenshot, check console.
8b. **Holding left click must keep attacking after ANY skill ends** (user 2026-12-05, spear): shared safety net in `CombatClient` (`holdWanted` re-arms `attackHeld` while the button is physically down; release stops it). Test: hold LMB, press a skill, swings (`Remotes.AttackFX` events) must resume, and stop on release. Root cause of the original report NOT reproduced with simulated input - ask for the exact skill if it recurs.
9. Save place, fresh Play, sync tools/sheets/tables.json + board, update docs.

**Audit 2026-12-05 (live Config):** no skill has sound yet except Dagger ShadowStab/NerveStrike/Hemorrhage/FadeStep/SmokeVeil (+ some); Spear KeenPoint/Tailwind/StormAvatar + Bow RapidFire/RicochetShot have no buff-bar icon; stiff CastLock (> last hit + 0.5) still on SwordShield ShieldBash/SanctifiedCleave/Consecration/BastionSlam/SecondWind, Dagger DancingBlades/VenomCyclone/UmbralFlash/ShadowDance, Bow ArrowRain/SnipersFocus; Bow variants (StormNova, PiercingGale, TripleBolt...) have no Move (likely unused alt roster - confirm).

**How to apply:** open this list at the start of every skill task and again before reporting. Related: [[feedback-skill-build-method]], [[feedback-anim-vfx-standard]], [[feedback-test-on-arena]].
