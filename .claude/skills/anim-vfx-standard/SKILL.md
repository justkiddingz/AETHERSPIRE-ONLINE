---
name: anim-vfx-standard
description: Aetherspire quality standard for combat ANIMATION, VFX and SOUND design (basic attacks, skills, weapons, monster attacks). Load before designing or changing any attack animation, skill animation, hit effect, projectile, buff/impact effect, or a new weapon's moveset. Quality bar = the Galewind Spear basic attack (2026-12-01) - a quality reference, NOT a template to copy.
---

# Animation + VFX standard (Aetherspire Online)

The Galewind Spear basic attack (3-hit thrust combo + green wind/leaf FX) is the **quality bar**.
The user approved it and asked for this standard to be kept for every future weapon and skill.

## Rule 0: copy the standard, never the look

- Reuse **the quality, the method and the workflow**. Do NOT reuse the spear's motion, shapes or colours on another
  weapon or skill.
- Every skill gets its own identity, derived from **weapon + element + power + mechanic**:
  - **Thrust (spear)**: one straight line, piercing, pushes *through* the target.
  - **Slash (sword)**: an arc that follows the edge direction, with a cutting crescent.
  - **Fireball**: power gathers in, then a projectile, then an expanding explosion.
  - **Ice**: forms and crystallises, then shatters into shards.
- If a new effect "looks like the spear's with a different colour", it fails this standard.

## 1. Design brief first (write it down before building)

Answer these 6 questions in the chat or in a script docstring before modelling anything:

1. **Verb**: what does the move *do*? (pierce / cleave / crush / bind / heal / shield)
2. **Shape language**: which ONE hero shape expresses that verb?
   - spear: a long needle-lance with a spiral wound round it
   - sword: a crescent
   - slam: a ground ring plus rising debris
3. **Colour family**: one per weapon/element.
   - Sword = fire red/orange
   - Bow = blue light
   - Spear = wind green
   - A new element gets a new family; don't borrow an existing one.
4. **Hierarchy**: light hits stay small and fast; the finisher or skill gets the full treatment. The player must
   *feel* the difference.
5. **Timeline**: anticipation → strike → impact → dissipation, with times in seconds (see section 3).
6. **Readability**: how does it read from the isometric MMO camera, about 25–35 studs away, looking down at an
   angle?

## 2. Animation standard

Authored in Blender as code. Roblox plays it procedurally through `ReplicatedStorage.Shared.SwordMoves`.

### Phases and timing
Use the spear's numbers as a guide, not a rule:

| Phase | Light hit | Finisher | Ease | Notes |
|---|---|---|---|---|
| Anticipation | 0.11–0.13 s | ~0.28 s | `"out"` | pull back, sink, coil the torso |
| Strike | ~0.1 s after the wind-up (contact 0.22–0.26) | contact 0.42 | `"in"` (accelerates into contact) | |
| Hold | ~0.1 s | ~0.18 s | `"out"` | let the hit read |
| Recovery | end at 0.55–0.6 s | end at 0.9 s | `"inout"` | back to the guard stance |

Weight comes from the whole body, not just the arms:
- root drop (sink)
- lean (root X − is forward)
- waist twist (Y + turns left)
- feet planted by IK, with a real step on the strike
- for two-handed weapons, the back hand slides along the shaft

### Chaining
- Every move starts and ends on the weapon's stance pose (`*_STANCE_LEGS`), so combos chain without pops.
- The stance must be designed too: it is the idle the player sees most.

### Basic attacks
- Basic attacks don't move the character: lean and step only, no `Travel` (user rule).
- They must allow walking: SwordMoves hands the legs to the walk animation while moving, and walking during an
  attack is 30% slower.

### No flips
`CFrame:Lerp` takes the shortest path. Two keys far apart can swing the weapon behind or over the head.
- After building a move, print the weapon tip position every ~0.03 s.
- Any jump of several studs means you need an in-between key.

### IK must be clean
- The build prints "out of reach" warnings; zero warnings is required.
- Fix them with the pose (`slide`, step closer, rotate the waist), never by ignoring them.

### Verify the pose
Verify from a side view in Blender: `look` with `mode="frames"`, `view=[0.9,-0.55,0.2]`, `shading="solid"`, on the
stance, wind-up and strike frames.
- Show the user in Blender **before** putting it into the game.

## 3. VFX standard: one coherent effect, built in 5 stages

| Stage | Purpose | Spear example (do not copy the look) |
|---|---|---|
| 1 Anticipation | show power *building* toward the strike point | wind and leaves pulled into the spear tip, swirl ring tightening |
| 2 Hero shape | the move's identity, as a Blender **mesh** (not just particles) | wind lance (core + shell) plus spiral, grown out of the tip |
| 3 Secondary | supports the hero's *direction*: particles, trails, debris along the motion line | streak lines, leaves blown along the thrust, tip trail |
| 4 Impact | flash, light pulse, shockwave shape facing the hit, small shake: the weight | brief core flash, 2 counter-rotating rings, burst cone through the target |
| 5 Dissipation | the effect **changes shape** as it dies, not just fading | lance thins and drifts forward, spiral opens outward, leaves fall with drag |

### Hard rules
These come from the user's feedback history.

- **Restraint.** Never pile on particles to hide a weak shape.
  - "ฟุ้งเกินไป ดูไม่รู้เรื่อง": too misty, unreadable, cut down.
  - Bow skills got a `lite` particle mode for exactly this reason.
- **Size caps relative to the target.**
  - Impact rings and flashes ≤ about the target's height (training dummy ≈ 5.4 studs).
  - Light-hit flash ≈ 1.5–2 studs; finisher flash ≈ 3 studs, lasting ≤ 0.12 s.
  - The first spear pass had a 6-stud white ball and 12-stud rings, and it read as a messy magic orb.
- **White and core colour only for instants** (flash, lance core). Long-lived parts use the family colour with
  transparency.
- **The shape must match the weapon.**
  - "crescent ≠ arrow": the user rejected a sword crescent on a bow skill.
  - "lightning looks like magic": lightning was removed from the bow.
  - Spear = pointed, straight lines.
- **Readable from the isometric camera.**
  - The main motion should run horizontally across the screen.
  - Avoid big opaque discs facing the camera that cover the character.
  - Keep things above the ground plane.
  - Check it from the real game camera, not only close-ups.
- **No leftovers from other weapons.** For example, the server's red `slashVisual` hit flash was switched off for
  the spear. When adding a weapon, grep for `"Bow"` / `"Sword"` / `~= "Bow"` branches.
- **Screen shake** goes through `shake()`, so it respects the player's ScreenShake setting.
  - light ≈ 0.25 / 0.1 s
  - finisher ≈ 0.45–0.6 / 0.12 s
  - big slam ≈ 1.3 / 0.22 s
  - Only for the attacker's own hits (`own`).

## 4. Sync: the strike time is the single source of truth

- The `Strike` in the move must equal `Config.Animations.<Key>.StrikeAt`.
  - The server applies damage at `(StrikeAt - StartAt) / Speed / attackSpeed`.
- All FX are scheduled **relative to `strike`** and divided by `mult` (attack speed).
  - The hero shape launches slightly *before* contact: spear lance at `strike - 0.07/mult` (finisher),
    `-0.05` (light).
  - The impact lands exactly at contact.
  - The weapon trail runs from `strike - 0.12` to `strike + 0.06`.
- Sound: `SoundClient` uses the same StrikeAt (melee swing 0.12 s early, bow 0.02 s early). A new weapon or
  element needs its own sound key, not the sword swing.

## 4b. Sound design standard (user 2026-12-01): every skill has its OWN sound

The same rule as the visuals: reuse the method, never one generic "swing + boom" for everything.

1. **Identity.** Sound follows the weapon, element and mechanic.
   - spear thrust = a short, airy, piercing whoosh plus a sharp wind "pop" on impact
   - greatsword = a heavy low swoosh plus a meaty clang/thud
   - fire = crackle, then roar, then burst
   - ice = crystalline forming, then a glassy shatter
   - New skills don't borrow another skill's signature sound.
2. **Phases.** Map sounds onto the same timeline as the animation and VFX, using only the phases the skill needs:
   **Preparation/Charge** (gather, hum, rising) → **Attack** (the whoosh, travel) → **Impact** (hit, burst) →
   **Recovery/Tail** (debris, fizzle, wind settling).
3. **Sync.** The impact sound lands exactly on `StrikeAt` (the same source of truth as damage and VFX).
   - Swooshes start a little before the strike (the whoosh peaks at contact): melee ~0.12 s early, bow release ~0.02 s.
   - Every delay is divided by attack speed (`mult`).
   - Charge loops start and stop with the anticipation stage.
4. **Weight and hierarchy.**
   - Light hits: short, higher pitch, lower volume.
   - Finishers and skills: lower pitch, a body layer, and a tail.
   - Impacts of different strengths must sound different (graze < hit < heavy < explosion).
5. **Layering, without mud.** At most ~2–3 layers per moment, each with a job:
   - **transient** (the click/crack at the instant)
   - **body** (the weight: thud, boom)
   - **texture/tail** (element: wind, fire crackle, ice tinkle)
   - Don't stack several of the same kind.
6. **Mix.**
   - **Volume:** the skill's impact is the loudest part of that skill.
   - **Pitch:** use a PitchMin/PitchMax randomisation range, about ±5–10%, so repeats don't sound copy-pasted. Pitch can also separate variants.
   - **Distance:** 3D positional sound with `RollOff` (≈15 → 120 studs). Other players' skills are quieter and audible only nearby.
   - **SoundGroup:** everything in "SFX", so the player's Settings slider applies.
7. **No sameness.** Before adding a sound, check that the skill doesn't end up sharing its key sound with another skill.
   - Shared *base* sounds (footsteps, a generic weapon draw) are fine.
   - *Signature* sounds are unique per skill.
8. **Performance.** Multiplayer can stack sounds.
   - Destroy each Sound when it ends.
   - Cap simultaneous instances per key (e.g. drop a new hit sound if 4 of the same key are already playing within 0.1 s).
   - Avoid long loops for other players.
   - Keep tails short.

### Asset management
- All sound ids live in `Config.Sounds`. Each entry gives:
  - `Id`, `Volume`, `PitchMin/Max`
  - **`Role`**: `"base"` (reusable, e.g. `SpearSwing`) or `"skill"` (signature)
  - **`Phase`**: `"prep"` / `"charge"` / `"attack"` / `"impact"` / `"tail"`
  - a comment saying what it is and its source pack/asset
- Naming: `<Weapon>_<What>` for reusable weapon bases (`Spear_Swing`, `Spear_Hit`), `<SkillId>_<Phase>` for signatures
  (`PiercingGale_Charge`, `PiercingGale_Impact`).
- The timing for each skill sits next to its animation entry: `Config.Animations.<Key>.Sounds =
  { {key, at = seconds | "strike" | "strike-0.12"} }`. SoundClient plays them; there are no hard-coded delays in random
  scripts.
- Find sounds with the Creator Store search, or import them through the asset pipeline. Write the source in the comment.
  Only use sounds the project may use.
- The current sounds are **placeholders that fail this standard**: one `SwordSwing` for every melee weapon, one `Hit` for
  everything, the spear reusing the sword's whoosh. Replace them skill by skill as each one is rebuilt.

## 5. Technical workflow (details in `reference.md`)

1. **Model and animation**: a Blender Python script per thing, run through the Blender MCP
   (`exec(open(script))`).
   - Moves use `*_anim_common.py` (IK on the measured R15 rig) and export `.lua` keys.
   - Meshes are one object per colour.
   - Show the result in Blender and wait for the user's OK.
2. **FX meshes**: a `*_fx_kit.py` script, authored in studs, axis +Z (which becomes Roblox +Y).
   - Give open shapes thickness (Roblox meshes are single-sided).
   - Export with `use_active_scene=True`.
3. **Upload**: Open Cloud `POST /assets/v1/assets` (Model), poll the operation, then `insert_asset` into
   ServerStorage.
   - Build the template: Blender (x,y,z) → Roblox (−x,z,y) × 2.85 for metre models; FX authored in studs need no
     scale.
   - Strip `.001` name suffixes.
   - Park old versions in `ServerStorage.AssetPreview`.
4. **Code**: effect functions live in `SkillFXClient`, built from small reusable pieces.
   - Pieces: `galeMesh`, `alongY`, an emitter part, ring and impact helpers.
   - One `RenderStepped` connection per effect instance, which disconnects itself.
   - Every part is destroyed on a timer.
   - Particles use `:Emit(n)` bursts rather than `Rate`, except short-lived follow emitters.
5. **Test**: in Play, with a training dummy.
   - Bind a scriptable camera with `BindToRenderStep`.
   - Record with `video_capture` and pull frames with OpenCV (the score-by-colour trick).
   - Judge every stage. Iterate.
   - Then start a fresh Play for the user and remind them about Ctrl+S.
6. **Sync**: update Config, then `tools/sheets/tables.json` (Weapons / Skills / Assets tabs) and rebuild the board (`python tools/design/board_excalidraw.py`). Google Sheets is no longer used.

## 6. Done checklist

- [ ] The design brief exists, and the shape language fits the verb, element and weapon (not the spear's look).
- [ ] Anticipation, strike, hold and recovery are all visible; the move starts and ends on the stance; 0 IK
      warnings; no tip flips.
- [ ] The light-vs-heavy hierarchy is clear.
- [ ] All 5 FX stages are present, each with a job; nothing is just "more particles".
- [ ] Sizes are capped against the target; the white flash is ≤ 0.12 s; it reads from the isometric camera.
- [ ] FX timing derives from StrikeAt / attack speed; shake goes through `shake()`, own hits only.
- [ ] No leftover effects or colours from another weapon.
- [ ] Sound: a signature for this skill (not shared); phases mapped; the impact sound on StrikeAt; ≤3 layers per
      moment; pitch randomised; 3D roll-off; in the SFX group; ids documented in `Config.Sounds` with Role/Phase.
- [ ] Verified with a video in Play; the user saw the Blender preview first; the sheet is synced; a fresh Play has
      been started.
