---
name: feedback-boss-no-guide-text
description: Bosses show NO guide/hint text for their moves (all floors) - players learn by feel; keep the screen clean
metadata:
  node_type: memory
  type: feedback
  originSessionId: 11451d6a-6d21-49ef-81a0-d97510dc9b1b
  modified: 2026-12-11T07:09:13.414Z
---

User 2026-12-11: "ไม่ต้องไกด์บอกผู้เล่น ให้ผู้เล่นสัมผัสและลองสู้เอง ทุกบอสเลย" + "ไม่เอารกจอ".
No centre-screen hint per boss move ("Get behind the sphinx!", "Stand in the gap!" ...) on any floor boss.

**Why:** the hints cluttered the screen and took away the discovery of each fight.
**How to apply:** `Boss:Say` in BossService is a no-op; don't add new hint notices for new bosses (floors 4-7). Barrier event notices ("arena sealed", "barrier fades", "joined the fight") were left in - ask before removing them. Related: [[feedback-boss-safe-zone-bare-floor]], [[feedback-notice-hold-5s]].
