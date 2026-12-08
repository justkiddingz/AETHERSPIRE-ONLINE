---
name: project-all-floors-same-level
description: "2026-12-07: every floor, arena, town and bridge now sits at base y = 3 (village 2); old builders assume the old heights"
metadata:
  type: project
---

User 2026-12-07 chose "all floors on the same level": base ground y = 3 from Floor 1 to Floor 7 Boss (village stays 2), bridges flat. Done in game (v927), tested in Play by walking all 17 bridges. Backup: ServerStorage."LevelBackup_2026-12-07" (map copy with tags in attribute _tags, terrain chunks, scripts).

**How to apply:** build every new floor (Floor 6 next) at y = 3. Floor4Build / Floor5Build / boss builders were written for the old heights (24..33) - do not re-run them without converting. Hills per floor still apply: [[feedback-floor-elevation-standard]]. Floor 4 hills were added with Floor4Build.Relief; Floor 5 with the shared WorldGen.Relief.
