---
name: feedback-defense-is-dodge-not-invuln
description: User 2026-12-05 - defense skills raise the DODGE value (EvadeChance), never true invulnerability; durations differ per class theme
metadata:
  type: feedback
---

User: "มันคือการหลบ เพิ่มค่าหลบ ไม่ใช่อมตะ" and "ระยะเวลาบัพ กับการส่งผลของสถานะ ไม่ต้องเท่ากันเป๊ะๆ" (tune by class theme, use MMO principles).

**Why:** i-frames are an exploit risk (user 2026-12-04); the game already does this: Fade Step EvadeChance 1 for 3 s, Evasive Roll 0.8 for 3 s, boss signatures undodgeable.
**How to apply:** write every defense as "ค่าหลบ +X% N วิ" in drafts, board, md. Never trust `require(Config)` alone in Edit mode (stale cache): clone it. Check the skill handler code before claiming how a skill behaves. Stun/DoT/buff/defense durations: start from the Dagger + Bow numbers ([[feedback-skill-build-method]]), then vary by class theme.
