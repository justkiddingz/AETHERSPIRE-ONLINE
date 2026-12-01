---
name: feedback-anim-vfx-standard
description: "Every combat animation / VFX job must follow the project skill .claude/skills/anim-vfx-standard (spear basic attack = quality bar, never a template)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-01T15:51:02.703Z
---

On 2026-12-01 the user approved the Galewind Spear basic attack: the 3-thrust combo plus the green wind/leaf FX built in 5 stages. They asked for its standard to be kept for all future weapons and skills. The standard is the project skill `.claude/skills/anim-vfx-standard/` (`SKILL.md` + `reference.md`).

**Why:** the user does not want to re-explain the quality bar each time. The most important rule: reuse the QUALITY, METHOD and WORKFLOW, never the spear's motion or look. Every skill needs its own identity from weapon, element, power and mechanic (thrust = pierce, slash = edge arc, fireball = gather → explode, ice = form → shatter).

Sound design was added to the same skill on 2026-12-01 (section 4b). Every skill gets its own signature sound, with phases prep/charge → attack → impact → tail, the impact landing on StrikeAt, at most 3 layers, randomised pitch, 3D roll-off and the SFX group. The current sounds are placeholders to replace.

**How to apply:** load the skill before designing any attack, skill or impact animation or effect. Write the design brief first. Verify the animation in Blender, then test the VFX with a video in Play. Run the checklist. Related: [[feedback-monster-models]], [[skill-system-plan]].
