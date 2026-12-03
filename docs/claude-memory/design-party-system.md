---
name: design-party-system
description: "Party system plan agreed 2026-12-03 (not built) - 4 max, EXP share table, over-floor damage rule, loot modes, no leaving in boss area, AUTO support required; Sheet tab \"Party (แผน)\""
metadata:
  node_type: memory
  type: project
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T04:37:41.793Z
---

Agreed with the user on 2026-12-03. The full plan is in Sheet tab "Party (แผน)". **Not built yet** (the game has no party system).

**Size:** at most 4 members.

**EXP sharing**
- Share goes to members on the same floor who are alive. They do not need to have hit the monster.
- Total EXP is boosted, then split equally:

  | Members | Total EXP | Each gets |
  |---|---|---|
  | 1 | 100% | 100% |
  | 2 | 130% | 65% |
  | 3 | 160% | 53% |
  | 4 | 200% | 50% |

- Result: a party levels about 1.3–2× faster than solo. The user said "ดีแล้ว".
- Per-player rules still apply on top: over-zone 50%, locked floor = 0.

**Over-floor helpers** (level above the floor's max level)
- Each kill's EXP and mastery is multiplied by the share of damage dealt by players who are **not** over-floor.
- Example: a Lv 30 kills alone on Floor 1 → nobody else gets anything.
- This rule applies to solo play too.

**Mastery:** in a party, a member must have hit the monster at least once for the kill to count.

**Party loot (final, 2026-12-03): a monster ALWAYS drops ONE set, rolled once, never one roll per player.**
- **Who is eligible for loot and gold:** members within **120 studs** of the monster when it dies. EXP is still shared across the whole floor.
- **Drop chance:** ×1.3 / ×1.6 / ×2, counting only eligible members in range (`Config.Loot.PartyChanceMult`).
- **Gold (every mode):** one party gold bag. Anyone can pick it up, and it is split equally into every eligible member automatically. The loot mode only affects ITEMS.
- **Mode "ของใครของมัน" (personal, default):** items work exactly like outside a party — the member with the most damage on that monster gets them; members who didn't hit get only EXP.
  User: "ก็ได้ของเหมือนนอกปาตี้ แค่ได้ exp และเรทดรอปต่างกันนิดหน่อย"
- **Mode "สุ่ม" (random):** the item bag belongs to the party, any member can pick it up, and it goes to a random eligible member. If that member's bag is full → next member; if all are full → stays on the ground.
- **Party feed:** announces every item, e.g. "B ได้ Iron Gloves (Rare)".
- **Leaving the party:** you lose the right to pick up party bags immediately.
- **Equipment level requirement:** **already in the game.** `InventoryService` refuses to equip an item below its `def.Level`.
  - This stops high-level helpers farming gear for low-level players.
  - TODO: give each floor's gear a real level. Most items, including the floor boots, are still Lv 1.

**Outside a party — BUILT 2026-12-03** (nobody is in a party yet, so this is how everyone plays now):
- EXP: each player gets their own share of the damage. Damage past the HP the monster had left doesn't count.
- Gold and items: one roll, all to the top damager (tie → whoever hit first). `MonsterService.TopDamager`, `LootService.Drop(enemy, winner)`.
- Mastery: the top damager only.

**Bosses — BUILT:** one roll; gold split equally between players who dealt ≥ 5%; each item goes to one of them at random (`LootService.DropShared`). `Config.Loot.Boss` numbers are placeholders.

**Board:** the Excalidraw summary is topic 4 "แบ่ง EXP / ทอง / ของ" on [[feedback-one-excalidraw-board]].

**Bosses**
- Players cannot leave the party while in the boss area.
- Rewards are per player and need ≥ 5% of the boss's damage dealt (see [[design-weapon-mastery]]).

**AUTO hunt must support parties** (user: "ทำระบบ auto ให้รองรับให้เรียบร้อย")
- Party members are exempt from the no-kill-stealing rule (`LastHitBy`).
- Prefer monsters a teammate is fighting, or monsters attacking a teammate.
- FOLLOW can follow the party leader.
- Stay within AUTO range of the party.
- Never follow a teammate into a floor that is locked for you.

**Why:** the user wants parties faster than solo but not exploitable, and no power-levelling by high-level helpers.

**How to apply:** build this when the user asks for parties. Keep the numbers in Config so they can be tuned.
