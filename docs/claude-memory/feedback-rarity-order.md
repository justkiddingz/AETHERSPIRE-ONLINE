---
name: feedback-rarity-order
description: ONE rarity ladder for every item - Common < Uncommon < Magic < Epic < Legendary; NO "Rare" tier; gear tier = affix count
metadata:
  type: feedback
---
ONE ladder for every item kind (gear, potions, orbs, stones, materials, mounts...), user 2026-12-09:
**Common (white-grey) < Uncommon (green) < Magic (blue) < Epic (purple) < Legendary (orange-gold)**.
There is **NO "Rare" tier** - user: "rare is a word for rarity, not a tier" (Magic = the blue tier). Legendary is always the top.

- Gear tier comes from its affix count (`ItemSystem` `Items.RarityKey`): 0 Common, 1-2 Magic, 3-4 Epic, 5-6 (+corrupt 7th) Legendary. Uncommon never used for gear.
- Table only in `Shared.Items` `Items.Rarity`; `Rare` / `Normal` kept as read-only aliases (old bags / settings) - never use them for new items.
- `Items.DropRarity` = Magic 80 / Common 12 / Epic 5.6 / Legendary 2.4 (= the old Rare 8 split by affix count). **Drop rates are still to be discussed with the user at the very end** (user said so 2026-12-09).
- Boots' pool has only 1 suffix, so boots top out at 4 affixes = Epic (no Legendary boots) - open item.
- Upgrade / crafting consumables are high-value: Enhance Stone Magic (blue, user choice), Greater Epic, Superior Legendary; craft orbs Epic, Astral/Bloodsun Legendary.

**Why:** user corrected me twice on 2026-12-09 (stones below Epic; then "Rare" is not a tier). Two ladders used to overlap (gear Normal/Magic/Rare-gold vs items Common..Legendary with Rare overridden to gold).
**How to apply:** before giving any item a rarity, use only these 5 names and compare with same-role items in `Shared.Items`. Related: [[project-enhance-stones]], [[project-affix-crafting-redesign-plan]].
