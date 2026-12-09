---
name: feedback-exp-bottle-no-stack
description: "EXP bottles (+10/20/30/40%) never stack - no re-drink, no time adding while one runs; AUTO auto-drink later"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T10:14:56.225Z
---

EXP bottles (`potion_exp_1..4`, InventoryService `handlers.UseItem`): while ANY EXP bottle is working, no EXP bottle can be
drunk (same or other tier), time never adds up. Bonus is added to the base (like the Robux shop boosts, which DO stack time).
Per character, real expiry (`ExpBottleBonus` / `ExpBottleUntil`, saved as `ch.ExpBottle`). Every bottle lasts 10 minutes (user 2026-12-09). In game v1127.

**Why:** user 2026-12-09: players should drink the next bottle by hand when it ends when not using AUTO.
**How to apply:** don't re-add stacking or a time cap. LATER (user: "เรื่อง AUTO มาทำกันภายหลัง"): AUTO hunt mode should
drink EXP bottles by itself - see [[project-robux-shop]] for the shop boosts that sit alongside.
