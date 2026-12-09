# Robux shop: what to block where (DRAFT, user decides later)

User 2026-12-09: "write a table of which system closes in which country, I decide again later; build first."
Nothing here is applied in game yet. Rules: `docs/claude-memory/feedback-robux-sales-rules.md`.

## How Roblox decides (we do not keep our own country list)
`PolicyService:GetPolicyInfoForPlayerAsync(player)` (server) returns flags per player. The two that matter:
- `ArePaidRandomItemsRestricted` = true: the player must not use **paid random items** (anything bought with Robux,
  or with currency / items bought with Robux, whose result is random) and must not trade them.
  Known examples: **Belgium, Netherlands** (loot-box laws). Roblox can add countries without telling us; the flag is the truth.
- `IsPaidItemTradingAllowed` = false: Robux-bought items must not be traded to other players.
- Also `AllowedExternalLinkReferences`, `IsSubjectToChinaPolicies` (not relevant now).

## Table: system x restriction (proposal)

| System | Paid with | Random? | Players with `ArePaidRandomItemsRestricted` (e.g. Belgium, Netherlands) | Others | Decide |
|---|---|---|---|---|---|
| Bag / Storage Expansion | Robux | No (fixed) | Allowed | Allowed | - |
| Character slot 2 / 3 | Robux | No | Allowed | Allowed | - |
| EXP +100% / +200% (30 min) | Robux | No | Allowed | Allowed | - |
| Gold packs 1K-1M | Robux | No (fixed amount) | Allowed **only if** Gold can't reach the random systems below, else see next rows | Allowed | ? |
| Merchant shops (potions...) | Gold | No | Allowed | Allowed | - |
| Blacksmith craft orbs (% success) | Gold + orb | **Yes** | **Block**, or block only with "Gold that came from Robux" (hard to track) | Allowed, odds shown before the try | ? |
| Enhance stones (% success, not built) | Gold / drops | **Yes** | **Block** (same reason) | Allowed, odds shown | ? |
| Gem socket drilling 30% (plan) | Gold | **Yes** | **Block** | Allowed, odds shown | ? |
| Robux socket 100% (plan) | Robux | No | Allowed | Allowed | - |
| Trading Robux-bought items (if trade is added) | - | - | Block items from paid random systems | Block when `IsPaidItemTradingAllowed` = false | ? |

## Options for the user
1. **Strict (simplest):** players with the flag cannot use crafting / enhance / drilling at all (button greyed with a note).
2. **Split Gold:** keep "Robux Gold" separate from "earned Gold"; restricted players may craft with earned Gold only (more code, more bugs).
3. **No Robux Gold for them:** hide the Gold packs for restricted players instead; crafting stays open (then Robux never reaches a random roll).

Option 3 is the lightest to build and keeps the game whole for them. Decide before publishing.
