# Multi-place plan (decided 2026-12-06)

**สรุปไทย:** ตอนนี้ยังสร้างทุกอย่างใน place เดียว แต่แบ่งเขตไว้ชัดเจนเพื่อแยกเป็น 2 place ทีหลัง
- **Place A** = Village + Floor 1-3 (รวมบอส 3) + ลานวาป A + เหมือง / **Place B** = ลานวาป B + เมืองเริ่มต้น (ไม่มีเลขชั้น) + Floor 4-7
- ผู้เล่นสูงสุด **12 คนต่อเซิร์ฟเวอร์** ทั้งสอง place เหตุผล: ให้คนกระจุกกัน เจอกันบ่อย (ไม่ใช่แค่เรื่องโหลด)
- ตัวตัด = สะพาน `Bridge_WarpA_to_WarpB` (Z กลาง = **3400.9**) เป็นทางเดินให้ dev เท่านั้น ตอนแยกจริงตัดออก แล้ววาปจากลาน A ไปลาน B

## Why
Players should meet often. 12 players over 3-4 floors per server = about 3-4 per floor, 20 over 7 floors was under 3.
Side effect: each place has about half the parts (~65k each, estimate) and far fewer players, so the server-load list
(`memory/project-server-load-and-floor-chain.md`) becomes much less urgent. Same experience (universe): one game page,
shared DataStores / passes / badges; separate maps, scripts, servers, player caps. No extra hosting cost (Roblox hosts).

## The boundary (what is where)
| Group | Folders under `Workspace.Map` | Z range |
|---|---|---|
| **A** | Village, Floor1, Floor1Boss, WorldTreeArena, Floor2, Floor2Boss, Floor3, Floor3Boss, `WarpPlazaA`, `Mine` | about -180 .. 3378 (Mine: X -438 .. -228) |
| **SEAM** | `Bridge_WarpA_to_WarpB` (+ visual, rails, walls) and marker `Map.PLACE_SEAM_A_B` | 3378 .. 3424 (mid 3400.9) |
| **B** | `WarpPlazaB`, Town, Floor4 .. Floor7Boss | 3424 .. 8060 (since the bridge-edge alignment, 2026-12-07) |

Layout (2026-12-07): Boss 3 -> bridge 85 -> round plaza A (diameter 120; right = long bridge 168 (two spans) -> Mine 210x210) -> bridge 46 (seam) ->
round plaza B -> bridge 86 -> Town -> Floor 4. Warp spots = painted circle + invisible `WarpCircle.WarpSpot` (attr `ToPlace`);
no portal model and no teleport yet. Place B sizes = Floors 2-3 sizes: floors 312x572, boss floors 210x210, bridges ~85.

- Every Map folder and every part/model in `Bridges`, `EndRamps`, `Bounds`, `Gates`, `WarpPads` carries the attribute
  **`PlaceGroup` = "A" | "B" | "SEAM"** (seam pieces also `PlaceSeam = true`). **New things must get the attribute too**
  (set it when you create them; by Z: < 3400.9 = A, > 3400.9 = B).
- `Config.Places` (`Shared.Config`) holds `SeamZ`, `MaxPlayers = 12` and the floor lists. Metadata only, nothing reads it yet.
- The marker part `Map.PLACE_SEAM_A_B` is invisible, no collision; it only shows the cut line in Studio.

**Capital "Aurelion" (2026-12-07, `Map.Town`)**: octagon ~422x422 studs, centre (0, 21, 3532.8), Z 3322 .. 3744; Floors 4-7
(parts, bridges, walls, terrain) were shifted +204 in Z. Built by `ServerStorage.WorldGen.CapitalBuild` (repo copy
`tools/studio/CapitalBuild.lua`, pieces from `capital_kit.py` / `capital_export.py`); real Roblox water in moat + canals;
warp point `Aurelion` (needs `Cleared_3`). Safe town and its own music are in; NPCs not placed yet. Backup `ServerStorage.MapBackup_2026-12-07_Capital`.

**Bridge ends = map edges (2026-12-07, `Map` attribute `EdgeShift`)**: every bridge now stops at the edge of the floor it joins;
floors were pushed north (up to +310 studs), with terrain, walls, gates, warp pads and the Z constants in scripts. Short walk-ins
(`BridgeWalk` / `WalkSlope`, painted like that floor's ground) fill the old notch. Z numbers in the paragraphs below are from before it.

## Rules while we keep building in ONE place (so the split stays cheap)
1. Never reference across the seam: nothing in A may read Floor 4-7 parts/tables, nothing in B may read Village/Floor 1-3.
   Exception = the warp network list (`Config.Warp*`) which is data, split later.
2. Refer to floors by **name/id** (`"Floor4"`), never by hard-coded world Z or coordinates (zones by `Config.Zones` stay per place).
3. Saved player data must not contain map positions; only floor id + flags (`Cleared_1..7`, level, items). DataStores are
   shared by the universe, so the same save works in both places.
4. New server scripts go in `ServerScriptService.Modules` as now; keep a list of scripts that only make sense in one place
   (e.g. BossService zones of floors 4-7 -> B).
5. Anything new that is global (UI, items, skills, combat) must not assume the other place's map exists (use `FindFirstChild`).
6. Cross-server features later (market, chat, party invites across places) need MessagingService / DataStore; not now.

## Split procedure (when we decide to do it)
1. User creates a second place inside the same experience (Creator Hub > Places), sets **Maximum Visitor Count = 12** on both.
2. In Studio: Publish the current place to the new place slot (both start identical).
3. Place A: delete everything with `PlaceGroup = "B"`. Place B: delete everything with `PlaceGroup = "A"`. Seam pieces:
   delete them in both places (the plazas are the two warp ends).
4. Add `TeleportService`: plaza A warp spot -> Place B (arrive at plaza B); plaza B -> Place A (arrive at plaza A). Players arrive with
   data loaded from the shared DataStore. Party/friends: teleport together into one reserved server (design needed).
5. Place B must check `Cleared_3` on arrival (it is joinable by link) and teleport back otherwise.
6. Config per place: trim `Config.Zones`, `Config.Warp*`, `WarpOrder`, `MonsterZones` to that place's floors.
7. Keep scripts in sync: try Roblox **Packages** (shared scripts across places); if not workable, a copy discipline
   (change in A, then publish the same scripts to B). Not verified yet on this project.
8. Test: join A, clear boss 3 (or set flag), walk through the gate, check data, die/respawn, rejoin, join B directly by link.

## Open items
- Where Floor 7's final boss lives (kept in B) and what players do after it.
- Social hub idea: Village (A) and Town (B) are the meeting places; make them useful (market, vault, board).
- Party/friend teleport across the seam; what happens when A's server is full when you return.
- Warp pedestal network across places (list per place + "other place" entries).
- Fresh server-load numbers after the split (DataStore save rate and monster AI items are lower priority at 12 players).

See also `memory/project-server-load-and-floor-chain.md` (floor chain + server-load fixes done 2026-12-06).
