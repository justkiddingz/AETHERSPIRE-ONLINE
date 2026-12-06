---
name: feedback-no-climbing-tall-structures
description: "Scenery taller than the character must never be climbable (no shooting monsters from height); HeightGuardService enforces it, new collision shapes must follow it"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a70e1c60-0265-4d0b-b57f-9a781939d6f4
  modified: 2026-12-06T17:11:47.915Z
---

User 2026-12-06: any structure/prop taller than the character must be impossible to jump or walk onto, so players cannot climb and shoot monsters from above.

**Why:** ranged classes could exploit height (monsters cannot reach them).

**How to apply:** `ServerScriptService.HeightGuardService` checks what each player stands on; if it is a scenery prop / cliff (Map.<Floor>.Env / Nature / Cliffs) more than 5.5 studs above the terrain, the player is put back on the ground beside it (2 ticks, 0.35 s each). Bridges, gates, camps, arenas are not scenery folders so they stay walkable. When building new props (new pyramid, colossus, ruins) give them vertical-walled collision (no steps / ledges a player can use), not stepped boxes. Related: [[project-live-vs-studio-split]].
