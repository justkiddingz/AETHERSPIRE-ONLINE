---
name: project-floor6-monster-rework
description: "Floor 6 (Stormreach) 6 monsters v5 IN GAME 2026-12-10 (place v1176): Cogfang, Rain Wraith, Belfry Crab, Skyray, Tempest Stag, Orrery Eye; awaiting user test"
metadata:
  node_type: memory
  type: project
---

2026-12-10: v5 concepts (fantasy-character / relic style from F1 + F7 method) approved by "go all the way": full anim (idle/walk/attack/death), GLB (asset 73748554865497), `Shared.F6Monsters`, templates `F6*`, Config roster + zones (BrokenCauseway 76-80, ShatteredPlaza 81-85, EyeOfTheStorm 86-90), 27 foley sounds (audio 101950292543783), 81 spawns / 27 packs, MonsterZones. Details + file names: progress.md "NEWEST (2026-12-10)".
Older rounds (v1 humanoid objects, v2 beasts, v3 one-skin, v4) were rejected / superseded; scripts `f6_rework_concepts*.py` v1-v4 remain in the repo.

**Why:** same F1-F7 pipeline (`f6_to_luau.py`, `f6_build_module.py` copy `f7_*`).
**How to apply:** wait for the user's test; open: walk / attack motion check, flyer heights, Crab shell + Skyray bulk, sounds unheard, placeholder balance, material icons ("?"). Do not redesign unasked.
