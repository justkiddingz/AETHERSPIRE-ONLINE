---
name: feedback-damage-numbers-on-top
description: Damage numbers + TOTAL must draw above every nameplate/label - they live on a ScreenGui layer, not BillboardGuis
metadata:
  type: feedback
---

User 2026-12-04: damage numbers over a head must sit ABOVE the name, no name or other label may cover them.
Done in HUDClient: popNumber + the TOTAL draw on ScreenGui `DamageNumbers` (DisplayOrder 2) that follows a world anchor each frame.

**Why:** BillboardGuis (nameplates, status icons, loot tags) all render under ScreenGuis, so a ScreenGui is the only way to stay on top.
**How to apply:** any new floating combat text goes on that layer (`worldLabelFrame`), never a BillboardGui; keep DisplayOrder under menus (5+).
