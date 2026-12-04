---
name: feedback-sounds-one-at-a-time
description: "Skill/weapon signature sounds: make them ONE skill at a time and let the user listen before moving to the next"
metadata:
  type: feedback
---

User 2026-12-04: "เสียง ทำต่อเลยก็ได้แต่ทำทีละสกิลให้ฉันฟังก่อน" - sound work is approved, but build one skill's sound, let the user hear it (file / in-game), wait for OK, then the next.

**Why:** user wants to judge each sound by ear; a batch of unheard sounds wastes work.
**How to apply:** synthesize via `tools/audio/*.py`, give the user the .wav path (and/or play in Studio), stop and wait. Follows [[feedback-anim-vfx-standard]].

**Listen to the FILE first (user 2026-12-04 "ให้ฉันลองฟังก่อนดิอย่าเพิ่งรีบเอาเข้าเกม"):** after synthesizing a sound, open the .wav for the user
(Start-Process) and WAIT for OK before uploading / adding to Config / wiring it in game.
Shared buff sound (user: one sound for every buff of every class): not made yet - all attempts deleted, see [[feedback-buff-debuff-sound-tone]].
