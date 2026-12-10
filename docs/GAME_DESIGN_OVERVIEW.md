# Aetherspire Online — GAME DESIGN OVERVIEW

> เอกสารสรุปภาพรวมเกม ณ **2026-12-11** เขียนโดยการสำรวจ Source Code จริงใน Roblox Place (Studio) + เอกสารใน `docs/`
> วัตถุประสงค์: ให้ Game Designer คนอื่นวิเคราะห์ทิศทางเกมได้โดยไม่ต้องเปิดทุกสคริปต์
> เอกสารนี้ **ไม่ได้แก้ไขโค้ดหรือไฟล์ใดๆ** และ **ไม่ได้ทดสอบเล่นเกมจริง**

---

## 0. วิธีอ่านเอกสารนี้

### ป้ายสถานะ
| ป้าย | ความหมาย |
|---|---|
| **Implemented** | พัฒนาและใช้งานได้แล้ว (พบในโค้ด) — *ไม่ได้แปลว่าผู้ใช้ทดสอบ/ปรับสมดุลแล้ว* |
| **Partially Implemented** | มีบางส่วน ยังไม่สมบูรณ์ |
| **Planned** | มีแนวคิด/แผนในเอกสาร แต่ยังไม่มีในโค้ด |
| **Unknown** | ข้อมูลไม่พอจะยืนยัน |
| `[CODE]` | ข้อเท็จจริงที่อ่านจาก Source Code |
| `[DOC]` | มาจากเอกสาร Design เท่านั้น (ยังไม่ได้ยืนยันกับโค้ด) |

### ข้อจำกัดของการสำรวจ (ต้องรู้ก่อนใช้ข้อมูล)
1. โค้ดเกมทั้งหมด **อยู่ใน Roblox Place** ไม่ได้อยู่ใน Git (ไม่มี Rojo) — สำรวจผ่าน Studio MCP (`script_read` / `script_grep`)
2. ระหว่างสำรวจ Studio สลับ Play/Edit เอง ทำให้บางช่วง **อ่านสคริปต์ฝั่ง Server ไม่ได้** (`BossService`, `MonsterService`, `CombatService`, `SkillService`, `GateService`, `DataService`, `HeightGuardService`, `DevAuth`) หัวข้อที่พึ่งพาไฟล์เหล่านี้อ้างจาก `Config` + `script_grep` + คอมเมนต์ + เอกสาร จะระบุไว้ว่า "ไม่ได้อ่านทั้งไฟล์"
3. ตัวเลขทั้งหมดเป็นค่าใน `Config` ณ วันสำรวจ และส่วนใหญ่ **เป็น placeholder** (โค้ดเขียนกำกับไว้เอง) ไม่ควรใช้เป็นข้อสรุปเรื่องสมดุล
4. ไม่ได้รันเกม จึงยืนยันไม่ได้ว่าระบบทำงานถูกต้องในการเล่นจริง ผู้ใช้ยังไม่ได้ทดสอบหลายรายการล่าสุด (ดูหัวข้อ 19)
5. `docs/studio_script_index.md` (2026-12-09) เก่ากว่าโค้ดปัจจุบัน เช่นระบุ `Config` 1907 บรรทัด แต่จริงยาวกว่า ~2,500 บรรทัด

### ที่อยู่ของสิ่งต่างๆ
| อะไร | ที่ไหน |
|---|---|
| โค้ด Luau ทั้งหมด, แผนที่, มอนสเตอร์, VFX | Roblox Place "AETHERSPIRE ONLINE" (placeId `125960142708655`) — อ่านผ่าน Studio |
| สคริปต์ Blender, โมเดล GLB | `Assets/Blender/` (Git) |
| เสียง/เพลง | `Assets/Audio/`, `audio_research/`, `docs/audio/` |
| เอกสารออกแบบ | `docs/*.md`, `docs/claude-memory/*.md` (145 ไฟล์), บอร์ด `docs/aetherspire_board.excalidraw` |
| ดัชนีสคริปต์ใน Studio | `docs/studio_script_index.md` |

---

## 1. สรุปสถานะรวม (อ่านหน้านี้หน้าเดียวก็พอได้ภาพรวม)

| # | ระบบ | สถานะ | หมายเหตุสั้น |
|---|---|---|---|
| 1 | Concept / Art direction | Implemented | ชัดเจน มีมาตรฐานเอกสารครบ |
| 2 | Core loop (เลือกตัวละคร→ฟาร์ม→บอส→ประตู) | **Partially** | วนได้จริงถึง **บอสชั้น 1 เท่านั้น** (ชั้น 2-7 ไม่มีบอสใน Config) |
| 3 | ตัวละคร / เลเวล / EXP / Stats | Implemented | ค่าหลายอย่างเป็นค่าทดสอบ |
| 3 | Weapon Mastery (นับ kill 1-50) | **Planned** | ไม่มีโค้ด |
| 4 | 7 อาวุธ (7 คลาส) | Implemented | 11 สกิล/อาวุธ |
| 5 | Combat / Skill / AUTO hunt | Implemented | ตัวเลขเป็น placeholder |
| 6 | มอนสเตอร์ (48 ชนิด, F1-F7) | Implemented | F6 ยังไม่ผ่านการทดสอบของผู้ใช้ |
| 6 | บอส | **Partially** | มี **1 ตัว** (Ancient Mossback) จาก 7 |
| 7 | ไอเทม / Loot / Drop | Implemented | อัตราดรอปเป็น placeholder |
| 8 | Inventory / Vault / Wardrobe | Implemented | ไม่มีระบบขายให้ NPC |
| 9 | Craft Orb / Enhance / Gem+Socket | Implemented | Gold เป็นค่าทดสอบ (1) และ **ไม่มีแหล่งดรอปหิน/เจมในเกมปกติ** |
| 9 | ร้านค้า NPC / เศรษฐกิจ Gold | **Partially** | ขายแค่ยา 1 Gold; ราคาจริงยังไม่ตั้ง |
| 10 | แผนที่ Village + F1-F7 + Aurelion | Implemented (ฉาก) | Place A/B ยังไม่แยกจริง |
| 11 | Quest | **ยังไม่มี** | มีแค่ hologram ตกแต่ง |
| 12 | Party / Trade / Guild | **ยังไม่มี** | party มีแผนใน doc |
| 13 | PvP | **ยังไม่มี** | มีโครงรองรับบางจุด |
| 14 | Pet | Implemented (เฉพาะแบบบัฟจากร้าน Robux) | ไม่มี pet สู้/โต/ไข่ |
| 14 | Mount | **Partially** | ม้า 1 ตัว; แผนไข่/มอนสเตอร์ขี่ได้ยังไม่มี |
| 15 | UI/UX | Implemented | ไม่รองรับมือถือ |
| 16 | VFX / Animation / Sound / Music | Implemented | เสียงหลายชุดรอผู้ใช้ตัดสิน |
| 17 | Monetization (Robux) | Implemented | ไม่มี Game Pass; **ยังไม่ทำ PolicyService gate** |
| 18 | Admin/DEV, Save, Anti-exploit | Implemented / **Partially** (anti-exploit) | DEV โค้ดยังอยู่ แต่ปิดบน live |
| 19 | พร้อมเปิดทดสอบ? | **ยังไม่พร้อม** | ดูรายการหัวข้อ 19 |

### ปัญหาใหญ่ที่สุดที่พบ (สำหรับการตัดสินใจ)
1. **เกมเคลียร์ได้แค่ชั้น 1.** `Config.Bosses` มีบอสตัวเดียว (ยืนยันด้วยตัวเอง: `Config` บรรทัด 1154 `AncientMossback`) ธง `Cleared_2..6` ที่ล็อกวาร์ปชั้น 3-7 จึงไม่มีทางได้ตามปกติ (ได้เฉพาะ DEV)
2. **ไม่มีแหล่งได้หิน Enhance / Drill Stone / เจม** ในเกมปกติ (ได้จาก DEV MENU เท่านั้น) ระบบเหล่านี้จึงยังไม่เชื่อมเข้า loop
3. **เศรษฐกิจยังไม่ตั้งค่า** — Gold sink ทุกอย่างเป็น 1 Gold (ค่าทดสอบ), ร้านขายแค่ยา, ไม่มีรับซื้อ
4. **จำนวนผู้เล่นต่อเซิร์ฟเวอร์ขัดกัน 3 ค่า** (12 / 20 / 60) และไม่มีโค้ดบังคับค่าใด
5. **ยังไม่ทำ PolicyService gate** ทั้งที่มีของสุ่มและขายด้วย Robux

---

## 2. Game Concept และแนวทางของเกม  — Implemented

**[DOC]** (`game-brief-summary.md`, `design-decisions.md`, `CLAUDE.md`)
- Roblox MMORPG (Luau) เน้น PC ก่อน มือถือทำทีหลัง
- โลกเป็นเส้นตรงเรียงด้วยสะพาน: Village (Floor 0) → Floor 1 → บอส → Floor 2 → … → Floor 7 ไม่มีหน้าโหลดระหว่างชั้น (ในโค้ดตอนนี้) แต่วางแผนตัดเป็น 2 Place
- **ไม่มีคลาส** — อาวุธกำหนดชุดสกิล (7 อาวุธ = 7 "คลาส")
- ต่อสู้แบบ target-based + skill manual + AUTO hunt; บอสมี telegraph (แดง = อันตราย, ขาว = ปลอดภัย)
- สไตล์: Stylized 3D / Low poly, ตัวละครสไตล์ Modern Anime MMORPG, UI แบน "Ring Gauge" สีน้ำเงินเข้ม+ทอง+ขาว
- ห้ามใช้ชื่อ/IP ของ SAO แม้แรงบันดาลใจเป็นแนวเดียวกัน
- ธีมชั้น: 0 Dawnhollow Village · 1 Verdant Glade · 2 Mistfen Marsh · 3 Sunscar Dunes · 4 Frostveil Peaks · 5 Cinder Depths · 6 Stormreach Ruins · 7 Aether Sanctum (+ เมืองหลวง Aurelion ระหว่างชั้น 3 กับ 4)
- มาตรฐานงานศิลป์: `docs/ASSET_ART_DIRECTION.md` (ไอคอน/ภาพทุกชิ้นเรนเดอร์จาก Blender มุม 3/4), skill `gear-design-standard`, `anim-vfx-standard`

**[CODE]** `Config.Look`: โครงร่างตัวละครเดียวกันทุกคน (HeightScale 0.9, WidthScale 0.7, DepthScale 0.85); ตัวเลือกสร้างตัวละคร: ทรงผม 14, สีผม 5, หน้า 6, สีผิว 4, สีตา 8

**ข้อสังเกต:** กล้องในโค้ดปัจจุบันเป็น *ข้ามไหล่ขวา ล็อกเมาส์กลางจอ* (ไม่ใช่ top-down/isometric ตาม brief แรก) — brief ต้นฉบับกับสถานะจริงต่างกัน

---

## 3. Core Gameplay Loop — Partially Implemented

### Loop ที่เล่นได้จริงตอนนี้ `[CODE]`
```
เข้าเกม → เมนูเลือก/สร้างตัวละคร (CharacterMenuClient)
  → เกิดที่หมู่บ้าน Dawnhollow (ชุดเริ่มต้น: อาวุธ Lv1 ทั้ง 7 + โพชัน HP/MP อย่างละ 20, Gold 0)
  → เลือกอาวุธ = สวมไอเทมอาวุธในกระเป๋า → ออกไปฟาร์ม Floor 1 (กลุ่มมอนสเตอร์ตามโซนเลเวล)
  → ได้ EXP / Gold / ไอเทมเป็นถุงบนพื้น (กด V เก็บ) → เลเวลอัป
  → Lv15 (หรือเคลียร์บอส 1) ผ่านประตูบอส → สู้ Ancient Mossback (ต้องทำดาเมจ ≥ 5% จึงได้ EXP)
  → ได้ธง Cleared_1 + แต้ม Passive → ปลดวาร์ป/ประตู Floor 2
  → … (ชั้น 2-7 มีฉาก+มอนสเตอร์ครบ แต่ ไม่มีบอสใน Config)
```
- ตาย: หน้าจอ "YOU DIED" → Respawn in Town (ไม่มีโทษที่พบในโค้ด ตรงกับ `design-decisions`)
- พักฟื้น: กองไฟ 5% / ในเมือง 10% (`Config.Rest`)
- ระยะยาว: การ gear hunting (ดรอป → Craft Orb → Enhance → Gem) + passive tree + สกิล 11 ท่า/อาวุธ แต่ **loop ระยะยาวขาดหลายชิ้น** (ไม่มีบอสชั้นสูง, ไม่มีแหล่งหิน, ไม่มี quest/party/PvP/endgame)

### Loop ระยะยาวตามแผน `[DOC]`
`design-decisions`: "Endgame: gear hunting/builds → PvP, future patches" — ยังไม่มีเนื้อหารองรับในโค้ด

**ไฟล์:** `Modules.MonsterService`, `BossService`, `GateService`, `LootService`, `DataService`, `PlayerService`; `Shared.Gates`, `Shared.SafeZones`; `StarterPlayerScripts.CharacterMenuClient`, `DeathScreenClient`

---

## 4. Character System, Level, EXP และ Stats — Implemented

### 4.1 การสร้างตัวละคร/ช่องเก็บ `[CODE]`
- ช่องฟรี 1, สูงสุด 3 (ช่อง 2 = 169 R$, ช่อง 3 = 249 R$; Developer Product แยก)
- ชื่อ 3-14 ตัว ห้ามซ้ำทั้งเกม; server ตรวจ; autosave ทุก 90 วินาที
- UI: `CharacterMenuClient`; ปุ่ม "Characters" เปิดเมนูซ้ำในเกมได้
- **ขัดแย้ง:** `project-character-slot-robux.md` บอกช่อง 2 และ 3 ราคา 129 R$ เท่ากัน → โค้ดจริง 169 / 249 (เชื่อโค้ด)

### 4.2 เลเวล / HP / MP `[CODE]` (`Config.Player`)
- MaxLevel 100; HP = 100 + 20/เลเวล; MP = 50 + 5/เลเวล; regen HP/MP 1/วินาที
- WalkSpeed 10 (ไม่มีปุ่มวิ่ง); ตีธรรมดาแล้วเดินช้าลง 30%
- `DamagePerLevel = 0.08`

### 4.3 EXP `[CODE]`
- ตาราง `Config.ExpTable` 99 แถว: Lv1→2 = 130, Lv10 = 4,710, Lv30 = 29,300, Lv50 = 116,000, Lv80 = 716,000, Lv99→100 = 2,110,000
- มอนสเตอร์: แบ่ง EXP ตามสัดส่วนดาเมจของแต่ละคน; ถ้าเลเวลผู้เล่นเกินช่วงโซน EXP × 0.5 (`OverZoneExpMult`)
- บอส: ต้องทำดาเมจ ≥ 5% (`ExpMinDamagePct = 0.05`)
- โบนัส EXP แบบ **บวก** = ร้าน Robux boost + ขวด EXP + เพ็ท (`PlayerService.ExpBonus`)
- **ขัดแย้ง:** `design-decisions` บอก "ตีโดนครั้งเดียวได้ EXP 100%" และบอสต้อง ≥10% → โค้ด: แบ่งตามดาเมจ / 5%

### 4.4 Stats `[CODE]`
- **STR / DEX / INT:** 2 แต้ม/เลเวล (`AttributePointsPerLevel = 2`; design-decisions เขียน 3 → **ขัดแย้ง**) ใส่ในหน้าต่างกระเป๋า **ไม่ให้โบนัสพลังใดๆ** ใช้เป็นเงื่อนไขสวมไอเทม (เลเวล + stat) เท่านั้น
- Reset stat ราคา 0 Gold (ช่วงทดสอบ)
- Stat ที่ใช้จริง: Max HP/MP, Attack, Defense, Crit rate, Crit damage, Attack/Combat/Cast speed, CDR, Physical/Magic dmg %, Armor pen, Crit resistance, Move speed ฯลฯ
- สูตรลดดาเมจ: DEF/(DEF+K), K = 60 + 6 × level, เพดาน 75%
- เพดาน (`Config.Caps`): CritRate 100% · CritDamage +200% · AttackSpeed +200% · CombatSpeed +50% · CastSpeed +100% · CDR 100% (cooldown ครึ่งหนึ่ง) · Evasion 40% · MoveSpeed +50% · ArmorPen 30% · DefReduction 75% · StatusRes 50%
- Crit พื้นฐานของผู้เล่น 0% (`Config.Combat.CritChance`), คริของมอนสเตอร์ 8% + 3%/ชั้น (บอส +5%) × 1.5
- **มอนสเตอร์ตีโดนเสมอ** — Evasion / Accuracy / Ward break เป็น stat เตรียมไว้สำหรับ PvP (ยังไม่มีผล)
- Ward (เกราะ INT) ฟื้น 5%/วินาที หลังพ้นการสู้ 5 วินาที
- Stamina สำหรับกลิ้งหลบ: 200 (กลิ้งได้ 3 ครั้ง), ฟื้น 8/วินาที (Daggers ×1.5)
- **Element stats ถูกลบทั้งหมด** (2026-12-07) — สกิลยังมีธีมสี/DoT แต่ไม่มีตัวเลขธาตุ

### 4.5 Passive Tree (ปุ่ม P) `[CODE]` — Implemented (บางส่วน inactive)
- 153 node: small 72 · mastery 32 · attr 16 · notable 16 · mnotable 8 · keystone 8 · start 1
- แต้ม = `floor(Level/2)` + จำนวนบอสที่เคลียร์ (+ TestBonus 0); node ต้องต่อกับ node ที่เอาแล้ว; refund ทีละ node (ราคา 0 Gold ช่วงทดสอบ)
- บาง effect ติดป้าย `Active=false` (เก็บค่าแต่ยังไม่ทำงาน) เช่น spell/orb/area/dot/pen/cast/eva/ward/block และสาย w_XB/DG/ST/OR/SH
- Keystone ตัวอย่าง: Unbreakable, Glass Edge, Deadeye
- **ขัดแย้ง/ปัญหา:** โครงสร้างต้นไม้มีสาย Crossbow (XB) และ Summoner ซึ่งไม่ตรงกับ 7 อาวุธจริง; `design-passive-ricochet.md` ว่าจะออกแบบใหม่; `tools/design/passive_tree.py` ล้าสมัย (Studio `Shared.PassiveTree` คือของจริง)

### 4.6 Weapon Mastery (นับ kill 1-50) — **Planned**
- `[DOC]` `design-weapon-mastery.md` (ตกลง 2026-12-03): mastery ต่ออาวุธ 1-50 จากจำนวนมอนที่ฆ่า ปลดสกิลที่ mastery 5/8/10/15/…/45 และ ★ ที่ 15/35/50
- `[CODE]` ไม่พบโค้ดนับ kill/mastery; คำว่า "mastery" ในโค้ดคือ node ชนิด mastery ของ Passive Tree (คนละระบบ) ตอนนี้ `Config.SkillUnlockAll = true` (ทุกสกิลใส่ได้ทุกเลเวล)

**ไฟล์:** `Shared.Config`, `Modules.PlayerService`, `PassiveService`, `Shared.PassiveTree`, `StarterPlayerScripts.PassiveClient`, `InventoryClient`

---

## 5. Class และ Weapon System — Implemented

`[CODE]` `Config.Weapons` มี 7 อาวุธ (`DefaultWeapon = "Greatsword"`); **อาวุธ = ไอเทมที่สวมอยู่ในกระเป๋า** (ไม่มีปุ่มสลับอาวุธแยกแล้ว)

| อาวุธ | Range | Damage | AttackInterval | Windup | ประเภท |
|---|---|---|---|---|---|
| Bow | 30 | 9 | 0.9 | 0.3 | ไกล (Combat Speed) |
| Spear | 6 | 11 | 0.75 | 0.22 | ใกล้ ("thunder dragon" ทอง+ดำ) |
| Greatsword | 6 | 14 | 1.15 | 0.46 | ใกล้ ("Blood Rage") |
| SwordShield | 6 | 11 | 0.8 | 0.5 | ใกล้ ("Heavenly Judge" ขาวเงิน+น้ำเงิน) |
| Daggers | 6 | 8 | 0.6 | 0.2 | ใกล้ (ninja) |
| Staff | 30 | 10 | 0.9 | 0.26 | ไกล เวทย์ (Cast Speed) ธีมน้ำแข็ง |
| Grimoire | 30 | 10 | 0.9 | 0.24 | ไกล เวทย์ ธีม shadow summon |

- Basic attack เป็น combo 3 ท่า; ท่าสุดท้าย × 1.3 (`ComboFinisherMult`); combo รีเซ็ตหลัง 2.0 วินาที
- Staff/Grimoire (`MagicWeapons`) ใช้ **Cast Speed**; อาวุธอื่นใช้ Combat Speed
- สาย stat ของ Spear = DEX ใน `[DOC]` แต่ระบุว่า "unconfirmed"
- `[DOC]` `design-class-skill-structure.md`: ธีม passive ของสายใกล้/ไกล; `project-seven-weapons-classes.md`: **ห้ามลืม Spear** ในทุกรายการอาวุธ

**ปัญหา:** ชื่อสกิลของ Greatsword ยังเป็นธีมไฟ (CinderCleave, FlameWave, EmberHeart) ขณะที่ธีมใหม่คือ "Blood Rage"; ชื่อ key เก่า `Axe`/`Sword` ถูกลบแล้ว (`DataService.migrateLegacy` แปลงเซฟเก่า)

**ไฟล์:** `Shared.Config`, `Shared.WeaponMoves` + `Shared.*Moves`, `Modules.CombatService`, `Modules.<Weapon>Skills` (7 ไฟล์), `Modules.InventoryService`, `StarterPlayerScripts.<Weapon>SkillClient / ReworkClient`

---

## 6. Combat System, Basic Attack และ Skill — Implemented (ตัวเลข placeholder)

### 6.1 ช่องสกิลและปุ่ม `[CODE]`
- 6 ช่อง: **1/2/3 = Damage, 4/5 = Buff, Q = Defense** (กฎ 3/2/1 มาจากคอมเมนต์ใน Config)
- เมนูสกิล K; **เปลี่ยน loadout ได้เฉพาะในเมือง**
- ทุกอาวุธมี **11 สกิล** (Damage 6 / Buff 3 / Defense 2) ครบทั้ง 7 อาวุธ (`Config.SkillsLive` = true ทั้งหมด)
  - Daggers: ShadowStab, DancingBlades, NerveStrike, VenomCyclone, Hemorrhage, UmbralFlash, ShadowEdge, PhantomTempo, ShadowDance, FadeStep, SmokeVeil
  - SwordShield: ShieldCharge, RadiantSmite, ShieldBash, SanctifiedCleave, Consecration, BastionSlam, BulwarkStance, SteadfastOath, SecondWind, HoldTheLine, GuardedRetreat
  - Staff: AetherOrb, RimeNeedle, IceShackle, ArcaneComet, Blizzard, GlacialSlam, ArcaneIntellect, TemporalFlow, ManaSurge, FrostBarrier, BlinkAway
  - Spear: GaleLunge, CycloneSweep, PinningThrust, RazorGale, RendingFlurry, Skyfall, KeenPoint, Tailwind, StormAvatar, WindVault, GaleWall
  - Greatsword: CinderCleave, SearingUppercut, MagmaCrusher, PowerSlash, FlameWave, LeapSlam, BlazingBlade, BloodfireRage, EmberHeart, GreatParry, SanguineBulwark
  - Bow: SomersaultVolley, ArrowRain, PinningShot, BarbedVolley, SerratedArrow, ShockwaveArrow, HawkEye, RapidNock, SnipersFocus, EvasiveRoll, MirageStep (ชุดเก่าที่ `Retired = true` ยังค้างใน Config แต่ซ่อนจากเมนู)
  - Grimoire: ShadowSwap, GnawingShade, ShadowBind, GiantsFist, DevouringMire, NightClap, DarkPact, TwinShade, SoulHarvest, GiantsEmbrace, UmbralVeil
- ตัวอย่างค่า: ShadowStab MP10/CD5/×1.6; CinderCleave MP14/CD7/×2.4; ArcaneComet MP30/CD14/Cast 3.0วิ; ShieldBash stun 4 วิ; UmbralFlash AoE stun 6 วิ/CD22
- มาตรฐานระยะ: AoE รอบตัวรัศมี 11; dash-to-target ระยะ 30; lock-on 30 (`design-range-standards.md`)

### 6.2 กลไก `[CODE]`
- **MP/Cooldown:** ทุกสกิลมี MPCost + Cooldown; CDR: `cd = base/(1+CDR)`; ค่า DEV `NoSkillCooldowns` เปิดอยู่ใน Studio
- **สายเวทย์ (Staff/Grimoire):** มี CastTime (ลดด้วย Cast Speed), ขยับไม่ได้ขณะร่าย, stun ขัดจังหวะ, ใช้ warp แทน dash
- **Dodge roll:** (PlayerSettings = Left Shift) ความเร็ว 46, ระยะเวลา 0.25 วินาที, i-frame = duration + 0.2; **Perfect Dodge** (หลบตอน telegraph จบ) = อมตะ 1 วินาที + เอฟเฟกต์ทอง
- **Defense skill = ค่าหลบ/โล่ ไม่ใช่อมตะ** (ตัดสินใจ 2026-12-05): โล่ = % MaxHP (SwS: 90% / 30%), สายเวทย์ = 150% MaxMP, EvadeChance Spear 40/80%, Staff Blink / Bow Roll 80%, Daggers Fade Step = IFrames 3 วิ
- **Status:** stun (2-6 วิ), DoT (burn/poison/bleed/frostbite = ดาเมจอาวุธ ×/วินาที), slow, stealth (`Stealth`), decoy (Mirage Step), buff หลากหลาย; `StatusRes` ลดระยะ status สูงสุด 50%; ขั้นต่ำการแสดง status ≥ 5 วินาที (`feedback-status-min-5s`)
- **บอส stun:** ไม่ stun ตรง แต่เติม stun gauge (`Config.BossStun`: StaggerTime 2.5, ImmuneTime 20)
- **In-combat:** เริ่มเมื่อมีดาเมจเกิด/ได้รับเท่านั้น (`feedback-in-combat-rule.md`)
- **Basic attack:** ไม่มี telegraph / ไม่มี windup ของมอนสเตอร์ (ตีทันทีเมื่อในระยะ); ของผู้เล่นอ้างอิง Windup ในตารางข้างบน
- **AUTO hunt (ปุ่ม G):** รัศมี 6-38, โหมด STAY/FOLLOW, เลือกสกิลที่ใช้, ขั้นต่ำ MP %, กรองชนิดมอน, ไม่ขโมยมอน, ปิดในเมืองและบอส (บอสสู้มือเท่านั้น), input มือหยุดชั่วคราว 3 วิ — `AutoHuntClient`
- **ยา:** HP = Z, MP = X (คูลดาวน์ 10 วิ/ชนิด); ช่องยา + ใช้อัตโนมัติ (ค่าเริ่ม HP 40%, MP 30%)

### 6.3 ปัญหา/ข้อขัดแย้ง
- ตัวเลขสกิล/ดาเมจเป็น placeholder ทั้งหมด; ไอคอนแถบสกิลยังไม่ได้ทำ (CLAUDE.md)
- `Config.DefaultLoadouts.Bow` มี 5 รายการ (อาวุธอื่น 5-6)
- **ปุ่ม:** `Config.Dash.Key = Q`, `Config.Mount.Key = C` ในโค้ด config **ไม่ตรงกับ** `PlayerSettings` ที่ใช้จริง (Dash = Left Shift, Ride = R, Q = สกิลช่อง 6, C = ยกเลิกเป้า); `project-six-skill-slots-keys` ว่า dash บน Left Ctrl แต่จริงๆ Left Ctrl = สลับเป้า → ถือ `PlayerSettings.Actions` เป็นความจริง (ค่า `Config.Dash.Key` น่าจะไม่ถูกใช้แล้ว ยังไม่ยืนยัน)
- ชื่อ flag `SkillsRetired = true` ทำให้เข้าใจผิด (ถูก override ด้วย `SkillsLive` ต่ออาวุธ)
- `design-class-skill-structure` บอก "3 attack + 3 buff + 2 defense" ขณะที่โค้ดคือ 6/3/2 (เลือกใส่ 3/2/1) และ doc อื่นบอก "5 slots" → เอกสารเก่ากว่า
- Parry ของ Greatsword ยังกันสกิลบอสได้ ขัดกับกฎ "สกิลบอสต้องหลบ" (`[DOC]`: ถามผู้ใช้แล้วยังไม่ตอบ)
- ตรรกะภายใน `CombatService`/`SkillService` **ไม่ได้อ่านทั้งไฟล์** (ดูข้อจำกัดข้อ 2)

**ไฟล์:** Server: `CombatService`, `SkillService`, `Enemies`, `LoadoutService`, `PlayerService`, `<Weapon>Skills`; Client: `CombatClient`, `SkillFXClient`, `SkillMenuClient`, `AutoHuntClient`, `PotionSlotsClient`; Shared: `Loadout`, `WeaponMoves`; Docs: `SKILL_REFERENCE.md`, `SKILL_REWORK_PLAYBOOK.md`, `SKILL_REWORK_CHECKLIST.md`

---

## 7. Monster AI, Behavior และ Boss — Monster: Implemented / Boss: **Partially**

### 7.1 มอนสเตอร์ `[CODE]` (`Config.Monsters`, `Config.MonsterZones`)
- **48 ชนิด** ใน 7 ชั้น, **21 โซนเลเวล** (เลเวลสุ่มต่อ spawn ในช่วงโซน)

| ชั้น | จำนวน | ตัวอย่าง | เลเวล |
|---|---|---|---|
| F1 | 8 | Hornhare, PuffSlime, Bear, Sproutling, Capshroom, Rotboar, Mossguard, Thornwolf | 1-15 |
| F2 | 8 | Bogtoad, MireLeech, Mistwisp, SwampLurker, Bloatcap, MarshStalker, BogGolem, VoltgillEel | 16-30 |
| F3 | 8 | DuneScuttler, SandJerboa, Pricklet, SunscaleLizard, DustJackal, ScorchScorpion, SandstoneSentinel, MirageDjinn | 31-45 |
| F4 | 6 | Rimeback, Hoarstalker, Driftwyrm, Rimecrane, Tuskmaw, Gloomwing | 46-60 |
| F5 | 6 | Ashmole, Cinderspine, Basaltram, Lavafin, Slagtitan, Crucible | 61-75 |
| F6 | 6 | Cogfang, Rain Wraith, Belfry Crab, Skyray, Tempest Stag, Orrery Eye | 76-90 |
| F7 | 6 | Dawnblade, Skyarcher, Bulwark, Choirmage, Duelist, Veilwarden | 91-100 |

- ตัวอย่างค่า: Hornhare Lv1 HP 44 / Damage 19 / EXP 15 / Aggro 20 / Leash 40 / `Aggressive=false`; Choirmage (F7) HP 10,900 / Damage 1,310
- `Aggressive` = true/false หรือ 0..1 (ความน่าจะเป็นต่อตัว); ทุกชนิดมี 3 สี variant
- **กฎ AI:** respawn สุ่ม 10-15 วิ · leash 40 studs · กลับบ้านแล้วฟื้น 30%/วินาที · ไม่เข้าน้ำลึก ≥ 1.2 studs และผู้เล่นตีจากน้ำลึกไม่ได้ · มอนสเตอร์อยู่ในโซนของ spawn · basic attack ทันที ไม่มี telegraph · ท่า skill มีวงแดง telegraph · wake/sleep ตามระยะผู้เล่น (~450/520) · ค่ายช่วยกัน · F4+ = 1 ไกล + 2 ใกล้ ต่อค่าย (ห่าง 55 studs)
- **ระดับ/การล็อก:** ผู้เล่นเลเวลสูงกว่าโซน EXP × 0.5; ตีมอนที่อยู่เลยประตูที่ยังล็อกได้ดาเมจ × 0.1 และไม่ได้ EXP/loot
- **ชั้นบน:** F4+ ต้องมีมอนไกลปนอยู่เพื่อต้านการ kite ด้วยธนู (`project-monster-packs-floor4plus`)
- ค่าของ F6 (HP/Damage/EXP) เป็น placeholder; ผู้ใช้ยังไม่ได้ทดสอบ F6 v5

**ไฟล์:** `Modules.MonsterService`, `Enemies`, `LootService`, `DeepWater`, `Nearby`, `StarterPlayerScripts.MonsterVisualClient`, `Shared.F1Monsters/F2Monsters`, `ReplicatedStorage.MonsterClips.*`

### 7.2 บอส `[CODE]` — มี **1 ตัว**
`Config.Bosses.AncientMossback` (ชั้น 1) — *ยืนยันด้วยตัวเอง* (`Config` บรรทัด 1154, ชื่อ "Ancient Mossback")
- RequiredLevel 15, MaxHP **4,000** (placeholder), Damage 55, EXP 1,500 (ต้องทำดาเมจ ≥ 5%), respawn 15 นาที, ArenaRadius 69, ResetAfterIdle 5 วิ
- ท่า: RootSwipe (basic ทันที) · SporeBreath (เตือน 2.0 วิ, 120 dmg + พิษ) · BloomBurst (รัศมี 20, 220 dmg) · ThornLines (HP < 60%, 5 เส้น, 260 dmg) · Overgrowth (HP < 30%, ทั้งห้อง 900 dmg, เตือน 3.8 วิ, มีวงขาวปลอดภัยรัศมี 9)
- `TelegraphHold 0.3` ทำให้ perfect dodge ได้; HP บอส **คงที่** ไม่ปรับตามจำนวนผู้เล่น
- ของตก: Gold × 20, โอกาสไอเทม × 3 (placeholder); Gold แบ่งเท่ากันให้ผู้ทำดาเมจ ≥ 5%, ไอเทมแต่ละชิ้นสุ่มให้ 1 คน; สู้บอสด้วย AUTO ไม่ได้
- ประวัติ: เดิมคือ Grovewarden/Thornlord (กวางเกราะหนาม); **เปลี่ยนเป็นด้วงยักษ์ 2026-12-11** (`Config` คอมเมนต์ "replaces the Grovewarden stag"; ID สกิลเดิมคงไว้)

### 7.3 บอสชั้น 2-7 — **Planned (ยังไม่มีในโค้ด)**
| ชั้น | สถานะจริง |
|---|---|
| 2 | ห้องอารีน่า "Sunken Maw" (bone cage) สร้างแล้ว; ไม่มีตัวบอสใน Config |
| 3 | ห้อง "Sun Temple Colosseum" สร้างแล้ว; ตัวอย่างที่ตรวจ: `Floor3Boss` ไม่มี `BossSpawn`; concept Blender เท่านั้น |
| 4 | ห้อง "Moon Summit Altar"; ไม่มีบอสใน Config |
| 5 | ห้อง throne hall; ผู้ใช้สั่งให้ออกแบบบอสใหม่เป็น "ตัวละครแฟนตาซี ไม่ใช่สัตว์"; ยังไม่ทำ |
| 6 | เลือกแล้ว "Engine Colossus" แต่ "build later" |
| 7 | บอสนางฟ้า "on hold" |

- **ผลกระทบ:** ผู้เล่นปกติไม่สามารถได้ธง `Cleared_2..6` → วาร์ปชั้น 3-7 ปลดไม่ได้ (ยกเว้น DEV)
- **ขัดแย้งเอกสาร:** `CLAUDE.md`, `MEMORY.md`, `project-grovewarden-boss-design.md`, `design-weapon-mastery.md` ยังเรียกบอส 1 ว่า Grovewarden; `GwThorn` (clip) ยังชื่อเดิมแม้บอสเปลี่ยนแล้ว
- `ServerScriptService.Modules.BossService` (854 บรรทัด) **ไม่ได้อ่านทั้งไฟล์**

**ไฟล์:** `BossService`, `Enemies` (stun gauge), `BossFXClient`, `BossSightClient`, `Shared.Gates`

---

## 8. Equipment, Item, Drop Rate และ Loot — Implemented (ตัวเลขเป็น placeholder)

### 8.1 อุปกรณ์ `[CODE]` (`Shared.Items`, `Shared.ItemSystem`)
- **8 ช่อง:** Weapon, Helmet, Armor, Gloves, Boots, Necklace, Ring1, Ring2 (Ring แสดงเป็น "Bracelet" — สร้อยข้อมือ)
- **Rarity 5 ขั้น:** Common < Uncommon < Magic < Epic < Legendary (ไม่มี "Rare"); rarity ของอุปกรณ์ที่สร้างเองมาจากจำนวน affix: 0 = Common, 1-2 = Magic, 3-4 = Epic, 5+ = Legendary (Uncommon ไม่ใช้กับอุปกรณ์)
- อุปกรณ์สร้างอัตโนมัติ: อาวุธ 7 ชนิด × 7 ชั้น (tier ทุก 5 เลเวล), เกราะ 4 ช่อง × 3 สาย STR/DEX/INT (tier ทุก 3 เลเวล); ค่า base เป็นช่วง สุ่มตอนดรอป
- ค่าป้องกันหลักตามสาย: STR = DEF, DEX = Evasion, INT = Ward
- **ชุดเกราะ 21 ชุด** (7 ชั้น × 3 สาย) เป็นรูปลักษณ์ **ไม่มีโบนัสชุด**
- **Affix 28 ตัว** (prefix 16 / suffix 12) สูงสุด 3 + 3
  - Prefix: ATK, PhysDmg, MagicDmg, ArmorPen, Accuracy, WardBreak, MoveSpeedPct, HP, DEF, Evasion, Ward, MP, STR, DEX, INT, GoldFind
  - Suffix: CritRate, CritDamage, AttackSpeed, CombatSpeed, CastSpeed, CDR, CritRes, StatusRes, HPRegen, MPRegen, ItemFind, PotionDuration
  - **GoldFind / ItemFind / PotionDuration มีใน pool แต่ไม่มีโค้ดอ่านค่าไปใช้ = ไม่มีผล**
- ต้องมีเลเวล + STR/DEX/INT ตามที่กำหนดจึงสวมได้ (`Items.ReqFail`)
- มี `gloves_test_*` 7 ชิ้นและ `Items.TestBoots` (ไอเทมทดสอบ — ต้องลบก่อน publish)
- `[DOC]` `feedback-rarity-order`: รองเท้าได้ suffix เดียว จึงสูงสุด 4 affix = Epic ไม่มี Legendary → ปัญหาค้าง

### 8.2 Drop `[CODE]` (`Config.Loot`, `Items.DropRarity`, `LootService`)
- ต่อมอนสเตอร์ 1 ตัวสุ่ม **ครั้งเดียว**:
  - Gold = (6 + 3 × เลเวลมอน) ± 30% (ดรอป 100%)
  - อุปกรณ์ **10%**
  - Craft Orb **3%** (น้ำหนัก: birth/fall 10, shift 8, Astral 2, Bloodsun 1)
  - วัสดุ 40% (1-2 หรือ 1-3 ชิ้น; ผูกกับชนิดมอน)
  - โพชันไม่ดรอป
- Rarity ตอนดรอป: Magic 80% · Common 12% · Epic 5.6% · Legendary 2.4%
- ช่องที่ดรอป (น้ำหนัก): Weapon 20 · Helmet/Armor/Gloves/Boots 15 · Necklace/Ring 10; ฐาน = tier สูงสุดที่ไม่เกินเลเวลมอน
- บอส: Gold × 20, ChanceMult × 3
- `PartyChanceMult = {1, 1.3, 1.6, 2}` อยู่ใน Config **แต่ไม่มีโค้ดใช้** (ไม่มีระบบ party)
- **ผู้ได้ของ:** ผู้ทำดาเมจสูงสุดคนเดียวได้ทั้ง Gold และไอเทม (มอนสเตอร์ปกติ) — **ขัดแย้ง** กับคอมเมนต์ใน Config/เอกสารเก่าที่ว่า "ทุกคนที่ตีได้ถุงของตัวเอง"
- **ถุงของ:** เป็นของส่วนตัว (เห็นชื่อเจ้าของ คนอื่นเก็บไม่ได้), กด V ในระยะ 6.5 studs, หายใน 60 วินาที, เก็บด้วยเพ็ทได้ (รัศมี 30); ของที่ผู้เล่นทิ้งเอง (`PlayerDropped`) คนอื่นไม่เห็น
- **ตอนขี่ม้า กด V เก็บของไม่ได้** (เพิ่งเพิ่มเมื่อ 2026-12-10/11; แจ้งเตือน "Dismount first to pick up loot.")

### 8.3 ที่ยังไม่มี `[DOC]`
- แหล่งดรอป stone/gem: "shiny monster 5% สูงสุด 3 ตัว/ชั้น" และกล่องสุ่มแร่ 5% — ยังไม่มีในโค้ด
- อัตราดรอป: ตัดสินใจ "คุยกับผู้ใช้ตอนท้ายสุด" (`design-items-plan`)

**ไฟล์:** `Shared.Items`, `Shared.ItemSystem`, `Shared.ItemTooltip`, `Modules.LootService`, `Modules.InventoryService`, `StarterPlayerScripts.LootClient`, `ItemFeedClient`

---

## 9. Inventory, Storage และ Item Management — Implemented

`[CODE]`
- **กระเป๋า:** ฐาน 40 ช่อง; ขยายด้วย Robux +40/ขั้น สูงสุด 2 ขั้น → 40/80/120 (`BagMax = 200` เป็นเพดานโค้ด; Studio ตั้ง `TestBagSize = 200`); แท็บ All / Equipment / Use / Material; stack: โพชัน 100, ของใช้/วัสดุ 20
- **Lock / Drop / Sort:** Lock (หลายชิ้นสูงสุด 60) กันลบ/ทิ้ง; ปุ่ม "Delete" **ไม่ลบจริง** แต่ทิ้งเป็นถุงส่วนตัวที่เท้า (หายใน 60 วิ — ผู้ใช้ตัดสินใจ 2026-12-10); Sort เรียงตามแท็บ → rarity → เลเวล → ชื่อ; จำกัดคำขอ 0.08 วินาที
- **Vault (NPC Bastian):** 40 ช่อง ขยายด้วย Robux สูงสุด 120; **ใช้ร่วมทุกตัวละครในบัญชี**; มี **Gold กลางของบัญชี** (ฝาก/ถอน); เก็บใน record เดียวกับตัวละคร (UpdateAsync ครั้งเดียว กันของซ้ำ)
- **Wardrobe / Skins (ปุ่ม U):** ปลดล็อกต่อตัวละครเมื่อเคยได้ไอเทมที่มีฟิลด์ `Skin`; ใส่ทั้งชุด/ทีละชิ้น/อาวุธ; สลับผ้าคลุม; **สกินไม่เปลี่ยนสถานะ** (ค่ามาจากไอเทมที่สวมจริง)
- **ใช้ไอเทม:** ยา HP/MP (คูลดาวน์ 10 วิ); **ขวด EXP** +10/20/30/40% นาน 10 นาที ดื่มซ้อนไม่ได้ (`feedback-exp-bottle-no-stack`)

**ปัญหา/ข้อจำกัด**
- **ไม่มีระบบขายไอเทมให้ NPC**; Salvage / Repair ในเมนูช่างตีเหล็กเป็น "soon"
- ไอคอนวัสดุชั้น 3-7 ส่วนใหญ่เป็นรูป "?" ชั่วคราว
- คอมเมนต์เก่าล้าสมัยใน `Shared.Items` / `ItemSystem` (เขียนว่า enhance/ใช้ขวด "ยังไม่ได้ทำ" ทั้งที่ทำแล้ว)
- **ไม่มีระบบเทรดผู้เล่น** (ตั้งใจ: "No player trading for now")

**ไฟล์:** `Modules.InventoryService` (อ่านเฉพาะช่วงที่เกี่ยวข้อง), `SkinService`, `Shared.Skins`; Client: `InventoryClient`, `StorageClient`, `SkinClient`

---

## 10. Crafting, Enhancement และระบบเศรษฐกิจ

### 10.1 Craft Orb (ช่างตีเหล็ก) — Implemented, ค่าทดสอบ `[CODE]`
- Orb 11 ชนิด: Starbirth/Dawnbirth/Moonbirth (เพิ่ม affix), Starfall/Dawnfall/Moonfall (ลบ), Starshift/Dawnshift/Moonshift (ลบ+เพิ่ม), **Astral** (สุ่มตัวเลขใหม่), **Bloodsun** (Corrupt ล็อกถาวร: ไม่เกิดอะไร 40 / เกินเพดาน ×1.1-1.3 35 / เพิ่ม affix ที่ 7 สีทอง 25)
- **ความสำเร็จทุกชนิด = 100%** (`Config.Craft.Chance` = 1) ความสุ่มอยู่ที่ affix อะไร/ค่าเท่าไร; ค่า Gold = 1 ต่อครั้ง (ทดสอบ); ต้องยืนใกล้ช่างตีเหล็ก (14 studs); craft ได้เฉพาะอุปกรณ์ที่สร้างอัตโนมัติ
- ปุ่ม "100% SUCCESS ด้วย Robux" ปิดอยู่
- `[DOC]` แผนเดิมให้ orb มีโอกาส % + Robux ซื้อ 100% — เปลี่ยนเป็น 100% ก่อน; ทิศทางรายได้ยังไม่ตัดสิน

### 10.2 Enhance (+1..+10) — Implemented, Gold ทดสอบ `[CODE]`
| เป้าหมาย | สำเร็จ | พลาดแล้วตกระดับ | หิน |
|---|---|---|---|
| +1..+4 | 100/90/80/70% | 10% | Enhance Stone |
| +5..+7 | 60/50/40% | 20% | Greater |
| +8..+10 | 30/20/10% | 30% | Superior |
- ค่า base +3%/ระดับ (+10 = +30%); สร้อย STR/DEX/INT +1/ระดับ; affix ไม่เปลี่ยน; พลาด = เสียหิน (+อาจตกระดับ) ไอเทมไม่แตก; เอฟเฟกต์ค้อนทุบทั่งเหนือหัว (รัศมี 15)
- **ไม่มีแหล่งได้หินในเกมปกติ** (`LootService` ไม่ดรอป, ร้านค้า MATERIAL ว่าง → ได้จาก DEV MENU เท่านั้น)
- ระวังชื่อ: `Config.Enhance.DropChance` = "โอกาสตกระดับ" ไม่ใช่โอกาสดรอปหิน

### 10.3 Gem + Socket — Implemented, ค่าทดสอบ `[CODE]`
- เจม 12 ชนิด × 7 tier = 84 ไอเทม (Attack: Might/Precision/Ruin/Swift/Pierce; Defence: Vitality/Bulwark/Mirage/Aegis/Resolve/Purity/Wellspring); ค่า % ตัวอย่าง Might T1 2% → T7 8% (placeholder)
- ช่อง: ไอเทมชั้น 1-3 = 1 ช่อง; ชั้น 4-7 = 2 ช่อง + 1 ช่อง Extra (Robux); ไม่มีช่องที่สร้อย/แหวน
- เจาะ: ช่อง 1 Drill Stone 100 Gold 50%; ช่อง 2 Greater Drill 300 Gold 50%; Extra = Robux 100% (ProductId 3742371144); พลาด = เสียหิน+Gold ไอเทมไม่เสีย
- ใส่เจม 50 Gold / ถอด 200 Gold (เจมไม่หาย) / รวม 3 เจม tier+กลุ่มเดียวกัน → 1 ชิ้นสุ่ม (80 Gold)
- **ไม่มีแหล่งดรอป Drill Stone/เจม** (DEV เท่านั้น)
- **ขัดแย้ง:** `project-gem-socket-plan` ว่า drill 30% / boss 10% / ใช้ Silver Stone / Robux ยังไม่ผูก → โค้ด 50% / 50% / ไม่มี Silver Stone / ผูกซื้อจริงแล้ว

### 10.4 ร้านค้าและเศรษฐกิจ Gold — Partially Implemented `[CODE]`
- **แหล่งได้ Gold:** ดรอปมอนสเตอร์, บอส × 20, เหมืองแร่ (`Config.Mining` 1 Gold/ครั้ง ทดสอบ), เพ็ท (+10/20% Gold ที่เก็บ), Vault Gold (ย้ายระหว่างตัวละคร), Robux Gold pack
- **ที่ใช้ Gold:** Craft 1, Enhance 1, Socket 100/300/50/200/80, โพชัน 1/ชิ้น, ช่างตัดชุด 1, รีเซ็ต stat/passive 0
- ร้านพ่อค้า: ขายเฉพาะแท็บ USE (โพชัน HP 4 ระดับ + MP 4 ระดับ ราคา 1 Gold) ซื้อได้สูงสุด 99 ต่อครั้ง; แท็บ EQUIPMENT/MATERIAL **ว่างเปล่า**
- **ไม่มี** ตลาดผู้เล่น, การเทรด, การขายให้ NPC, repair, salvage
- `[DOC]` ราคา/อัตรา Gold "คุยหลังทุกระบบเสร็จ" → **เศรษฐกิจจริงยังไม่ได้ออกแบบตัวเลข**

**ไฟล์:** `Shared.Crafting`, `Shared.Sockets`, `Shared.Config` (Craft ~1500, Socket ~1534, Enhance ~1557, Shop ~1484), `Modules.InventoryService`, `StarterPlayerScripts.BlacksmithClient`, `ShopClient`, `TailorClient`, `MineClient`, `Modules.MineService`

---

## 11. Map, World Design, Floor และ Zone Progression — Implemented (ฉาก)

### 11.1 โครงแผนที่ `[CODE]` (`Workspace.Map`, `Config.Zones` ตามแกน Z)
ลำดับโซน (MaxZ): Village 134.6 → F1 Verdant Glade 725.6 → F1 Boss Arena 1101.9 → F2 Mistfen Marsh 1828.1 → F2 Boss "Sunken Maw" 2199.5 → F3 Sunscar Dunes 2917.7 → F3 Boss "Sun Temple Colosseum" 3257.9 → Warp Plaza A 3400.9 → Warp Plaza B 3629.9 → **Aurelion (เมืองหลวง ไม่มีเลขชั้น)** 4136.6 → F4 Frostveil Peaks 4946.7 → F4 Boss 5288.9 → F5 Cinder Depths 6098.1 → F5 Boss 6393.2 → F6 Stormreach Ruins 7202.4 → F6 Boss "Thunder Cathedral" 7497.6 → F7 Aether Sanctum 8154.7 → F7 Boss "Sanctum of the Halo"
- มีสะพาน 18 เส้น (รวม `Bridge_WarpA_to_WarpB` = รอยต่อ place), เหมือง (Mine) แยกจาก Warp A
- ทุกชั้นพื้นฐาน y = 3 (`project-all-floors-same-level`)
- เนื้อหาที่ตรวจในฉาก: Village (อาคาร 15, ต้นไม้/ธรรมชาติ 231, NPC 4: Vault, Merchant, Blacksmith, Tailor); F1 (MonsterZones 4, Spawns 32, กำแพงหน้าผา 89); F2 (Spawns 32); F7 (Spawns 84, โครงสร้าง 49, ภูเขา 50)

### 11.2 ประตูและเงื่อนไขก้าวหน้า `[CODE]`
- ประตูเป็น Part จริงแค่ **2 ชิ้น**: `LevelGate_F1Boss` (Lv ≥ 15 **หรือ** เคลียร์บอส 1) และ `Barrier_F2` (ต้อง `Cleared_1`) — ตรรกะ `Shared.Gates`
- ชั้น 2 ขึ้นไปล็อกผ่าน **ระบบวาร์ป** ด้วยธง `Cleared_n`: F2 = Cleared_1, F3 = Cleared_2, Aurelion/F4 = Cleared_3, F5 = Cleared_4, F6 = Cleared_5, F7 = Cleared_6 (Village / F1 / Mine ไม่มีเงื่อนไข)
- ผู้เล่นที่ก้าวผ่านประตูปิด: ถูกดันกลับฝั่ง server และทำดาเมจ × 0.1 ไม่ได้อะไร
- ชั้นเลเวลบังคับด้วยเลเวลจริงเฉพาะประตูบอส 1 (Lv 15) ส่วนที่เหลือบังคับด้วยธงบอส → **ขึ้นกับบอสที่ยังไม่มี**

### 11.3 วาร์ป `[CODE]`
- ต้องไป "ค้นพบ" waystone ก่อน (รัศมี 14); กด E ที่เสา → หน้าต่าง WORLD 1 (Village, F1-F3, Mine) / WORLD 2 (Aurelion, F4-F7)
- Channel 2 วิ, cooldown 10 วิ, ห้ามใช้ใน 8 วิหลังต่อสู้, ขยับ > 2.5 studs ยกเลิก; server ตรวจ + anti-teleport
- วาร์ปข้าม "WORLD" ตอนนี้เป็นแค่วาร์ปธรรมดา (ยังไม่ใช่ teleport ข้าม place)

### 11.4 Safe zone / Rest `[CODE]`
Village และ Aurelion เป็นเมืองปลอดภัย; กองไฟแคมป์ฟื้น 5%, ในเมือง 10%

### 11.5 แผน Multi-place `[DOC]` (`MULTIPLACE_PLAN.md`)
- Place A = Village + F1-F3 + Warp A + Mine; Place B = Warp B + Town + F4-F7; สูงสุด 12 คน/เซิร์ฟเวอร์; ทุกอย่างใต้ `Map` ต้องมี attribute `PlaceGroup` (A/B/SEAM)
- `[CODE]` `Config.Places` ระบุเองว่า "Metadata only (nothing reads it yet)" → **ยังไม่ได้แยกจริง**

### 11.6 มาตรฐานที่ผู้ใช้ตั้ง (`[DOC]`, มีผลต่อการสร้างชั้นใหม่)
ฉากหนาแน่น (floor scenery standard), สะพานสิ้นสุดที่ขอบแผนที่เสมอ (bridge junction), ทุกอย่างสูงกว่าตัวละครต้องปีนไม่ได้ (anti-climb, `HeightGuardService`), ทุกชั้นต้องมีความสูงต่ำของพื้น (elevation standard), ธีมสะพานแต่ละชั้นตามธีมชั้น (ยังเป็น TODO), ห้ามพร็อพกะโหลกซ้ำๆ

**ไฟล์:** `Shared.Config` (Zones ~1575, Places ~1600, WarpPoints ~1626), `Shared.Gates`, `SafeZones`, `Modules.GateService`, `CampService`, `StarterPlayerScripts.WarpMenuClient`, `WaystoneClient`, `GateHologramClient`, `WorldFXClient`; `docs/MULTIPLACE_PLAN.md`

---

## 12. Quest และระบบ Progression

### Quest — **ยังไม่มี** `[CODE]`
- ไม่พบ QuestService / สคริปต์ Quest ใดๆ; NPC ในหมู่บ้านมี 4 ตัว (Vault, Merchant, Blacksmith, Tailor) ไม่มี quest giver
- `Hologram_Quest` ที่ป้ายประกาศ/Floor 1 เป็นของตกแต่ง ไม่มีโค้ดอ้างถึง
- `[DOC]` `game-brief-summary`: quest ถูกเลื่อนไว้ในรายการ "Deferred"

### Progression ที่มีจริง `[CODE]`
1. เลเวล/EXP (หัวข้อ 4)
2. ธงเคลียร์บอส `Cleared_n` → ปลดวาร์ป/ประตู + แต้ม Passive
3. Passive Tree (floor(Level/2) + บอสที่เคลียร์)
4. Gear: ดรอป → Craft Orb → Enhance → Gem/Socket (ติดปัญหาแหล่งหิน)
5. สกิล 11 ท่า/อาวุธ (ปลดทั้งหมดอยู่แล้วเพราะ `SkillUnlockAll = true`)
6. Wardrobe/Skins (ปลดจากการได้ไอเทม)
7. Mount/Pet (ซื้อด้วย Robux หรือ ม้าเริ่มต้น)

ไม่มี: daily/weekly, achievement, titles (มีเพียงบรรทัด Title ที่สำรองใน nameplate), battle pass, season

---

## 13. Multiplayer, Party, Server และ Player Interaction

### ที่มีจริง `[CODE]`
- ผู้เล่นหลายคนในโลกเดียวกัน: nameplate, AUTO ไม่ขโมยมอน (`LastHitBy`), ถุงลูทเป็นของส่วนตัว, ทิ้งของให้คนอื่นเก็บ (ผู้เล่นทิ้งเอง = เห็นเฉพาะตัวเอง ตามธง `PlayerDropped`), `Nearby.Fire` กรอง event ตามระยะ, วาร์ป/ประตูแยกต่อผู้เล่น, ที่นั่ง (`SeatService`)
- การแชต: ใช้ระบบเริ่มต้นของ Roblox (ไม่พบสคริปต์แชตของเกม)

### **ยังไม่มี**
- **Party:** ไม่พบ PartyService/PartyId — `[DOC]` `design-party-system` (2026-12-03): สูงสุด 4 คน, ตาราง EXP ปาร์ตี้เร็วขึ้น ~1.3-2×, ลูท 2 โหมด, โอกาสดรอป ×1.3/1.6/2, Gold แชร์เท่ากัน, ออกในโซนบอสไม่ได้ — ยังไม่สร้าง; `project-party-buff-plan`: บัฟปาร์ตี้ 1 ตัว/คลาส รัศมี 30 ("later")
- Trade, Guild, Friend system, Marketplace ผู้เล่น: ไม่พบ (ตั้งใจเลื่อน)

### จำนวนผู้เล่นต่อเซิร์ฟเวอร์ — **ขัดแย้ง 3 ค่า**
| ที่มา | ค่า |
|---|---|
| `design-decisions`, `game-brief-summary`, `MULTIPLACE_PLAN`, `Config.Places.MaxPlayers` | 10-12 (12) |
| `project-server-load-and-floor-chain` (ผู้ใช้ตัดสิน 2026-12-06) | 20 |
| Creator Hub (ตามเอกสาร) | 60 |
`Config.Places.MaxPlayers` เป็น metadata ไม่มีโค้ดบังคับ → **ยังไม่นิ่ง**

**ไฟล์:** `Modules.Nearby`, `SeatService`, `LootService`, `StarterPlayerScripts.NameplateClient`; docs: `design-party-system.md`, `project-world-scale-streaming-players.md`, `project-server-load-and-floor-chain.md`

---

## 14. PvP และระบบการแข่งขัน — **ยังไม่มี**

- `[CODE]` ไม่มีโหมด/Config PvP; มีเพียงโครงรองรับ: `Shared.HitReaction` ("player characters in PvP later"), `Modules.Stealth` ("PvP-ready"), สูตร `Items.HitChance / CritChanceVs` (เตรียมไว้), stat Evasion/Accuracy/Ward break ที่ยังไม่มีผลกับมอนสเตอร์
- `[DOC]` `feedback-design-for-pvp`: ระบบต่อสู้ (stealth/ดาเมจ/ล็อกเป้า/status) ต้องออกแบบรองรับ PvP; PvP ใช้ stat เดียวกับ PvE; `feedback-robux-sales-rules`: ต้องเตือนถ้า Robux สร้างช่องว่างพลังโดยเฉพาะใน PvP
- ไม่มี ranking, arena, PvP zone, ladder (ไม่มีทั้งในโค้ดและแผนละเอียด)

---

## 15. Pet System — Implemented (เฉพาะแบบบัฟจากร้าน Robux) / Mount — Partially

### Pet `[CODE]`
- `Config.RobuxShop` มี 3 ตัว: **Peach Poling** (99 R$ ช่วงโปร / 249 เต็มราคา; EXP +10% Gold +10%), **Aether Cat** (369; +20/+20), **Baby Dragon** (369; +20/+20; บินตลอด); ทุกตัว 3 สี
- บัฟทำงานเมื่อ "สวมอยู่" (`WornPet`): EXP (`PlayerService`), Gold ที่เก็บ (`LootService`); **เก็บลูทให้เจ้าของ** ในรัศมี 30 studs
- เมนู Pets (ปุ่ม J), ตามเจ้าของด้วย `PetFollowClient`, คลิป `ReplicatedStorage.PetClips.*`
- **ไม่มี:** pet ต่อสู้, เลเวล/ฟีด, pet จากมอนสเตอร์/ไข่/ฟักไข่
- ปัญหาเอกสาร: คอมเมนต์ใน Config บอก "not built yet" แต่ใช้งานจริงแล้ว; บางรายงานระบุว่าหน้าต่าง Pets เป็น placeholder ขณะที่ระบบซื้อ/สวม/บัฟทำงาน — **ไม่ได้ตรวจ UI โดยตรง**

### Mount `[CODE]`
- มี **Horse ตัวเดียว** (Starter Horse, SpeedMult 1.5 "test value"); ปุ่ม R (PlayerSettings) / เมนู Mounts ปุ่ม H; ตกม้าเมื่อต่อสู้/ลงน้ำ/ตาย; ห้ามกระโดดขณะขี่; **เก็บของด้วย V ไม่ได้ตอนขี่**
- ขี่ได้ทุกที่ (`Config.Mount.CanRideAt` คืน true เสมอ) — CLAUDE.md บอก "ทุกที่ยกเว้นเมือง" → **ขัดแย้ง/ไม่ยืนยัน** (อาจมีเงื่อนไขเมืองที่อื่น)
- `[DOC]` `project-mount-system-plan`: ทุกมอน/บอสขี่ได้, ไข่ 1% จากมอน, เวลาฟักตามเลขชั้น, speed เพิ่มเล็กน้อยต่อชั้น → **ยังไม่มีโค้ด**
- **บั๊กที่เพิ่งแก้ (2026-12-10/11):** กด V ตอนขี่ทำให้ความเร็วทบซ้ำ (RunClient คูณซ้ำจากค่าที่ LootClient จำไว้) แก้โดยคืนความเร็วฐาน + บล็อก V ตอนขี่

**ไฟล์:** `Modules.MountService`, `StarterPlayerScripts.MountClient`, `PetFollowClient`, `RobuxShopClient`, `RunClient`, `Shared.HorseClips`

---

## 16. UI/UX และระบบ Interface — Implemented (PC เท่านั้น)

### หน้าต่าง/HUD ที่มีจริง `[CODE]`
| UI | สคริปต์ | ปุ่ม |
|---|---|---|
| HUD การ์ด Ring Gauge (EXP วงแหวน 90 ส่วน, HP/MP), กรอบเป้า, แถบบอส, ชื่อโซน, damage numbers, แจ้งเตือนกลางจอ | `HUDClient` | — |
| เลือก/สร้างตัวละคร | `CharacterMenuClient` | ปุ่ม Characters |
| กระเป๋า + สถานะ + STR/DEX/INT | `InventoryClient` | I |
| Vault | `StorageClient` | คลิก NPC |
| ร้านค้า / ช่างตัดชุด / ช่างตีเหล็ก | `ShopClient`, `TailorClient`, `BlacksmithClient` | คลิกป้าย NPC → เดินไป → เปิด |
| เมนูสกิล | `SkillMenuClient` | K |
| ตู้เสื้อผ้า/สกิน | `SkinClient` | U |
| Passive Tree | `PassiveClient` | P |
| วาร์ป (WORLD 1/2) | `WarpMenuClient` | E ที่เสา |
| ตั้งค่า (SFX/Music/Screen Shake/ปุ่ม) | `MenuClient` | O |
| Minimap/Compass | `MinimapClient` | — |
| AUTO hunt | `AutoHuntClient` | G |
| บัฟบาร์ / ไอคอน status / ช่องยา | `BuffBarClient`, `StatusIconClient`, `PotionSlotsClient` | Z/X |
| ร้าน Robux + ไอคอนบูสต์ EXP | `RobuxShopClient`, `ShopBoostBuffClient` | แถบบน |
| Mount / Pet | `MountClient`, Pets | H / J |
| Loading screen (3 ชั้น + SKIP) | `ReplicatedFirst.LoadingScreen` | — |
| หน้าจอตาย | `DeathScreenClient` | F |
- แถบไอคอนบน (`Shared.TopBar`): Logout, Settings, Bag, Skins, Passive, Mounts, Shop, Pets

### ปุ่มควบคุม (`Shared.PlayerSettings.Actions` — แก้เองได้ทั้งหมด) `[CODE]`
WASD เดิน/Space กระโดด · Left Shift กลิ้ง · R ขี่ · 1/2/3/4/5 สกิล, Q สกิลช่อง 6 · Z/X ยา · CapsLock ล็อกเป้า · Left Ctrl สลับเป้า · C ยกเลิก · Left Alt ปล่อยเมาส์ · E interact · V เก็บของ · L ล็อกไอเทม · G AUTO · K/I/U/P/H/J/O เมนู — **คลิกขวา = เดินแบบ MOBA, คลิกซ้าย = ล็อก/โจมตี**
- กฎ UI สำคัญ (`[DOC]`): คลิก UI ไม่ทะลุไปโลก (`Shared.UiHit`), เมนูไม่ซ้อนกัน (`WindowGroup`), ตัวหนังสือมาตรฐาน 14/16/18/22 (`UiTextClient`), กด F ยืนยัน popup, ช่องว่างข้อความ ≥ 6 px, หน้าต่างสูงเท่ากัน
- **แจ้งเตือนกลางจอ** (ปรับล่าสุด 2026-12-11): อยู่ที่ 40% จากบนจอ ตัวอักษร 30 (ข้อความเก็บของใช้ระบบเดียวกัน)

### ปัญหา
- **มือถือ: Planned** — เลื่อนไว้ทำสุดท้าย (`queue-mobile-ui-later`); มีเฉพาะหน้าต่างช่างตีเหล็กที่มีโหมดย่อ; ControlsClient ระบุว่า touch/gamepad ใช้ตัวควบคุมเดิมของ Roblox
- ชื่อปุ่มในเอกสารบางไฟล์ไม่ตรง: `studio_script_index` เขียน bag = B (จริง = I), header ของ `PotionSlotsClient` เขียนยา MP = C (จริง = X)
- ข้อความจากเมนูเลือกตัวละครใช้ป้ายของมันเอง (ยังอยู่ต่ำ)
- UI Kit: ร่าง HP card จาก Blender ถูกปฏิเสธ → ใช้ Ring Gauge 2D แทน (`UI_KIT_PROCESS.md`)

---

## 17. VFX, Animation, Sound และ Game Feel — Implemented

### Animation `[CODE]`
- ท่าทางทั้งหมดเป็น keyframe ในโค้ด (`Shared.*Moves`, `*SkillMoves`) ผลิตจาก Blender (ไม่ใช้ AI clip); basic attack combo 3 ท่า/อาวุธ; มอนสเตอร์ใช้ baked clips + `MonsterVisualClient`; ม้า/NPC idle มี
- กระบวนการ: `SKILL_REWORK_PLAYBOOK.md` (ดูตัวอย่างใน Blender ก่อน → ผู้ใช้อนุมัติ → พอร์ต → ทดสอบคีย์จริง)

### VFX `[CODE]`
- `SkillFXClient` (~8,100 บรรทัด ชนเพดาน local 200 ตัว → โค้ดใหม่ต้องห่อด้วย `;(function() ... end)()`) + ไฟล์ต่อชุดอาวุธ (…SkillClient / …ReworkClient / ธีมพิเศษ SwsJudge, SpearDragon, GreatswordBlood)
- `FxOnTopClient` กันเอฟเฟกต์จมในตัวเป้า; buff มี emblem หันหน้าจอ + ไอคอนบน buff bar; `LineLight` เส้นเรืองแสงตามรูปของเอฟเฟกต์
- Damage numbers: Normal / Critical (32 สีส้ม-ทอง "!") / PlayerHurt / PlayerCrit / Heal / Mana / Miss / Blocked / Shield / Link (ตัวเลขข้อความล้วน, มี TOTAL ลอยเหนือมอน)

### Game feel `[CODE]`
Screen shake (ปรับ 0-1 ใน Settings), HurtFeedback (ขอบแดง+กล้องสั่น+กะพริบ), HitReaction (ตัวฝึกซ้อม/NPC กระเด็น; มอนสเตอร์แค่ stun), เครื่องหมาย "!" เมื่อมอนสเตอร์ล็อกเป้า, Perfect Dodge ทอง+เสียง, ย่ออัตโนมัติเมื่อมีวัตถุบังกล้อง (Occluder / WalkThroughFade)

### Sound `[CODE]`
- `Config.Sounds` 298 รายการ (สกิล ~251, ฐาน 30); เสียงสกิลไฟล์เดียวต่อท่า ปรับความเร็วตาม Combat/Cast Speed (`SoundClient.playSkillSound`)
- นโยบาย: foley/noise ล้วน ห้ามเสียงคล้ายเครื่องดนตรี; **ผู้ใช้ฟังและเลือกทีละเสียง** (`docs/audio/SOUND_WORKFLOW.md`)
- **รอผู้ใช้ตัดสิน:** เสียงอาวุธ v2 ทั้ง 7 (ลงเกม v1009), เสียงมอนสเตอร์ F6 (27 เสียง, สถานะ "Reviewing" ตอนอัพโหลด)

### Music / Ambience `[CODE]`
- `Config.Music` 16 key (Village, Field/FieldNorth, Floor1-7, Arena2-6, Aurelion) สลับตามพิกัด Z + cross-fade; Music ค่าเริ่ม 30%; เพลง Arena2-6 ใช้ asset id เดียวกับ Field (ชั่วคราว)
- วัฏจักรกลางวัน-กลางคืน 20 นาที (เริ่ม 9 โมง) + อากาศ/บรรยากาศ: หิมะ, พายุ, ฝน, ผีเสื้อ, ทะเลทราย, ลูกโป่ง Aurelion ฯลฯ

---

## 18. Monetization — Implemented (Developer Product เท่านั้น)

`[CODE]` ไม่พบ Game Pass (`UserOwnsGamePassAsync` ไม่มี); ทุกอย่างผ่าน `ProcessReceipt` (`DataService`) ที่บันทึก PurchaseId กันซื้อซ้ำก่อนตอบ Roblox; ซื้อผูกกับ **บัญชี** (ยกเว้น Gold pack เข้าตัวละครที่เล่นอยู่; ถ้าไม่มีเก็บเป็น `GoldCredit`)

| หมวด | สินค้า | ราคา (R$) |
|---|---|---|
| ขยายกระเป๋า | +40 ช่อง × 2 ขั้น (40→120) | 129 / 249 |
| ขยาย Vault | +40 ช่อง × 2 ขั้น | 129 / 249 |
| EXP boost | +100% 30 นาที / +200% 30 นาที (ซื้อซ้ำ = ต่อเวลา, +200% ก่อน) | 49 / 99 |
| Gold pack | 1,000 / 10,000 / 100,000 / 1,000,000 | 99 / 499 / 2,499 / 9,999 |
| เพ็ท | Peach Poling / Aether Cat / Baby Dragon | 99 (โปร)–249 / 369 / 369 |
| ช่องตัวละคร | ช่อง 2 / ช่อง 3 | 169 / 249 |
| ช่อง Extra socket | 1 ช่องต่อชิ้น (ProductId 3742371144) | ตาม Roblox |
- ปุ่ม 100% craft ด้วย Robux: **ปิด**
- ราคาจริง = ราคาของ Product บน Roblox; ค่าใน Config เป็นค่าสำรอง

**นโยบายผู้ใช้ `[DOC]`:** อนุญาต "light pay-to-win" (2026-12-09) แต่ต้องเตือนถ้าช่องว่างพลังกว้าง โดยเฉพาะ PvP; Auto Sell เป็น Robux only (ยังไม่มีระบบ sell)

**ยังไม่ทำ (ความเสี่ยง):** `PolicyService` / `ArePaidRandomItemsRestricted` ไม่มีในสคริปต์ใดเลย → ยังไม่ gate ตามประเทศ (`ROBUX_POLICY_TABLE.md`: ผู้ใช้ "ตัดสินทีหลัง", เอกสารแนะนำซ่อน Gold pack ในประเทศที่จำกัด); เอกสารนั้นยังเขียนว่า enhance/gem socket "ยังไม่สร้าง" (ล้าสมัยแล้ว); ต้องมีตารางอัตราก่อนขายของที่ผลเป็นสุ่ม

**ไฟล์:** `Shared.Config` (`RobuxShop` ~1364, `Account` ~1694), `Modules.DataService` (ProcessReceipt), `StarterPlayerScripts.RobuxShopClient`, `ShopBoostBuffClient`

---

## 19. Admin, Data Persistence และ Anti-Exploit

### 19.1 Admin / DEV tools — Implemented (ปิดบน live)
- `Modules.DevAuth`: `ALLOW_LIVE = false` และปิดเมื่อ `not IsStudio()` → เมนู DEV ใช้ได้เฉพาะใน Studio; ค่าสวิตช์จำใน DataStore `DevMenuPrefs_v1`
- ท้าย `Config` บังคับค่า release เมื่อไม่ใช่ Studio: `ShowHitboxes=false`, `NoSkillCooldowns=false`, `ShowPosition=false`, `AntiTeleport=true`, `Skins.UnlockAllForTesting=false`
- DEV ที่ยังอยู่ในโค้ด: `DevMenuClient`, `DevPosClient`, `DevGateWallsClient`, `DevHitboxViewClient`, `ServerScriptService.DevCooldownService`, DevGive ใน `LootService`, DevSkins, DevAllSkills (slot 6-12), DevGatePass, `TestHooks.GiveItems`, `ServerStorage.SkillMenuClient_OLD`; (`Workspace.DevArena` ถูกลบบน live ตามเอกสาร)
- ค่าปัจจุบันใน Studio: `NoSkillCooldowns = true`, `AntiTeleport = false`, `ShowPosition = true`
- **ไม่ถูกบังคับปิดบน live:** `Config.SkillUnlockAll = true` (ไม่อยู่ในบล็อก IsStudio) — ต้องตัดสินใจ

### 19.2 Data persistence — Implemented
- `[CODE]` DataService ใช้ DataStore (บัญชี + ชื่อตัวละคร); `FreeSlots 1 / MaxSlots 3`; autosave 90 วิ; `migrateLegacy` แปลงเซฟเก่า (Axe/Sword → Greatsword, ล้าง element stat); Vault + Gold กลางเซฟ record เดียวกับตัวละคร
- `[DOC]` (`project-save-system-spear-wipe-fix`, ตรวจที่ v671): saveSoon 4 วินาทีหลังเปลี่ยนกระเป๋า/ทอง/อุปกรณ์ (ล้มเหลวลองใหม่ 10 วิ), autosave live ~45 วิ, เซฟตอน PlayerRemoving, BindToClose รอเซฟค้าง, session lock, โหลดล้มเหลวจะ kick; เสี่ยงสูญสูงสุด ~4 วินาทีถ้าเซิร์ฟเวอร์ crash
- การตรวจ `BindToClose`/`UpdateAsync` ซ้ำด้วย grep ภายหลังไม่พบ (อ่านไฟล์ DataService ทั้งไฟล์ไม่ได้) → รายละเอียดส่วนนี้ถือเป็น `[DOC]`
- **ขัดแย้ง:** แท็บ "Before Publish" ใน `tools/sheets/tables.json` และ `progress.md` ส่วน PENDING เขียนว่า "ไม่มี DataStore" → **ล้าสมัย** (มี DataService จริงแล้ว)
- เซฟต่อบัญชี/ตัวละครไม่เก็บตำแหน่งแผนที่ (เตรียมแยก place)

### 19.3 Anti-exploit — Partially Implemented
- `[CODE]` ดาเมจ/การโจมตี/การตัดสินผลอยู่ฝั่ง server (`CombatService`, `SkillService`, `Enemies`); anti-teleport (`GateService.NoteTeleport`, warp cooldown 10 วิ server-side); push-back ที่ประตูตรวจ server; `HeightGuardService` กันปีนของสูง; ซื้อ Robux กันซื้อซ้ำด้วย PurchaseId; คำขอ inventory จำกัดความถี่
- **Unknown:** การตรวจ validate ของทุก RemoteEvent/RemoteFunction (ไม่ได้อ่าน handler ครบ)
- `[DOC]` ความเสี่ยง: AntiTeleport ยังไม่เคยทดสอบหลังเพิ่มสกิลใหม่ (อาจ rubber-band); เพดาน Move speed ±50% ยัง "ไม่มี" ในรายการ Before Publish (แต่ `Config.Caps.MoveSpeed = 0.5` และ `RunClient` ใช้เพดานนี้กับส่วนของ gear — ไม่ได้ตรวจเทียบ)

---

## 20. Roadmap และสิ่งที่ยังขาดก่อนเปิดให้ผู้เล่นทดสอบ

### 20.1 เนื้อหา/ระบบหลักที่ขาด (เรียงตามผลกระทบ)
1. **บอสชั้น 2-7** (6 ตัว) — ไม่มีแล้ว loop หยุดที่ชั้น 2; ต้องออกแบบ (บอส 5 ต้องเป็นตัวละครแฟนตาซี), สร้าง, ผูก Config และธง `Cleared_n`
2. **แหล่งหิน/เจม** (Enhance Stone, Drill Stone, Gem) และดรอปวัสดุที่ใช้งานจริง — ตอนนี้ได้จาก DEV เท่านั้น
3. **เศรษฐกิจ**: ตั้งราคา Gold sink จริง, ร้านขายอุปกรณ์/วัสดุ, ระบบรับซื้อ (Auto Sell/Salvage/Repair), อัตราดรอปจริง
4. **การปรับสมดุล**: HP/ดาเมจมอนสเตอร์/บอส/สกิล/EXP/ดรอปเป็น placeholder ทั้งหมด; ปัจจุบัน `NoSkillCooldowns` ยังเปิดใน Studio; HP/MP ทดสอบ 9999 ตามที่ CLAUDE.md ระบุ (ไม่ได้ตรวจค่าปัจจุบัน — **Unknown**)
5. **Party** (แผนครบ ยังไม่สร้าง), **Quest**, **PvP**, **Pet ที่สู้/ไข่**, **Mount ไข่/มอนสเตอร์**, Weapon Mastery (kill-count)
6. **มือถือ** (เลื่อนไว้ท้ายสุด)
7. **แยก Place A/B** + หน้าโหลดข้ามโลก (ตอนนี้เป็นแค่วาร์ปในที่เดียว); ตัดสิน **จำนวนผู้เล่น** (12/20/60)

### 20.2 ก่อน Publish (รวมจาก CLAUDE.md + Before Publish + เอกสาร)
- ลบ/ยืนยันปิดโค้ด DEV ทั้งหมด (รายการหัวข้อ 19.1) และไอเทมทดสอบ (`gloves_test_*`, `Items.TestBoots`, `TestBagSize`)
- ตัดสิน `SkillUnlockAll`, Parry vs สกิลบอส, เพดาน Move speed
- คืนค่า HP/MP ผู้เล่นจริง (BaseHP 100 + 20/เลเวล ฯลฯ) และตั้งราคา reset stat/passive ที่ไม่ใช่ 0
- ใส่ PolicyService gate (ประเทศที่จำกัดของสุ่ม) ตาม `ROBUX_POLICY_TABLE.md`
- **ต้องกด File → Publish ใน Studio เอง** — `save_place` ผ่าน MCP เป็นเพียงเวอร์ชัน ไม่อัปเดตเกมจริง (`project-live-vs-studio-split`)
- เซิร์ฟเวอร์ live ใช้ชุดเริ่มต้น (อาวุธ Lv1 ทั้ง 7 + ยา 20/20) — ตรวจแล้วตรงกับ `Items.StarterBag`

### 20.3 รายการที่ผู้ใช้ยังไม่ได้ทดสอบ (ตาม `progress.md` ล่าสุด)
มอนสเตอร์ F1-F6 rework, ninja dagger, เสียงอาวุธ v2, ร้าน Robux/EXP boost/Gold pack/ขวด EXP, ระบบ Enhance + Gem/Socket, Aurelion + Aether Spire (v1188), เสียงมอนสเตอร์ F6

### 20.4 Roadmap ที่ระบุไว้ในเอกสาร `[DOC]`
Floor 3 monster rework (concept ใน Blender, ผู้ใช้ต้องการ status-on-hit แทนธาตุ), F4/F5/F7 monster rework (F5 อยู่ในเกมแล้ว; F4 รอ feedback), ธีมสะพานใหม่ตามชั้น, กำหนดบอสชั้น 5-7 ใหม่, affix crafting แบบมี % สำเร็จ (ยังเป็นแผนทางเลือก), shiny monster / กล่องสุ่มแร่, ไอคอนแถบสกิล + ไอคอนสกิลป้องกัน, ground FX ให้ตามภูมิประเทศ (`queue-ground-fx-follow-terrain`), aura VFX ของยา/สถานะ (`queue-status-aura-vfx`), บัฟปาร์ตี้, mobile UI

---

## 21. ข้อขัดแย้งที่พบ (สรุปรวม)

| # | เรื่อง | ฝั่ง A | ฝั่ง B | ควรเชื่อ |
|---|---|---|---|---|
| 1 | บอสชั้น 1 | Docs/MEMORY/CLAUDE.md: Grovewarden (กวางหนาม) | โค้ด: **Ancient Mossback** (ด้วง) แทนเมื่อ 2026-12-11 | โค้ด; เอกสารต้องอัปเดต |
| 2 | จำนวนผู้เล่น/เซิร์ฟเวอร์ | 12 (design, Config, MULTIPLACE) | 20 (ตัดสิน 12-06) / 60 (Creator Hub) | **ยังไม่ตัดสิน** |
| 3 | แต้ม STR/DEX/INT ต่อเลเวล | design-decisions: 3 | โค้ด: 2 | โค้ด |
| 4 | EXP มอนสเตอร์ | design: ตีครั้งเดียวได้ 100% | โค้ด: แบ่งตามดาเมจ, ×0.5 ถ้าเลเวลเกินโซน | โค้ด |
| 5 | เกณฑ์ EXP บอส | design-decisions: ≥ 10% | โค้ด: ≥ 5% | โค้ด |
| 6 | ใครได้ลูท | คอมเมนต์ Config/เอกสารเก่า: ทุกคนที่ตีได้ถุงของตัวเอง | โค้ด: ผู้ทำดาเมจสูงสุดคนเดียว (บอสแบ่งตามดาเมจ ≥ 5%) | โค้ด |
| 7 | ราคาช่องตัวละคร | `project-character-slot-robux`: 129 เท่ากัน | โค้ด: 169 / 249 | โค้ด |
| 8 | ปุ่ม Dash / Ride | Config.Dash.Key=Q, Mount.Key=C, doc "Left Ctrl" | PlayerSettings: Left Shift / R | PlayerSettings |
| 9 | ปุ่มกระเป๋า / ยา MP | index: B; PotionSlots header: C | PlayerSettings: I; X | PlayerSettings |
| 10 | โครงสกิล | `design-class-skill-structure`: 3+3+2; อื่น: 5 ช่อง | โค้ด: 6 Damage/3 Buff/2 Defense, ใส่ 3/2/1 (6 ช่อง) | โค้ด |
| 11 | Weapon Mastery | doc เก่าเขียนเหมือนปลดสกิลตาม mastery | โค้ด: ไม่มี kill-count; `SkillUnlockAll=true` | โค้ด (= Planned) |
| 12 | `SkillsRetired = true` | ชื่อ flag ชวนเข้าใจว่าสกิลเก่าปิดหมด | โค้ด: override ด้วย `SkillsLive` ทั้ง 7 | โค้ด |
| 13 | DataStore | tables.json "Before Publish"/progress PENDING: ไม่มี | โค้ด: มี DataService | โค้ด (เอกสารล้าสมัย) |
| 14 | Debug flags ก่อน publish | CLAUDE.md: ปิดมือ | โค้ด: บังคับอัตโนมัติเมื่อไม่ใช่ Studio | โค้ด (ซ้ำซ้อน ไม่ผิด) |
| 15 | Pet bonus | คอมเมนต์ Config: "not built yet" | โค้ด: ทำงานแล้ว | โค้ด |
| 16 | Gem socket | `project-gem-socket-plan`: 30%/10%/Silver Stone/Robux ยังไม่ผูก | โค้ด: 50%/50%/ไม่มี Silver/ผูกจริง | โค้ด |
| 17 | Rarity | `design-items-plan`: Normal/Magic/Rare | โค้ด: Common/Uncommon/Magic/Epic/Legendary | โค้ด |
| 18 | Mount ในเมือง | CLAUDE.md: ขี่ได้ทุกที่ยกเว้นเมือง | `CanRideAt` คืน true เสมอ | **Unknown** |
| 19 | Greatsword ธีม | CLAUDE.md: "Blood Rage" | ชื่อสกิลธีมไฟ | ธีมใหม่ (ชื่อยังไม่เปลี่ยน) |
| 20 | Passive tree สาย | ต้นไม้มี Crossbow/Summoner | อาวุธจริง 7 ชนิดไม่มี Crossbow | โครงต้นไม้ไม่ตรงอาวุธ |
| 21 | Weapon stat line ของ Spear | doc: DEX (unconfirmed) | — | Unknown |
| 22 | กล้อง | brief: top-down/isometric | โค้ด: ข้ามไหล่ล็อกเมาส์กลางจอ | โค้ด |
| 23 | เวอร์ชัน place | CLAUDE.md "LATEST": v1176 | progress.md: ถึง v1191+; ปัจจุบัน ≥ v1199 | progress/Studio |
| 24 | Studio script index | 178 scripts, Config 1907 บรรทัด | ปัจจุบันมากกว่า (Config ~2,500 บรรทัด, StarterPlayerScripts 92 ตัว) | โค้ด; index เก่า |

---

## 22. ตารางอ้างอิงไฟล์หลัก (Studio)

| กลุ่ม | ที่ตั้ง |
|---|---|
| ค่าทั้งหมด | `ReplicatedStorage.Shared.Config` (Debug ~51, Dash ~136, Bosses ~1154, Loot ~1270, RobuxShop ~1364, Shop ~1484, Craft ~1500, Socket ~1534, Enhance ~1557, Zones ~1575, Places ~1600, WarpPoints ~1626, Account ~1694, ท้ายไฟล์ = สวิตช์ live ~2257) |
| ไอเทม | `Shared.Items`, `ItemSystem`, `Crafting`, `Sockets`, `ItemTooltip`, `Skins` |
| ต่อสู้ | `Modules.CombatService`, `SkillService`, `Enemies`, `PlayerService`, `LoadoutService`, `<Weapon>Skills` |
| มอนสเตอร์/บอส | `Modules.MonsterService`, `BossService`, `LootService`, `DeepWater`, `Nearby` |
| โลก/ประตู | `Modules.GateService`, `CampService`, `MountService`, `MineService`; `Shared.Gates`, `SafeZones`; `HeightGuardService` |
| ข้อมูล/ผู้ดูแล | `Modules.DataService`, `InventoryService`, `PassiveService`, `SkinService`, `DevAuth`, `DevCooldownService` |
| UI | `StarterPlayerScripts.*Client` (HUD, Inventory, Storage, Shop, Blacksmith, Tailor, Skin, Passive, SkillMenu, WarpMenu, Menu, AutoHunt ...) |
| VFX/เสียง | `SkillFXClient`, `*SkillClient`, `*ReworkClient`, `SoundClient`, `MonsterVisualClient`, `FxOnTopClient` |
| เอกสาร | `docs/SKILL_REFERENCE.md`, `SKILL_REWORK_PLAYBOOK.md`, `SKILL_REWORK_CHECKLIST.md`, `MULTIPLACE_PLAN.md`, `ROBUX_POLICY_TABLE.md`, `ASSET_ART_DIRECTION.md`, `UI_KIT_PROCESS.md`, `audio/SOUND_WORKFLOW.md`, `claude-memory/progress.md` (ล่าสุดอยู่ส่วนบนของไฟล์), `claude-memory/design-*.md`, `claude-memory/project-*.md` |
