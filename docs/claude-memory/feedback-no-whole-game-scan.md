---
name: feedback-no-whole-game-scan
description: "Never run execute_luau over game:GetDescendants() reading every script's Source with patterns - it froze Studio (2026-12-09)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6d53c45d-8980-4273-8224-af3d0b4977ea
  modified: 2026-12-09T08:18:41.021Z
---

Never loop `game:GetDescendants()` reading `.Source` with several gmatch patterns in execute_luau. On this huge place it froze Studio's main thread for minutes (2026-12-09); every later MCP call timed out and the user asked "studio ค้าง นายทำอะไร".

**Why:** execute_luau runs on Studio's main thread and cannot be stopped; the place has tens of thousands of instances and big scripts.

**How to apply:** find code with `script_grep` (one simple query at a time) or loop only over known script folders (ReplicatedStorage.Shared, ServerScriptService, StarterPlayerScripts), with `task.wait()` between scripts. Never scan the whole `game`, and never ServerStorage backups.

The script list now lives in `docs/studio_script_index.md` (user 2026-12-09: "จดไว้สักที่นึงเพื่อให้รอบหน้าค้นหาได้ง่าย"). Look there first; rebuild it in chunks after adding scripts. Thousands commas: `Shared.NumFmt.Commas`.
