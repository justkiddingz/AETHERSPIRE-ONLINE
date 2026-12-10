---
name: ref-match-modeling
description: How to model a character / pet / creature in Blender so it really LOOKS LIKE the user's reference image (ref/...). Load before building ANY model from a concept-art reference. Born from the 2026-12-10 angel-cat failure (user: "no resemblance at all, ugly").
---

# Modelling to match a reference (Aetherspire Online)

## Why the 2026-12-10 angel cat failed (never repeat)
- I stacked raw spheres + cones ("blob + spike") and called it a cat. Intersecting balls never merge into one organic form, cones read as
  thorns, tubes read as hoses. It matched the ref's *parts list*, not its *shapes, proportions or feel*.
- I never compared my render with the ref. I iterated on my own idea of the model, not on the picture.
- RULE: the reference picture is the judge. Every iteration is compared side by side with it. Parts list != likeness.

## Step 0 - read the reference like an artist (write it down before touching Blender)
For each view of the ref (large 3/4 view, front, side, back, head close-ups) note:
1. **Silhouette**: head : body ratio (ref cat = head ~45% of seated height), ear size / angle, tail shape, wing span, leg thickness.
2. **Big shapes first**: head = wide soft rounded wedge (cheeks wider than the skull), body = pear, tail = big S curl.
3. **Fur language**: soft clumps that FLOW (cheek ruff sweeping back-down, chest bib, tail plume) - broad, curved, tapering clumps,
   not cones. Clumps overlap in layers and follow the body's flow direction.
4. **Face language**: where the eyes sit (low, wide apart), size, iris gradient, highlights, lid line, tiny nose, "w" mouth, whiskers.
5. **Colour**: base cream-white, shadow tint (pink-lilac), where blue / gold appear and how they GRADE (white -> blue on feather tips and tail).
6. **Accessories**: each one's shape and where it sits (halo double ring + stars, collar + diamond, shoulder gold trims, ribbons, star charm).
Crop the ref views into separate files (PIL) and keep them next to the work: `Assets/Blender/<Thing>/ref_*.png`.

## Step 1 - set up the comparison BEFORE modelling
- Crop ref views; in Blender put them as reference images (Shift+A > Image > Reference, front = Numpad 1, side = Numpad 3, opacity 0.5,
  own collection, orthographic only). Match the horizon: feet on the same ground line, then eye line, ear tip, top of head.
- Render the model from the SAME angle as the chosen ref view (same aspect, ortho/long lens), then build a **side-by-side + 50 % overlay
  image with PIL** (ref left, render right) and LOOK at it every iteration. Say honestly what still differs.
- Blockout must read as the ref's silhouette (fill the silhouette black in both and compare) before any detail.

## Step 2 - modelling techniques that give organic, matching forms (from research + practice)
Sources: [GameArtForge low-poly guide](https://gameartforge.com/tutorials/low-poly-character-guide), [Creative Bloq box-model cat](https://www.creativebloq.com/3d/heres-how-to-model-a-cute-cat-or-anything-else-in-blender-in-just-a-few-easy-steps),
[Polygon Runway kawaii cat](https://www.youtube.com/watch?v=ZZdkmgLs464), [SouthernShotty cat](https://m.youtube.com/watch?v=C1CFWDWTamo),
[Murska hair cards](https://murska.digital/blog), [feather cards / layered wings](https://blenderartists.org/t/bird-feather-challenges/1601521).
1. **Box-model with Mirror + Subdivision, not primitives.** Start from a cube (bmesh, in code if needed), scale per axis to the ref, extrude
   head/legs/body, add loop cuts only where it bends, Mirror X with Clipping + Merge, Subdivision level 2, then move verts to the ref.
   One continuous head+neck+body mesh. Blockout 200-500 faces must already match the silhouette.
2. **If blobs are used for speed, MERGE them**: join + Voxel Remesh (voxel ~0.01) + Smooth / or Shrinkwrap -> one skin; never leave
   visibly intersecting spheres. Eye sockets: inset + extrude inward (or a bevelled recess) so the eyes sit IN the face.
3. **Ears**: wedge with thickness (not a cone): flat tapered box with subdivision, slightly curved, inner pink surface as a separate
   thin sheet, a few soft fur tufts inside.
4. **Fur clumps = flattened, curved, tapering teardrop strips (hair-card idea)**: one reusable clump mesh (curve with bevel + taper, or a bent
   plane strip), instanced along the flow direction (cheek ruff, chest bib, tail plume, leg feathering). 2-3 layers, overlapping, sizes varied.
   Never cones. Flow starts at the head top / spine and runs to the extremities.
5. **Feathers (wings)**: cards, each a curved, tapered, slightly twisted strip with a rounded tip; THREE overlapping rows (small covert row,
   secondary row, long primary row), each row fanned from the wing root, each lower row slightly offset in depth. Colour gradient white ->
   blue with a gradient shader (object/Z coordinate ramp) or vertex colours, NOT a separate blue blob on the tip.
6. **Tail**: one smooth tapering curve mesh (Bezier + bevel + taper object, or a subdivided tube) with plume clumps added on top; gradient to
   blue at the tip; star charm + ribbons attached to it.
7. **Ribbons / cloth**: subdivided strips with a few control points and a slight twist, with fluttering curves; give them thickness + a gold
   end piece. Straight stiff strips look like sticks.
8. **Face is painted, not built**: anime eyes (iris gradient, big pupil, 2 highlights, lid line, lashes) = a texture generated with PIL / painted
   on a slightly curved eye mesh set into the socket. Nose, mouth and blush likewise are small decal planes hugging the surface.
   Primitive balls for eyes look like toys.
9. **Materials**: toon-ish soft shading: cream base, soft subsurface, pink-lilac shadow tint (gradient by normal / ambient), gold = bright
   yellow metal with warm emission 0.3-0.5, soft rim light. Check the real in-game size.
10. **Roblox budget**: finished pet < ~10-15 k tris as ONE or few MeshParts; separate objects only per colour/part that must be recoloured.

## Step 3 - iterate with discipline
- One change group per iteration (silhouette -> head -> face -> ears -> fur -> wings -> tail -> accessories -> colour -> effects), compare with the
  ref each time, keep a short "differences list" and cross items off.
- Show the user only when the side-by-side genuinely resembles the ref; say plainly what is still different.
- If I cannot reach the ref's quality with procedural modelling, SAY SO and propose the alternatives (never ship a poor imitation):
  `mcp__blender__generate_3d` (image-to-3D from the cropped ref - may cost the user a credit, ask first) then clean up / retopo / re-colour in Blender,
  or ask the user for a different workflow.

## Checklist before showing anything
- [ ] side-by-side with the ref image looked at, differences listed honestly
- [ ] silhouette matches (head ratio, ears, tail, wings)
- [ ] face reads like the ref (eye size/position/style)
- [ ] fur is clumps that flow, no thorn cones, no hose tubes
- [ ] colour gradients as in the ref (white -> blue, gold trims)
- [ ] accessories correct and attached to the body (nothing floating through the model)

## MANDATORY process (user 2026-12-10) - reference-driven modelling only
Installed helpers: `.claude/skills/reference-to-3d/` and `.claude/skills/reference-analysis-validator/` (from github.com/RobLe3/cc-blender-skill, MIT; scripts are local-only, need `opencv-python-headless`, installed). Their SKILL.md mention `../text-to-blender/...` which is NOT installed - ignore that line.
1. **Analyse first**: parts list, proportions (H/W/D), sharp corners vs curves, what is hidden. Write `reference_manifest.json` (expected parts + thresholds). No guessing hidden shapes without a reason.
2. **Primary shape (silhouette) first**: no decoration to hide a wrong main shape; no random Cube/Sphere stacking; no auto-bevel everything; don't make everything round just because it is "stylized".
3. **Blender MCP**: reference image placed in the scene, ORTHOGRAPHIC views for proportion checks, show the user via the viewport.
4. **Measure, don't judge by eye**: flat silhouette/matte render from the SAME camera as the ref -> `reference-analysis-validator/scripts/render_overlay_validator.py` (IoU target >= 0.90, centre drift <= 12 px, bbox <= 3 %). A wrong match is fixed in GEOMETRY, never with material/texture.
5. **Iterate**: blockout -> measure -> fix -> re-render, until the numbers pass. Then (and only then) materials, UV, normals, details, export to Roblox.
6. Never call it done because it "looks nice": it must pass the overlay check against the ref and the report must show the numbers + the overlay picture.
