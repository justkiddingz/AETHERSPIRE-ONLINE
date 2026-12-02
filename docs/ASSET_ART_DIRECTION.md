# Aetherspire Online - Asset Art Direction (global visual standard)

Set by the user 2026-12-02. **Every new or changed visual asset follows this document**: icons (skills, items,
equipment, weapons, damage types, menu buttons), illustrations, and any rendered image used in the game.
Asset types that need a different presentation may change the *presentation* (framing, crop, size) but keep the
visual language below. Status: the standard is approved as direction; the first test set (6 damage-type icons) is
**waiting for approval** before anything in the game is replaced.

## 1. Art direction: Stylized 3D Game Asset Illustration
Looks like assets from a high-quality **anime fantasy MMORPG**: small 3D models, deliberately lit and rendered.
- Clear form and **volume**; visible **thickness / depth** of every object.
- **Stylized light and shadow** (believable, not photoreal); **material-correct reflections**.
- Refined detail, professional composition, anime-fantasy flavour - never flat vector clipart.

## 2. Camera (very important - one visual language for every asset)
- **3/4 view**: front + a little of the side, slightly from above; thickness and side faces visible.
- Orthographic (or a fixed, controlled perspective) - keep it consistent across a set.
- **Key light from the top-left**. Contact / cast **shadow** under the object to show volume.
- A thin **rim light** (top-right / back) to separate the object from any background.
- Not every asset must have the identical angle, but the direction of view and light stays the same.

## 3. Lighting + materials
Lights: **Key** (main, warm-white, top-left) · **Fill** (soft, cool, front-right, details in the shadows) ·
**Rim** (thin, cool, behind) · **Ambient occlusion** in joints / contact points · **specular highlights** on
reflective materials · **controlled shadows** that describe the form.

| Material | Look |
|---|---|
| Metal | strong specular highlight + reflection, low roughness (0.2-0.35) |
| Crystal / gem | transparent, inner light (emission inside), sharp facets, coat layer |
| Leather | matte, slight roughness, darker edges |
| Cloth | folds and layers, soft sheen, no hard highlight |
| Fire / energy | emissive, layered forms with depth (outer -> mid -> white-hot core), never a flat shape |
| Ice | translucent, faceted crystals, cool inner glow, deeper blue at the base |

## 4. Per asset type
- **Skill icons**: readable at a glance; volumetric shapes + effects with clear direction; a foreground and a
  background layer for depth; never a lone flat symbol.
- **Item icons**: a small 3D object - form, thickness, material, details. Weapons show blade / grip / parts in 3D;
  jewellery and crystals get beautiful reflections.
- **Equipment icons** (helmet, armour, gloves, boots, necklace, ring): volume + detail, materials that differ, and
  they must **match the real in-game equipment models** (render those models, see `gear-design-standard`).
- **Other illustrations**: same direction, deliberate composition and lighting; never fall back to flat vector.

## 4b. Stat icons = painted medallions (user 2026-12-02, overrides the 3D render for this asset type)
The user preferred the HAND-PAINTED style of `ref/stats_01.jpg` for stat icons (2D, no 3D render needed):
spiky riveted bronze medallion frame (12 spikes, lit top-left edge, faceted shading, grain + scratches), dark iron
inner ring, round plate with a radial glow in the stat colour, a painted symbol (gradient fill, dark outline, rim
highlight, glow). Made in code: `tools/icons/stat_badges_painted.py` (frame / plate kit) + `tools/icons/stat_badges_all.py`
(all symbols + the game atlas). Refs in `ref/` (items_01, items_02, stats_01) set the painted fantasy-RPG direction;
we never copy their icons.

## 5. Not wanted
Flat vector icons · thick black outline round every object · flat fills with no light · shapes without volume ·
ready-made gradients pretending to be light · glow that hides detail · clipart look · basic primitives stacked without
design · detail so busy it can't be read when small.

## 6. Production method (how we make it)
1. **Model it in Blender as code** (a script per set in `Assets/Blender/scripts/`, e.g. `damage_icons_3d.py`), run
   through the Blender MCP. Reuse real game models where they exist (gear, weapons, monsters).
2. **Render in Cycles** (~96 samples, denoise), transparent film, "Standard" view transform, 256 px (icons) -
   key / fill / rim area lights as in section 3, a shadow-catcher plane for the contact shadow.
3. **Game crop**: crop to the object (ignore the faint shadow), ~6 % padding, square, 128 px -> that file is uploaded.
4. **Check at real size** before approval: make a comparison sheet at 96 / 48 / 32 / 24 px on dark UI, grass and
   bright backgrounds (`docs/asset_art/*_compare.png`). Meaning and silhouette must survive at the smallest size.
5. **HUD-scale icons** (<= 32 px over the 3D world, e.g. damage numbers): allowed to add a *soft* dark drop shadow
   behind the icon in the UI so it stays readable on snow / white effects - not a hard black outline.
6. Upload (Open Cloud) only after the user approves; keep the old asset ids in the comment until replaced.

## 7. Files
- Standard: this file. Skill that points here: `.claude/skills/asset-art-direction/`.
- First test set: `Assets/Blender/scripts/damage_icons_3d.py` -> `Assets/Icons/Damage/3d/` (renders) and
  `Assets/Icons/Damage/3d/game/` (cropped 128 px), comparison `docs/asset_art/damage_icons_compare.png`.
