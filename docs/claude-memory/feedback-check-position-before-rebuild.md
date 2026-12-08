---
name: feedback-check-position-before-rebuild
description: "Before re-running any floor builder, check its centre matches Map.<Floor>.Ground (2026-12-07 stale Floor4Build built over the capital)"
metadata:
  type: feedback
---

2026-12-07: re-running ServerStorage.WorldGen.Floor4Build put Floor 4 308 studs south, over the capital, because floors had been shifted after it was written. Builders also call Destroy(), so ChangeHistory undo cannot bring the old objects back.

**Why / how to apply:** before running any builder again, compare its centre with the live floor Ground; run one builder per call and check before the next; prefer terrain-only patches over full rebuilds on floors that were hand-patched later. See [[feedback-save-place-every-change]].

The place is **Team Create**: Studio edits sync to the cloud as they happen, so closing without saving does NOT discard them, and File > Version History was not found by the user. Recovery = our own copies in ServerStorage (tags stripped -> re-add them).
