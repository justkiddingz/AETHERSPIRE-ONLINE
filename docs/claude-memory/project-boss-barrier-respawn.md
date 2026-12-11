---
name: project-boss-barrier-respawn
description: "Boss barrier rule (sealed arena, E to join, exit only by death, all 7 floors) + respawn rule (F1-3 village, F4-7 capital) - user 2026-12-11, in game v1311"
metadata:
  node_type: memory
  type: project
  originSessionId: 11451d6a-6d21-49ef-81a0-d97510dc9b1b
  modified: 2026-12-11T03:01:25.285Z
---

User rules 2026-12-11 (built, place v1311):
- When a floor boss starts fighting someone in its zone, tall red barriers close BOTH doorways of its arena. Nobody inside leaves except by dying. Anyone outside (either side, no level / party / count limit beyond the boss's own fight rule) presses [E] at a barrier to be teleported inside, then is sealed too. Barrier drops when the boss dies or resets (everyone inside dead). The boss never hits players outside the barrier.
- Separate from the Lv / floor gates (Map.Gates); those stay.
- Every floor: `Config.BossBarrier.Arenas` holds all 7 arena centres; all arenas share one layout (walkable square +-73, 23-stud doorways at x=0), lines at centre -73.5 / +74 (user-marked on floor 1).
- Look the user asked for: TALL and clearly red (Height 45, ForceField + neon glow + neon frame).
- Respawn after ANY death: died in place A (Z < Config.Places.SeamZ) -> village spawn; place B -> beside the Aurelion waystone. Also on next login if they quit while dead.

**How to apply:** new bosses only need `Floor` in Config.Bosses for the barrier to work. Code: BossService "BOSS BARRIER" block, `StarterPlayerScripts.BossBarrierClient`, DataService `deathPlace` / `respawnAfterDeath`. Studio test hook: `ServerStorage.BossTestHook:Invoke("state"|"raise"|"lower"|"kill")` (Studio only). Related: [[feedback-bridge-junction-standard]], [[project-grovewarden-boss-design]].
