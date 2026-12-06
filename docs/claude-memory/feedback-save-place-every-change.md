---
name: feedback-save-place-every-change
description: "User 2026-12-05 - Claude must save the Studio place itself (save_place) after every change; replaces the old \"remind Ctrl+S\" rule"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6b342acd-bd0c-47be-a698-f5cd6362b219
  modified: 2026-12-04T19:17:37.835Z
---

User 2026-12-05: "ตั้งกฏให้นาย save เองทุกครั้งที่แก้ไขไปเลย" - save the place myself after every change.

**Why:** the World Tree boss arena (Workspace.Map.WorldTreeArena + its ServerStorage sources) vanished from the place; cause never found (user suspects the MCP internet-permission setup, unlikely). I rebuilt it from the uploaded assets (73591695511161, 82339823174310, 121354149385642, ZC 710, floor top 5.26). Unsaved work is the risk.
**How to apply:** after each finished change: stop Play -> `save_place` (Busy during playtest) -> start a fresh Play. Do not spam it mid-edit (each save = a version). Before editing Workspace.Map, copy the affected parts into ServerStorage first; if something looks missing or wrong, stop and tell the user before fixing. Overrides [[restart-play-after-edits]]'s old "remind Ctrl+S" and the CLAUDE.md "do not save" rule.
