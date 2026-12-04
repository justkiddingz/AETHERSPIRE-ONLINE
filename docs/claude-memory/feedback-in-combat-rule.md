---
name: feedback-in-combat-rule
description: "IN COMBAT status starts ONLY when damage is dealt or taken (LastCombat) - never from locking a target, drawing the weapon or a swing/cast that hits nothing"
metadata:
  type: feedback
---

User 2026-12-04: "incombat สถานะนี้จะขึ้นก็ต่อเมื่อทำดาเมจแล้วหรือโดนทำดาเมจแล้ว ไม่ใช่เพียงแค่คลิกซ้ายล็อคเป้า".
Implemented: `CombatService` tick sets attribute InCombat = LastCombat within Config.Combat.SheatheDelay (LastCombat is set by
Enemies when the player deals damage and by PlayerService.DamagePlayer when hit). Same rule for InventoryService.inCombat
(weapon swap), GateService warp check, DataService/LoadoutService (already LastCombat).

**Why:** locking a target is just selection; the user doesn't want running/warping/swapping blocked by it.
**How to apply:** any new "in combat" gate uses LastCombat only, never LastAttack / WeaponDrawn / target lock. Different needs get their
own flag - e.g. "a skill is still playing out" = attribute SkillBusyUntil (SkillService), which blocks weapon swaps
("Can't change weapons while a skill is in use."). Skills never work with the wrong weapon; weapon-skill buffs end on weapon type change.
