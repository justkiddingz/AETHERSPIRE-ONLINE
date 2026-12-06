---
name: feedback-say-greatsword
description: "Always call the weapon \"Greatsword\" in replies and new text; never \"Sword\" or \"Axe\" (internal key Axe is a legacy leftover)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9ba3df8c-e274-4c63-a174-81a2b412e336
  modified: 2026-12-05T18:56:23.809Z
---

User 2026-12-06 (angry): "มันไม่ใช่ sword ไม่ใช่ axe มันคือ greatsword". The weapon is the Berserker **Greatsword**. Internal code key is still `Axe` (rename + save migration pending) and `Sword` was the old key; both caused a silent-sound bug because code only checked `"Sword"`.

**Why:** the user thinks of it only as Greatsword; saying Axe/Sword in answers reads as not understanding the game.
**How to apply:** write "Greatsword" in every reply, comment and doc. Mention `Axe` only when quoting an internal key, and say it is the Greatsword's legacy key. When adding weapon checks in code, grep for `"Axe"` / `"Sword"` so Greatsword is not skipped. See [[project-greatsword-skill-roster]].
