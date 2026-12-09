---
name: feedback-menu-window-same-height
description: "Every menu window has the same height, centred between the top of the screen and the skill bar's MP numbers - use Shared.WindowFit"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T07:19:06.847Z
---

User 2026-12-09: all menu windows must be the same height and their BOTTOM edge sits right on top of the skill bar's MP cost numbers (BOTTOM_GAP 8 px). Tries rejected as "too high": top fixed at 42 px, then centred with a 56 px gap above the MP numbers.

**Why:** windows of different heights and positions looked messy, and the bag window covered the MP numbers.

**How to apply:** every new menu / NPC window calls `Shared.WindowFit.Attach(gui, win, scale, W, H, { MinH = ... })` (GAP 56, MAX_H 640). It changes the window's height, not its text: panels that reach the bottom stretch, the main list moves its footer down. Opening pops must tween the UIScale (`local s = fit(); scale.Scale = s*0.96; tween to s`), never `win.Size`. Already wired: Inventory, Passive, Skins, Mounts, Settings, Skill menu, Storage, Blacksmith, Tailor, Shop (v1091). Not wired (small dialogs): NPC talk window, warp window, DEV menu.
Closing (user 2026-12-09): Esc can't be taken from Roblox, so `WindowGroup` closes every registered window on `GuiService.MenuOpened`; and each menu's own key closes it again (toggle). X is NOT a close key (user said no). Every new window: `WindowGroup.Register(name, close)` + toggle on its key.
Note: GuiObject.AbsolutePosition is measured from under the top-bar inset (screen y = abs + 58) even in IgnoreGuiInset guis.
Related: [[feedback-ui-text-uniform-columns]]
