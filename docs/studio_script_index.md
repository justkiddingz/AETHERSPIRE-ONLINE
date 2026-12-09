# Studio script index (place AETHERSPIRE ONLINE)

Generated 2026-12-09 from the live place (178 scripts). ServerStorage backups are left out.
Use this list to find the right script, then read only that one with `script_read` / `script_grep`.
**Never scan the whole `game` in `execute_luau`**: it froze Studio on 2026-12-09.
To rebuild this list, loop only over ReplicatedFirst, ReplicatedStorage, ServerScriptService, StarterPlayer, StarterGui and Workspace, with a `task.wait()` every 10 scripts.

Columns: path | lines | main functions

## Number formatting helpers (thousands commas)
- `ReplicatedStorage.Shared.NumFmt` (added 2026-12-09): `NumFmt.Commas(n)`, the one helper for every number shown to the player.
- Older local copies: `HUDClient.commas`, `TrainingService.commas`, `DevMenuClient.fmt`, `BuffBarClient.fmt`, `Crafting.Fmt`, `Items.FormatStat`.

## ReplicatedFirst
| Script | Lines | Main functions |
|---|---|---|
| PreloadIds | 55 | (data, rebuilt by ServerStorage.PreloadListBuilder) |
| LoadingScreen | 340 | 3-tier preload, SKIP |

## ReplicatedStorage.Shared (modules)
| Script | Lines | Main functions |
|---|---|---|
| Config | 1907 | all values: weapons, skills, monsters, drops, sounds, Craft, music |
| Items | 481 | item defs, StarterBag, StatsOf, FormatStat, Compute, DefReduction, MoveSpeed |
| ItemSystem | 618 | generated gear (w_/a_/ring_/neck_), GEAR_ICON, WEAPON_ICON, SET_NAME |
| Crafting | 310 | orbs: Label, Fmt, Format, Chance, Cost, Craftable, Outcomes, Apply |
| ItemTooltip | 363 | item popup builder (Sections, Fill, RangeText) |
| Gates | 42 | floor gate rules |
| WeaponMoves | 1416 | basic attack animation player |
| DayNight | 75 | clock |
| SafeZones | 74 | InTown, InBossField, PushOut |
| CharacterLook | 289 | creation look, Apply |
| Loadout | 147 | skill bar loadout, IsEquipped (DEV all-skills check) |
| HitReaction | 90 | hit flinch |
| PlayerSettings | 234 | settings defaults + Sanitize |
| UiHit | 70 | UI click-through guard |
| Skins | 148 | wardrobe piece ids |
| PreviewModel | 79 | character preview rig |
| PassiveTree | 342 | passive tree data (the truth) |
| WindowFrame | 116 | window chrome |
| WindowFit | 154 | same-height menus |
| WindowGroup | 36 | one menu open at a time |
| ConfirmDialog | 154 | popup + F to confirm |
| StatIcons / StatusIcons | 38 / 53 | icon ids |
| ClassIdles / NpcIdles / NpcIdlesCapital / NpcIdleTailor | 329 / 363 / 334 / 40 | idle poses |
| *Moves, *SkillMoves (Greatsword, Sws, Dagger, Staff, Bow, Grimoire, Spear), GsJawMoves, MineSwing | 42-591 | animation clip data |
| HorseClips / HorseRiderPose | 29 / 12 | mount anims |
| CapeToggle | 122 | cape show / hide |
| LineLight | 394 | glowing line VFX helper |
| TopBar | 21 | top icon row layout |
| UiKit | 101 | Ring Gauge UI parts |
| F1Monsters / F2Monsters | 600 / 698 | monster poses + attack FX |
| MonsterClips.GwThorn | 66 | boss clip |

## ServerScriptService
| Script | Lines | Main functions |
|---|---|---|
| Main | 46 | starts every service |
| DevCooldownService | 152 | DEV remotes (delete before publishing) |
| SeatService | 46 | seats |
| HeightGuardService | 156 | anti-climb |
| Modules.InventoryService | 1307 | bag, equip, Apply (starter kit), DevResetToStarter, ShopBuy, Craft, Storage |
| Modules.DataService | 1018 | saves, characters, migrateLegacy, tailor |
| Modules.LootService | 411 | drops, loot bags, DevGive (`@reset`) |
| Modules.SkinService | 514 | wardrobe |
| Modules.PassiveService | 269 | passive tree |
| Modules.LoadoutService | 164 | skill bar |
| Modules.MountService | 277 | mounts |
| Modules.CombatService | 920 | basic attacks, weapons in hand |
| Modules.SkillService | 1069 | skills, cast, dodge stamina |
| Modules.Enemies | 638 | monster damage, stun / burn / DoT |
| Modules.MonsterService | 1064 | AI, zones, leash, packs |
| Modules.BossService | 854 | boss 1 |
| Modules.PlayerService | 492 | HP / MP / level / EXP, DamagePlayer |
| Modules.GateService | 362 | warps, anti-teleport |
| Modules.TrainingService | 240 | dummies, DPS meter (`commas`) |
| Modules.CampService | 89 | campfire regen |
| Modules.DayNightService | 27 | clock |
| Modules.DevAuth | 164 | dev check |
| Modules.Stealth | 97 | stealth |
| Modules.MineService | 211 | mine |
| Modules.LavaService / DeepWater / Nearby / DebugDraw | 58 / 85 / 58 / 107 | helpers |
| Modules.<Weapon>Skills (Dagger, Bow, Sws, Staff, Spear, Greatsword, Grimoire) | 149-289 | server skill logic |

## StarterPlayer.StarterPlayerScripts (UI)
| Script | Lines | What |
|---|---|---|
| HUDClient | 1236 | HP / MP / EXP bars, damage numbers (`commas`), zone names |
| InventoryClient | 1456 | bag window (B), gold, tooltips |
| StorageClient | 665 | vault |
| ShopClient | 425 | merchants |
| BlacksmithClient | 1607 | craft orbs, chance bar, craft FX |
| TailorClient | 450 | tailor |
| SkinClient | 670 | wardrobe (U) |
| PassiveClient | 733 | passive tree (P) |
| SkillMenuClient | 706 | skill window (K) |
| PotionSlotsClient | 619 | potion slots |
| BuffBarClient | 306 | buff bar (`fmt`) |
| MenuClient | 559 | settings (O) |
| AutoHuntClient | 577 | AUTO (G) |
| WarpMenuClient | 302 | warp window |
| CharacterMenuClient | 1006 | character select / create |
| DevMenuClient | 1436 | DEV MENU (delete before publishing) |
| DevPosClient / DevGateWallsClient / DevHitboxViewClient | 193 / 124 / 21 | DEV tools |
| LootClient / ItemFeedClient | 605 / 134 | loot bags, pickup feed |
| NameplateClient / NameplateHudGuard / PropNpcNameClient | 219 / 113 / 95 | name signs |
| NpcInteractClient | 368 | NPC click -> walk -> window |
| DeathScreenClient | 165 | death screen |
| MinimapClient | 452 | minimap |
| UiTextClient / UiSoundClient | 148 / 90 | text standard, UI clicks |
| CombatStatusClient / StatusIconClient / StatusMarksClient | 141 / 154 / 451 | combat state, status icons |

## StarterPlayer.StarterPlayerScripts (gameplay, camera, world)
| Script | Lines | What |
|---|---|---|
| CombatClient | 1240 | click-to-move, lock target, dash, facing |
| CameraClient | 272 | camera, ALT cursor |
| ControlsClient | 112 | key binds |
| SoundClient | 569 | music, hit / skill sounds |
| MonsterVisualClient | 779 | monster clips |
| MountClient | 392 | riding |
| WorldFXClient | 347 | lighting, occluders |
| WalkThroughFadeClient | 192 | props fade |
| RunClient / RunAnimClient | 58 / 163 | running |
| HurtFeedbackClient / HitReactionClient | 107 / 57 | hurt feedback |
| GateHologramClient / WaystoneClient / WarpFXClient / PortalFXClient | 38 / 189 / 469 / 45 | gates, warps |
| MineClient / MineCameraClient | 243 / 58 | mine |
| BossFXClient / BossSightClient | 455 / 48 | boss |
| Weather + ambience: Snowfall, Storm, Rain, Floor5Air, SanctumAir, Butterfly, Tumbleweed, DustDevil, BarrierFX, TreeCamera | 39-268 | ambience |
| NpcIdleClient / DummyClient / StealthClient / PerfectDodgeFXClient / StunFXClient / FxOnTopClient | 57-189 | misc |

## Skill VFX (client)
| Script | Lines |
|---|---|
| SkillFXClient | 8116 (at the 200-local limit: new code in its own `;(function() ... end)()`) |
| DaggerSkillClient (+ .Skills 928) / DaggerReworkClient | 481 / 1632 |
| BowSkillClient / BowReworkClient | 3670 / 1463 |
| SwsSkillClient / SwsReworkClient / SwsJudgeClient | 1341 / 1110 / 1542 |
| StaffSkillClient / StaffReworkClient | 1159 / 1581 |
| SpearSkillClient / SpearReworkClient / SpearDragonClient | 696 / 1129 / 1346 |
| GreatswordSkillClient / GreatswordReworkClient / GreatswordBloodClient | 917 / 1476 / 1486 |
| GrimoireSkillClient (+ .Stage 1103, .Stage.Kit 261) | 849 |

## Other
| Script | Lines |
|---|---|
| StarterPlayer.StarterCharacterScripts.Health | 2 (turns off default regen) |
