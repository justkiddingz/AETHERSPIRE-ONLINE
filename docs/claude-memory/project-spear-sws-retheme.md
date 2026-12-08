---
name: project-spear-sws-retheme
description: "Spear (thunder dragon) and SwordShield (Heavenly Judge) re-themes in game, plus new sounds for all 7 weapons (2026-12-08); waiting for the user's test"
metadata:
  node_type: memory
  type: project
  originSessionId: 892a2da8-3327-4f06-b127-3f30c66b560f
  modified: 2026-12-08T05:46:59.151Z
---

User 2026-12-08: Spear and SwordShield were not cool enough compared with the other weapons.

- **Spear (in game):** "thunder dragon", gold + black. `SpearDragonClient`, preview `spear_dragon_all.py`.
- **SwordShield (in game 2026-12-08, v1004):** "อัศวินพิพากษาสวรรค์" (Heavenly Judge), white-silver + deep navy; the real sword and shield are the actors plus judge's tools (gavel, chains, scales, bell, portcullis). `SwsJudgeClient`, preview `sws_judge_all.py`. **No sword wings** on this theme; gold belongs to the spear.
- **Sounds:** the user asked for all weapon sounds to be redesigned and put straight in the game for them to test (a one-time skip of the listening page). Done for all 7, see `docs/audio/SOUND_WORKFLOW.md` section 10. Verdict not yet given. They then asked for the old unused sounds to be deleted (done) and for a tiered loading screen where SKIP appears only after the important assets are in (done, v1006).

**How to apply:** ask what they heard / saw before changing anything; fix single skills they name. The user does not remember "A/B/C" letters: always name options in full.
