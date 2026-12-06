---
name: feedback-test-on-arena
description: "ALWAYS test skills / VFX / damage on the sky ARENA (Workspace.DevArena, Y=800) - never the village training yard (water). User scolded twice (12-03, 12-05): re-read this BEFORE the first Play test"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T11:49:14.646Z
---

User 2026-12-03: "ตอนที่นายทดสอบสกิลให้ขึ้นไปบน arena สิ" - when Claude tests skills, go up to the dev arena (round platform at Y~800, centre (0,800,0), dummies at roughly (-16/0/16, 28), (-9/9, 10), (0,-8), sparring NPC at (-30,0) / (0,803.8,28); ARENA button next to DEV, or `char:PivotTo`).
User 2026-12-05 again ("ทำไมไม่ขึ้นไปทดสอบบนลานทดสอบบนหัว? ไม่จดจำไว้เลยเนาะ") after Claude tested Staff skills on the village training yard (32,-89) and stood in the stream.

**Why:** the training yard at (32,-89) is by a stream and test characters keep falling into the water; the arena has walls all round.
**How to apply:** FIRST action of any in-game skill/VFX test: `GateService.NoteTeleport(p, 3)` then `char:PivotTo(CFrame.lookAt(Vector3.new(0,806,50), Vector3.new(0,806,28)))` (server execute_luau), set `DevNoCooldown`/`DevAllSkills` attributes, fire skills with the client `Remotes.UseSkill:FireServer(id, aim, point)` for ones not on the bar. Take screenshots on the arena, check the console. Delete the arena before publishing (CLAUDE.md pre-publish list). See [[feedback-test-character-select]].
