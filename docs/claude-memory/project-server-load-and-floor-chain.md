---
name: project-server-load-and-floor-chain
description: "2026-12-06 flat floor chain F2-F7 + Town built, server-load fixes 1-3 done (Nearby.Fire, monster wake/sleep, stream radius 500), and the open list to discuss"
metadata:
  node_type: memory
  type: project
  originSessionId: a70e1c60-0265-4d0b-b57f-9a781939d6f4
  modified: 2026-12-06T07:34:47.734Z
---

**Built 2026-12-06 (place v730 -> v732):** flat placeholder floors only. Bridges after boss 1 = x1.5 (61.7 long, Boss1->F2 lengthened in place). Floors F2-F7 = 312 wide x 572 long, boss zones 290x290 (same as F1), **Town** (unnumbered, theme undecided) 240x217.5 between boss 3 and Floor 4, floor tops rise +3 per bridge (F2 top 9 ... Boss7 top 45), Z runs 855 -> 7047. Folders `Map.Floor2..Floor7`, `Map.Floor2Boss..Floor7Boss`, `Map.Town`; each has one `Ground` part; perimeter InvisibleWalls in `Map.Bounds`; bridges `Bridge_<A>_to_<B>` + `EndRamps`; `Config.Zones` has names for all; Floor 2 warp pad/position moved to Z ~932/935. Backups: `ServerStorage.MapBackup_2026-12-06_F2Chain`, `Config_OLD_before_floorchain`. Town has NO safe zone yet. Gate pushes players back to Z 521 until boss 1 is cleared (testing beyond it needs the gate removed/flag set).

**Server-load fixes done (user: "ทำ 1.2.3"):**
1. `Modules.MonsterService`: floor wake/sleep. Spawn points with no player within 450 studs stay "pending"; idle monsters whose home has no player within 520 are removed silently and go back to pending; 12 spawns per 2 s tick; sleep step skipped while any player has no body (menu/dead). Tested: Y~800 -> 1 monster left, back at camp -> refills. Bosses (BossService) and training dummies are NOT covered.
2. `Modules.Nearby` (`Nearby.Fire(remote, ...)`, radius 250, caster always gets it): 81 `FireAllClients` call sites in 14 server modules rewritten (DamageNumber, SkillFX, ArrowFX, AttackFX, warp, mount, heal). `Notify` and `BossFX` stay FireAllClients on purpose. Tested near/far. Side effect to watch: a far client can miss a CastStart/CastCancel pair.
3. `workspace.StreamingTargetRadius` 1024 -> 500 (Min 64 unchanged). Client scripts were already streaming-aware; "Infinite yield" warnings on soldiers are normal. Needs a real walk-through test of minimap / warp pedestals / gate holograms.
Script backups: `ServerStorage.ScriptBackup_2026-12-06_nearby_wake`.

**Open list to discuss (user asked to note it):**
- Players per server: user wants 20; Creator Hub still 60 (user sets it). Do a real load test before raising above 20.
- Turn off CastShadow on GroundCover / small props (63% of parts cast shadows).
- Mobile memory: mesh variety will grow (now 1,021 unique; maybe 2-3k) - test on a phone; Terrain size per floor + place file size unmeasured.
- ServerStorage holds 61k instances (old backups, AssetPreview, new MapBackup/ScriptBackup) - clean before publishing.
- Monster count per floor (~90 on F1): with 7 floors, tune wake radius / respawn; boss spawning per floor not designed.
- Town safe zone (`Config.SafeTown` is Z<=45 only), Town theme, warp pads/`Config.Warp` entries for floors 3+, gates/barriers per floor.
- Scripts that read far parts (minimap, Occluder, WalkThroughFade) under radius 500.
- Party finding / 15-min boss grouping with only 20 players spread over 7 floors.

See [[project-world-scale-streaming-players]] for the earlier measurements.

**User decision 2026-12-06 (later):** stay in ONE place; only if real problems show up in testing, split into a Multi-place experience (TeleportService).

**User decision 2026-12-06 (final): max 20 players per server** ("60 is too many"). Not yet set in Creator Hub (still 60 there; user sets it: Places > Access > Maximum Visitor Count). The DataStore save-rate and monster-AI items stay on the list for later, lower priority at 20.

**User decision 2026-12-06 (supersedes "stay in ONE place" and "20 players"): MULTI-PLACE, 12 players per server, to keep players concentrated so they meet often.** Place A = Village + Floors 1-3 (+ boss 3). Place B = Town (unnumbered) + Floors 4-7. Cap 12 per server in both (set in Creator Hub by the user). Reason = player density (fewer floors per server), not only load. Needs: second place in the same universe, TeleportService at the boss-3 -> Town bridge, DataStore shared (save must not depend on map coordinates), B must check the Cleared_3 flag on arrival (joinable by link), scripts kept in sync (try Packages, unverified), party/friends teleport together (reserved server). Until the split is built, keep working in the current single place; the flat Town + F4-F7 slabs built 2026-12-06 move to place B later. Open: where Floor 7 final boss lives (kept in B), social hub idea for Village/Town.

**Boundary built 2026-12-06 (v733):** attribute `PlaceGroup` (A/B/SEAM) on all Map folders + bridge/ramp/bounds/gate/warp parts (A=126, B=120, seam=14), marker part `Map.PLACE_SEAM_A_B` (Z 2857.0), `Config.Places` (metadata), backup `ServerStorage.Config_OLD_before_places`. Full plan + rules + split steps in repo `docs/MULTIPLACE_PLAN.md`, pointer added to CLAUDE.md. New map objects MUST get PlaceGroup.
