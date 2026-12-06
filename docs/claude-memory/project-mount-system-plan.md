---
name: project-mount-system-plan
description: "PLAN ONLY (user 2026-12-05): every monster + boss is a rideable mount, 1% egg drop, hatch hours = floor number, small speed % per floor; starter horse sculpted in Blender"
metadata:
  node_type: memory
  type: project
  originSessionId: 6b342acd-bd0c-47be-a698-f5cd6362b219
  modified: 2026-12-04T18:34:17.101Z
---

User 2026-12-05 — plan only, "จดเอาไว้ก่อน", details to be decided later:
- **Every monster in the game, bosses included, can become a rideable mount.** Each one is sculpted separately later (own model + idle/run with the rider on top).
- Each monster has a **1% chance to drop an egg**. The egg is **hatched over real time = the floor number in hours** (Floor 1 = 1 h, Floor 2 = 2 h, ...).
- Mounts add **run speed, in small steps per floor** (example given: Floor 1 = +5%), never excessive. Exact numbers undecided.
- **Floor 1 map to be widened a bit later** so mounts are useful.
- Starter horse (plain brown, saddled) built in Blender scene `Horse`, `Assets/Blender/scripts/horse_mount.py`: Idle 1-48, Run 60-84, rider = real R15 mannequin. Awaiting the user's approval; not exported or in Roblox yet; speed bonus not coded.

**Why:** user wants mounts as the long-term collection / progression loop.
**How to apply:** do not build any of it in game until asked; when building a mount, model it WITH the rider seated (real character size) and make Idle + Run.
Related: [[project-seven-weapons-classes]], [[design-range-standards]].

**Update 2026-12-05:** starter horse is IN GAME (not just a plan): Ride key = `Ride` setting (default R, because C = Cancel target; user OK'd R), Mounts menu key H (`Mounts`), run key now the `Run` setting. Rules: rideable only on monster floors, auto-dismount in town/boss zone/combat/water/death, no jump, Shift run works, speed through the central stats pipeline. Still plan only: eggs (1%), hatch hours, other animals, mount sounds.
