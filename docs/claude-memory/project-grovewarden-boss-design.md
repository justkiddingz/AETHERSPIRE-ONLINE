---
name: project-grovewarden-boss-design
description: Floor 1 boss Grovewarden = design C "Thornlord" (armoured thorn stag) chosen by the user 2026-12-04; skills, rules, where the Blender script is
metadata:
  type: project
---

**SUPERSEDED 2026-12-11:** the Floor 1 boss is now the Ancient Mossback beetle, see [[project-boss1-ancient-mossback]]. Skill ids / damage patterns below still apply; the Thornlord model is parked in ServerStorage.Backup_Thornlord_2026-12-11.

User 2026-12-04 picked **design C "Thornlord"** out of 4 stag-tree concepts (A Elder Stag, B Blossom Warden, C Thornlord, D Hollow Oak) - "ชอบแบบ 3 ... C อะไม่ใช่ที่มีต้นไม้". D (tree on its back) is NOT wanted.
Thornlord: hunched dark green-black stag, spiked armour plates down the spine, forest of thorns on huge antlers with red tips, glowing cracks on the flanks, root claws hanging under the belly, thorn crown.
Blender: `Assets/Blender/scripts/grovewarden_boss.py`, `DESIGN = "thorn"` (scene GwThorn, variants Thornlord / Cinderbark / Nightshade), lineup scene `Gw_Designs`. ~125 parts with joint chains; IDLE only so far; SIZE 2.5.
Skills (all red zone >= 3 s before the hit, see [[feedback-boss-telegraph-min-3s]]): Root Swipe (basic, between skills), Spore Breath cone 90deg, Bloom Burst circle r20, Thorn Lines (from <60% HP), Overgrowth arena wipe with white safe circles (from <30% HP); each skill has a cooldown; random target among players who hit it.
Floor 1 theme context: Verdant Glade, the forest is swallowed by Grovewarden's spores the closer you get ([[floor1-monsters-import-spec]]).
**Next:** polish Thornlord (user look), Walk/Attack/Death clips, upload, BossService rewrite (random target, cooldowns, telegraphs), VFX/sounds. Nothing in Roblox yet.

**Size rule (user 2026-12-04): the Floor 1 boss is 3x the size of a normal Floor 1 monster (linear).** Normal monsters (template bbox, studs): Bear 3.3w x 5.0h x 5.7l, Rotboar 2.3x4.0x5.8, Mossguard 5.4x5.5x4.2, Thornwolf 1.6x3.0x5.4 -> ~5-6 long, 4-5 high -> boss ~17 long, ~12-15 high.
Thornlord at SIZE 2.5 (2.85 studs/m) = ~18 studs long, ~9 at the shoulder, ~17 with antlers = about 3x. Config.Bosses.Grovewarden Size (10,14,10) and AttackRange 10 are old placeholders: update when it goes into the game.

**Arena (user 2026-12-04, design only so far):** big circle = 2/3 of the Floor 0 town (town fence is 157 x 142 studs; width-based diameter ~105, area-based radius ~69, asked which), a giant WORLD TREE with the boss INSIDE its hollow trunk, so nobody sees the boss before walking in (bent root-tunnel entrance, opaque walls NOT tagged Occluder, boss model/name/HP bar/sound only shown once the player is inside the arena). Whole place built in Blender except water. Not started.

**World Tree arena in Blender (2026-12-04, first pass shown to user):** `Assets/Blender/scripts/world_tree_arena.py` (scene `WorldTree`, 1 unit = 1 stud, uses facet_lib + facet_joints).
User decisions: ONLY the trunk, rising very high (no branches/crown: "ปั้นแค่ลำต้นสูงๆ"), big; hollow OPEN to the sky; boss stands in the MIDDLE; the camera must see the boss/arena when walking in (nothing may block it).
Defaults used (not confirmed): inner radius 69, wall height 260, 96 slices, straight root tunnel (-Y, 18 wide x 22 high) + curved root BAFFLE (r 47-55, +-34 deg) so the boss is hidden until the player walks round it.
Details: spore veins/shelves (glow), thorn growths with red tips, hanging roots, buttress roots outside, root pillars + thorn arch at the mouth, boss spot stone ring, root ridges on the floor. Cameras WT_Entrance/Mouth/Inside/Walk, boss + 5-stud player reference instances.
Roblox TODO: tile the wall under the MeshPart triangle cap, invisible colliders (wall must not trap the camera - verify how the camera behaves at the wall), NO Occluder tag on the outer wall; baffle may fade (Occluder) ONLY when the player is already inside; boss model/name/HP bar/sound shown only inside the arena.

**In game (2026-12-04 night):** all 5 skills + VFX + Walk/Run + skill clips wired; wake = green floor ring r60, chase = floor circle r69 + door circles r18 (Z 641/779); basic attack instant, no telegraph; warnings shortened. Left: Death/Attack clips, sounds, HP/damage balance (4000 HP placeholder), hide name/HP until inside. Details: progress.md.
