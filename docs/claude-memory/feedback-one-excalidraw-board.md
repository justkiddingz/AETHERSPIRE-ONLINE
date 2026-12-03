---
name: feedback-one-excalidraw-board
description: "ONE Excalidraw board docs/aetherspire_board.excalidraw, topics side by side; must ALWAYS match the game's real rules (update it in the same turn as any rule change)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T04:14:04.153Z
---

All Excalidraw summaries go into one file, `docs/aetherspire_board.excalidraw`. Each topic gets its own area, placed to the right of the previous one.

User 2026-12-03:
- "ใช้ไฟล์เดียวกันทั้งหมดเลย แค่แบ่งพื้นที่ว่างข้างๆกัน ขี้เกียจเปิดหลายไฟล์"
- "ต้องเขียน excalidraw ให้ตรงกับเงื่อนไขในเกมเสมอนะ"

**Why:**
- The user doesn't want to open several files.
- The user reads the board as the truth about how the game works. A stale box misleads them; this happened once with an old party-loot rule.
- Overlapping text was unreadable once, and the user complained.

**How to apply:**
- **Rule changes:** every time a game rule or a planned rule changes (Config, server logic, agreed plans), update the board's topic scripts in the same turn and rebuild.
- **Status marks:** mark ✅ only for what is really in the game, and 🕓 for what is planned or not built.
- **Adding a topic:**
  1. Write a script in `tools/design/` that outputs its own .excalidraw.
  2. Add `(script [arg], output, title)` to `TOPICS` in `tools/design/board_excalidraw.py`.
  3. Run `python tools/design/board_excalidraw.py`.
- **Readability:** the builder prints a readability check (text overlap or spilling out of a box). It must say 0 problems.
- **Current topics:** 0 mind map · 1 level+EXP · 2 mastery · 3 party · 4 loot share · 5 monsters (7 floors) · 6 items plan · 7 stats/affix + caps · 8 base stats per tier · 9 damage formula (full logic + worked examples; keep in sync with PlayerService / Enemies / MonsterService code)
- **LEFT ZONE = replaces Google Sheets (user 2026-12-03: "ยกเลิกการบันทึกลง google sheet เอาเป็นบันทึกลง excalidraw แทน").**
  `sheet_zone_excalidraw.py` draws every tab of `tools/sheets/tables.json` left of x = 0, apart from the design topics.
  NEVER run `sheet.py push` again. Keep `tables.json` updated (Config values, progress, Before Publish) and rebuild the board.
- Never hand the user a separate .excalidraw file.
