# คู่มือกระบวนการรีเวิร์กสกิล (Skill Rework Playbook)

เขียน 2026-12-08 หลังรีเวิร์กครบ 7 อาวุธ ผู้ใช้บอกว่า **"process skills ตอนนี้ดูดีขึ้นมากๆๆ"** และสั่งให้จดทุกอย่าง
เพื่อทำต่อบนเครื่องอื่น ใช้คู่กับ:
- `docs/SKILL_REWORK_CHECKLIST.md` = รายการติ๊กก่อนบอกว่าเสร็จ + ตารางสถานะรายอาวุธ
- `.claude/skills/anim-vfx-standard/` = กฎกลางเรื่องจังหวะ ขนาด เสียง

ตัวอย่างล่าสุดและครบที่สุด: **มีดคู่** (`dagger_rework_all.py` → `DaggerReworkClient.lua`) และ **คทา** (`staff_rework_all.py` → `StaffReworkClient.lua`)

---

## A. หลักคิดที่ทำให้ผลออกมาดี (บทเรียนจากคำติของผู้ใช้)
1. **ลอกวิธี ห้ามลอกหน้าตา** แต่ละอาวุธมีรูปทรง สี และ "ตัวแสดง" ของตัวเอง
2. **หนึ่งท่า = เรื่องราว**: เตรียม → ตีหลายจังหวะ (≥3) → ท่าปิดที่ใหญ่ชัด → ของค้าง/สลาย
3. **ตัวแสดงของอาวุธที่ไม่ใช่สายอัญเชิญคืออาวุธเอง** (ขยาย/แยกร่าง/ลอย) ห้ามดูเป็น summoner
4. **สิ่งที่ค้างบนสนามผูกกับสถานะจริง** (สตั๊น/DoT/โล่/บัฟ) หมดสถานะ = หาย เป้าตาย = หาย
5. **รูปทรง mesh ก่อน particle** แผ่นแบนๆ แปะๆ ถูกปฏิเสธ ("เหมือนแผ่นกระดาษมาแปะ"), ไฟสต็อกของ Roblox ก็ถูกปฏิเสธ
6. **อยากได้แสงเพิ่ม = เส้นแสงวิ่งตามเส้นของรูปทรงเอง** (`Shared.LineLight`) ห้ามแฟลช/ลูกแสง/เสาแสง
7. **Neon ในเกมต้องเข้มกว่าใน Blender มาก** ไม่งั้นฟุ้งจนรูปทรงหาย
8. **บัฟ**: ตราเหนือหัวขนานจอเสมอ และห้ามมีอะไรพุ่งออกจากตัว
9. **ตีธรรมดาต้องรีเวิร์กด้วย** เบากว่าสกิลชัดเจน ใหญ่ขึ้นเฉพาะจังหวะที่ 3
10. **ดาเมจรวม / MP / คูลดาวน์ไม่เปลี่ยน** แค่แบ่งดาเมจตามจังหวะ (`HitTimes` + `HitShares`)
11. ถ้าท่ายาวขึ้นต้อง**บอกผู้ใช้เป็นตัวเลข** (เดิม → ใหม่) และเสนอว่าบีบได้
12. **เสียงทำท้ายสุด** ทำของอาวุธนั้นครบทีเดียว ผู้ใช้ฟังและเลือกเอง
13. ท่าจับสองมือบนตัวละคร R15 แขนสั้นหนา มือจะทะลุตัว: **วัดการทะลุทุกเฟรมก่อนบอกว่าแก้แล้ว** (ดู `gs_basic_preview.py`)

---

## B. ขั้นตอน (ทำทีละอาวุธ)

### ขั้น 1: ถามก่อน (AskUserQuestion เป็นภาษาไทย)
- สี/ธีม ของอาวุธ
- "ตัวแสดง" 2–4 แบบ (ผู้ใช้เลือกผสมได้)
- ตัวอย่างคำตอบจริง: คทา = "ชอบ B กับ C" (วงเวทซ้อน + ปริซึม) · มีดคู่ = "ดำ + เขียวพิษ", "A รอยฟันค้างในอากาศ, C ฝูงมีดบิน"

### ขั้น 2: พรีวิวใน Blender ครบทุกท่าในครั้งเดียว
ไฟล์เดียว `Assets/Blender/scripts/<weapon>_rework_all.py`
- 11 สกิล + ตีธรรมดา 3 จังหวะ บนตัวละคร R15 จริง (ด้ามอยู่กลางฝ่ามือ) + หุ่นเป้า
- แผง N-panel: **ปุ่มเล่นทีละท่า** + เล่นทั้งหมด + สโลว์ 1/3 + มุมข้าง/มุมเกม (ห้ามเล่นแบบ rendered สด)
- จำลองการพุ่ง/วาร์ป/หมุน/กระโดดในพรีวิว (ฟังก์ชัน `body()`)
- โครงข้อมูล: `BASIC = {B1: (strike, keys)}`, `SKILLS[sid] = (moveName, keys, beats, finisher, previewBlock)`
- ท่าโจมตีมี beats ≥3 + finisher · StrikeAt ของตีธรรมดาคงเดิม

### ขั้น 3: ตรวจเองก่อนส่งผู้ใช้
- เรนเดอร์แผ่นภาพหลายเวลา (workbench `render.opengl`) แล้วเปิดดูเอง (ผู้ใช้มองไม่เห็นรูปที่ Claude เปิด)
- คำเตือน IK ต้องเป็น 0
- แก้สิ่งที่อ่านไม่ออกก่อน (ตัวอย่างจริง: ควันดูเป็นก้อนหิน → วัสดุโปร่ง + ก้อนเล็กลง)

### ขั้น 4: รายงานเป็นภาษาไทย + รออนุมัติ
ตารางทุกท่า: เห็นอะไร กี่จังหวะ เวลาเปลี่ยนจากเท่าไรเป็นเท่าไร · **ห้ามเอาเข้าเกมก่อนผู้ใช้ OK**

### ขั้น 5: พอร์ตเข้าเกม (หลังอนุมัติ)
ตามลำดับนี้:

1. **สำรอง** `ServerStorage.Backup_Before<Weapon>Rework_<date>` (client เก่า, SkillFXClient, โมดูลท่า, WeaponMoves, Config, โมดูลสกิลฝั่ง server, SkillService) และ**ลบ CollectionService tags ออกจากของสำรอง**
2. **ท่า** `<weapon>_rw_export.py` → `Assets/Blender/<Weapon>Rework/*.lua` → ModuleScript `Shared.<Weapon>Moves` / `<Weapon>SkillMoves`
   (ต้องห่อด้วยหัวโมดูล `local rad...; local function A()...; return { ... }`)
3. **โมเดลเอฟเฟกต์** `<weapon>_rw_kit.py` → GLB → อัปโหลด → โฟลเดอร์ `ReplicatedStorage.Assets.FX.<Weapon>ReworkFX`
   - แมปแกน: เขียนพิกัดแบบ Roblox แล้วแปลง `loc3` → Blender `(-x, z, y)`; ตรวจด้วยลูกบาศก์ `REF` / `AXIS` (AXIS ต้องไปอยู่ที่ 1,2,3)
   - ในโฟลเดอร์: ทุกชิ้นตั้ง `CFrame = identity` และ attribute `Off` = ตำแหน่งจุดกลาง mesh เดิม
4. **Client ใหม่** `tools/studio/<Weapon>ReworkClient.lua` → `StarterPlayerScripts` (โครงในหัวข้อ C)
5. **Config**: `HitTimes`, `HitShares` (รวม = 1), `CastLock` = ความยาวท่า, `SpinCurve`, คำอธิบายสกิล
6. **การเคลื่อนที่** `Shared.WeaponMoves`: `Travel` (ไปข้างหน้า), `Retreat` (ถอย — Travel ถอยหลังไม่ได้), `Lift` (กระโดด)
7. **Server**: handler รับ `hitIndex`, แบ่งดาเมจตาม `HitShares[i]`, สตั๊น = จังหวะแรก, DoT = จังหวะสุดท้าย, ยิง FX ทุกจังหวะผ่าน `Nearby.Fire`
8. **SkillService**: ให้ตีธรรมดารอจนครบ `CastLock` (ไม่งั้นกดตีค้างจะตัดท่า) — ตอนนี้ทำให้ Greatsword + Daggers
9. **ปิดของเก่า**: `<Weapon>SkillClient.Disabled = true` และตัดการเรียกเอฟเฟกต์ตีธรรมดาเก่าใน `SkillFXClient`
   (**ก่อนปิด** ต้องหาว่าของเก่าทำอะไรอีก: เล่นท่า `WeaponMoves.Play`, ภาพบัฟค้าง, การจางตัว ฯลฯ ต้องย้ายมาด้วย)

### ขั้น 6: ทดสอบ → save → จด
ดูหัวข้อ E · แล้ว `save_place` → เปิด Play ใหม่ให้ผู้ใช้ · อัปเดต `tools/sheets/tables.json` + สร้าง board + ตารางสถานะใน checklist

---

## C. โครงของ ReworkClient (ใช้ซ้ำได้ทุกอาวุธ)
- ส่วนหัว: สีของอาวุธ, โฟลเดอร์ `camera.<Weapon>ReworkLive`, preload ชุด mesh
- คณิตชื่อเดียวกับพรีวิว Blender: `sm, ramp, window, bell, along, at, circ, flat, ground, frame` → แปลสคริปต์พรีวิวมาได้เกือบตรงตัว
- รูปทรง: `Fx:one / torus / crystal / needle / rod` + `put(shape, cframe, sx, sy, sz)` (ขนาด 0 = ซ่อน)
- ชิ้นประกอบเฉพาะอาวุธ (เช่น `newCut` รอยฟันค้าง, `newBlade` มีดเงา, `newRing` วงเวท, `newEmblem`)
- `BUILD.<SkillId>(c, fx)` คืน `(ความยาว, step(t))` โดย `t` = วินาทีของพรีวิว = `(เวลาจริง) × spd`
- ตัวควบคุม 1 อันต่อ 1 การร่าย: เก็บ `start, dir, target`; ฟังก์ชัน `targetFrame/targetPoint` ตามเป้าที่ยังอยู่ และจำจุดสุดท้ายเมื่อเป้าตาย
- สถานะบนเป้า (วงสตั๊น หยดพิษ) แยกเป็น `status(model, kind, duration, attribute)`
- ภาพบัฟค้าง: วนเช็ค attribute เวลาเซิร์ฟเวอร์ (`...Until`) ทุก 0.25 วิ; เปลี่ยนอาวุธ/ตาย = ลบ
- ตีธรรมดา: ฟัง `Remotes.AttackFX` (ท่ายังเล่นโดย SkillFXClient)
- อีเวนต์ `Remotes.SkillFX`: `"<id>Cast"` {Speed, Target} = เริ่มท่า (client ต้องเรียก `WeaponMoves.Play`), `"<id>"` = ทุกจังหวะดาเมจ
  (สายเวทมี `"<id>CastStart"` / `"<id>CastCancel"` เพิ่ม)

### ข้อควรระวังในโค้ด
- จอสั่นต้องอ่าน `PlayerSettings.Get().ScreenShake` (ตัวเลข 0–1) — เคยเขียน `Get("ScreenShake") == false` ทำให้สไลเดอร์ไม่มีผล (แก้แล้ว 2026-12-08)
- ห้ามใช้ `Instance:GetDebugId()` ใน LocalScript (ต้องสิทธิ์ปลั๊กอิน)
- `SkillFXClient` ชนเพดาน 200 local แล้ว: โค้ดใหม่อยู่สคริปต์ของตัวเอง

---

## D. การย้ายของเข้า Studio (ไม่มี Rojo)
- **โมเดล**: `open_cloud_invoke POST /assets/v1/assets` (assetType Model, creator userId 3891890328, contentType `model/gltf-binary`) → poll `/assets/v1/operations/{id}` → `game:GetObjects("rbxassetid://id")`
- **โค้ดไฟล์ใหญ่**: รวมเป็น `.rbxmx` (ModuleScript + CDATA) ใน `Assets/Blender/_tmp/` → อัปโหลดแบบเดียวกัน (`model/x-rbxm`) → อ่าน `.Source` → `ScriptEditorService:UpdateSourceAsync` → ลบ `_tmp`
- แก้โค้ดบางจุด: สคริปต์ Luau ที่ `find` แบบตรงตัวและ `assert` ว่าเจอครั้งเดียว
- โฟลเดอร์ `Assets/Blender` ต้องอยู่ใน approved upload directory ของ Studio (Assistant Settings → MCP Permissions)

## E. สูตรทดสอบใน Play
1. `start_stop_play` → รอ 11 วิ → คลิก PLAY ที่ (957,678) → รอ 9 วิ
2. Server: `CombatService.SetWeapon(p, "<Weapon>")`, `GateService.NoteTeleport(p, 10)`, ย้ายไป `Workspace.DevArena` `(0,806,8)` หันไป +Z, วนเติม MP
3. DevAllSkills เปิดอยู่: แถบสกิลมี 11 ท่า ปุ่ม `1 2 3 4 5 Q 6 7 8 9 0`
4. **ทดสอบด้วยปุ่มจริง** (`user_keyboard_input`) — การยิง `UseSkill:FireServer` เองจะ**ข้ามการพุ่ง/หมุน**ฝั่ง client
5. ตีธรรมดา: กดคลิกซ้ายค้างที่หุ่น · ล็อกเป้า CapsLock
6. อัดวิดีโอ → แตกเฟรมเป็นแผ่นภาพด้วย OpenCV → ดูครบทุกจังหวะ
7. `get_console_output` ต้องไม่มี error ใหม่ (บรรทัด `ContentId ... Asset type does not match` มีอยู่ก่อนแล้ว)
- Blender MCP: งานเกิน 3 นาทีจะรายงานว่า "didn't answer" แต่ยังรันต่อจนจบ ให้เช็คด้วยคำสั่งสั้นๆ

## F. ไฟล์ของแต่ละอาวุธ
| อาวุธ | พรีวิว | โมเดล | client ในเกม | โฟลเดอร์ FX |
|---|---|---|---|---|
| Grimoire | `grimoire_skills.py`, `grim_skill_preview2.py` | `grim_game_kit.py` | `GrimoireSkillClient` | `GrimoireSkillFX` |
| Bow | `bow_rework_all.py` | `bow_rw_kit.py` | `BowReworkClient` (+ `BowSkillClient` ยังเปิด) | `BowReworkFX` |
| Spear (มังกรสายฟ้า) | `spear_dragon_all.py` | `spear_dragon_kit.py` (export ท่า `spear_dragon_export.py`, ไอคอนบัฟ `spear_dragon_buff_icons.py`) | `SpearDragonClient` (`SpearReworkClient` ปิดแล้ว) | `SpearDragonFX` |
| SwordShield | `sws_judge_all.py` | `sws_judge_kit.py` | `SwsJudgeClient` | `SwsJudgeFX` |
| Greatsword | `gs_moves_v3.py`, `gs_all_onehand.py`, `gs_all_fx.py` | (วาดจากโค้ด + `gs_rw_kit.py`) | `GreatswordBloodClient` | `GsReworkFX` |
| Staff | `staff_rework_all.py` | `staff_rw_kit.py` (export ท่า `staff_rw_export.py`) | `StaffReworkClient` | `StaffReworkFX` |
| Dagger | `dagger_rework_all.py` | `dagger_rw_kit.py` (export ท่า `dagger_rw_export.py`) | `DaggerReworkClient` | `DaggerReworkFX` |

สคริปต์ Blender ใช้ตัวแปรสภาพแวดล้อม `AETHERSPIRE_REPO` ถ้าโฟลเดอร์โปรเจกต์ไม่ได้อยู่ที่
`C:\Users\taego\Desktop\AETHERSPIRE ONLINE` (บางสคริปต์รุ่นเก่าฝัง path ไว้ ให้แก้ตอนรัน)

## G. ตัวอย่างจริง: มีดคู่ (2026-12-08)
ภาษาภาพ: **รอยฟันค้างในอากาศ** (เข็มดำ ขอบเขียวพิษ แกนซีด → ค้าง → ฉีกพร้อมกันตอนปิด) + **มีด Nightfang เงา**ลอย/ปัก

| สกิล | จังหวะ / ปิด (วิ) | ความยาวท่า | แบ่งดาเมจ |
|---|---|---|---|
| Shadow Stab | 0.28 0.40 0.58 / 0.86 | 1.35 (เดิม 0.7) | 20/20/20/40 |
| Dancing Blades | 0.52 0.72 0.92 / 1.18 | 1.65 (1.2) | 20/20/20/40 |
| Nerve Strike | 0.30 0.45 0.60 / 1.00 | 1.55 (1.0) | 15/15/15/55 · สตั๊นจังหวะแรก |
| Venom Cyclone | 0.75 0.98 1.21 / 1.38 | 1.75 (1.4) | 20/20/20/40 · พิษจังหวะสุดท้าย |
| Hemorrhage | 0.60 0.80 1.00 / 1.32 | 1.8 (1.2) | 20/20/20/40 · เลือดจังหวะสุดท้าย |
| Umbral Flash | 0.80 0.94 1.06 / 1.34 | 1.85 (1.6) | 20/20/20/40 · สตั๊นจังหวะแรก |
| Edge / Tempo / Dance | ตรา 0.48 / 0.50 / 0.60 | 0.8 / 1.0 / 1.2 | บัฟ |
| Fade / Smoke | 0.25 / 0.25 | 0.5 / 0.9 | ป้องกัน |

## H. กฎเพิ่ม 2026-12-08
- **เอฟเฟกต์ห้ามจมในตัวเป้า** (ทุกอาวุธ) และต้องสมเหตุสมผล: `tools/studio/FxOnTopClient.lua` จัดการให้ทุกโฟลเดอร์เอฟเฟกต์
  - ดันเฉพาะชิ้นที่อยู่ใน **hitbox** ออกมาหน้าตามแนวกล้อง + ย่อชดเชย (ภาพบนจอตำแหน่งเดิม)
  - ไม่แตะ: ของข้างหลัง/ข้างตัว, เอฟเฟกต์พื้น, วง/เกราะที่ครอบตัว, ควัน (ตั้ง attribute `NoTop`)
  - อาวุธ/โฟลเดอร์เอฟเฟกต์ใหม่ต้องเพิ่มชื่อใน `FOLDERS`
- **ในเกมต้องเหมือนพรีวิว**: รูปทรงที่พรีวิวสร้างด้วย mesh ห้ามแทนด้วย particle (ควัน Smoke Veil ใช้ก้อน `SmokeBlob1-3` แล้ว)
- Neon สีเข้มที่โปร่งแสงแทบมองไม่เห็น: ของโปร่งสีเข้มใช้ SmoothPlastic + สีพรีวิวแปลงเป็น sRGB
