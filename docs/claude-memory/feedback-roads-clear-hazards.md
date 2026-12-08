---
name: roads-clear-and-hazard-streams
description: Floor layout rules from the Floor 5 import (user 2026-12-07) - nothing on roads, bridges line up with the road, nothing placed on lava / water, streams run diagonally
metadata:
  type: feedback
---
User 2026-12-07 on Floor 5:
- Nothing may stand in the way on the roads; a bridge must line up exactly with the road that uses it.
- Nothing is placed on lava except what is designed to be there (fall rocks, pool rims, the bridge).
- A lava stream should not cut straight across the floor: one winding line from the lower right corner to the upper left corner.

**Why:** straight cross-floor streams looked wrong, bridges missed the path, props blocked walking.
**How to apply:** after generating a floor layout, run an automatic road-clear and hazard-overlap pass (see cinder_floor.py) and check each bridge against its road. Related: [[floor-scenery-standard]], [[anticlimb-check-every-prop]].
