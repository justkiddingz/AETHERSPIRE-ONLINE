---
name: warp-ui-night-lights
description: "Warp window with WORLD 1 / WORLD 2 tabs (2026-12-09) and the night light fixes (Floor 3 camp, boss 1 arena)"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T13:50:32.203Z
---

2026-12-09, in game: `WarpMenuClient` in the Ring Gauge style with tabs from `Config.WarpWorlds` (World 1 = place A, World 2 =
place B). **Later (when the places are really split):** a warp across worlds shows the loading screen and teleports to the other
place - user said not needed yet. All 10 landings checked OK.

Night lights (user: Floor 3 camp far too bright, boss 1 arena far too dark): Floor 3 torches Night 1.5->0.45 (range 13),
campfire 3->1.1, waystone 1.4->0.7, nearby firefly lights ~1.4->0.12 (range 12); `Map.Floor1Boss.NightFill` = 13 soft DNLight parts.
Backups in `ServerStorage.Backup_BeforeWarpUI_2026-12-09`. Check night in Play by setting `workspace.DayCycleStart`
(`Shared.DayNight.ElapsedForClock`). See [[feedback-save-place-every-change]].

User then asked to remove ALL glow at tent camps (eye strain, e.g. the mine): camp lights cut hard on floors 1-7 + Mine, lamp / window neon -> SmoothPlastic (v1027, backup `Backup_BeforeTentGlow_2026-12-09`); not yet verified on screen. Keep camps dim.
Mouse look is 1:1, no smoothing (user: laggy) - `CameraClient`, v1028; keep it that way.
