---
name: design-class-skill-structure
description: "User's 2026-12-03 design: class passive themes (Melee / Range types) and the skill-slot structure per weapon (3 attack AOE/single, 3 buff, 2 defense)"
metadata:
  type: project
---

Pasted by the user 2026-12-03 (not built yet; relates to [[skill-system-plan]] which says 3 dmg / 1 buff / 1 defensive slots, 11 skills per weapon).

**TYPE MELEE** (class -> class-specific passive theme)
- Warrior: attack power, toughness, defense, endurance
- Shadow: Critical Rate, Critical Damage, attack speed, evasion
- Berserker: stronger the longer it fights; more damage at low HP or on continuous attacks
- Spearmaster: (theme not written yet)

**TYPE RANGE (PROJECTILE)**
- Mage: magic power, elemental damage, cooldown reduction
- Ranger: accuracy, attack speed, long-range damage
- Summoner: empower Companions, more summons, or fight with summoned allies

**Skills per weapon**
- Attack skills (player picks 3 to use):
  - 3 AOE skills: 1 applies a DoT, 1 applies a stun (short stun)
  - 3 single-target skills: 1 applies a DoT, 1 applies a stun (LONGER stun than the AOE one)
- Buff: 3 skills (pick 1)
- Defense: 2 skills (pick 1)

**Why:** user's target structure for every weapon/class; note it totals 3+3+3+2 = 11 skills per weapon, matching the existing 11-skill plan, but the slot choice (3 attack / 1 buff / 1 defense) and the AOE/single + DoT/stun split are the new part.
**How to apply:** when designing skills for Staff/Spear/SwordShield/Grimoire/Berserker (and revisiting greatsword/bow), follow this split; ask before changing the already-built greatsword/bow sets. Class passives belong in the Passive Tree (`tools/design/passive_tree.py`).

**Balance standards added 2026-12-03 (user)**
- **Gap-closer rule:** every class OTHER than Daggers must have **at least 2 single-target skills that dash/rush to the target** (lunge + hit,
  built like the dagger Stab: Move `Travel` curve + Config `LungeStop`, stops short of the target's edge). Reason: balance - gap-closing must
  not be a dagger-only tool. **Daggers are the exception** (they have 3: Shadow Stab, Nerve Strike, Hemorrhage) because it fits the class's
  assassin tone; no cap on daggers, and the ">= 2" is a minimum for the others, not a copy-the-dagger rule.
- **Defense duration rule:** evade/dash defense skills give **>= 1.5 s** of invulnerability, cover/smoke defense skills **>= 2.5 s**
  (dagger Fade Step 1.5 s / Smoke Veil 2.5 s; bow Gale Step raised to 1.5 s). Show the protection for its whole length in the VFX.
- **Defense flourish (user 2026-12-03):** defense skills should move the character too (smoke then hop back, blink forward), not just stand still.
- **Buff VFX rule:** buffs/self-powerups never use attack slashes (no crescents); use power-up looks (light into the blades, afterimages, rising shadow).

**REVISED 2026-12-03 (user, supersedes the Gap-closer rule above): every weapon has exactly ONE dash-to-target skill in its ATTACK category.**
Daggers = Shadow Stab (dash-stab). Nerve Strike stays in place (no dash). Hemorrhage = leap-and-stab (jump, not a ground dash).
Other weapons: exactly 1 dash skill each; the other single-target attacks use other movement or none. Dash must start at once (short wind-up ~0.1 s,
fast travel, strike at ~0.28 s) - the user found the first slow version laggy ("ช้าและหน่วง"). Dash animation is authored in Blender, not stretched from a stand-still stab.
