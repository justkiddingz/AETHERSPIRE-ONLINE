---
name: project-character-slot-robux
description: Character slots 2-3 are sold for 129 Robux each via one repeatable Developer Product (in game v1111, 2026-12-09)
metadata:
  type: project
---
User 2026-12-09: 1 free character slot; slots 2 AND 3 cost 129 Robux each, sold as ONE Developer Product "Character Slot" (productId 3741946126, universe 10779974869), bought once per slot.

- Config.Account.SlotProductId / SlotPrice. Locked card shows "Unlock 129 Robux" (CharacterMenuClient buySlot).
- DataService ProcessReceipt -> grantSlot: PurchaseId kept in acc.Receipts (no double grant), SAVES before PurchaseGranted, NotProcessedYet on failure; bought past the 3-card cap -> acc.SlotCredit (turns into a slot when MaxSlots grows).
- Studio-only test hook ServerStorage.DevTestReceipt (BindableFunction, guarded by RunService:IsStudio()).
- Studio test purchases use fake Robux (user saw "millions") - no real money.

**Why:** monetization without pay-to-win ([[feedback-robux-sales-rules]]).
**How to apply:** more slots later = raise Config.Account.MaxSlots, same product.
