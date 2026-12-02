---
name: gear-design-standard
description: Aetherspire standard for designing wearable EQUIPMENT (helmet, armor, gloves, boots, necklace, ring) in Blender - fitted on the REAL in-game player character, Modern Anime MMORPG style, sets themed by stat (STR / DEX / INT). Load before designing, reworking or adding any armor / clothing / accessory set or tier (not weapons). Quality bar = Tier 1 sets in scene GearT1 (2026-12-02, user: "สวยมาก").
---

# Equipment design standard (Aetherspire Online)

The Tier 1 (Lv 1-15) sets in Blender scene **`GearT1`** (script `Assets/Blender/scripts/gear_t1.py`) are the
**quality bar**. The user approved them ("ดีมากเลยอะสวยมาก") and asked for this method to be kept for every future set.
Reuse the METHOD and the kit; every new tier / set gets its own look.

## Rule 0: the real character is the mannequin - never guess proportions
- Gear is authored around the **actual in-game player character**, not a generic body:
  - body parts = the real R15 body meshes (`Assets/Blender/Character/rbx_mesh/*.mesh`, Roblox mesh v2.00,
    read by `game_mannequin.read_mesh_v2`), scaled to the in-game part sizes and placed at the in-game rest pose;
  - sizes / rest pose / ground = `SIZES`, `REST`, `GROUND` in `outfit_gen.py` (measured in Studio; the game's
    `Config.Look.Body` Height 0.9 / Width 0.7 / Depth 0.85). The R15 `StandardRig` in ReplicatedStorage is NOT
    posed - don't read joint positions from it;
  - head = the game's BlockHead cube (1.2 studs) + a real face (`face_gen.py`); base layer = the game's long shirt +
    long pants (`outfit_gen.py`) in black (anime inner suit).
- If the body changes (new body type, scaling), re-measure in Studio first (sizes + joint rest pose) and update
  `outfit_gen.py` - then every set follows automatically.
- The head mesh can't be downloaded (HTTP 401); the BlockHead cube is what the game shows, so that is correct.

## Coordinates (avoid the classic mistakes)
- Author everything in **ROBLOX HumanoidRootPart space**: studs, +X = character's right, +Y up, **-Z = front**.
- Convert to Blender with outfit_gen's mapping: Blender (x, y, z) = (-x, z, y + GROUND). 1 Blender unit = 1 stud,
  front = -Y, feet on Z = 0. Mirroring across X must flip face winding (`mirror_x`).
- Landmarks (rest pose): torso front face z = -0.425, UpperTorso y -0.54..0.90, LowerTorso -0.90..-0.54,
  head y 0.886..2.086, arms x 0.70..1.40 (centre 1.05), hand y -0.90..-0.63, legs x 0..0.70 (centre 0.35),
  lower leg -2.518..-1.444, foot -2.70..-2.43 (ground).
- **Clearance**: gear sits 0.04-0.10 stud off the body (shirt layer adds ~0.05). Nothing floats, nothing clips.

## Art direction: Modern Anime MMORPG
- Sleek, modern fantasy - NOT medieval leather / knight / classic wizard robes, no wood + moss as main materials.
- Mix metal plates, cloth, leather and fantasy materials; trims on edges, layered pieces, capes / coat tails.
- **NO GLOW on normal gear (user rule 2026-12-02)**: floor / drop sets have no emissive parts at all - glow is
  reserved for the future paid SKIN system. Keep the accent lines and crystals as SHAPES in a plain accent colour /
  polished metal / matte crystal (key `g` = non-emissive accent). Coolness per floor comes from silhouette, layers,
  materials and colour. In code: `gear_t1.py` builds `g` non-emissive unless `SKIN_GLOW = True` (skin previews only).
- The body is BLOCKY: gear wraps the blocks (rounded boxes, plates, panels) - keep the anime identity through
  silhouette (capes, tails, wings, horns, collars), colour blocking and glow lines, not through organic sculpting.
- Concept reference the user liked: `References/art/No_1.png` (direction only - designs are our own).

### Stat identity (every set must read as its stat)
| Stat | Feel | Shapes |
|---|---|---|
| STR | strong, imposing | cuirass + segmented abdomen + belt, LAYERED pauldrons (3 `arc_plate`s), faulds, full helm with visor + glowing eye slit, gauntlets with elbow guards, greaves with pointed knee, cape / tabards; rerebrace plates on the arms |
| DEX | agile, fast, slim | fitted coat + lapels (NO crossing chest straps - user removed them, "made the armor look less cool"), sash, light single shoulder guard, high collar, split coat tails, hood (mask / scarf variants), bracers, slim tall boots with straps, side glow lines; fitted sleeves |
| INT | elegant, mystic | long coat open at the front (dark inner vest), flared skirt panels, mantle (2 arc plates) + tall open collar, gold hems, crystals at chest / belt / brow, hood with gold edge, long gloves with gold cuff, tall boots with trim; sleeves with flared gold-trimmed cuffs |

Sets in a tier: 3 per stat, each with its own palette (main / dark / trim / glow / accent metal / cape) and ONE
signature element (wings, horns, mask, scarf, stars, flame runes...). Pieces per set: Helmet, Armor (incl. arm
coverage), Gloves, Boots, Necklace (worn on the chest), Ring (worn on the right hand + an enlarged display copy).

## The kit (gear_t1.py) - build with these, not with piles of primitives
- `rbox(size, at, bevel, seg, taper)` rounded box from outfit_gen (shells around body blocks; `taper` = flared cuffs).
- `prism(outline, normal, t)` closed plate from an outline (crests, visors, lapels, emblems, knee guards).
- `arc_plate(c, r, a0, a1, depth, thick, depth_end)` curved shell around the front-back axis (pauldrons, mantles,
  elbow guards; `depth_end` < 1 = pointed anime tips).
- `panel(tl, tr, bl, br, thick, rows, cols, bulge, wave, jag, flare)` closed cloth sheet (capes, coat tails,
  tabards, skirts; `jag` = tattered hem, `flare` = skirt spreading out).
- `tube(points, r)` trims, straps, chains, glow lines, horns (radius list = taper). `gem(...)` crystals / cores.
- `ring_band(c, r, t, axis)` rings ("z" = standing, for display). `both(g, piece, key)` = right + mirrored left.
- Materials per set: keys `m d t g k c` -> `mat()` (metallic for STR plates / trims, emissive for `g`).
- Every piece is a CLOSED mesh (Roblox meshes are single-sided: an open edge / hole shows through).
- **No z-fighting** (flickering colours when the camera moves): `place_vf` -> `layer_push` pushes each material out along
  its normals - suit +0.004, gear >= `GEAR_BASE` 0.012, then +`LAYER_EPS` per layer in the order `m c d k t g`
  (thin tubes / gems capped so they keep their thickness). Check with `gear_zfight_check.py` -> `scan("<scene>")`
  (only face decals and hidden down-facing caps at hands / soles may remain).
- Things worn on the BLOCK head / neck are square (`sq_band`), never round rings (a ring clips through the cube).
- **In-game export (skins) needs MORE room than Blender** (user 2026-12-02: black flicker in game): `gear_skin_export.py`
  gives every piece >= 0.03 stud over the inner suit, +0.01 per layer (`m c d k t g`), gloves +0.05 over sleeves,
  necklace +0.03; THIN pieces are moved out as a whole (radially), pieces WRAPPED round a limb are inflated; then an
  auto-fix pass scans the game-accurate scene `SkinCheck` (real suit, NOT pushed) and nudges every piece that is
  still within 0.012 stud of another colour (`gear_zfight_check.scan_game`). Must end with 0 hits.
- Under armor / boots the game swaps the starter clothes for a PLAIN black inner suit (no collar, pocket, belt,
  knee patches - they reach the gear surface). Skin parts have CastShadow = false (layered plates = shadow acne).
- Side panels of long coats start BELOW the hanging hands (y < -0.95) - higher they cut through the hands.

## Workflow
1. Brief: tier, level range, 3 sets per stat with names, palettes and one signature element each.
2. Build in Blender on the mannequins (one scene per tier, e.g. `GearT1`): the characters in a line grouped
   STR | DEX | INT, labels above, enlarged ring beside each.
3. **Keep Blender light**: merge pieces into ONE mesh per (character, material) (`BATCH` + `flush()`); check with
   `look` in **material** shading first (rendered shading of ~1000 objects crashed Blender once).
4. Check every set from the front and 3/4: fit (no floating / clipping), arms covered, silhouette, stat identity.
5. Show the user in Blender and let them choose / mix. **No icons and no import before the user picks.**
6. After the choice: refine the chosen sets, then icons (`tools/icons/item_icons.py` style) + item defs
   (`Shared.Items`, all levels of a tier share the look), then the in-game wearing system (pieces welded to body
   parts like `CharacterLook` clothes; export per piece in the part's LOCAL frame, as `outfit_gen.export_kit` does).

## Done checklist
- [ ] Built on the real mannequin (outfit_gen SIZES/REST + rbx_mesh body + BlockHead + face), no guessed body.
- [ ] Modern anime look; nothing reads as medieval / classic-RPG.
- [ ] Each set reads as its stat; each set has its own palette + signature element.
- [ ] 6 pieces per set; arms covered; ring and necklace visible; glow + crystal focal points.
- [ ] Closed meshes; 0.04-0.1 stud clearance; mirrored pieces have correct winding.
- [ ] Merged per material; checked in material shading; user saw it in Blender before icons / import.
