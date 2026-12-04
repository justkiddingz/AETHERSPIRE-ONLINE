---
name: feedback-bow-light-kit
description: User liked A2 Barbed Volley's extra light; every bow attack skill uses the GLOW kit in BowSkillClient
metadata:
  type: feedback
---

User 2026-12-04 on A2 Barbed Volley's added light: "ฉันชอบแสงแบบนี้นะ เพิ่มลงในสกิลที่ผ่านมาด้วย" (after first saying the
skill had too little light/particles).

**Why:** the user wants bow attacks to read brighter (bow glows, light pops, ground light lines), not just the arrow.

**How to apply:** every bow ATTACK skill (S1, A1, S2, A2 done; future S3/A3/...) calls the shared `GLOW` kit in
StarterPlayerScripts.BowSkillClient: `GLOW.bow` (bow light + motes + limb light trails while shooting), `GLOW.release`
(needles + motes + light pop per release), `GLOW.land`
(sparks + light where an arrow ends). Still archery, no magic rings: see [[feedback-bow-vfx-archery-not-magic]],
arrows still = [[feedback-bow-arrow-s1-template]]. B1 Hawk Eye / D1 Roll were not changed.

**NO ground light lines:** user 2026-12-04 rejected the light line on the ground under shots, straight ("เส้นตรงๆ ไม่สวย") AND curling ("เอาออกไปดีกว่า มันแปลกๆตา"). GLOW.streak is kept in code but unused - never call it.
