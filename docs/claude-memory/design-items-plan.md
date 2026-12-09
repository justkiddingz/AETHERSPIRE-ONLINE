---
name: design-items-plan
description: "Planned item list agreed 2026-12-03 - gear rarity by affix (Normal/Magic/Rare, no Unique), 7 weapon types, 11 craft stones (user's design, Dawn=prefix/Dusk=suffix), potions incl. EXP x1.5 15 min, one material per monster"
metadata:
  node_type: memory
  type: project
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T05:06:11.084Z
---

Agreed with the user on 2026-12-03. Shown on board topic 6 and in Sheet tab "Items (แผน)". **Not built yet.** These rules replace the older ones in [[design-decisions]] where they conflict.

**Categories**
1. ของสวมใส่ — gear and weapons
2. ของใช้งาน — potions and craft stones
3. วัตถุดิบ — materials

**Rarity names**
- Common / Uncommon / … is used only for consumables and materials.
- Gear and weapons use the affix-count scale below.

**Gear and weapons**
- Rarity by affix count, no Unique:
  - Normal = white, 0 affixes
  - Magic = blue, 1–2 affixes
  - Rare = gold, 3–6 affixes (the maximum)
- Up to 3 prefixes and 3 suffixes. Which affixes exist is **not decided yet** — it waits for the stats summary.
- Weapons have base stats plus affixes, the same way gear does.

**Gear sets:** the 21 Blender sets — 7 floors × STR / DEX / INT, 6 pieces each. **NO set bonus / set combo (user 2026-12-03)**: a "set" is only a matching look; every piece is independent, mix freely.

**Weapons:** 7 types only — Greatsword, Spear, Bow, Sword&Shield, Grimoire, Staff, Daggers. No Crossbow or Summoner for now. Each type gets one look per floor.

**Cut from the plan** (keep them in the game for now)
- Per-floor boots ("Striders")
- Starter trial items
- TEST items

**Craft stones** — the user's design, 11 stones. Named by me: "Dawn" = prefix, "Dusk" = suffix, no prefix word = any affix.

| Group | Any affix | Prefix | Suffix |
|---|---|---|---|
| Add +1 (repeat until full; rarity follows the count automatically) | Starbirth Orb | Dawnbirth Orb | Moonbirth Orb |
| Remove 1 at random (no replacement) | Starfall Orb | Dawnfall Orb | Moonfall Orb |
| Remove 1 at random + add 1 new | Starshift Orb | Dawnshift Orb | Moonshift Orb |

- **Astral Orb** (was Aether Tear): rerolls the numbers.  (names renamed to the orb theme, user 2026-12-09)
- **Bloodsun Orb** (was Corrupt Ember) has three possible outcomes:
  1. Nothing happens.
  2. The numbers go over the cap or drop — the % logic is still to be designed.
  3. A 7th affix line is added in gold text as a special affix.
  - After a corrupt, the item is **locked**: no other stone works on it.
- Essence and Omen are not planned for now.

**Consumables:** Health Potion, Mana Potion, EXP Potion (EXP ×1.5 for 15 minutes, the only starting version).

**Materials:** every monster drops its own material for future crafting (potions, EXP bottles …).
- Already in game: Glowing Spore (Capshroom), Rotboar Tusk, Thornwolf Pelt.
- Proposed names: Hare Horn, Slime Gel, Sprout Leaf, Bear Claw, Moss Core, Warden Heartwood (boss).

**Why:** the user wants a simpler-than-POE crafting system and a clean item plan.

**How to apply:**
- Build only when asked. Crafting comes after the passive tree and stats are finalised.
- Keep board topic 6 and the Sheet tab in sync with any change.

**Stat floors / caps (agreed 2026-12-03, board topic 7 — not built yet)**
- Caps are FIXED for the whole game. Passives and Keystones cannot raise them.
- Values are controlled at 3 levels:
  1. the affix range on each item, set by item level
  2. the character's total cap
  3. a floor (the lowest a value can go after debuffs or penetration)
- **Floors / caps**

  | Stat | Floor | Cap |
  |---|---|---|
  | Attack speed | −50% | +200% |
  | Combat speed | −50% | +50% |
  | Cast speed | −50% | +100% |
  | CDR | — | 40% |
  | Move speed | −50% (7) | +50% (21) |
  | Crit rate | — | 100% (user 2026-12-03, already the game cap) |
  | Crit damage | 50% (×1.5) | 200% stat = ×3 multiplier (user 2026-12-03) |
  | DEF reduction | — | 75% |
  | Each element resistance | — | 75% |
  | Evasion | — | 50% |
  | Block | — | 50% |
  | Status chance | — | 75% |
  | HP regen | — | 20% of max per second (room for future heal-burst skills, user 2026-12-03) |
  | MP regen | — | 20% of max per second (same reason, user 2026-12-03) |
  | Lifesteal | — | 10% (heals ≤ 5% max HP per second) |
  | Gold find / Item find | — | +100% |

  Damage % and HP/MP have no cap; the affix ranges control them.
- **To change in the game:** move speed has no cap yet.
- **Monsters**
  - Armor: 0–35% (boss 50%), physical only. Already in the game as `Config.MonsterArmor`.
  - Element resistance: −30% (weak to it) up to 50%. Floor 1 monsters have no element.
- **Penetration:** subtracts points from the monster's armor or resistance, but never below 0. Range is 3–15% per item.
  - Armor pen plus 4 element pens (Fire / Thunder / Wind / Frost), each as its own affix.
  - PvP IS planned (design-decisions: same stats as PvE). In PvP, penetration also lowers the other player's DEF / resistance - counters per defence still to agree (2026-12-03).

**Base-stat tiers (user 2026-12-03, board topic 8 + Sheet "Item Base (แผน)" — proposal, not built)**
- Tier sizes
  - Weapons and rings: a new tier every 5 levels (20 tiers).
  - Armour pieces and necklace: a new tier every 3 levels (33 tiers).
- Every base stat is a RANGE, rolled when the item drops. Items in the same tier share the same ranges.
- Base stats by item type
  - **Weapon:** ATK, attack speed, crit, STR/DEX/INT requirement.
  - **Ring:** ATK + crit (damage line, like a weapon). No stat line, needs ONLY a level.
  - **Armour pieces:** DEF (STR) / Evasion (DEX) / Ward (INT), + HP, + STR/DEX/INT requirement.
  - **Necklace:** HP only, no stat line, needs ONLY a level (user 2026-12-03).
- **Models are fixed per floor:** one model per weapon type and 3 armour sets per floor. Every tier on that floor uses the same model; only the stats follow item level.
- **Balance knobs** live in `tools/design/items_base_excalidraw.py`. Its `gear_factor(L)` multiplies the HP of planned floor 2–7 monsters (topic 5), so hours per floor stay at ×2.

**Counters + PvP (agreed 2026-12-03, board topic 7 group "หักล้าง")**
- Every defence has an attack stat that counters it. Each counter subtracts points, never below 0, and has a lower cap than the defence it counters.

  | Defence | Counter | Counter cap |
  |---|---|---|
  | Defense (STR) | Armor pen | 30% |
  | Evasion (DEX) | Accuracy | 25% |
  | Ward (INT) | Ward Break | +100% |
  | Each element resistance | That element's pen | 30% |
  | Crit resistance | Crit rate | — |

- **Accuracy:** removed only from MASTERY rewards. It still exists as an affix.
- **Weak spots:**
  - DEF does not reduce elemental damage (changes the game: DEF currently reduces all damage).
  - Evasion cannot dodge monster or boss moves that show a warning circle.
  - Ward: damage over time goes straight through, and when swarmed the shield never recharges.
- **PvP (future):** same stats as PvE. Player-vs-player damage ×0.5.
  - Player skills have NO warning circle in the real game. The current circles are the test hitboxes (`Debug.ShowHitboxes`).
- Monsters can carry counter stats too (e.g. armor pen, accuracy, ward break).
- **Utility affixes (user 2026-12-03):** Gold find, Item find and Potion DURATION (longer timed potions, cap +100%, user 2026-12-03 - not potion strength) are wanted as **necklace and ring** affixes. Their values come later.
- **STR / DEX / INT:** equipment requirements PLUS a small bonus (CHANGED by user 2026-12-03 — earlier rule "no power at all" is replaced; see the affix section below). Main defence still comes from gear base stats.
  - Checked in game: only `InventoryClient` shows the points and `PassiveTree` adds them; no combat code reads them. Keep it that way.
- **Block is NOT a stat (user 2026-12-03):** no Block-chance affix and no % stat. Block exists only as a SKILL effect, e.g. a block skill = no damage taken for a short time, with a cooldown.
  - Armor pen does not counter it.
  - TODO when the passive tree is reworked: `tools/design/passive_tree.py` still has "block" nodes for Sword & Shield (STATS "block", the SH wedge, CONVERT SH) — replace them.
- **Counter principle (user 2026-12-03):** every damage-related stat needs a counter or a cap, so nothing ends up too strong or too weak.
  - **Crit:** Crit damage has NO counter (cap 200% = ×3). Crit resistance reduces only crit CHANCE.
  - **Statuses** (burn / shock / freeze) come from ATTACK SKILLS. The counter is the new **Status resistance**: it cuts the status DURATION by %, cap 50% (burn 3 s → 1.5 s). Which slots get it: undecided.
  - **Lifesteal:** a stat from SKILLS and the PASSIVE tree; maybe also a gear affix (undecided). No counter, cap 10%.
  - **Speeds** (attack / combat / cast / move): no counter. Slows from skills or Chill subtract their % straight from the target's current value (e.g. −10%), never below the −50% floor.
- **Move speed = PREFIX** (user 2026-12-03), an exception to the 'speed = suffix' rule.

- **Magic damage vs defence (user 2026-12-03):** Staff / Grimoire base damage is reduced by monster armor / player Defense exactly like physical (Magic % replaces Physical % in the attacker step). NO separate magic-defence stat. Full planned formula = board topic 9 section ⑥ (`damage_formula_excalidraw.py`).

- **Affix pool per stat — DECIDED, all 45 (user 2026-12-03, board topic 7; W weapon H helm A armor G gloves B boots N necklace R ring):**
  - ATK: weapon PREFIX only (added 2026-12-03), rolls ≈20–50% of the weapon base (implicit) ATK (agreed range; per-tier numbers later). Ring keeps its base ATK.
  - NOT affixes: Physical→element conversion (Passive only), Lifesteal (Passive / skills only).
  - prefix: Physical % WGR · Magic % WGR · element flat ×4 WR · element % ×4 WR · Armor pen NR · element pen ×4 NR ·
    Accuracy WGNR · Ward Break WNR · Move speed B only · Max HP HANR · Defense HAGBN · Evasion HAGBN · Ward HAGB ·
    Max MP HANR · STR/DEX/INT R only · Gold find NR.
  - suffix: Status chance WR · Crit rate WGN · Crit dmg WGN · Attack speed WGR · Combat speed WGNR · Cast speed WGNR ·
    CDR WGN · element res ×4 HAGBR · Crit res NR · Status res HAGB · HP regen HAN · MP regen HANR · Item find NR · Potion duration NR.
  - Value per piece (APPROVED 2026-12-03): main piece full, other pieces lower (makes crafting harder): Def/Eva/Ward armor 100%, helm/gloves/boots 50%, necklace 40%; attack stats on gloves ~50% of weapon.
  - **STR/DEX/INT now give SMALL power (reverses "no power"):** draft STR +1 Max HP/pt, INT +0.25 Max MP/pt, DEX +0.5 Stamina/pt and Dash cooldown −0.1 s per 50 pts (max −0.5 s; Dash 4 s → ≥3.5 s). Numbers APPROVED 2026-12-03.
  - Move speed base in game = 9 (not 14) → cap ±50% = 4.5–13.5.
  - Board shows PREFIX table left, SUFFIX right, non-affix below suffix (user: one mixed table was hard to read).

- **Enhancement +1..+10 (user 2026-12-03, board topic 6 section ④):** +3% of the base/implicit values per step (+10 = +30%), affixes unchanged, shown as "(+N)" after the base line. Success: +1 100% then −10% per step (+10 = 10%). Fail: drop one step with 10% (target +1..+4) / 20% (+5..+7) / 30% (+8..+10), else stay; item never breaks; 1 stone used per try. 3 NEW stones: Temper Stone (Common), Temper Crystal (Rare), Temper Heart (Epic) — approved 2026-12-03: stone 1 for +1..+4, stone 2 for +5..+7, stone 3 for +8..+10. Expected 0→+10 ≈ 5 / 19 / 47 stones (≈71). Stone names must NOT clash with the affix craft stones (Star/Dawn/Moon + birth/fall/shift Orb, Astral Orb, Bloodsun Orb). Every piece WITH base stats can be enhanced (all 7). Ring/necklace KEEP their base (ring ATK+crit, necklace HP; user chose option 1). NECKLACE base also rolls one of STR/DEX/INT (small) — enhancing it gives HP +3% and +1 point per step. RING gets NO STR/DEX/INT base. Monster HP/armor may need raising later. User wants "lots of systems".

- **STR/DEX/INT on ring (affix) + necklace (base) (user 2026-12-03):** small, by tier, sized against item req so players must invest points / craft to wear off-stat gear (not too easy, not too hard). Draft (balance_check topic 10 ⑤): ring per tier e.g. Lv1-5 1–3, Lv6-10 2–4 … Lv96-100 7–15; necklace ≈60% of ring (Lv1-5 1–2 … 4–9). Req stays 1.2×(L−1) single-stat / 0.7×(L−1) hybrid; players get 2 pts/level.
- **Balance check (board topic 10, `balance_check_excalidraw.py`, 2026-12-03, no passives):** affix max values there are Claude's DRAFT. Result: typical player (Rare mid rolls, +0→+6 by floor) out-damages the old monster-HP plan → proposed monster HP × per floor 1.09 / 1.13 / 1.25 / 1.49 / 1.75 / 2.05 / 2.34 (APPLIED to topic 5 monster table 2026-12-03 via balance_check.floor_mult; HP column widened). Armor kept 0–35% (boss 50%). Normal-only gear ends ~4× slower than plan, best gear ~2.5× faster.

- **Drops + affix rolls (user 2026-12-03, board topic 6 section ⑤):** monster dies → BASE drops per kill: gold 100% · item 10% · its own material 40% (rolled separately; in game Floor 1 is still item 30% / potion 15% / some mats 50%) → item path: slot (weapon 20% split 7 types, helm/armor/gloves/boots 15% each split STR/DEX/INT, necklace 10%, ring 10%) → rarity Magic 80% / Normal 12% (white = craft base, also rare) / Rare 8%. Magic 1–2 affixes (≤1 prefix, ≤1 suffix); Rare 3 40% / 4 30% / 5 20% / 6 10% (≤3 each side). Affix weights DROP core-damage 10 · secondary-damage 20 · element 35 · general 100; CRAFT 40/60/80/100 (crafting easier than drops). Target (user option ก): chance a single item carries a damage affix ≈ 10–20% (Rare drop weapon: ATK/Phys ~4%, crit dmg/attack speed ~16%). NO filtering by weapon type (a greatsword can roll Magic % / Cast speed). Values by item-level tier, higher values rarer (draft: low + range × rand²).
- **Potions never drop** (user 2026-12-03): sold by the NPC shop + crafted from materials later.
- **Bag stacks (user 2026-12-03, IN GAME via Items.StackOf):** potions HP/MP/EXP 100 per slot, other usable items 20, materials 20 (def.StackMax overrides). Storage / bank = future.
- **Step 2 BUILT (2026-12-03):** `ReplicatedStorage.Shared.ItemSystem` (called by Shared.Items): generated bases Lv 1-100 (ids w_<Weapon>_<L>, a_<Slot>_<STR|DEX|INT>_<L>, ring_<L>, neck_<L>), instance fields b (rolled base) + a (affixes), rarity = affix count, AffixRange/RollItem/RollDrop, ReqFail (Lv + Psv_/Gear_ STR/DEX/INT). Affix max values APPROVED by user 2026-12-03 ("ทดสอบแล้วเอาตามนั้น") = board topic 6 ⑥. Status panel shows every stat (non-live dimmed); STR/DEX/INT = Attr_<s> (AttrBase_ points+passive, + gear via InventoryService). Tooltip shows (min-max) after every line (user request). Test: bag 200 slots via Items.TestBagSize (remove before publish), Studio `/drop n [lv] [rarity]` + ServerStorage.TestHooks.LootDrop.
