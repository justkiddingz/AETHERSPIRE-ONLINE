---
name: vfx-light-follows-lines
description: "More light" on VFX means thin glowing lines running along the effect's own shapes, never big flashes/shafts/glow balls
metadata:
  type: feedback
---

When the user asks for more light on skill effects, put the light ALONG the effect's own lines (a spiral wind gets a light
line that twists with it, a ring gets a light running round it). Do not add separate glow balls, flashes, light pillars or
strong PointLights on top.

**Why:** 2026-12-08, first attempt (particle flashes + beams + lights) was far too bright and hid the shapes: "ฉันต้องการให้แสง
ควบคู่กันไปกับเส้นของ effect ที่นายปั้นใน blender".

**How to apply:** build the light from the same geometry numbers as the Blender mesh (helix, arc, ring path) and drive it from the
same transform, so it moves, scales and fades with the shape. Related: [[feedback-grimoire-skill-bar-rework]].
