---
name: project-robux-shop
description: "Robux SHOP window (top-bar button) - bag / storage expansion 40->80->120, tier prices, product ids, 3D floating items + VFX, Robux coin icon rule"
metadata:
  node_type: memory
  type: project
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T09:34:05.411Z
---

In game 2026-12-09 (latest place v1129), waiting for the user's test.
- Window title just "SHOP" (no "Robux"), top-bar round badge = market stall (`menu_icons.py` shop()), small cards 5 per row (`RobuxShopClient`).
- Bag Expansion / Storage Expansion: +40 each, 2 buys (40->80->120), then MAX. Account-wide. Step 1 = 129 Robux, step 2 = 249 Robux, one Developer Product per step (`Config.RobuxShop.<key>.ProductIds`).
- Character slots: slot 2 = 169, slot 3 = 249 (`Config.Account.SlotProductIds`).
- Every Robux price = Robux coin icon + number (`Shared.RobuxPrice.Fill`), user rule.
- Items: 3D render at the normal 3/4 angle that floats up/down slowly; light = live UI VFX (pulsing glow, turning rays, twinkling stars, rising motes), not a still background (user asked twice).
- Test receipts: Studio-only `ServerStorage.DevTestReceipt`; reset test upgrades in DataStore `Aetherspire_Accounts_v1` key `u_<UserId>` with Play stopped.
Related: [[feedback-robux-sales-rules]], [[project-character-slot-robux]]
- EXP boosts IN GAME (v1121): +100% = 49, +200% = 99 Robux, 30 min, ADDED to base like bottles (+10/20/30/40% bottles, wired v1127, 10 min, no stacking):
  EXP = base x (1 + bottles + shop) in PlayerService.AddExp. Buy again = +30 min, no cap; real expiry times on the ACCOUNT
  (ExpBoost100Until / ExpBoost200Until, os.time); +200% runs first, +100% waits. Buff icons above the HP card: ShopBoostBuffClient.
- Gold packs IN GAME: 1K = 99, 10K = 499, 100K = 2,499, 1M = 9,999 Robux, to the character being played (else account GoldCredit).
- Shop = one scrolling page with category headers (Config.RobuxShop.Categories), NO tabs (user).
- Country blocking (PolicyService): NOT applied, user decides later; table in docs/ROBUX_POLICY_TABLE.md.
- RULE (user 2026-12-09): everything bought with Robux is bound to the ACCOUNT (all characters), not to one character. Exception so far: Gold packs go to the character in play (Gold is per character); ask before changing that.
- Shop hover popup next to the mouse (v1129), hidden while on a buy button (user). Vault Gold lets alts share Gold: [[project-storage-npc]].
