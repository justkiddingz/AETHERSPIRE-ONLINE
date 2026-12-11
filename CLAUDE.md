# CLAUDE.md — Aetherspire Online

> **Claude: read this first.** If this machine has not been set up yet (there are no project memories in your
> memory folder, or Roblox Studio / Blender MCP tools are not connected), walk the user through
> **[SETUP.md](SETUP.md)** step by step **before doing any other work**. The user prefers Thai, so explain in Thai.

## LATEST (2026-12-11 night)
Bosses of Floors 2-4 are in the game (**Mist Wing Queen, Eclipse Sphinx, Moon Queen Idol**; models, clips, sounds, FX clients `QueenFXClient` / `SphinxFXClient` / `MoonQueenFXClient`), FX made richer like Boss 1 then toned down (no glare), each boss has its own Blender floor props (`Shared.GroundProp`: lotus / obelisk / ice cluster), Moon Queen donut r14, Sphinx now wears a **jackal war mask**, boss face icons for all 4 on the boss bar. Place **v1357**, waiting for the user's test. Details: progress.md "NEWEST (2026-12-11 night)"; boss rules: memory `design-boss-mechanics-ledger.md`.

## EARLIER (2026-12-11 late)
Logo + Key Art set made in Blender (`Assets/Blender/LogoKeyArt/`, exports in `Final/`; monogram V1B AO picked, wordmark approved) and showcase videos in `Assets/Showcase/`. No game change. Details: progress.md "NEWEST (2026-12-11 late)".

## EARLIER (2026-12-11)
Floor 1 boss is now the **Ancient Mossback** (antler beetle) instead of the Grovewarden stag: model + 9 clips from Blender (`boss1_beetle_*.py`, export in `Assets/Blender/Boss1Rework/Export/`), new VFX (`BossFXClient`), 8 new sounds, renamed everywhere (Config key `AncientMossback`), place **v1304**. Waiting for the user's test. Details: progress.md "NEWEST (2026-12-11)".

## EARLIER (2026-12-10)
Floor 6 monsters v5 (Cogfang, Rain Wraith, Belfry Crab, Skyray, Tempest Stag, Orrery Eye) are in the game with anim + sounds + spawns (place **v1176**), F5/F6 terrain relief reduced, old monster data cleaned. Waiting for the user's test. Details: progress.md "NEWEST (2026-12-10)".

## EARLIER (2026-12-09 late)
Robux SHOP (bag / storage expansions, character slots, EXP +100% / +200% boosts, Gold packs, hover popups), EXP bottles usable
(10 min, no stacking), vault Gold shared by every character of the account - place **v1129**, all waiting for the user's test.
Country blocking not applied yet (`docs/ROBUX_POLICY_TABLE.md`). Details: progress.md "NEWEST (2026-12-09 late)".

## EARLIER (2026-12-09 night)
Ninja dagger (2F idle, 11 skills, new sounds) is in the game (**v1060**), plus the rest of 12-09 (Ring Gauge UI, Floor 1+2 monsters, Grimoire / Bow reworks, shops, warp window). All waiting for the user's test. Details: progress.md "NEWEST (2026-12-09 night)".

## EARLIER (2026-12-08 evening)
HUD/controls polish (ALT toggle cursor + right-drag camera, red target outline, top icon row `Shared.TopBar`, target box, MOUSE/LOCK/RIDE next to AUTO,
floor names, mount-on-bridge fix, "press any key to skip"), Blender all-skills viewer. HP-card redesign paused (user disliked the Blender drafts),
see `docs/UI_KIT_PROCESS.md`. Details: progress.md "NEWEST (2026-12-08 evening)".

## EARLIER (2026-12-08) - read this when the user asks "ความคืบหน้าล่าสุด"
Answer in Thai from **`docs/claude-memory/progress.md` section "NEWEST (2026-12-08)"** (full status table, open items, next steps, how to resume on another computer). Short version:
- **All 7 weapons have 11 skills and all 7 are reworked** (new effects + new basic attack) and in the game; dagger was last (place **v991**). Waiting for the user's in-game tests; skill-bar icons not made.
- **How skills are made now (the user loves this process): `docs/SKILL_REWORK_PLAYBOOK.md`.** Status per weapon: `docs/SKILL_REWORK_CHECKLIST.md`.
- **Spear re-theme "thunder dragon" (gold + black) is in the game (v998). SwordShield "Heavenly Judge" (white-silver + navy) is in the game too (v1003)** (`SwsJudgeClient`, preview `sws_judge_all.py`).
- **Loading screen has 3 tiers (2026-12-08)**: essentials (UI, sounds, character, weapons, skill FX, surroundings) load first, SKIP appears only after them; then monsters / outfits; then music. After new ids in code: `require(game.ServerStorage.PreloadListBuilder:Clone()).Build()` (sorts ids by type, ~80 s). Old weapon sounds are deleted.
- **Sounds v2 (noise / foley only, 78 sounds) are IN GAME (v1009), not yet tested** (v1 rejected as instrument-like): `docs/audio/SOUND_WORKFLOW.md` sections 11-12.
- Old note: all 7 weapons got new sounds v1 (2026-12-08): `docs/audio/SOUND_WORKFLOW.md` section 10. Effects are now kept in front of targets by `FxOnTopClient`; dagger Smoke Veil uses the preview's puff meshes (place **v996**).
- Greatsword is now the **"Blood Rage"** theme, one-handed, bigger sword (some names / icons / sounds are still fire-themed).

## What this project is
A Roblox MMORPG prototype (Aetherspire Online). Design brief, locked decisions and workflow rules are in
`docs/claude-memory/` (a snapshot of the original machine's Claude memory). Install them as your memory
(SETUP.md step 6), then follow them.

## Where things live (important)
| What | Where | In git? |
|---|---|---|
| **Game code (all Luau scripts), map, monsters in-game, VFX** | Inside the Roblox place **"AETHERSPIRE ONLINE"** (placeId `125960142708655`, universe `10779974869`), saved to the Roblox cloud. Built directly in Studio via the Roblox Studio MCP. There is **no Rojo**, and scripts are **not** mirrored in this repo. | ❌ (cloud) |
| Blender build scripts (models are generated by code) | `Assets/Blender/scripts/*.py` | ✅ |
| Exported models (GLB), .blend files, preview renders | `Assets/Blender/<Thing>/` | ✅ |
| Art reference sheets | `monster_ref/` | ✅ |
| Map layout sketch | `docs/map_sketch.png` | ✅ |
| Claude memory snapshot | `docs/claude-memory/` | ✅ |

To change the game, open the place in Roblox Studio (from Roblox, not from a file) and use the Studio MCP tools.

## Design data: the Excalidraw board, NOT Google Sheets (user 2026-12-03)
**Google Sheets is cancelled** - never push to it again. All system data lives on ONE board,
`docs/aetherspire_board.excalidraw`, built by `python tools/design/board_excalidraw.py`:
- **Left zone** = the old Sheet data (system values in the game, progress log, Before Publish checklist, plans), drawn
  from `tools/sheets/tables.json` by `tools/design/sheet_zone_excalidraw.py`. `tables.json` is still the data file:
  when you change a value in the game's `Config`, update `tables.json` and rebuild the board (no `sheet.py push`).
- **Right side** = design topics 0-8 (mind map, EXP, mastery, party, loot, monsters, items, stats/affix, base stats).
- The board must always match the game; the readability check must say 0 problems.

## Animation + VFX standard (read before any attack / skill / effect work)
Project skill **`.claude/skills/anim-vfx-standard/`** (`SKILL.md` + `reference.md`). The Galewind Spear basic attack
(2026-12-01) is the QUALITY bar, not a template: reuse the method (design brief, anticipation/strike/recovery, 5-stage
VFX, size caps, strike-time sync, video test), never the spear's look. Every skill gets its own identity.

## Asset art direction (read before ANY icon / illustration / rendered image)
**`docs/ASSET_ART_DIRECTION.md`** + project skill **`.claude/skills/asset-art-direction/`** (user 2026-12-02): every
visual asset is a **Stylized 3D Game Asset Illustration** made in Blender (3/4 camera, top-left key light, rim light,
material-correct Cycles render), checked at real in-game size, never flat vector. Old flat icons get replaced only
after the user approves each new set.

## Equipment design standard (read before any armor / clothing / accessory work)
Project skill **`.claude/skills/gear-design-standard/`**. Gear is built on the REAL in-game character (outfit_gen.py
SIZES/REST + real R15 body meshes), Modern Anime MMORPG style, sets themed by STR / DEX / INT. Quality bar = Tier 1
sets in Blender scene `GearT1` (`Assets/Blender/scripts/gear_t1.py`, 2026-12-02).

## Floor scenery standard (read before dressing ANY new floor's environment)
`docs/claude-memory/feedback-floor-scenery-standard.md` (user 2026-12-05, from Dawnhollow + Floor 1): dense scenery with a random mix of
original and x2 trees (bushes bigger, structures x1/x1.5/x2, rocks in many sizes, purple trees, mushrooms, own grass + flowers), thick
foliage (rotated leaf copies on scaled trees / bushes), big props that block the view, spawns / camp / paths / water kept clear.
Walk-through props (no collider) fade while you stand in them: `StarterPlayerScripts.WalkThroughFadeClient`, scenery folders must be
named `Nature` / `Env` / `GroundCover` under `Workspace.Map.<Floor>` (separate from the Occluder system in `WorldFXClient`).

## Bridge / floor junction standard (read before building or moving ANY floor or bridge) - user 2026-12-07
`docs/claude-memory/feedback-bridge-junction-standard.md`: bridge ends exactly at the map edge, each deck end level with that floor,
one continuous ground in that floor's own material (no raised or brick strips), zone name + music + condition gate on the line where
you step off the bridge going forward. Check the look in Play, then walk both ways.

## Anti-climb standard (every prop, every floor) - user 2026-12-07
`docs/claude-memory/feedback-anticlimb-check-every-prop.md`: anything taller than the character gets a straight vertical blocking wall
round it (too tall to jump on, no steps / ledges). Run a climb audit over ALL placed props before saying a floor or prop is done.

## Multi-place plan (read before building ANY floor / town / gate / warp) - user 2026-12-06
One place for now, but the game will be cut into **Place A = Village + Floors 1-3 + WarpPlazaA + Mine** and **Place B = WarpPlazaB + Town (unnumbered) + Floors 4-7**,
**12 players per server**, to keep players concentrated. Seam = bridge `Bridge_WarpA_to_WarpB` (Z 3092.9, dev walkway only). Everything under `Workspace.Map`
needs the attribute `PlaceGroup` = A / B / SEAM (new things too); no cross-seam references; floors by name, never by coordinates;
saves carry no map positions. Full rules + split procedure: **`docs/MULTIPLACE_PLAN.md`**, `Config.Places`.

## Working rules (short — full versions in docs/claude-memory/)
- The user speaks Thai, so answer in Thai.
- After every change in Studio: stop Play → edit → test in Play → **start a fresh Play** for the user to try.
- **Save the place yourself after EVERY change in Studio** (user 2026-12-05, after the World Tree arena vanished): stop Play, `save_place`, then start a fresh Play. Saves go to the Roblox cloud as versions. Before editing the map (Workspace.Map), copy what you change into ServerStorage first; if the place looks wrong, stop and report before fixing.
- Update `progress` memory **only** when the user types "จดความคืบหน้า".
- Monsters: the **Thornback Bear is the standard**. Pipeline: ref image → Blender low-poly script → 3 colour variants →
  Idle/Walk/Attack/Death poses written in code (`MonsterVisualClient`). See `feedback-monster-models.md`.
- Blender: models are built by Python scripts run through the Blender MCP (`execute_blender_code` + `exec(open(script))`).
  Show the result in Blender first, then upload to Roblox once the user approves.
- Upload to Roblox: Open Cloud `POST /assets/v1/assets` through the Studio MCP. The GLB must be inside an
  **approved upload folder** (Studio → Assistant Settings → MCP Permissions). Import notes: 1 m = 1 stud, colours
  arrive grey, Blender (x, y, z) → Roblox (-x, z, y). Scale with 2.85 studs/m. Full notes in `asset-pipeline-split.md`.
- Before publishing the game: turn off `Config.Debug.ShowHitboxes` and `Config.Debug.NoSkillCooldowns`, and restore
  the Config player HP/MP values (test values are 9999). Also delete the dev-only sky test platform `Workspace.DevArena`,
  the **DEV MENU** (`DevMenuClient`, `DevPosClient`, `ServerScriptService.DevCooldownService`, the DevGive / DevSkins blocks in
  LootService / SkinService; or keep `DevAuth.ALLOW_LIVE = false`) and `ServerStorage.SkillMenuClient_OLD` (old skill window backup). Also the DEV "All skills on bar" toggle
  (`DevAllSkills`: remote in `DevCooldownService`, check in `Shared.Loadout.IsEquipped`, slots 6-12 in `SkillFXClient` hotbar).

## Skill rework standard (user 2026-12-07, finished 2026-12-08)
Method: **`docs/SKILL_REWORK_PLAYBOOK.md`** (read before any skill work), checklist `docs/SKILL_REWORK_CHECKLIST.md`: copy the method, never the look; one weapon at a time; the user picks the look and approves the Blender preview first.

## Newest (2026-12-07) - see docs/claude-memory/progress.md "NEWEST (2026-12-07)"
- **Element STATS are removed from the game** (affixes, passive nodes, element numbers; numbers are white). Skills, themes, icons and DoT effects are untouched; never re-add element stats unasked (`feedback-skill-theme-not-element.md`). Old saves are cleaned by `DataService.migrateLegacy`. `tools/design/passive_tree.py` is outdated - the Studio `Shared.PassiveTree` is the truth.
- **Boss 1 arena B** in game; sky walls to Y=1000; mounts everywhere except towns; gate push-back is server-checked and only when truly past a gate. ServerStorage backups must have their CollectionService tags stripped (they caused duplicate bosses).
- DEV-only additions to delete before publishing: `DevGateWallsClient`, `DevGatePass` (DevMenuClient row, DevCooldownService remote, DevAuth attr, GateService / CombatClient exceptions).

## Newest (2026-12-06) - see docs/claude-memory/progress.md "NEWEST (2026-12-06)"
- **Greatsword is complete**: 11 skills (live Config), all-new sounds (`audio_research/scripts/greatsword_*_v3.py`, rule: make ALL of a weapon's sounds at once, look at the real skill first), buff HUD icons + overhead emblems. Skills are live for 6 of 7 weapons (**only Grimoire has none**).
- **Blazing Blade = +30% damage to monsters under your DoT** (`Config.Skills.BlazingBlade.DotBonus`, `Enemies.HasDotFrom`); not yet tested in game.
- **The key `Axe`/`Sword` is gone from the game**: always say **Greatsword** (SwordShield = separate class); `DataService.migrateLegacy` converts old saves. Old docs/Blender file names may still say Axe/Sword - purge pending.
- Open: defense-skill icons (8) + skill-bar icons, CastLock feel, Greatsword balance, many untracked files to commit, DEV pieces to remove before publishing (board "Before Publish" tab).

## Newest (2026-12-04, late) — see docs/claude-memory/progress.md "NEWEST (2026-12-04 late)"
- **Sound workflow: `docs/audio/SOUND_WORKFLOW.md`** (read before ANY sound work). Tools in `audio_research/` (project-only venv:
  `py -3 -m venv .venv` + `pip install -r requirements.txt`), foley layers `scripts/foley.py`, listening page `scripts/preview.py`.
  The user listens and picks every sound, one at a time; nothing goes in game before their OK.
- **Buff sound** (all classes) = 2 bubble variants at random; **dagger skill sounds (8)** in game (`Config.Sounds.<Id>_Skill`),
  auto speed-up with Combat/Cast Speed (`SoundClient.playSkillSound`).
- **AUTO (G)** now also locks Training Dummies + Sparring Partner (height check ±40 studs).
- **Loading screen** `ReplicatedFirst.LoadingScreen` (black, text logo, bar, SKIP keeps loading). After adding asset ids in code run
  `require(game.ServerStorage.PreloadListBuilder:Clone()).Build()` in Edit mode (rewrites `ReplicatedFirst.PreloadIds`).

## Newest (2026-12-04, later)
- **Save fix:** BindToClose now waits for every in-flight save (incl. the PlayerRemoving one); saves of one account never overlap;
  Inventory/Skin/Passive clear their state 5 s after leaving, so the leave-save reads the real state (deleted items no longer come back).
- **No T weapon swap, no prototype weapons:** the weapon = the equipped bag item; in-hand model = that item's real floor model
  (`Items` def `Skin` = "F<n><S|D|I>_<Key>", starters = F1). `Assets.Weapons` parked in `ServerStorage.AssetPreview.OldPrototypeWeapons_2026-12-04`.
- **DEV MENU** (one DEV button) + `ServerScriptService.Modules.DevAuth` (server-checked, devs only, toggles per player). See `project-dev-item-panel.md`.

## Newest (2026-12-04) — see docs/claude-memory/progress.md "NEWEST (2026-12-04)"
- **7 weapons = 7 classes, the SPEAR (Spearmaster) is one of them - never leave it out** (`project-seven-weapons-classes.md`). Floor weapons 7 floors x 7 types (`weapon_floors.py`, `build_spear`), 49 icons, 70 weapon-skin templates; spear on the DEX line (unconfirmed).
- **Wardrobe WEAPONS tab**: one long icon-only row per floor (7 squares, bag-slot size 54/5 px), wrong weapon type = whole frame red, locked = chains + padlock, all skins dev toggle. Rules in progress.md + `feedback-weapon-skin-ui.md`.
- Studio gotchas: `require` caches ModuleScripts (clone before re-requiring); `execute_luau` Edit mode only when Play is stopped; character-select PLAY click is flaky (click once, wait ~9 s).
- Before publishing also remove `DevSkinsClient` + DevSkins in `SkinService.Init` + `Config.Skins.UnlockAllForTesting`.

## Newest (2026-12-03 night) — see docs/claude-memory/progress.md "NEWEST (2026-12-03 night)"
- **Nightfang dagger skills (11) = the skill-building standard** (method in `docs/claude-memory/feedback-skill-build-method.md`; copy the method, never the look).
- **Auto-approach** on locked target + skill key (held WASD no longer fights it), **skill menu K v2** (drag fixed), moodier lighting (`WorldFXClient` MOOD_*).
- Dev-only, delete before publishing: `DevArena`/`DevArenaClient`, `DevCooldownClient`/`DevCooldownService`, `SkillMenuClient_OLD`, DEV item panel (`DevGive`).
- **Next: weapon redesign** (base on existing weapons, match the existing gear sets' tone, Floor 1 first, show the user).

## Newest (2026-12-03 evening) — see docs/claude-memory/progress.md "NEWEST (2026-12-03 evening)"
- **Gear icons complete F1-F7** (126, 3D renders of the real skin pieces): `item_icons_3d.py` -> `tools/icons/item_icons_crop.py`;
  ids in `Assets/Icons/Items/F<n>/asset_ids.json` + Studio `Shared.ItemSystem` GEAR_ICON. Weapon icons wait for the weapon redesign.
- **Ring slot = wrist Bracelet** (fitted to the worn cuff, `SkinService` WRIST). **Back cape** split for F3S/F5S/F6S/F7S/F7I with a
  Cape toggle in the bag + wardrobe (`Shared.CapeToggle`, `SetCape`).
- **Wardrobe:** Starter Outfit = creation outfit worn as a skin; skins come off only via Take off all / re-click (`feedback-wardrobe-rule.md`).
- **UI:** menus never stack (`Shared.WindowGroup`), text padding >= 6 px everywhere, centred tick boxes (`feedback-ui-padding-centered.md`).
- Before publishing also remove `TestHooks.GiveItems`. Open issue: Studio data sometimes doesn't persist across Plays.

## Newest (2026-12-03) — see docs/claude-memory/progress.md "NEWEST (2026-12-03)" section
- **Basic-attack VFX upgraded** for SwordShield (holy gold-white), Staff (frost cyan), Grimoire (purple), Bow (navy-black + white, no cast circle). SkillFXClient is at the 200-local limit: new code goes in its own `;(function() ... end)()`.
- **Speed stats:** Attack Speed cap +200%, Combat Speed (physical skills) cap +50%, Cast Speed (magic: Staff/Grimoire) cap +100% = instant. Config in `Config.Combat`; test gloves in `Items.TestBoots` (remove before publishing).
- **Class/skill structure the user wants:** `docs/claude-memory/design-class-skill-structure.md`.
- Character-select menu: window frame + per-weapon idle from the bag's equipped weapon.

## Newest (2026-12-02 evening) — see docs/claude-memory/progress.md "NEWEST" section
- **Gear + wardrobe:** 21 sets (`gear_floors.py`), skins per floor in `Assets.Skins`, wardrobe U (`SkinClient`/`SkinService`).
- **Passive tree P** (`tools/design/passive_tree.py` → `Shared.PassiveTree`), STR/DEX/INT in the bag; all costs 0 Gold while testing.
- **Stats + elements really apply**; damage numbers text-only with a world-space TOTAL above the monster.
- **Bag:** multi-select Lock/Delete, drag out of the window = drop as your own loot bag. **Loot:** "[V] Pick up", hold V, click bag, 3 min.
- **UI:** `UiTextClient` text standard 14/16/18/22 (`UiTextKeep` opts out), **F confirms every popup** (`ConfirmDialog.BindF`),
  angular HP/MP/EXP bars, "Press [X] to cancel attack", default cursor, round-edged head (`Assets.Character.RoundHead`).
- **Rejected (don't redo unasked):** bronze stats_01 frames, all stat-icon sets. See `feedback-ui-text-and-frames.md`.

## Earlier (2026-12-02, later)
- **Thornwolf + Rotboar reworked angular** (faceted bodies, spikes; `monster_lib.blob` low-segment shapes). Assets 90432341316888 / 95294518774209.
  `export_monster.py` now writes the in-game compact clip format; import via `ServerStorage.BakedMonsterBuilder`.
- **Background music per floor**: `tools/audio/bgm_compose.py` → `Assets/Audio/BGM/`; `Config.Music` (Village / Field by Z, cross-fade in
  `SoundClient`); Settings slider Music, default 30% (`PlayerSettings.Defaults.MusicVolume = 0.3`).

## Earlier (2026-12-02) — see docs/claude-memory/progress.md "PREVIOUS (2026-12-02, home machine)" section
- **Skills + VFX done for 2 weapons, quality bar set by the 3rd**: Ember Greatsword and Stormcaller Bow each have all 11 skills
  (moves authored in Blender → `Assets/Blender/SwordCombo/`, `BowSkills/` → `Shared.SwordMoves` / `Shared.BowMoves`; FX in `SkillFXClient`).
  Galewind Spear: stance + 3-hit combo + wind FX (= the quality bar), no skills yet. Standard: `.claude/skills/anim-vfx-standard/`.
- **Floor 1 monster roster complete** (8 monsters, 4 zones) via the baked-clip pipeline `monster_lib.py` → `export_monster.py`.
- **AUTO hunt** (`AutoHuntClient`, key G): range circle, STAY/FOLLOW, skill slots + Save MP %, target filter, no kill-stealing,
  potions/loot = placeholders until the inventory exists. Settings key O. **UI clicks never walk the character** (`Shared.UiHit`).
- Fountain angel statue (`angel_faceted.py`), crystal kit (`crystal_kit.py`), warp FX + synthesized sounds (`tools/audio/warp_sounds.py`),
  warp cooldown 10 s server-side.

## Earlier (2026-12-01 night)
- **Answer in Thai in every message**, including short status lines and final summaries.
- **Hornhare** monster (`hornhare_lowpoly.py`, asset 81849154394298): 20 in Floor 1's Sunlit Meadow, random level 1-4
  per zone (`Config.MonsterZones` + invisible `MonsterZone` parts), passive, idle wander, "!" alert, leash 60 studs
  (HP refills only back at its spawn spot).
- **Warp network**: press E at a pedestal → HUD warp window; pedestals must be discovered (orange until visited);
  everything checked on the server + anti-teleport speed check (`GateService.NoteTeleport` for server-side moves).
- **Controls**: right-click = MOBA walk (pathfinding around obstacles), left-click = lock, X / Esc / HUD X = un-lock.
- **HUD** compact (HP/MP/EXP bars, yellow EXP %), nameplates for monsters + players (Title line reserved),
  damage-number kinds in `Config.DamageNumbers` (Normal / Critical / PlayerHurt; crit chance is a placeholder).
- **Floor 0**: training yard with 3 immortal straw dummies + DPS plate (`training_yard.py`, `TrainingService`),
  fence round the whole village, flat bridge colliders. Roblox grass off → Blender ground cover (`groundcover_kit.py`).

## Earlier (2026-12-01 evening)
- **Floor 1 environment done:** Terrain from `ServerStorage.WorldGen.Floor1Terrain` (port of `floor1_layout.py`), 377 props
  from `floor1_kit.py`, layered cliff walls (unclimbable invisible walls), new floor bridges (`bridge_v2.py`),
  camp at (0,305) with campfire HP/MP regen + monster safe zone (`camp_v2.py`, CampService, Shared.SafeZones),
  fireflies, per-player gate holograms (GateHologramClient). Blue ore kept in ServerStorage.FutureAssets.
- **Next: Floor 1 monsters** — roster not decided yet; MonsterService needs invisible zone Parts (ground is Terrain now).

## Latest (2026-12-01, later) — see docs/claude-memory/progress.md "LATEST" section
- **Dawnhollow v2:** every village structure rebuilt in a chunky stylized style (scripts `inn_v2.py` kit, `shrine_v2.py`,
  `village_v2.py`, `fountain_v2.py`, `export_building_glb.py`), new spacious layout, cobblestone roads/borders painted
  into Terrain, lamps replaced by night-only firefly swarms, fountain with warrior statue + real water, QUEST/WARP holograms.
- **Floor 1** enlarged to 312×440 studs (boss arena / Floor 2 shifted north, Config zones/arena/warp updated);
  normal monster spawns are switched off until the Floor 1 monster roster is decided. Next: sculpt Floor 1's 4 zones
  (board left zone "Floor1 Zones"). Board left zone "Progress" has the dated log.
- Old models are parked in `ServerStorage.AssetPreview` (not deleted).

## Earlier state (2026-12-01) — newer than the older parts of progress.md
`progress.md` was last written before the items below. These were done after it:
- **Thornback Bear v2** (Blender, `bear_lowpoly.py`, asset 128297355632589): Brown/Black/White via `Config.Monsters.Bear.Variant`. Idle/Walk/Attack/Death in `MonsterVisualClient`.
- **Slime v2** (`slime_v2.py`, asset 83069406655523): Blue/Green/Purple, modelled expressions (eyes, brows, `> <` hurt face, X eyes).
- **Ember Greatsword** (`greatsword_lowpoly.py`, asset 117264214995804) = `Assets.Weapons.Sword`.
- **Stormcaller Bow + Quiver** (`bow_lowpoly.py`, `quiver_lowpoly.py`, assets 87603776326685 / 110691211767122).
- Bow skill 4 "Shadow Parry" restyled to a **blue light** theme. Name unchanged.
- **Monster zones**: monsters only aggro and chase inside the floor part under their spawn. HP resets only when the target leaves the zone (`MonsterService`).
- **Death fix**: dead monsters are anchored and their visuals freeze in place (they no longer sink into the ground).
- **Facing**: out of combat the character faces where it walks. In combat (weapon drawn) it faces the nearest monster within 25 studs (`CombatClient.updateFacing`).
- **Dawnhollow Village (Floor 0) rebuilt**:
  - Blender kit `village_lowpoly.py` (asset 138047100437744): inn, shop, blacksmith, tailor, shrine, 3 houses, fountain, warp pedestal, gate, notice board, lamps.
  - Island expanded to 160×145 studs with Terrain grass, a stream with a waterfall, and a footbridge.
  - Nature kit `nature_lowpoly.py` (asset 92929665915629) → `ReplicatedStorage.Assets.Nature`.
- **Day/night cycle**: 20-minute day (`Config.DayNight`, `Shared.DayNight`, `DayNightService`, `WorldFXClient`). Studio test command `/time 20`.
  - Tags used by `WorldFXClient`: `DNLight`, `NightNeon`, `NightWindow`, `NightParticle`, `Spin`, `Occluder`.
  - Buildings and trees tagged `Occluder` fade out when they block the camera's view of the player.
- The old graybox village parts and old models are parked in `ServerStorage.AssetPreview` (not deleted).
