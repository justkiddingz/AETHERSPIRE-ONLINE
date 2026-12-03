---
name: feedback-test-on-arena
description: "Test skills / damage in Play on the sky ARENA (Workspace.DevArena, Y=800), not on the ground, because the ground test spot is next to water and the character falls in"
metadata:
  type: feedback
---

User 2026-12-03: "ตอนที่นายทดสอบสกิลให้ขึ้นไปบน arena สิ" - when Claude tests skills, go up to the dev arena (round platform at Y~800, centre (0,800,0), dummies at roughly (-16/0/16, 28), (-9/9, 10), (0,-8), sparring NPC at (-30,0); ARENA button next to DEV, or `char:PivotTo`).

**Why:** the training yard at (32,-89) is by a stream and test characters keep falling into the water; the arena has walls all round.
**How to apply:** after the Play/PLAY-click steps in [[feedback-test-character-select]], teleport the character to ~(0,806,50) facing -Z and lock arena dummies (client `player.CurrentTarget.Value = model`) for dash / approach tests. Delete the arena before publishing (CLAUDE.md pre-publish list).
