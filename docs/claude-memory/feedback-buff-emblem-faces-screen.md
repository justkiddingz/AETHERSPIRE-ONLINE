---
name: feedback-buff-emblem-faces-screen
description: "Every buff's overhead emblem must be flat to the player's screen; a buff must never look like an attack (user 2026-12-07)"
metadata:
  type: feedback
---

The circle emblem over the head must face the player's screen on every buff, so the symbol is clearly seen. A buff must not send anything out of the character (arrows, targets, aim lines): the user read that as an attack skill.

**Why:** a tilted emblem hides the symbol; showing a buff's effect with shots confuses buff with damage.

**How to apply:** emblem pivot = `CFrame.new(centre) * camera.CFrame.Rotation` (in game all 7 weapons fixed 2026-12-07; no `fwd.Y * 0.3` tilt). Buff previews and effects stay on the body. Related: [[feedback-skill-completeness-checklist]], [[feedback-grimoire-skill-bar-rework]].
