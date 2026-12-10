---
name: project-enhance-stones
description: "Enhance (+) system BUILT + in game 2026-12-09 (v1134-1138): stones, server roll, +N labels, anvil picture over the head, sounds; stone look approved (style B wrapped whetstone)"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T08:21:51.295Z
---

Enhance stones icons APPROVED by the user 2026-12-09 ("OK icon ดูดี"):
- Look = style **B "wrapped"**: black whetstone with dark-leather straps, a red glow line running all the way round each strap, white edge highlight, grit scratches and red embers. ONE colour tone for all 3 tiers (black / red / white); tiers differ by detail: 1 / 2 / 3 straps, iron clasp from tier 2. No white tusk caps.
- Names (plain, user: "ตรงตัว"): **Enhance Stone** (+1~+4), **Greater Enhance Stone** (+5~+7), **Superior Enhance Stone** (+8~+10). These replace the old plan's Temper Stone / Crystal / Heart.
- Script `Assets/Blender/scripts/temper_stones_styles.py` (STYLE_MODE "b_icons" / "b_show"). Icons: `Assets/Icons/Items/TemperStones/B/` (256 px), game crops in `B/game/` (128 px).
- Rejected: cute pastel colours (v1), different colours per tier, white tusks. The user said: design from the item's FUNCTION, not its name.

**Why:** the user wants a cool, dark look, with tiers told apart by detail.

**How to apply:** next, upload the 3 icons, add the item defs, then build the Enhance (+) system (rules in design-items-plan / [[project-affix-crafting-redesign-plan]]), reusing the blacksmith chance bar.

**UPDATE 2026-12-09 night: the system is BUILT and in game** (v1134 labels, v1137 anvil effect). +1..+10 on `it.e`, fail = stone lost + chance to drop one level, never breaks.
Effect: hand-drawn anime anvil + big hammer over the enhancer's head (`Shared.EnhanceFx`), sounds E1A / E2C / E3A, radius `Config.Enhance.FxRadius` 15 (unconfirmed). Details + open items: progress.md "NEWEST (2026-12-09 night 2)".
