# Multi-place plan (decided 2026-12-06)

**สรุปไทย:** ตอนนี้ยังสร้างทุกอย่างใน place เดียว แต่แบ่งเขตไว้ชัดเจนเพื่อแยกเป็น 2 place ทีหลัง
- **Place A** = Village + Floor 1-3 (รวมบอส 3) / **Place B** = เมืองคั่น (ไม่มีเลขชั้น) + Floor 4-7
- ผู้เล่นสูงสุด **12 คนต่อเซิร์ฟเวอร์** ทั้งสอง place เหตุผล: ให้คนกระจุกกัน เจอกันบ่อย (ไม่ใช่แค่เรื่องโหลด)
- ตัวตัด = สะพาน `Bridge_Floor3Boss_to_Town` (Z กลาง = **2857.0**) จะกลายเป็นประตูวาร์ปข้าม place

## Why
Players should meet often. 12 players over 3-4 floors per server = about 3-4 per floor, 20 over 7 floors was under 3.
Side effect: each place has about half the parts (~65k each, estimate) and far fewer players, so the server-load list
(`memory/project-server-load-and-floor-chain.md`) becomes much less urgent. Same experience (universe): one game page,
shared DataStores / passes / badges; separate maps, scripts, servers, player caps. No extra hosting cost (Roblox hosts).

## The boundary (what is where)
| Group | Folders under `Workspace.Map` | Z range |
|---|---|---|
| **A** | Village, Floor1, Floor1Boss, WorldTreeArena, Floor2, Floor2Boss, Floor3, Floor3Boss | about -180 .. 2826 |
| **SEAM** | `Bridge_Floor3Boss_to_Town` (+ its visual, rails, walls, ramps) and marker `Map.PLACE_SEAM_A_B` | 2826 .. 2888 (mid 2857.0) |
| **B** | Town, Floor4, Floor4Boss, Floor5, Floor5Boss, Floor6, Floor6Boss, Floor7, Floor7Boss | about 2888 .. 7047 |

- Every Map folder and every part/model in `Bridges`, `EndRamps`, `Bounds`, `Gates`, `WarpPads` carries the attribute
  **`PlaceGroup` = "A" | "B" | "SEAM"** (seam pieces also `PlaceSeam = true`). **New things must get the attribute too**
  (set it when you create them; by Z: < 2857 = A, > 2857 = B).
- `Config.Places` (`Shared.Config`) holds `SeamZ`, `MaxPlayers = 12` and the floor lists. Metadata only, nothing reads it yet.
- The marker part `Map.PLACE_SEAM_A_B` is invisible, no collision; it only shows the cut line in Studio.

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
   A keeps the bridge up to a warp gate at its end; B gets a matching entry platform at the Town side.
4. Add `TeleportService`: gate at the seam in A -> Place B (spawn at Town); in B the way back -> Place A. Players arrive with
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
