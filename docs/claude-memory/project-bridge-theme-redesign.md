---
name: project-bridge-theme-redesign
description: "User 2026-12-07: every bridge must be restyled to its floor's theme; only the first town's bridge stays as it is"
metadata:
  type: project
---

User 2026-12-07: improve every bridge so it shares its floor's theme; keep the original look **only for the first town (Dawnhollow) bridge**.

**How to apply:** design in Blender and show first, then put in game. Follow [[feedback-bridges-end-at-map-edge]] (ends at map edge, deck level, continuous ground) and [[feedback-anticlimb-check-every-prop]]. The Floor 7 -> boss arena bridge is already the sanctum style.

**Done (in game, v944):** 16 bridges themed by `tools/studio/BridgeThemesBuild.lua` (meshes from `bridge_themes.py` / `bridge_export.py`), junction caps added at 3 ends, walked both ways. User then asked for the warp-gate plaza floors to match: `tools/studio/WarpPlazaTheme.lua`. Bright Neon washes out in Play - keep glow lines thin and mid-dark.

Gotcha: big no-collider models inside `Nature` / `Env` / `GroundCover` folders turn see-through when you stand in them (`WalkThroughFadeClient`) - this made the Floor 7 boss bridge transparent. Put built structures in a `Structures` folder.
