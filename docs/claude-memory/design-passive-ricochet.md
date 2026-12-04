---
name: design-passive-ricochet
description: "Ricochet (bouncing) of BASIC-attack projectiles is reserved for a PASSIVE, not a skill buff (user 2026-12-04)"
metadata:
  node_type: memory
  type: project
  originSessionId: d98326b6-7b84-40b6-984f-a744f39634a2
  modified: 2026-12-04T09:07:59.652Z
---

User 2026-12-04, asked whether Sniper's Focus should also ricochet: "เก็บการชิ่งของ projectile (เฉพาะตีธรรมดา) เอาไว้เป็น passive ดีกว่า".

- Sniper's Focus (bow B3) stays PIERCE only (straight line), no ricochet. See [[project-bow-skills-new-set]].
- Ricochet = a future passive (passive tree P), applies ONLY to basic-attack projectiles (bow arrows, staff/grimoire orbs),
  never to skills.
- Code that already exists and can be reused: CombatService `takeRicochetCharge` / `ricochetChain` + player attr
  `RicochetCharges` (from the retired old bow skill Chain Shot; currently nothing grants charges).

**Passive tree status (user 2026-12-04 "ยังไม่แก้ passive ใหม่ต้องแก้ใหม่ทั้งหมด"):** the whole passive tree will be REDESIGNED
from scratch later (current one = old 8-weapon layout). Just keep this note; don't touch the passive tree until the user starts that rework.

**Why:** the user wants skill buffs to keep distinct jobs; bouncing is a build choice for the passive tree.
**How to apply:** don't add ricochet to any skill. When the passive tree is reworked, add a ricochet node/keystone for
projectile basic attacks (the current passive_tree.py still has the old 8-weapon layout, see [[project-seven-weapons-classes]]).
