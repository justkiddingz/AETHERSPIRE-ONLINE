---
name: feedback-anim-preview-real-character-grip
description: Animation previews in Blender must use the real Roblox R15 character; weapon handles must sit in the middle of the palm; items follow the chest
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4dea40ae-db42-4786-b65f-714cd70d61cc
  modified: 2026-12-02T14:01:49.642Z
---

Two rules from the user (2026-12-02) for every weapon animation / idle preview in Blender:

1. **Always use the real in-game character as the mannequin** (R15 body meshes from `Assets/Blender/Character/rbx_mesh`, BlockHead, real face), never boxes. `class_idle_common.make_real_part` does this.
2. **Every weapon with a handle is gripped in the MIDDLE of the palm** (handle axis passes through the hand block). Class weapons use `HAND_BACK = 0.05` (hand origin to grip axis), not the old game mount offset 0.45 which leaves the hand beside the handle. Weapon origin = middle of the leather grip.

**Why:** with the old 0.45 offset the hand sat next to the sword handle and the user spotted it ("มีดถือแปลกๆ"). Boxes hid proportions problems.

**How to apply:** check hand-to-handle perpendicular distance numerically (should be ~0.05) and look at close-ups from 4 sides. Held items/free hands are authored in the rest chest frame and follow the UpperTorso (otherwise the shield stays still while the body breathes). Sword is held with the edge UP and the flat facing sideways. In-game, per-weapon mount (hand to item) must use the new offset, not CombatService GRIP_OFFSET 0.45 (not done yet).

Related: [[feedback-anim-vfx-standard]]
