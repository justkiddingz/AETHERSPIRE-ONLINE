---
name: asset-pipeline-split
description: "Aetherspire Online asset tool split — Blender for monsters/weapons/skill VFX meshes, Roblox Studio for maps"
metadata:
  node_type: memory
  type: project
  originSessionId: df67483f-9fec-40cd-ae6b-a4dd40b42e57
  modified: 2026-11-30T16:50:05.746Z
---

User (2026-11-30) wants Blender used for monsters, bosses, weapons, armor, characters, skill effect meshes; maps/terrain can be built in Roblox Studio if sufficient — Claude was given authority to decide the split. Blender 5.3 installed at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.

2026-11-30: user chose quality over speed — do Blender assets one at a time, detailed, starting with a style sample (sword + Power Slash FX + dash FX) for approval before maps. Pipeline: Python script `Assets/Blender/scripts/style_kit.py` run headless -> GLB + preview PNGs -> Open Cloud upload (needs upload dir approved in Studio Assistant Settings -> MCP Permissions) -> normalise into ReplicatedStorage.Assets.{Weapons,FX}. One material per mesh; colours/Neon set in Studio.

Update 2026-11-30: user found my Blender sword/VFX ugly; switched to Creator Store assets (textured low-poly sword pack, particle-based slash VFX recoloured cyan) as both in-game assets and style reference. Animations: Studio `generate_animation` (AI, prompt must be user's words) — clips come out ~3-6 s and slow, so trim with StartAt + speed up; config in `Config.Animations`. Store animations can't be used (must be owned by place owner). UPDATE: AI anims aren't prop-aware — user said sword swings "look like punching" and some used the LEFT hand. Replaced with hand-authored procedural keyframes (`ReplicatedStorage.Shared.SwordMoves`, drives Motor6D.Transform in Stepped; wrist X ~-75 makes the blade continue the arm line). Always verify which hand moves + blade tip path numerically. Testing gotcha: MCP execute_luau `require` gets a SEPARATE module instance from the running game (server and client), so live-editing module tables / calling module functions from tests doesn't affect the game. Solve poses with pure forward kinematics (Motor6D C0*T*C1^-1 chain) instead of live trial-and-error. User disliked background music (removed; Config.Music = {}).

2026-11-30: upload dir approved (first upload: Thornback Bear asset 128297355632589). Import facts: GLB arrives 1 m = 1 stud, all colours grey (set Color in Studio), Blender (x,y,z) -> Roblox (-x, z, y) (front -Y -> -Z). Don't export objects animated to scale 0 (they import collapsed) — export with animation off. Multi-part monsters are animated client-side in code from Blender pose tables (MonsterVisualClient), not Blender animations.

2026-11-30: user approved my self-designed Blender **Ember Greatsword** (greatsword_lowpoly.py, asset 117264214995804); it is now Assets.Weapons.Sword (old Flint sword moved to ServerStorage.AssetPreview.Sword_Flint). Weapon template rule: Model, PrimaryPart "Grip" (invisible 0.2 part) where the right hand holds it; Grip +Y = toward the blade tip, **guard along Grip X**, flat of the blade facing Grip Z (otherwise swings go flat-first). Blade should run about 0.5–4.4 studs along Grip Y (the blade trail is hard-coded to that). Use 2.85 studs/m.

2026-11-30: map BUILDINGS also come from Blender now (village_lowpoly.py kit: one object per colour per building, layout done in Blender, 31 m = 90 studs village). In Studio: meshes CanCollide=false + invisible Collision boxes; lights/particles live in Studio (Blender lights don't export), driven by tags DNLight / NightNeon / NightWindow / NightParticle / Spin read by WorldFXClient (day/night cycle: Shared.DayNight + DayNightService, /time N). Glow pieces that must animate separately need their own colour key (e.g. aetherRunes) so they become separate objects.

**Why:** Blender gives better custom models than Roblox parts; maps are blocky modular and Studio suffices.
**How to apply:** Still design-phase only — no development until user explicitly permits. See [[design-phase-no-dev]].

**Check an upload's moderation:** open_cloud_invoke GET `/assets/v1/assets/<id>?readMask=moderationResult,state` (scope asset:read)
-> moderationState Reviewing / Approved / Rejected. Buff_Activate 97765936129894 + _2 86185843855857 = Approved 2026-12-04 (~10 min).
Skill sound drafts live in audio_research/ (dagger: scripts/dagger_skill_sounds_v1.py + foley.py), user listens before anything goes in game.
