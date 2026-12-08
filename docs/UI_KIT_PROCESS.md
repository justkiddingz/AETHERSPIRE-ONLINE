# UI kit process (user 2026-12-08)

How we design the game's UI frames (HP card, windows, buttons, slots, tooltips ...). Started with the bottom-left
player card. Read this before changing any UI frame. Images follow `docs/ASSET_ART_DIRECTION.md` too.

## Theme (locked by the user)
- **Navy + gold + white/cream**, the same as the round menu button icons (`Assets/Icons/_sheet_menu.png`):
  deep navy enamel, gold rims, cream-white text and symbols, soft blue glow.
- Base shape language = design **"B Arcane Orb"** (picked 2026-12-08 from quick in-game mockups A/B/C, then B1/B2/B3):
  glass/enamel panel, round level orb on the left, pill-shaped bars.
- Not wanted: frames that look like plain rectangles and basic corners only ("เหลี่ยมแต่มุมพื้นฐานเกินไป").
  Every frame needs designed details (bevelled gold rims, orb bezels, gems, filigree ...).
- The look must work for ALL future UI frames, so every piece (rim, enamel, gem, orb, bar trough) is a reusable part.

## Steps
1. **Quick mockups in Studio** (optional, for shape / layout only): a temporary ScreenGui built from `execute_luau`
   during Play (never saved), 3 options side by side, screenshot, the user picks a direction.
2. **Design in Blender as code**: `Assets/Blender/scripts/ui_card_kit.py` (scene `UICard`). Curves extruded into 3D,
   bevelled gold, glossy orb, 3 variants stacked; Cycles render (front orthographic camera, key top-left, fill
   front-right, rim behind) -> `Assets/Blender/UIKit/card_variants.png` + real-size sheet `card_variants_realsize.png`.
3. **The user picks** (or mixes) a variant. Iterate in Blender until approved. Nothing goes in game before the OK.
4. **Cut for Roblox**: render each part separately on a transparent film: frame as a **9-slice** image (corners fixed,
   edges stretch, `ScaleType = Slice`), orb / gems / emblems as plain images, bar fills as images or gradients.
   Text (HP numbers, level) stays real Roblox text, so it can change.
5. Upload (Open Cloud) after approval, wire into the HUD, check in game at real size, then use the same parts for
   the next frames (windows, buttons, slots).

## Status
- 2026-12-08: card variants 1 Gilded Orb / 2 Crowned Filigree / 3 Winged Halo rendered -> the user strongly disliked them
  ("ไม่ถูกใจอย่างยิ่ง") and paused the work. Next time: ask what feels wrong first, gather references, then redesign.
