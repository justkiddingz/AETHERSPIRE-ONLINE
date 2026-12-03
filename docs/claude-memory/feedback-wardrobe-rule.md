---
name: feedback-wardrobe-rule
description: "Wardrobe/skins rule - Starter Outfit row = creation outfit worn AS A SKIN; skins come off only via \"Take off all\" or clicking the worn piece again"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T10:01:32.458Z
---

Wardrobe (SkinClient / SkinService), user 2026-12-03 (corrected me after I made the Starter row "take off"):
- Every piece clicked in the wardrobe is a SKIN that covers the equipped-gear look - INCLUDING the "Starter Outfit"
  row (= the outfit chosen at character creation; ids `Starter_<Slot>`, request `WearStarter` / `Wear`).
- A skin comes off ONLY by (1) the top "Take off all" button (`RemoveAll`) or (2) clicking the worn piece again
  (`Remove`, per piece). Then the gear equipped in the bag shows.

**Why:** the user explicitly asked "จำได้ไหม" - they had already stated this rule once and I implemented the starter
row as "remove skin", which showed the bag gear instead of the creation outfit.

**How to apply:** never map any wardrobe button other than "Take off all" / re-click to removing skins. Related:
[[feedback-ui-character-preview]].
