---
name: floor1-monsters-import-spec
description: Floor 1 monster roster IMPORTED 2026-12-02 via the baked-clip pipeline (export_monster.py -> MonsterClips + Baked visuals); ranged = bow range + red circle
metadata:
  node_type: memory
  type: project
  originSessionId: fa9fa5a1-f727-4e73-91af-02318fd8f4a2
  modified: 2026-12-01T17:57:35.193Z
---

On 2026-12-02 all Floor 1 monsters went into the game (user: "import all at once"):
zone 1 Hornhare + Puff Slime, zone 2 Sproutling + Thornback Bear, zone 3 Capshroom (RANGED) + Rotboar,
zone 4 Mossguard (RANGED, boulder throw) + Thornwolf (bite). ONE basic attack each (user rule for Floor 1).
Zones: invisible MonsterZone parts Zone_Meadow/Mosswood/Hollow/Ruins in Workspace.Map.Floor1.MonsterZones.

**Pipeline for new monsters (use this, not hand-ported pose tables):** model + clips in Blender with `monster_lib.py`
-> `export_monster.py` (GLB + parts JSON + every-frame baked clip, Roblox axes) -> upload GLB -> build templates
`ReplicatedStorage.Assets.Monsters.<Visual>.<Variant>` (attr StudsPerMetre) + ModuleScript
`ReplicatedStorage.MonsterClips.<Visual>` (compact string keys). `MonsterVisualClient` "Baked" visual plays any
Visual that has a clip module. Studio HTTP to localhost is NOT allowlisted - data was pasted into execute_luau
via `ServerStorage.BakedMonsterBuilder`.

User rules kept:
- **Ranged AttackRange = `Config.Weapons.Bow.Range`** (read, not copied); AggroRange = bow range + 4.
- **Ranged attacks put the RED CIRCLE where the target stood** at the start of the throw; projectile (Rock part of
  the template / glowing spore) is released at server attr `LaunchAt` and lands at `AttackAt` (`Attack.Ranged`,
  `Attack.Flight` in Config; MonsterService.telegraphAttack).

Related: [[feedback-monster-models]], [[progress]].
