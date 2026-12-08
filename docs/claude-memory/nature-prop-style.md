---
name: nature-prop-style
description: "Chosen nature prop art style = \"Lush Stylized\" (dense leaf cards on visible twigs); \"Layered Foliage\" kept for fantasy-world floors"
metadata:
  node_type: memory
  type: project
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-07T09:33:24.586Z
---

On 2026-12-01 the user compared 4 tree styles (`Assets/Blender/scripts/tree_styles.py`, Blender scene "TreeStyles") and **picked style 1, "Lush Stylized"**: dense foliage made of many small leaf cards clustered on visible twigs. Dark cards deep inside hide the gaps, and bigger, lighter cards on the outside break the silhouette. No round blob meshes.

The user also liked **style 4, "Layered Foliage"** (stacked drooping leaf-skirt clumps). It is **kept for trees on other, more fantasy-themed floors**. Don't delete it.

**Why:** the old props looked like plastic blobs; the lush look matches the `ref/no_1.png` reference.

**Status (2026-12-01):** every nature prop on Floor 0 (village Nature + GroundCover) and on Floor 1 (Env + GroundCover + ExtraTrees: trees, bushes, flowers, ferns, grass, clover, reeds, mushrooms, rocks, logs, stumps) is now lush. Templates are in `ServerStorage.F1TemplatesLush`. Vines hang under the 8 arches and ivy grows on the 8 ruin walls. The user said: "อย่าให้เหลือแบบเก่าเลย" (leave no old-style props). Old versions are parked in `AssetPreview/*PreLush*`.

**User was upset 2026-12-07** ("I told you to use the same tree approach, why don't you remember?"): the Floor 4 concept
scenes had stacked-cone pines. The rule covers **every** plant in **every** scene, concept renders and mood scenes
included - never draw a quick stand-in tree. Recolour the lush cards for the theme (snow = lit cards only) and keep the
x1 / x2 mix from [[feedback-floor-scenery-standard]].

**How to apply:**
- Before writing any scene script, exec `lush_kit.py` and call `pine()` / `broadleaf()` / `bush()` for plants.
- All plant props (trees, bushes, flowers, ferns, grass, vines, plus mushroom detail) come from `Assets/Blender/scripts/lush_kit.py` (scene "LushKit"). New plant props are built with its `foliage()` / `card()` helpers.
- Budget: trees ~5–8k tris, small props < 2.5k.

Related: [[asset-pipeline-split]], [[feedback-anim-vfx-standard]].
