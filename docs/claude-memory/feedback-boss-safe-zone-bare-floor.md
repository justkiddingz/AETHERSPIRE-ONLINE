---
name: feedback-boss-safe-zone-bare-floor
description: Boss safe zones = bare floor (no colour) + thin white edge line; red only on danger; no number labels; no white floor cones under laser effects
metadata:
  node_type: memory
  type: feedback
  originSessionId: 11451d6a-6d21-49ef-81a0-d97510dc9b1b
  modified: 2026-12-11T07:02:26.760Z
---

Every floor boss (user 2026-12-11, approved "ถูกต้องแบบนี้แหล่ะ"):
- Safe spot / safe lane = a HOLE in the red telegraph showing the bare floor - no fill colour at all (green/cyan/white fills were confusing, too bright).
- A thin white line marks the edge between red and the bare floor (circles and lane edges).
- No number labels on telegraphs (Sunfall 1-2-3-4 was "ugly").
- Laser-like moves (Eclipse Sweep spin, Mirage strike): no white floor cone/slice; only the light-beam effect.

**Why:** the user found coloured safe discs hard to read; bare floor reads instantly.
**How to apply:** use BossService `holeField(basis, R, color, transparency)` (:Set / :Follow / :Destroy, works in destroyAll) + `rimRing`/`moveRim`, and white `makeBar` lines for lanes. Client FX scripts must not draw filled discs over safe spots either (QueenFXClient moon discs removed). Boss 1 Overgrowth already did this. Related: [[design-boss-mechanics-ledger]], [[feedback-anim-vfx-standard]].
