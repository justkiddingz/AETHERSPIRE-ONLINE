---
name: monster-packs-floor4plus
description: "Pack rules - all floors: camp helps as one (in game 2026-12-07); floors 4-7: every camp = 1 ranged + 2 melee, 3 level ranges, balanced, camps 55+ studs apart, lock-on projectile"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T09:43:55.499Z
---

User 2026-12-07:
- **Every floor: a camp fights as one pack.** IN GAME (`MonsterService.callPack`, place v892; passive ones join too).
  Backup `ServerStorage.MonsterService_before_pack_2026-12-07`.
- Floors 4-7 (not built): monster sets by level range, **every camp = 1 ranged + 2 melee**; balance it (ranged weaker /
  less HP); camps >= 55 studs apart; ranged shot = normal lock-on projectile that the dash perfect-dodge avoids.
- Facts: Floor 1 has 4 level ranges with 2 species each = 8 monsters. User first said 3 ranges for floor 4+.
- **Confirmed (user 2026-12-07):** floors 4-7 have **3 level ranges** (not 4), each with **2 species: 1 melee + 1 ranged**
  (6 species per floor); every pack = **2 of the melee species + 1 of the ranged** one. Floor 4: 46-50 / 51-55 / 56-60.

Related: [[floor4-frostveil]], [[feedback-monster-camp-ground]].
