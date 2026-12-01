# Anim/VFX standard: technical reference

This is the companion to `SKILL.md`. Paths are relative to the repo root.

## Reference implementation: Galewind Spear basic attack (2026-12-01)
Treat this as a quality reference only; see Rule 0 in `SKILL.md`.

| Piece | Where |
|---|---|
| Spear model | `Assets/Blender/scripts/spear_lowpoly.py` → asset 122661932170785 → `ReplicatedStorage.Assets.Weapons.Spear` |
| Shared IK + export for two-handed shaft weapons | `Assets/Blender/scripts/spear_anim_common.py` |
| Stance + 3 thrusts | `Assets/Blender/scripts/spear_combo.py` → `Assets/Blender/SpearMoves/spear_combo_moves.lua` → `SwordMoves` (`SPEAR_STANCE`, `SpearThrust1/2/3`) |
| FX meshes | `Assets/Blender/scripts/spear_fx_kit.py` → asset 88904060445328 → `Assets.FX.SpearLance / SpearSpiral / SpearWindRing / SpearWindCone / SpearLeaf` |
| FX code | `SkillFXClient`: `spearThrustFX` → `galeGather` (stage 1), `galeLance` (stages 2 and 5), `galeStreaks` / `flingLeaves` / `spearTrail` (stage 3), `galeImpact` (stage 4) |
| Hook | `AttackFX` handler: `Config.Animations.<Key>.Slash` = `"Thrust"` / `"GaleThrust"` routes to `spearThrustFX`; other values go to the sword's `comboSlashFX` |
| Config | `Config.Weapons.Spear` (Range 6, Interval 0.75), `Config.Animations.SpearCombo1-3` |

Other quality references for their own identity:
- **Sword**: `sword_combo.py` (heavy cuts), `comboSlashFX` / `slashCrescent`, `cinderCleaveFX` (fire).
- **Bow**: `bow_anim_common.py` plus the per-skill scripts, and `empoweredArrow` (a real arrow mesh with lite
  particles).

## Blender side

### Rig and space
- The R15 rig was measured in Studio (`sword_combo.py`: `SIZES`, `JOINTS`, `GROUND_Y = -2.7`).
- Character space: +X right, +Y up, −Z forward, 1 unit = 1 stud.
- Signs:
  - root/waist X + = lean back
  - Y + = turn left
  - Neck X + = look up

### Anim common files
| File | What it solves |
|---|---|
| `sword_combo.py` | sword grip/tip/edge plus two-hand IK done at runtime |
| `skill_anim_common.py` | `MoveSpec`, `run_move` |
| `bow_anim_common.py` | bow in the left hand, draw hand IK, `check_draw` |
| `spear_anim_common.py` | spear grip/head/edge; **both** hands solved here (`twoHand = 0`); `slide` = left hand distance along the shaft |

- A new weapon class gets its own `*_anim_common.py` that reuses `solve_chain` / `fk` / `lua_cf`.

### Key format
- `{"t", "ease", "root": ((x,y,z),(rx,ry,rz)), "waist": (...), "rf"/"lf": (x, z, yaw, lift), <weapon placement>, "rpole"/"lpole"}`
- or `{"t", "fk": STANCE_KEY}`.

### Checks
- Tip path: print `(body_at(spec,t) @ W["Spear"] @ T(0, TIP, 0)).translation` every 0.03 s to find flips.
- IK warnings: the `warnings` list must be empty.

### Preview camera
- `look(mode="frames", frames=[...], view=[0.9,-0.55,0.2], target=[mannequin parts], shading="solid", distance≈14)`.

### Mesh scripts
- One object per colour, origin = grip.
- `export_building_glb.py` writes the GLB plus a `_parts.json` with each part's centre in metres.
  - Set `ob["dh_origin"]` when the model isn't at the world origin.
  - It now exports with `use_active_scene=True`; without that, objects from other scenes leak in.

### FX meshes
- Authored in studs, centred, axis +Z.
- `thicken()` open surfaces; keep tris low (a lance has ~50).

## Studio side

### Templates
- Weapon model: a `Grip` part (0.2, invisible) as PrimaryPart at the identity frame, with the mesh parts along +Y.
- `CombatService.mountWeapon` welds Grip to `RightHand * CFrame.new(0,-0.45,0) * Angles(-90°,0,0)`.
  - Use the `Hand="Left"` attribute for left-hand weapons.
  - Add a `BACK_OFFSET[weapon]` entry for the sheathed position.
- Imported MeshPart: `Size *= 2.85` and `CFrame = (-x, z, y) * 2.85` from `_parts.json`.
- Colours arrive grey, so set them from the palette. Glow pieces = `Neon`.

### New weapon checklist
1. `Config.Weapons.<W>` and `Config.Animations.<W>Combo1-3` (StrikeAt = move Strike) and `Config.DefaultLoadouts.<W>`.
2. `SwordMoves`:
   - add `<W>_STANCE` / `<W>_STANCE_LEGS` and the moves
   - add `STANCES.<W>`
   - two-hand runtime IK runs only for `kind == "Sword"`
3. `SkillFXClient`:
   - the stance list (`refreshStance`)
   - the `Slash` routing in `AttackFX`
4. `CombatClient`: the T cycle (`NEXT_WEAPON`).
5. `CombatService`:
   - `BACK_OFFSET`
   - the `hitVisual` exclusions
   - grep for `"Bow"` / `"Sword"` / `~= "Bow"` branches
6. Sound key in `SoundClient`, sheet tabs Weapons and Assets, and the HUD hint.

### FX code patterns (SkillFXClient)
- `prep(part, color, transparency)`: anchored, no collision or query, Neon, parented to `fxFolder` (the client
  camera).
- `alongY(pos, dir)`: frame whose +Y is `dir`, for meshes authored along +Y.
- Animate sizes and frames in **one** `RenderStepped` connection per effect, which disconnects itself.
  - Use `Tween`s only for simple fades and grows.
- Particles: `emitter(part, props)` with `TEX_LINES` / `TEX_SPARK` textures.
  - `Shape = Sphere` + `ShapeInOut = Inward` gives "gathering" effects.
  - `VelocityParallel` gives streaks.
- Physics debris (leaves) runs through one shared update loop that removes finished items.
  - Each item has velocity, `exp(-k·dt)` drag, gravity and spin.
- Light pulse: a `PointLight` tweened to 0 brightness over about 0.3 s.
- `shake(mag, dur)` is already scaled by the player's ScreenShake setting.
- Timing: `task.delay(strike - lead, ...)`, with every time divided by `mult`.

### Performance
- Short lifetimes (< 1 s), `Emit` bursts of about 6–20, everything destroyed.
- No per-frame `Instance.new`, and no new emitters per frame.

## Sound system (as of 2026-12-01)
- `StarterPlayerScripts.SoundClient` exposes `play(key, pos?, volumeMult?)`.
  - It creates a `Sound` in SoundGroup "SFX", with PlaybackSpeed randomised between PitchMin and PitchMax.
  - Roll-off is InverseTapered, 15 → 120 studs.
  - The sound is parented to an Attachment at `pos`, and the Sound and Attachment are destroyed when it ends (6 s safety).
- SoundGroups "SFX" and "Music" are created by SoundClient. Their volumes come from `PlayerSettings` (the Settings
  menu); character footsteps are routed to "SFX" too.
- Basic attacks: SoundClient listens to `AttackFX` and plays `SwordSwing`/`BowShot` at
  `(StrikeAt - StartAt)/(Speed*mult)` minus the early lead (melee 0.12 s, bow 0.02 s). A new weapon or skill should
  add its own keys and per-animation `Sounds` timing (see SKILL.md 4b) instead of falling back to `SwordSwing`.
- `Config.Sounds` entries today: SwordSwing, Hit, PlayerHurt, BowShot, FireSlash, Dash, LevelUp. These are
  placeholders. `Config.Music` is empty: background music is still to be added (the Settings menu already has the
  slider).

## Testing recipe (Studio MCP)

1. `start_stop_play(true)`, wait 5 s, then click PLAY in the character menu (around (838, 590); find it via
   AbsolutePosition if the window changed).
2. Client: `Remotes.ChangeWeapon:FireServer("<W>")`, then teleport next to the dummy, e.g.
   `PivotTo(CFrame.lookAt((32,4.5,-83.5),(32,4.5,-89)))`.
3. Camera: `RunService:BindToRenderStep("TestCam", Last+5, ...)` to set `CurrentCamera.CFrame`.
   - The game camera overrides `screen_capture`'s camera during Play.
4. Click the dummy: viewport point from `WorldToViewportPoint`, minus the GUI inset (58).
5. `video_capture` start, wait about 3.2 s for the full combo, then stop.
6. Python with `opencv-python-headless`: read the mp4 (~10 fps).
   - Score frames by green/brand-colour pixels to find the effect moments.
   - Build a crop contact sheet and Read it.
7. Unbind TestCam, stop Play, and start a fresh Play for the user.

## User feedback that shaped the standard
- 2026-12-01, bow:
  - "เอฟเฟคฟุ้งเกินไป ดูไม่รู้เรื่อง" (too misty) → lite particles.
  - Crescent-shaped bow FX rejected → real arrow shapes.
  - Lightning "looks like magic" → removed.
  - Arrows too small → ×1.35.
  - Asked for a sharp tip accent → white needle.
- 2026-12-01, spear:
  - "แค่เอนตัวพอไม่ต้องพุ่งไปจริงๆ" (basic attack lunges = lean only).
  - Reach only slightly longer than the sword.
- 2026-12-01, spear brief from the user: Anticipation / Slash-mesh / Secondary / Impact / Dissipation; build ONE move
  well in Studio; "ห้ามสร้างเอฟเฟกต์จำนวนมากเพื่อชดเชยคุณภาพที่ไม่ดี" (no piling effects to hide poor quality).
