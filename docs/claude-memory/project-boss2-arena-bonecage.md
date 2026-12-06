---
name: project-boss2-arena-bonecage
description: "Floor 2 boss arena (Sunken Maw) as built 2026-12-06 - 210x210, bone cage, Boss-1 ranges, short bridges, where the Blender/Studio sources are"
metadata:
  node_type: memory
  type: project
  originSessionId: a70e1c60-0265-4d0b-b57f-9a781939d6f4
  modified: 2026-12-06T09:46:25.109Z
---

Floor 2 boss arena is in the game (place v751, 2026-12-06). User decisions in order: boss arenas 2-7 square, arena props must NOT obstruct dodging (open fight floor, props behind an invisible wall), exit path to the next floor required, big props like Boss 1's tree but "too much" -> **huge bone cage with moss + hanging vines** (no big trees, no stone cliff wall), **ranges stay exactly Boss 1's** (wake 60, arena 69, door 18 at each gate, far 97 = 69+18+10) and instead the **whole arena is x1.5 with proportions kept** (210 x 210; gate 105 studs from the boss, so about 45 studs of walking before the wake ring).

**Why:** the user complained that stepping off the bridge meant meeting the boss at once, and wants Floor-1-like room to circle the boss.
**How to apply:** for boss 3-7 arenas repeat the recipe (scripts `Assets/Blender/scripts/boss2_arena.py`, `boss2_tall.py`, `export_boss2_glb.py`, `bridge_v2.py` with L; Blender files `Assets/Blender/Boss2Arena/Boss2Arena_v8_big.blend`). Never change range numbers when the user says "keep ranges like boss 1"; scale the arena instead. Changing arena size shifts bridge ends: here the bridges were rebuilt short (29 studs) rather than moving Floor 3+ by 70 studs. Show Blender preview (and the range rings) before putting anything in the game. Question != edit request ([[feedback-question-is-not-a-request-to-edit]]).

Open: boss model/skills (Bogmaw proposed, not confirmed), BossSightClient is hard-wired to the Boss 1 arena (generalise: hide boss until the player is inside the fight square), exit gating until boss clear, cage canopy/camera fade, board + tables.json sync, MULTIPLACE seam Z, DEV pieces to remove before publishing (Warp tab, Fast run).

**Bridges widened + sloped (2026-12-06, place v752, user request "ขยายความกว้างและเอียงตามระดับพื้น"):** the 5 bridges Village→F1, F1→Boss1, Boss1→F2, F2→Boss2, Boss2→F3 now have a 22-stud collider (mesh deck ~21), pitched so the deck follows the floor heights (Boss1 side tunnel floor 5.26 / 6.75, F2 9, Boss2 ground 12, F3 15; Village→F1 flat 1.5), end ramps removed. New Blender meshes `Assets/Blender/Boss2Arena/BridgeWide.glb` (L8.5), `BridgeWide41.glb`, `BridgeWide62.glb` (bridge_v2.py with W=7.4). Boss1 tunnel colliders widened (inner ±11.8), 4 arena wall pieces at 7.5° removed, barriers `LevelGate_F1Boss`/`Barrier_F2` 23 wide, Boss2 south/north outer wall gap ±11.5. Backup: `ServerStorage.MapBackup_2026-12-06_BridgeWide`. User asked NOT to start Play after this edit. Known caveat: Village gate pillar colliders (±7.7, z 42) are still 12.8 wide.
