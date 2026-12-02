---
name: feedback-asset-art-direction
description: Every icon / illustration = Stylized 3D render from Blender per docs/ASSET_ART_DIRECTION.md (no flat vector); load skill asset-art-direction
metadata:
  type: feedback
---

All visual assets (skill / item / equipment / weapon / damage / menu icons, illustrations) follow
`docs/ASSET_ART_DIRECTION.md`: Stylized 3D Game Asset Illustration, modelled in Blender as code and rendered in Cycles
(3/4 camera, key light top-left, fill, thin rim light, contact shadow, material-correct). Load the project skill
`asset-art-direction` before making or changing any image.

**Why:** user 2026-12-02 set this as the long-term visual standard: the PIL-drawn icons looked like flat vector clipart
(thick outlines, flat fills, gradient "fake light").

**How to apply:** no more PIL-drawn icons for game assets. Check new sets at 96/48/32/24 px on dark / grass / bright
backgrounds (comparison sheet) and wait for approval before replacing in-game assets. Reference: damage_icons_3d.py.
Related: [[feedback-gear-design]], [[feedback-anim-vfx-standard]].
