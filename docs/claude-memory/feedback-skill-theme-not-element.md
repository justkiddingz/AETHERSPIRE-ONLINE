---
name: feedback-skill-theme-not-element
description: "NO element stats in the game (removed 2026-12-07); a skill's frost/fire look is class theme only; DoT/status/icons untouched; damage numbers white"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a70e1c60-0265-4d0b-b57f-9a781939d6f4
  modified: 2026-12-06T20:20:49.738Z
---

**REMOVED 2026-12-07 (user: "ตัดระบบธาตุทั้งเกม ... หมายถึง stats นะ ไม่เกี่ยวกับสกิลหรือ icon / dot icon"):** the whole element STAT system is gone - Fire/Thunder/Wind/Frost Flat / Dmg % / Pen / Res, Status chance, element nodes in the passive tree (became Physical damage / Defense), element-coloured damage numbers (`Config.Elements.Order = {"phys"}`, white). `Enemies.splitHit` is physical-only. `DataService.migrateLegacy` strips the removed keys from old saves. Do NOT re-add element stats / element damage unless the user asks.

**What stays:** skills, skill themes / VFX / colours, existing icons (incl. DoT icons), DoT / status effects (burn, bleed, poison, shock) - these are skill-owned and stats never touch them. A skill's colour / theme (frost cyan staff, ember greatsword...) is only class identity, never an element.

**Why:** user corrected me 2026-12-05 (frost skills are not Frost element), then 2026-12-07 cut the element stats entirely.
**How to apply:** skill damage = ATK + Physical/Magic damage % + skill multiplier only. New DoT kinds get no own damage-number colour (normal white). See [[project-staff-skill-roster]].
