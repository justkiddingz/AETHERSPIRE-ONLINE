---
name: project-gem-socket-plan
description: "Gem + socket system decisions (user 2026-12-09, PLAN only, nothing built) - weapon/armor sockets only, % gems by tier, 30% drilling with 2 stones + Gold, Robux socket 100%, boss-stone socket 10%, removal destroys the gem"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T03:17:39.753Z
---

User decisions 2026-12-09 (discussion only, NOT built; numbers wait for the damage-rescale talk):
- **No sockets on necklace / ring.** Only TWO gem types, never mixed:
  - **Attack gem -> weapon only**: Phys / Magic dmg %, Crit rate, Crit damage, Attack speed, Armor pen.
  - **Defence gem -> armour only (helmet, armor, gloves, boots)**: HP %, DEF / Evasion / Ward %, Crit res, Status res, MP regen.
- Socket count (confirmed): Place A item = 1 normal + 1 extra = max 2; town-2 item = 2 normal + 1 extra = max 3. The extra socket comes from Robux OR the boss stone (one or the other, never both).
- Gems have tiers (by floor); effect grows with the tier. **No flat stats (no ATK flat)** - only small % stats.
- Combine 3 gems -> 1, the result is RANDOM.
- Normal sockets: 1 on items of Place A levels, 2 on town-2 (Place B) levels. Drilling: socket 1 and socket 2 each need their own drill stone + a "silver stone" + Gold (gold burn), **30% success**.
- **Robux socket**: +1 extra socket, 100% success, no stones, bound to that item. User chose to sell it as **light pay-to-win** (noticeable, not extreme, cheap price) - this overrides the old "no pay-to-win" line in design-decisions; Claude already warned about PvP.
- Extra socket can also come from a rare boss stone: very low drop rate, ~10% success, more Gold.
- Gems can be removed for Gold only; the removed gem is destroyed.
- Gold prices / monster gold drops: decide later, after all systems are discussed.

**Why:** more things for players to do + gold sink + light monetization.
**How to apply:** keep drill stones, combine and gems OUT of any Robux path (else paid-random-items rules apply, see [[feedback-robux-sales-rules]]); gem % must fit the per-floor stat budget ([[project-stats-pass-2026-12-09]]).
