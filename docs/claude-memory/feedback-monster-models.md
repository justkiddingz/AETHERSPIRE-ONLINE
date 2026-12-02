---
name: feedback-monster-models
description: "Monster models - the Thornback Bear v2 (Blender low-poly, 3 colours, code-driven poses) is THE standard for all future monsters"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9db0c44d-2d62-4d70-9518-8a25eee395f1
  modified: 2026-12-02T03:39:50.168Z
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

**2026-12-02 - the ONLY monster method kept:** after a day of experiments (lofted "stylized creature" prototypes,
Pokemon/Palworld/MH/Anime style study, surface-strand fur, displacement-sculpted fur, a full "anime fantasy creature"
redesign) the user said none looked good ("ยังไม่สวย") and told me to delete every method except this first one - the
Thornback Bear / Hornhare way (`bear_lowpoly.py`, `hornhare_lowpoly.py`, and `monster_lib.py` which generalises it).
All those experiment scripts and Blender scenes were deleted. Do NOT bring the lofted / stylized / sculpt-displacement
approaches back on my own; wait for the user's new art direction.

Related: [[asset-pipeline-split]], [[restart-play-after-edits]].

**2026-12-02 (later) - NEW APPROVED METHOD: faceted edge-loop low-poly (`facet_lib.py`).** The user rejected the
voxel-blob look ("shapes all look the same") and gave a Classic + Stylized Fantasy low-poly brief (refs in
`References/monster/`). Thornwolf v3 and Rotboar v3 were rebuilt with hand-placed anatomical cross-section rings
(`thornwolf_v3.py`, `rotboar_v3.py` on top of `facet_lib.py`) - user: "ดูดีขึ้นเยอะ", approved, both in game.
Use THIS for new/reworked monsters. Workflow the user liked: blockout first -> look in Blender -> fix proportions ->
details -> colours (3 variants) -> animation -> game. User cut the wolf's neck mane (MANE=False); asked for smaller
sizes twice (SIZE baked into meshes, wolf 0.8, boar 0.85).
Gotcha: never export vertex colours to Roblox (COLOR_0 -> random black faces); export_monster.py now strips them.
Monster skills: Config `Attacks = { {Id, Kind "Circle"|"Charge", Cooldown, Weight, MaxRange, DamageMul, Anim ...} }`
(MonsterService picks a ready one at random); extra clips go after frame 200 with markers <Anim>, _go, _dash, _dash_end, _end.
