---
name: project-boss5-arena-hall
description: "Floor 5 boss arena = throne hall of the Cinder Sovereign; in game 2026-12-07 (v922) - user's requirements and where the sources are"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T13:03:29.587Z
---

Floor 5 boss arena "throne hall" is IN GAME (2026-12-07, v922): `boss5_arena_concepts.py` arena_D -> `export_boss5_glb.py` (asset 133807517745483) -> `tools/studio/Floor5BossBuild.lua` (`ServerStorage.WorldGen`, backup `ServerStorage.Floor5Boss_before_hall`). Boss = [[feedback-bosses-fantasy-not-animals]] concept B, NOT sculpted yet. User also asked for orange fireflies on the lava floor (very dark at night): `tools/studio/Floor5Night.lua` (Floor5.NightGlow), run it again after any Floor5Build.

User's asks in order: mix concept A + field-of-swords, no trees, feel like a boss hall; no knight statues (now twin lava falls); fewer columns and fewer standing swords (3 columns + 2 swords per side wall); **entrance and exit ends identical**; **walls tall enough that the arena cannot be seen from outside**; **floor ring follows the boss-floor standard** (bright ring at r60 studs like Floor 1 / 4 `FloorGlow`, theme pattern inside).

**How to apply:** keep these when importing and for later boss arenas' floor ring; import needs standard 210x210, gates 22 studs, bridge junction standard, anti-climb walls (lava basins too), PlaceGroup, map backup.
