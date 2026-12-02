---
name: feedback-ui-character-preview
description: "Character previews in UI windows must play the idle animation (Shared.PreviewModel), never a frozen pose"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 583987f5-4663-462b-ab02-37eec91a0386
  modified: 2026-12-02T07:07:32.523Z
---

Every UI page that shows the player's character (inventory, skins/wardrobe, and any future page) builds the copy with
`ReplicatedStorage.Shared.PreviewModel.Build(player.Character, worldModel)`: joints reset to rest pose + the game's
idle animation looping (root anchored, other parts unanchored so the Animator moves them inside the WorldModel).

**Why:** user 2026-12-02: "เวลาโชวตัวละครให้มันเป็นท่า idle ไม่เอาแบบตัวละครยืนนิ่งค้างท่าล่าสุด" - the old
clone-and-anchor copy froze in whatever pose the real character was in.

**How to apply:** never `char:Clone()` + anchor everything for a preview; call PreviewModel.Build. Related UI rules:
[[feedback-ui-gold-buttons]], [[feedback-ui-click-through]]. Every new button also gets the standard click sound
automatically (UiSoundClient, Config.Sounds.UI_Click) - opt out with attribute NoClickSound.
