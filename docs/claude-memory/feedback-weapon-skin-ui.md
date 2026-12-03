---
name: feedback-weapon-skin-ui
description: How the wardrobe WEAPONS tab must look (user's step-by-step rulings 2026-12-04) - icon-only bag-sized cells, one row per floor, whole-frame red, no overlay
metadata:
  type: feedback
---

Wardrobe (U) WEAPONS tab rules from the user (2026-12-04):
- One long row per floor with all 7 weapons (Axe, SwordShield, Daggers, Spear, Bow, Staff, Grimoire); NO STR/DEX/INT grouping, NO set names, NO weapon names - icons only.
- Cell size/look = the bag slot (`InventoryClient` EQ = 54 px, GAP 5, image `1,-8,1,-8` offset 4, C_SLOT bg, 1.5 px border). Look at the bag's real code/slot as the reference ("ดู icon ในช่องกระเป๋าเป็นตัวอย่าง").
- Wrong weapon type: paint the WHOLE frame red (background + border). He asked for a red light over the icon, then retracted ("เอ้ยไม่ต้อง", "เอาแบบนี้แหล่ะ") - keep icon on top, no overlay.
- Nothing may stick out of the cell (worn tick badge sits inside the top-right corner; ClipsDescendants).

**Why:** he iterated the layout five times; the first versions (labels, STR/DEX/INT rows, 190 px cells, badge hanging over the border) were rejected.
**How to apply:** when touching `SkinClient` makeWeaponRow or adding another icon grid, copy the bag slot exactly; verify with a Play screenshot. See [[project-seven-weapons-classes]] and [[progress]].
