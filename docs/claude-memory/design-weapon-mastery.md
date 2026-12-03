---
name: design-weapon-mastery
description: "Weapon mastery 1-50 by kill count (agreed 2026-12-03, not built yet) - skill unlock schedule, ★ bonuses at 15/35/50, counting rules; Sheet tab \"Mastery (แผน)\""
metadata:
  node_type: memory
  type: project
  originSessionId: d2f2cf05-1628-44ba-b931-18c3138d0499
  modified: 2026-12-03T03:43:23.878Z
---

Agreed with the user on 2026-12-03. The plan is in Sheet tab "Mastery (แผน)" (`tools/sheets/tables.json`). **Not built in the game yet.**

**Mastery basics**
- Each weapon has its own mastery, levels 1-50, counted in **monsters killed**, not EXP.
- Kills needed per level ≈ 20 + 3.5 × mastery, about 5,270 in total. Mastery 50 lands around early Floor 4.

**Skill unlocks.** Every weapon starts with only 1 single-target attack skill. This replaces the old rule "all 5 slots filled at Lv 1".
- 5: AoE #1
- 8: Defense #1
- 10: Buff #1
- 15 ★: Single #2 (stun)
- 20: AoE #2 (DoT)
- 25: Buff #2
- 30: Defense #2
- 35 ★: Single #3 (DoT)
- 40: AoE #3 (stun)
- 45: Buff #3 (all 11 skills)
- 50 ★: Title or icon frame

**★ weapon bonuses** (at 15 / 35 / 50)
- Small and weapon-specific: damage, stun duration, crit, range, cast speed, cooldown.
- Must not overlap the generic Passive tree.
- **No accuracy** — the user cut it because there is no miss system.

**What counts as a kill**
- 1 per kill, credited to the weapon held at the moment the monster dies.
- Bosses count as 50 if you dealt at least 5% of their HP.
- Every player who hit the monster gets the count. AUTO hunt kills count.

**What does not count**
- Kills on a floor whose level cap you are already above (e.g. Lv 16+ killing Floor 1 monsters).
- Monsters more than 5 levels below you.
- Monsters on a floor you have not unlocked.

**Catch-up:** a weapon below your highest mastery counts kills ×2.

**Already in the game:** the boss EXP threshold is 5% (`Config.Bosses.Grovewarden.ExpMinDamagePct = 0.05`). User: "บอสแค่มีดาเมจ 5% ก็นับ ทั้ง exp และ mastery เผื่อคนดาเมจน้อยแต่พยายาม".

**Why:** the user wants long-term per-weapon goals and easy onboarding, and wants to stop people farming weak monsters or floors they have already passed.

**How to apply:**
- When building, keep `Config.SkillUnlockAll = true` while testing.
- Related plans: [[design-class-skill-structure]], [[skill-system-plan]].
