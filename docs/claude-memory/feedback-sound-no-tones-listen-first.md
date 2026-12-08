---
name: feedback-sound-no-tones-listen-first
description: Sounds = noise/foley only (no sine, string model, high-Q ring) and the user listens before anything goes in game
metadata:
  type: feedback
---

User 2026-12-08, angry: the new bow shot "still sounds like a musical instrument", "did you forget the sound principles?", redo every sound.

**Why:** rework v1 used sine partials, a plucked-string model and narrow resonant bands, and went into the game without a listening round.

**How to apply:** read `docs/audio/SOUND_WORKFLOW.md` before writing any sound; noise / foley layers only; reuse the layer recipes the user already picked; show the listening page and wait for OK. They ordered v2 into the game the same day (2026-12-08); Studio closed mid-step, see progress for the finishing step. See [[project-spear-sws-retheme]].
