---
name: queue-status-aura-vfx
description: "QUEUED (not started) - aura + floating-icon VFX on the character for ALL planned status effects and potions (heal hearts, mana plus, poison skulls, burning, shocked, stun, bleed, bound...); sculpt icons in Blender first"
metadata:
  node_type: memory
  type: project
  originSessionId: 1484b332-69dd-44d4-910c-23ad7ed1ea9c
  modified: 2026-12-03T14:03:08.126Z
---

User 2026-12-03 asked to queue (NOT build yet - "จดคิวไว้ก่อน") status / consumable VFX on the character, like typical MMOs.
User then clarified (same day): the queue is NOT only potions + poison - it covers **every status effect in our status plan**
(burning, shocked, stunned, bound/chain, poison, bleed, buffs/debuffs, etc. - check the status list in the board / `StatusIconClient` /
`Enemies` attributes `Burning`, `Shocked`, `Stunned`, `BoundUntil`).

Examples the user gave:
- **HP potion / heal**: pink aura on the body + many small hearts popping up and floating around the body.
- **MP potion**: blue aura + blue plus ("+") signs floating around the body.
- **Poison (DoT status)**: purple aura + purple skulls floating around the body.
- Same idea for burning (fire aura), shocked (electric), etc. - one aura colour + one small floating icon shape per status.
Icon models (heart, plus, skull, flame, bolt...) are sculpted in Blender first, shown to the user, then imported and driven from code
(own `;(function() ... end)()` scope in SkillFXClient or a new client script).

**Why:** user wants readable, game-standard feedback whenever a potion is used or a status is applied.
**How to apply:** start only when the user says so; follow [[feedback-anim-vfx-standard]] (5 stages, size caps, restraint) and Blender-first.
First list every planned status from the design board, then one aura+icon set each. Dagger Venom Cyclone poison / Hemorrhage bleed
(built 2026-12-03) should later reuse the poison / bleed status look.

**SUPERSEDED 2026-12-04:** done differently - red cross / blue bubbles regen in StatusMarksClient, see [[feedback-status-marks-standard]].
