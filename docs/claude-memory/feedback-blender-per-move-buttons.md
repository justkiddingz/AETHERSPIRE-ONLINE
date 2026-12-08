---
name: feedback-blender-per-move-buttons
description: Every Blender animation preview gets a side panel with one Play button per move (user 2026-12-07)
metadata:
  node_type: memory
  type: feedback
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T16:15:30.189Z
---

Whenever the user is shown character / skill animations in Blender, add a side panel (N > tab) with **one Play button per move** + Play all, camera view already set, solid shading (no live rendered playback - it froze Blender).

**Why:** user 2026-12-07 was surprised earlier weapons only got a single timeline with markers; the buttons made reviewing easy.
**How to apply:** copy the panel block at the end of `Assets/Blender/scripts/grimoire_skills.py`. "Show the animation" means the CHARACTER's moves, not the full VFX scene. See [[feedback-skill-build-method]].
