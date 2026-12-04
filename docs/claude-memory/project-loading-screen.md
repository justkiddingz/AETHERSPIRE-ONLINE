---
name: project-loading-screen
description: Loading screen + asset preload (ReplicatedFirst.LoadingScreen); rebuild PreloadIds after adding asset ids in code
metadata:
  type: project
---
Loading screen in game since 2026-12-04 (user asked): black bg, text logo "AETHERSPIRE ONLINE" (GothamBlack, menu blue; a real logo
image may come later), bar + "Loading ... %" and a SKIP button (bottom right, after 1 s). SKIP only hides it: preload keeps running;
player attribute `AssetsPreloaded` = true when done.
- `ReplicatedFirst.LoadingScreen` preloads: Config.Sounds/Music (live), `ReplicatedFirst.PreloadIds` (ids in code), one instance per
  unique content under ReplicatedStorage + Workspace; 6 parallel PreloadAsync workers (sequential was ~70 s cold).
- **After adding asset ids in scripts, run in Edit mode:** `require(game.ServerStorage.PreloadListBuilder).Build()` (clone before
  re-requiring) -> rewrites PreloadIds (298 ids on 2026-12-04).
- Test switch: attribute `SlowTest` (s per batch) on the LoadingScreen script - keep it unset.
