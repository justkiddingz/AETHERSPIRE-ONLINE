---
name: project-world-scale-streaming-players
description: "Single-place world scale: Roblox server player cap, one-place vs multi-place, measured part counts per floor, StreamingTargetRadius, estimate for 7 floors / 7x area, user's decision of 20 players per server (2026-12-06 chat)"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T20:00:03.510Z
---

Discussion 2026-12-06 (talk only, NOTHING changed in the game; place at v728). Use this to answer "will the map get too big / how many players / streaming" questions.

**Roblox facts (forum-sourced, not official docs):** max players per server = 200 for everyone (2023 announcement), 700 only in beta/limited (unconfirmed now). Set per place in Creator Hub > Places > place > Access > Maximum Visitor Count; `Players.MaxPlayers` is read-only in scripts. Place currently set to **60**. Terms: one place with all floors = single-place world; separate places + `TeleportService` = multi-place experience; per-group private copies = reserved servers.

**Measured 2026-12-06 (Edit mode):** StreamingEnabled = true, MinRadius 64, **TargetRadius 1024**, PauseOutsideLoadedArea. Workspace 20,220 instances, 16,598 parts, 15,193 MeshParts but only **1,021 unique MeshIds**; only 822 CanCollide, 0 unanchored; 10,142 MeshParts cast shadow; 504 neon, 243 lights+emitters. Parts per area: Village 2,828, **Floor1 12,909** (Env 5,715, GroundCover 6,441, Soldiers 458), WorldTreeArena 671, **Floor2 only 11 (still empty)**, bridges 45. Map spans X -196..196, Z -100..956 (~1,050 long). Studio's 4.5 GB memory reading is Studio itself, not the game.

**Estimates (rough multiplication, not measured):** a Floor-1-density floor ~13k parts -> 7 floors + village ~95-100k; plus mining + fishing floors and Floor 2 +20% ~110-120k. "7x the current area" ~116k parts, Z length ~7,000+ studs (far below precision trouble at tens of thousands). Verdict given: one place is fine; the real risks are (1) TargetRadius 1024 ~ whole current map, so with more floors the client would load ~2 floors (25k+ parts) at once - lowering to ~400-600 keeps client load ~1 floor, the biggest single lever; (2) density inside one floor (turn off CastShadow on GroundCover/small props helps more than radius); (3) server holds the whole world + all monster scripts (100k+ parts usually OK, must be measured in a real session); (4) scripts that grab far parts (minimap, Occluder, WalkThroughFade, DevArena at Y 800) can break under streaming; (5) Studio open/save slower, place file size (limit not checked). Split places only for boss/private dungeons if ever.

**User decision:** "players only 20 per server is enough" - said as a remark, **not yet applied** (still 60 in Creator Hub; user sets it there). With 20 players the server load drops ~2/3; client load unchanged; concern = players spread thin over 7 floors (party finding, 15-min boss grouping), cross-server features (market/chat) would need MessagingService/DataStore.

**Why:** the user is planning Floor 2 +20%, mining floor, fishing floor, 7+ floors in ONE place and wants to know it will not break. **How to apply:** answer from these numbers; if asked for fresh data, re-measure in Edit mode (read-only). Possible next measures if the user asks: per-floor Z extents, part counts at several radii, triangle count, triangle/memory on mobile. See [[feedback-question-is-not-a-request-to-edit]].
