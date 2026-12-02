---
name: feedback-ui-gold-buttons
description: "Every clickable UI button (Sort, tabs, X, Save...) gets the gold window border; slots equal size; item gains/uses show in the right-side item feed"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 583987f5-4663-462b-ab02-37eec91a0386
  modified: 2026-12-02T04:59:26.149Z
---

User (2026-12-02): every pressable button in any menu - now and in future windows - must have the same gold frame
as the UI windows (UIStroke C_GOLD 230,190,110, 1.5 px) so buttons are easy to see.

**Why:** plain dark buttons were hard to spot on the dark panels.
**How to apply:** InventoryClient / MenuClient `button()` helpers already add it; any new window's button helper must too.
Related UI rules from the same session: bag and equipment slots are the SAME size (54 px) for readability; anything the
player gains shows in the right-side item feed as "+ [icon] name" (ItemFeedClient, `InventoryService.Feed`), and item
use/loss later must show there as "-". See [[feedback-ui-click-through]].
