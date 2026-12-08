---
name: feedback-fx-never-sink-into-target
description: User 2026-12-08 - skill / hit effects must not be buried inside the monster or target (every weapon), but stay sensible; handled globally by FxOnTopClient
metadata:
  type: feedback
---

Effects must draw in front of the target, not sink into its body (user's example: the dagger basic X cross inside the training dummy), for every skill of every weapon. The user added: "ดูความสมเหตุสมผลด้วย" (keep it sensible).

**Why:** hit marks hidden in the body make the attack unreadable.

**How to apply:** `StarterPlayerScripts.FxOnTopClient` does it for all effect folders: only parts inside the target's HITBOX are slid toward the camera and scaled to keep the same screen size. Left alone: things behind / beside the body, ground effects, rings and shells wrapping a body, smoke (part attribute `NoTop`). A new effect folder must be added to its `FOLDERS` list; volume effects (smoke, fog) set `NoTop`. Measuring from the model's bounding box was wrong (spread arms counted as body).
