---
name: feedback-status-marks-standard
description: Shared status marks orbiting the head = STANDARD (user approved 2026-12-04); rules + where the spec lives
metadata:
  type: feedback
---
Status marks over the head are ONE shared look per status for every weapon/skill (user: "เยี่ยม ใช้อันนี้เป็นมาตรฐาน").
Spec = board topic "12 · สถานะรอบหัว (มาตรฐาน)" (`tools/design/status_marks_excalidraw.py`); models = `Assets/Blender/scripts/status_orbits.py` (scene StatusOrbits).

**Why:** user wants new statuses built from this base; the rules came from their corrections.
**How to apply:**
- each mark = big + small twin (55%) trailing (Weaken = single, no twin)
- many statuses share ONE ring split into sections in priority order (stacked layers rejected: overlap from the game camera)
- readable from every angle: no background plate, cores/cracks go through both faces, flat pieces thick
- user fixes: Shock = bolt only (no sparks); Burn = layered flame (not a drop); Weaken = thick cracked shield with rim; Sleep = ONE bold Z per piece (the small twin makes the "Zz"; a Zzz cluster overlapped); Curse = detailed skull
- new status: add a row on the board + a builder in status_orbits.py, show in Blender first
- Not in game yet; A3 Shockwave Arrow's circling arrows will be replaced by the shared stun star when wired in.
- Head marks BLINK slowly (fade in/out ~1.2 s, Transparency 0 -> 0.55) for the whole status time (user 2026-12-04).
- Potion regen (user 2026-12-04): HP = red 3D crosses (no white background), MP = blue bubbles; they keep floating OUT of the
  body and rise, dense+big at first, sparser+smaller toward the end of the status (shows time left). Board rows 11-12.

**In game (2026-12-04):** models `ReplicatedStorage.Assets.StatusMarks` (asset 140293282764670), drawn by `StatusMarksClient`
(reads enemy/player attrs: Stunned, BoundUntil, Burning, Shocked, DoT names Poisoned/Bleeding (dagger), Serrated/Barbed (bow)).
Old StunFXClient stars disabled, A3 arrow stun mark removed. HUD icons = 3D renders of the marks (`status_icons_3d.py` ->
`tools/icons/status_icons_crop.py`), ids in `Shared.StatusIcons`; shown bottom-left (BuffBarClient, red frame = debuff) and
on enemy plates (StatusIconClient). Potions set `Regen<HP|MP>Until/Time` (InventoryService, time = def.StatusTime or cooldown);
user asked for MORE glow on regen -> PointLight + soft aura puffs + halo per floater.
