---
name: queue-ground-fx-follow-terrain
description: "QUEUE (do later, user 2026-12-09): ground rings / magic circles sink into uneven ground - make them follow the terrain"
metadata:
  type: project
---

User 2026-12-09: ground effects (magic circles, rings) on a monster sink into the ground where it rises (waist-high mound).
User said to note it and do it later; nothing built.

**Why:** floors have real elevation (see [[feedback-floor-elevation-standard]]).

**How to apply:** suggested fix = one shared helper for all weapons: ring split into 24-48 segments, each raycast down for
height + normal; spikes / planted kunai raycast one by one; small foot rings just tilt to the ground; hide segments on cliffs.
