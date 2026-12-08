---
name: boundary-walls-deep
description: "Every invisible boundary wall must start well below ground (user 2026-12-07, after wading under the Floor 4 walls through the stream)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T10:41:45.132Z
---

User 2026-12-07: **every invisible wall must start deeper in the ground, all of them.**

**Why:** Floor 4 walls started at ground height (y 24) while the stream bed was 19.4, so players waded under them out of
the map.

**How to apply:** after building or adding any boundary wall run `require(ServerStorage.WorldGen.DeepWalls:Clone()).Apply()`
(= `tools/studio/DeepWalls.lua`, bottom -40, top kept; skips `GateSky` walls), then walk-test every place water crosses an
edge. Related: [[feedback-no-climbing-tall-structures]], [[floor4-frostveil]].

Also from the same day: when moving floors, move `Map.Bridges.EndRamps` too (they were left behind and made bumps).
