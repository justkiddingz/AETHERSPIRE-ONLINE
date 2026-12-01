---
name: feedback-ui-click-through
description: "Clicks on any UI window must never walk/attack in the world - Shared.UiHit blocks it; new windows need a solid background, overlays need ClickThrough"
metadata:
  node_type: memory
  type: feedback
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-01T18:23:07.526Z
---

User (2026-12-02): clicking inside Settings / AUTO HUNT / any future window must not make the character walk.

**Why:** clicks on plain Frames went through to CombatClient's click-to-move.

**How to apply:** `ReplicatedStorage.Shared.UiHit.Over(input.Position)` is checked in CombatClient (left click/touch),
CameraClient (wheel zoom) and AutoHuntClient (manual-pause). It blocks on any visible GuiButton, Frame with
BackgroundTransparency < 0.95, or ImageLabel with an image. New windows: give the panel a real background (it is
then automatic). Full-screen FX/overlay ScreenGuis or frames: set attribute `ClickThrough = true`. New world-click
input code must call UiHit too. Related: [[progress]].
