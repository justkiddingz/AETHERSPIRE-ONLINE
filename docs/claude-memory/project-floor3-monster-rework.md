---
name: project-floor3-monster-rework
description: "Floor 3 Sunscar Dunes monsters: 8 fantasy-character concepts + idle in Blender (2026-12-09), user wants status-on-hit instead of element; nothing in game"
metadata:
  node_type: memory
  type: project
---

Floor 3 monster rework started 2026-12-09, same pipeline as [[floor1-monster-rework]] / [[floor2-monster-rework]]. Concept + idle only, NOT in game.
- Feedback history: v1 "too cute" -> v2 animal-shaped relics "still too animal, look at F1/F2 as examples" -> v3 fantasy characters, user: "ดูดีนะ", asked for idle.
- Direction picked by the user: **A+C** = ancient sun-empire relics (sandstone, black basalt, gold, turquoise, lapis) with floating glass shards and detached parts; glow = eyes (+ stinger / hearts) only; no skulls.
- Roster keeps the board names / levels / zones (Golden Flats, Cactus Wastes, Bone Canyon, Mirage Ruins) but bodies are characters: hermit, masked imp, cactus shaman, saurian priest, jackal warrior, scorpion with brazier, sentinel, djinn from an urn.
- Scripts: `Assets/Blender/scripts/f3_rework_concepts.py` (execs the F1 kit), `f3_rework_anim.py` (rigs + idle, panel "F3 Monsters"); renders `Assets/Blender/Floor3Rework/`.
- Weak spots I listed: scorpion still an animal, sentinel too boxy, lizard stiff, some faces plainer than F1/F2.
- **Status-on-hit decision (user 2026-12-09):** the Element column becomes "chance to inflict a status when the monster hits the player". Numbers proposed, not approved; board not edited; player-side support of the statuses unchecked. See progress.md "NEWEST (2026-12-09 night 2)".

**Why:** the user wants every floor to look truly different in shape language, not recoloured F1-2 animals.

**How to apply:** wait for the user's idle feedback, then walk + attack clips from the board's attack table (adapt each to the character's prop), effects, sounds, icons, game import; never fall back to plain animals.
