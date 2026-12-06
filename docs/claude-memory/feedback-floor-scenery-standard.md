---
name: feedback-floor-scenery-standard
description: "Standard for dressing EVERY new floor's scenery - dense, mixed sizes, thick foliage, purple trees, mushrooms, grass/flowers/rocks, walk-through props fade when you stand in them (user 2026-12-05)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T06:26:00.760Z
---

When building any new floor (Floor 2+), the scenery must follow what Dawnhollow (Floor 0) and Floor 1 got on 2026-12-05. The camera is a raised shoulder view, so a plain floor looks small and EMPTY.

**Rules**
- **Size mix, randomly placed:** trees come in BOTH original size and x2 (about half each); bushes x1.2-1.8 (never original size only); structures (ruins, giant mushrooms, root arches) x1 / x1.5 / x2; rocks in many sizes (x0.6 - x2.4). Big props should block the view in places (the user complained everything was visible from everywhere).
- **Density:** fill the floor - lots of extra trees (include the purple ones: blossom + spore-twisted trees), bushes, mushrooms, ferns, lavender and flower clusters, logs, our own hand-made grass (GrassTuftS/M/L, GrassPatch) and flowers (Daisy / Trio / Bell / Clover). Themed per zone: clone props that already exist in that zone, mushrooms mostly in the dark zones.
- **Thick foliage:** a scaled-up tree / bush looks hollow because leaf cards do not get denser. For every tree >= x1.5 and bush >= x1.2 add rotated copies of the leaf MeshParts (name suffix leaf*/pine*/blossom*) around the vertical axis through the pivot (trees +2 copies at 50/100 deg, bushes +1-2 at 70/140 deg, copies 94 % / 88 % size so they never z-fight); mark the model `DenseFoliage`, copies `DenseCopy`.
- **Keep clear:** monster spawns (12 studs for new props), camp, warp pads / gates / bridges, paths and water (place only on Grass / LeafyGrass, slope < 2.5), village buildings (big crowns must not cover a building). Check every spawn against props afterwards.
- **Walk-through scenery fades:** props with NO collider (bushes, mushrooms, ferns, flowers, grass, small rocks) turn see-through (LocalTransparencyModifier 0.72) while your character stands inside them. Script `StarterPlayerScripts.WalkThroughFadeClient`, works for any floor whose scenery folders are named `Nature` / `Env` / `GroundCover` under `Workspace.Map.<Floor>`. It is SEPARATE from the Occluder system (`WorldFXClient`, fades solid trees / buildings that block the camera; models tagged Occluder are skipped). Solid props (trees with a Collider part, ruins) must keep a `Collider` part so they are not treated as walk-through.

**Why:** user 2026-12-05 ("environment looks small", "Floor 1 too empty", "everything visible everywhere", "leaves look hollow when scaled", "do the same for later floors").

**How to apply:** before editing `Workspace.Map`, back up what you touch to ServerStorage (Floor0Trees_backup_2026-12-05, Floor1Props_backup_2026-12-05 are the examples), mark new props with an attribute (`Added20261205` style) so they can be removed. Gotchas: scenery parts are `CanQuery = false` and the place uses StreamingEnabled, so GetPartBoundsInRadius cannot find them and cached part lists go stale; a random "x2 tree" must be chosen first and then placed (random-size-while-retrying biases toward small props); `SkillFXClient` is too big to assign `.Source` (use multi_edit). See [[feedback-save-place-every-change]].
