---
name: feedback-monster-models
description: "Monster models - the Thornback Bear v2 (Blender low-poly, 3 colours, code-driven poses) is THE standard for all future monsters"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9db0c44d-2d62-4d70-9518-8a25eee395f1
  modified: 2026-11-30T16:05:31.551Z
---

**User rule (2026-11-30): "the bear is the baseline for every monster from now on."** Build each new monster the same way as Thornback Bear v2, and keep the same quality, pipeline and features.

**Why:** the user approved this bear (look + 3 colours + idle/walk/attack/death) after rejecting primitive "balloon" slimes and my earlier Blender sword. Creator Store meshes were the fallback before; the bear workflow now comes first.

**How to apply (the bear checklist):**
1. **Ref first:** a ref sheet in `monster_ref/` (views + expressions + colour variants). Read it before modelling and match its style (faceted low-poly chibi).
2. **Blender script** in `Assets/Blender/scripts/<monster>_lowpoly.py`, run in live Blender via MCP. Copy `bear_lowpoly.py` as the template. Main shapes are overlapping ellipsoids fused by voxel remesh -> collapse decimate -> planar merge (7°) -> triangulate, flat shading. Face and belly details are shrinkwrapped decals; small parts are low-segment gems. Never use metaballs: they shrink and parts float.
3. **Parts:** one colour per MeshPart. Moving limbs are separate objects with their origin at the joint, and the body pivot sits at the belly centre. Expression parts (open mouth + fangs, X eyes) are hidden by default.
4. **Always 3 colour variants** (the user wants spares). The bear uses Brown/Black/White; pick variants that fit each monster. Make them via `Variant` in Config (a string, or a list for a random pick) -> attribute on the model -> template child `Assets.Monsters.<Name>.<Variant>`.
5. **Animations are always complete: Idle (loop), Attack (wind-up during the red telegraph + hit), Death (X eyes, collapse, fade).** Walk is procedural too. Key them in Blender first so the user can preview them (markers Idle/Attack/Death). Then port the same pose table into `MonsterVisualClient` (CLIP keyframes, mapping (x,y,z)->(-x,z,y), stepped visibility, pose blending).
6. **Show first, then build:** look in Blender -> user OK -> export the GLB with animation off (parts at full scale) -> upload 1 asset (the Brown base only; recolour the others in Studio) -> template at about 2.8 studs/m -> playtest screenshots of idle/attack/death -> fresh Play.

Related: [[asset-pipeline-split]], [[restart-play-after-edits]].
