---
name: feedback-robux-sales-rules
description: "Roblox rules for selling things for Robux (paid random items, odds, PolicyService) + the game's own no-pay-to-win rule; user wants Claude to object whenever a plan breaks them (2026-12-09)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T03:13:37.211Z
---

User 2026-12-09: "keep the rules for selling things for Robux; whenever we build something, you may object if it breaks a rule." So **check every monetization idea against these rules and speak up before building**, even when the user proposes it.

**Roblox rules (Creator Docs "Paid random items", checked 2026-12-09):**
- Selling a GUARANTEED thing for Robux (game pass / developer product with a fixed result) is allowed.
- **Paid random items** = anything bought with Robux, or with in-game currency/items bought with Robux, whose result is random: capsules / spins / crates, **enhancement items** (e.g. a stone with % success), combination items, re-roll tokens, keys, luck boosts (probability modifiers).
  - Must show ALL possible outcomes + the real NUMERICAL odds BEFORE purchase/use (rarity words alone are not enough).
  - Items that change odds must be explained before purchase; shown odds must update live while a boost is active.
  - `PolicyService:GetPolicyInfoForPlayerAsync().ArePaidRandomItemsRestricted` = true -> that player must not use paid random generators (hide / block / move them away) and must not trade the results.
- Indirect purchases count: Robux -> currency -> random roll is still covered.
- Sources: https://create.roblox.com/docs/production/monetization/paid-random-items , https://devforum.roblox.com/t/guidelines-around-users-paying-for-random-virtual-items/307189

**Our own rule:** was "no pay-to-win" (design-decisions). **Changed 2026-12-09 by the user: LIGHT pay-to-win is OK** (e.g. the Robux gem socket: noticeable but not extreme, cheap). Still flag anything that is a big power gap, especially for PvP.

**Why:** the user wants to stay within Roblox rules and be warned instead of discovering problems later.
**How to apply:** for any Robux idea: (1) is the result random? -> odds display + PolicyService gate, or make it 100% guaranteed; (2) does it give power? -> flag the no-pay-to-win conflict and offer an earn-in-game + Robux-shortcut or cosmetic alternative; (3) watch indirect paths (Robux currency buying % success stones, enhancement, craft stones). Related: [[design-decisions]], [[project-stats-pass-2026-12-09]].
