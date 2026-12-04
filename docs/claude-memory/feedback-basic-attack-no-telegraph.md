---
name: feedback-basic-attack-no-telegraph
description: "Basic attacks (boss now, normal monsters TODO) have no red zone and no wind-up, hit instantly in reach with lower damage; boss skill warnings shortened"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7ee1a313-9bbb-4408-bbdb-a5fe9fd11429
  modified: 2026-12-04T14:11:54.510Z
---

User 2026-12-04: the boss basic attack (Root Swipe) = NO red zone, NO cast, strikes at once when in reach, lower damage (80 -> 55). Boss skill warnings were too easy to dodge -> shortened (Spore 2.0 s, Bloom 2.0, Thorn Lines 2.4, Overgrowth 3.8). This overrides [[feedback-boss-telegraph-min-3s]].

**Why:** the old 3 s+ telegraphs and the 0.9 s basic-attack wind-up made the boss trivial to dodge; the swing also started before the boss was in reach so it never hit.
**How to apply:** when the boss is finished, ALSO convert the basic attack of normal monsters (MonsterService telegraphAttack) the same way: no red zone, instant hit when in reach, somewhat lower damage. Skills of monsters keep their telegraphs. The boss starts its swing only when the target is already in strike reach (same reach as the hit test).
