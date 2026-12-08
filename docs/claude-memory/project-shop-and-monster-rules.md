---
name: project-shop-and-monster-rules
description: "Merchant shop, potion tiers and the monster chase / water rules, in game 2026-12-09, waiting for the user's test"
metadata:
  node_type: memory
  type: project
  originSessionId: 65d5b126-8a8a-41c1-8e68-5e503922e713
  modified: 2026-12-08T14:46:36.797Z
---

In game 2026-12-09 (after v1035), waiting for the user's test.
- Merchants (Lyra, Maribel): `ShopClient` + `InventoryService` "ShopBuy"; list / prices in `Config.Shop` (1 Gold = testing price).
  User's wishes: tabs by ITEM TYPE like the bag (USE / EQUIPMENT / MATERIAL), not HP/MP; "Buy 1" buys at once with no
  confirm, "Buy more" = type an amount then OK. Exploit tests passed.
- Potions: 20 / 45 / 70 / 100 %, 10 s cooldown. Colours grey < green < purple < gold (user: gold must be above purple;
  the game's gear table still has Rare yellow below Epic purple).
- Monsters: leash 40, regen 30 %/s at home, never into water >= 1.2 studs (`Modules.DeepWater`), no damage to monsters
  from deep water (my addition to close the loophole - tell the user if asked). Aggro was already 360 degrees.
See [[floor1-monster-rework]].
