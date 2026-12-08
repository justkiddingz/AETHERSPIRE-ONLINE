---
name: feedback-monster-camp-ground
description: "Monster camp standard (F3 measured 2026-12-07): dark Terrain patch moves with the spawn, props kept clear, never on the trail or under a structure"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-07T05:24:21.617Z
---

A monster camp = invisible `Map.<Floor>.MonsterSpawns.Camp_*` part **plus** a dark Terrain patch (material `Ground` on Floor 3's `Salt`, radius ~14, about 45 voxel columns at 4 studs). Moving a spawn means moving its patch too (repaint the old one back to the floor material).

**Why:** the user was upset (2026-12-07) that I moved spawn parts but left the painted ground behind.
**How to apply:** no props within 20 studs of the camp centre (none reaching inside radius 14); camp patch and props must not cover the trail (camp centre >= ~15 studs from trail stones) or sit under a structure. Whenever a big structure or path moves, audit camps, patches, trail and props together before saying it is done. Check Floors 1/2 patch materials before assuming they match F3. Related: [[feedback-floor-scenery-standard]].
