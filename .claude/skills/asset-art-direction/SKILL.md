---
name: asset-art-direction
description: Aetherspire GLOBAL visual standard for every image asset - icons (skill, item, equipment, weapon, damage type, menu), illustrations, rendered pictures. Stylized 3D Game Asset Illustration, 3/4 camera, top-left key light, rim light, material-correct rendering made in Blender. Load before creating or changing ANY icon or illustration. Full rules in docs/ASSET_ART_DIRECTION.md.
---

# Asset art direction (Aetherspire Online)

**Read `docs/ASSET_ART_DIRECTION.md` first and follow it.** It is the single source of truth (user 2026-12-02).

Short version:
- Stylized 3D game-asset look (anime fantasy MMORPG), never flat vector / clipart / thick black outlines.
- Model in Blender as code, render in Cycles: 3/4 orthographic camera, key light top-left, fill front-right, thin
  rim light behind, contact shadow (shadow catcher), material-correct (metal / crystal / leather / cloth / fire / ice).
- Crop for the game (object-tight, ~6 % padding, 128 px), then check a comparison sheet at 96 / 48 / 32 / 24 px on
  dark, grass and bright backgrounds before asking for approval.
- Equipment / weapon icons render the REAL in-game models (see `gear-design-standard`).
- Do not replace in-game assets until the user approves the new set.
- Reference implementation: `Assets/Blender/scripts/damage_icons_3d.py`.
