---
name: project-ui-ring-gauge-style
description: "APPROVED UI style 2026-12-09: flat 2D 'Ring Gauge' kit (HP card design 2 + menu drafts); user said use this and put it in the game"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T13:19:35.871Z
---

The user approved (2026-12-09) the **flat 2D "Ring Gauge" UI style** for the HP card and all menus, and asked to try putting it in game. This replaces the rejected 3D Blender drafts (`ui_card_kit.py`) and the gold leaf-vine window frame.

- Card = design 2: level orb inside a segmented gold ring that IS the EXP gauge, gem on top, % tag under it, only HP + MP bars.
- Windows: navy face + gold rim + inner hairline; header = ring medallion with the menu icon + gem + title tab; round close button; gold = primary / selected, navy = normal, red = delete/reset, green = ON; diamond slider knob.
- Sources: `Assets/Blender/scripts/ui_card_2d.py`, `ui_menus_2d.py`; pictures in `Assets/Blender/UIKit/` (`card_2d_variants.png`, `menu_all.png`).

**In game since place v1022 (2026-12-09), waiting for the user's test:** `Shared.UiKit` (helpers) + `Shared.WindowFrame` (all windows; `Apply(win, {Title=, Icon=})` adds the header), HP card in `HUDClient` (native Roblox UI, no uploaded images). Backup: `ServerStorage.Backup_BeforeRingUI_2026-12-09`. Inner buttons / panels / hotbar / skill and wardrobe contents still use their old styling.

**How to apply:** every new window / popup / HUD piece follows this kit. Related: [[feedback-ui-kit-process]], [[feedback-ui-text-and-frames]], [[feedback-ui-padding-centered]].
