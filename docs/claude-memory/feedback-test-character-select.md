---
name: feedback-test-character-select
description: "When testing in Studio Play, a character must be selected and PLAY pressed in the character menu first (no character spawns otherwise)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-01T12:50:05.686Z
---

When testing in Studio Play, go through the character-select menu first: pick a character slot and press PLAY. Until then `LocalPlayer.Character` is nil and the camera sits on the menu stage.

**Why:** a character-select system (CharacterMenuClient, `Remotes.Account` RemoteFunction) was added; the user pointed out (2026-12-01) that my tests must select a character and press Play.

**How to apply:**
- Preferred: use `user_mouse_input` to click the PLAY button in `LocalPlayer.PlayerGui.CharacterMenu` (closes the menu properly and the game camera takes over). If the user already pressed PLAY, the menu is closed and the character exists.
- `user_mouse_input` x/y are GUI coordinates, NOT screenshot pixels (screenshots are scaled). Find the TextButton with Text "PLAY" in CharacterMenu (several buttons share the name "TextButton", so instance_path fails) and click its AbsolutePosition + AbsoluteSize/2 (CharacterMenu has IgnoreGuiInset = true). Worked 2026-12-01: (838, 718).
- Calling `Remotes.Account:InvokeServer("Play", slot)` directly does spawn the character, but the menu camera stays on the stage (screen-to-world clicks then aim wrong). Use it only for server-side checks.
- Converting a point seen in a `screen_capture` to `user_mouse_input` coordinates: input y = screenshot y - 58 (the top bar inset); x is the same. Example: the PLAY button showed at y 776 in the screenshot and was clicked at y 718.
- Real mouse tests work with `user_mouse_input` (click / hold / drag on the viewport). Avoid clicking near training dummies or monsters unless testing locking, because the forgiving pick radius locks them.
- The anti-teleport check is OFF during dev (`Config.Debug.AntiTeleport = false`, the user's request on 2026-12-01). Characters can be teleported directly for tests, e.g. `root.CFrame = ...` from the client. It must be turned back on before publishing (it is on the Sheet's "Before Publish" list).
- Modules required from `execute_luau` are separate copies, so their state (e.g. the Enemies registry) does not match the running game.

Related: [[restart-play-after-edits]]
