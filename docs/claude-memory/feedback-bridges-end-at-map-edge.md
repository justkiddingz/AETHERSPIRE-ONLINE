---
name: bridges-end-at-map-edge
description: "STANDARD (user 2026-12-07 'จดไว้เป็นมาตรฐาน') for every bridge / floor junction: ends at map edge, deck level with floor, one continuous ground, zone line + music + gate where you step off"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T11:45:30.952Z
---

User 2026-12-07 asked to keep this as a standard for every floor, now and new ones.

1. **Bridge ends exactly at the map edge**; nothing of the floor sticks out past it.
2. **Each deck end is level with that floor's surface** (tilt the bridge, no helper ramps).
3. **One continuous ground**, never a raised strip: terrain floors = copy the floor's own terrain voxels to the junction
   (sand/mud floors with part aprons also need an apron-look edge cap, terrain edges round off); part floors = same
   material/colour as the ground. Never brick on a floor whose ground is not brick.
4. **Zone line = where you step OFF the bridge going forward**: `Config.Zones` / `Config.Music` MaxZ = bridge north end,
   condition gate just inside it.

**Why:** user rejected overhanging floors, brick walk strips and raised slabs one after another.

**How to apply:** check the look in **Play** (Edit-mode screen_capture drew terrain ~2 studs low), then walk both ways.
When moving floors also move terrain (4-stud cells), `Bounds` walls (+ DeepWalls), gates + holograms, warp pads, Z constants
(Config zones/music/warp/arena/seam, DevCooldownService teleports, HUD/MineCamera/Minimap/Tumbleweed/DustDevil clients)
and position attributes. Done in game: `Map` attributes `EdgeShift`, `DecksLevelled` (do not re-run). Repo copy:
`docs/claude-memory/feedback-bridge-junction-standard.md`. Related: [[boundary-walls-deep]].
