---
name: project-bow-vfx-upgrade
description: "Bow skills + basic attack VFX upgrade to dagger level (user 2026-12-05): diagnosis, accent-colour decision, plan - one skill at a time"
metadata:
  node_type: memory
  type: project
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T08:32:24.260Z
---

User 2026-12-05: bow effects (all 11 skills + basic attack) feel less pretty than the dagger's; wants it better but "not too much / not over the top".

**Diagnosis (from code, not yet seen in game):** the bow already has 5-stage FX (BowSkillClient 3147 lines, basic shots in SkillFXClient ~2837+), BUT it uses only 5 Blender meshes (BowLance/Tail/Ring/Flare/EmberThorns) + particles and ONE palette (navy-black / deep blue / sky / white). Dagger has ~14 hero meshes (`DaggerSk*`, `dagger_skill_fx_kit.py`) and accent colours (venom green, blood red) per skill type.

**Decision (user):** accent colours BY SKILL TYPE, main family stays navy-black/blue/white: bleed skills = soft red, stun/bind = emerald-ish accent, buffs = soft gold, defense = silver-white. Keep restraint (size caps, white only for instants <= 0.12 s).

**How to apply:** new Blender kit `bow_skill_fx_kit.py` (hero meshes per skill, preview in Blender FIRST), then upload + SkillFX code, one skill at a time, test on DevArena. Not started building yet. See [[feedback-anim-vfx-standard]], [[feedback-skill-build-method]], [[feedback-test-on-arena]].
