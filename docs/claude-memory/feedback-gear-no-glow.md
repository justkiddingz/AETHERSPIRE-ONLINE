---
name: feedback-gear-no-glow
description: Normal (floor) gear sets have NO glow/emission at all - glow is reserved for future sellable skins
metadata:
  node_type: memory
  type: feedback
  originSessionId: 583987f5-4663-462b-ab02-37eec91a0386
  modified: 2026-12-02T06:19:33.370Z
---

All normal equipment sets on every floor (the 21 floor sets in gear_floors.py, and any future normal drop gear) must
have **no glowing / emissive parts**: no glow lines, no emissive crystals, no glowing halos or eye slits.
Glow (and similar flashy effects) is reserved for a **skin system sold later** (cosmetics, no pay-to-win - see
[[design-decisions]] monetization).

**Why:** user 2026-12-02: "ชุดธรรมดาพวกนี้ทุก floor จะไม่มีการเรืองแสงใดๆนะ เดี๋ยวจะทำระบบสกินมาขายในอนาคต" -
the paid skins need something visibly special that free gear doesn't have.

**How to apply:** when building or refining normal gear, the old glow key `g` becomes a plain (non-emissive) accent
colour / polished metal / matte crystal. Keep detail lines and crystals as shapes (they define the set), just not
lit. Floor 7's halos / orbiting crystals / floating shield crystals stay as shapes, just not glowing
(user: "floor7 ก็คงไว้แบบเดิมแค่ไม่เรืองแสง"). Code switch: `SKIN_GLOW` in gear_t1.py (default False). Floor coolness must come from silhouette, layers, materials and colour, not light. See [[feedback-gear-design]].
