---
name: feedback-bow-arrow-s1-template
description: Every bow arrow projectile copies the S1 Somersault Volley arrow (energy head + layered lance + streamer) - always
metadata:
  node_type: memory
  type: feedback
  originSessionId: d98326b6-7b84-40b6-984f-a744f39634a2
  modified: 2026-12-04T05:07:01.897Z
---

User 2026-12-04: "ลักษณะของลูกธนูที่พุ่งออกไป จำไว้นะว่าให้เอาท่าแรกเป็นแบบอย่างเสมอ ของธนู" - every arrow a bow skill shoots must look
like the S1 Somersault Volley arrow (IMPACT.SomersaultVolley in BowSkillClient): big energy head (sky shell ball + white core ball),
3-layer BowLance (DEEP shell / BLUE body / WHITE core), BowTail + lit tail, spark emitter + point light, flies then runs THROUGH
and thins out. Follow-up same day: "ลักษณะของลูกธนูให้เหมือนกันทุกท่า ยกเว้นบางอันอาจจะมีแสงเพิ่มขึ้น ขนาดเพิ่มขึ้น แล้วแต่ฉันจะสั่งอีกที" - SAME arrow in every
skill; extra glow or a bigger size ONLY when the user orders it for that skill (don't decide that yourself). The basic attack's
smaller S1 arrow was the user's own call ([[project-bow-skills-new-set]]).

**Why:** S2 Pinning Shot used slim plain arrows; the user said it was not good and set S1 as the permanent template.
**How to apply:** reuse/factor the S1 arrow builder for every new bow projectile; never invent a different arrow look. Also see [[feedback-bow-vfx-archery-not-magic]].
