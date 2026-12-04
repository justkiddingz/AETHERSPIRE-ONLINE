---
name: feedback-boss-telegraph-min-3s
description: "The RED danger zone of every boss skill must be on the ground at least 3 s BEFORE the move really lands; deadlier = easier to dodge in time"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7ee1a313-9bbb-4408-bbdb-a5fe9fd11429
  modified: 2026-12-04T11:07:59.670Z
---

User 2026-12-04 (while designing the Floor 1 boss Grovewarden), clarified: the RED zone (circle / cone / line) must appear on the ground at least 3 s ahead of the moment the move actually hits (not just a wind-up animation),
and the more severe the move, the more forgiving the dodge must be (not hard to escape in time).

**Why:** 10-12 players share the arena and boss skills cannot be evaded by skills ([[design-decisions]]), so fairness comes from readable, generous telegraphs.
**How to apply:** Config.Bosses.<Boss>.Skills Warning >= 3 (the older test values 2 / 2.5 s are too short); big moves (arena wipe, huge circles) get a longer
warning and a safe spot that is easy to reach (close white zones, wide gaps). Check run distance: escape distance must be reachable in the warning time at normal walk speed.
Only the boss's plain basic attack (evadable/blockable) may be quicker.

**Boss AI loop (user 2026-12-04):** the boss keeps using its plain BASIC attack between skills (basic attack = evadable/blockable, short wind-up is fine),
and EVERY boss skill has its own cooldown (no spamming; skill picked when off cooldown, otherwise basic attack). Applies to all bosses.

**Boss targeting (user 2026-12-04):** the boss picks its target at RANDOM among the players who have hit it (inside the arena), re-rolled for each attack -
it must NOT lock onto and chase one single player. Applies to all bosses (Grovewarden first).
