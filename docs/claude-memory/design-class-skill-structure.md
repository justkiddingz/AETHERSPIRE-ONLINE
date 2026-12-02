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
