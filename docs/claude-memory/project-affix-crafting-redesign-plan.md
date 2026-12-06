---
name: project-affix-crafting-redesign-plan
description: "PLAN (not built, user 2026-12-07): weapon affixes become hard to get via crafting stones with a % chance (press, may fail); total stat count cut to a few simple ones"
metadata:
  type: project
---

User 2026-12-07 (after cutting element stats): will change how weapon affixes are made - **crafting with stones that has a % success chance (press the stone, it either sticks or not), and make it hard**. Also **reduce the number of stats to a small set** so the system is easy to understand in the future. **NOT built yet - user said "ยังไม่ทำ จดไว้" (note only).**

**Why:** keep the item system simple and understandable; affixes should be a rare, earned result of crafting.

**How to apply:** do not rework affixes / stats / crafting stones unasked. When the user starts this: it replaces the current drop-weight / craft-weight affix pools (`Shared.ItemSystem` CAT, W_DROP / W_CRAFT, board "Items" topic, `tools/design/items_excalidraw.py`) and probably prunes `Items.StatOrder` (28 affixes today after the element removal). Ask which stats survive before cutting. Related: [[feedback-skill-theme-not-element]], [[stats-plan-pending]].
