# Skill & basic-attack reference (checked against the game 2026-12-05)

Every number below was read from the live place (`Config.Weapons`, `Config.Skills`, `Config.Animations`, `Config.Combat`), not from older notes.
Source of truth for the design board: `tools/sheets/tables.json` (tabs Weapons, Skills, "สกิลมาตรฐาน (อ้างอิง)") -> `python tools/design/board_excalidraw.py`.
Only **Dual Daggers** and **Bow** have real skills in the game (11 each). They are the standard for the other weapons.

## 1. Basic attacks (all 7 weapons)
| Key | Name | Damage | Range | Interval s | Windup s | Free-attack arc deg | Damage hit time (hit 1/2/3) s | Notes |
|---|---|---|---|---|---|---|---|---|
| Greatsword | Greatsword | 14 | 6 | 1.15 | 0.46 | 110 | 0.36 / 0.34 / 0.52 | Combo 3 ท่า (Chop, Sweep, Slam) · ท่า 3 = ×1.3 |
| SwordShield | Sword & Shield | 11 | 6 | 0.8 | 0.5 | 100 | 0.30 / 0.32 / 0.40 | Combo 3 ท่า (ฟัน, ฟันกลับ, Shield Bash) · ท่า 3 = ×1.3 · VFX ทองขาว (holy) · สกิลครบ 11 ท่า (2026-12-05) |
| Spear | Spear | 11 | 6 | 0.75 | 0.22 | 70 | 0.22 / 0.26 / 0.42 | Combo 3 ท่า (แทง, แทงบิด, Gale Thrust) · ท่า 3 = ×1.3 · สกิลครบ 11 ท่า (2026-12-05) |
| Daggers | Dual Daggers | 8 | 6 | 0.6 | 0.2 | 90 | 0.20 / 0.20 / 0.34 | Combo 3 ท่า (ฟันขวา, ฟันซ้าย, X) · ท่า 3 = ×1.3 · สกิลครบ 11 ท่า (มาตรฐาน) |
| Bow | Bow | 9 | 30 | 0.9 | 0.3 | 40 | 0.22 / 0.20 / 0.50 | ลูกธนู 130 studs/วิ · Combo 3 ท่า ท่า 3 = ×1.3 · สกิลครบ 11 ท่า (มาตรฐาน) |
| Staff | Staff | 10 | 30 | 0.9 | 0.26 | 40 | 0.26 / 0.26 / 0.44 | ลูกพลัง 48 studs/วิ · เวท (Cast Speed) · ท่า 3 = ×1.3 · สกิลครบ 11 ท่า (2026-12-05) |
| Grimoire | Grimoire | 10 | 30 | 0.9 | 0.24 | 40 | 0.24 / 0.24 / 0.46 | วิญญาณ 52 studs/วิ · เวท (Cast Speed) · ท่า 3 = ×1.3 · ยังไม่มีสกิล |


Shared rules (`Config.Combat`): combo hit 3 = x1.3 damage, combo resets after 2 s, crit chance 10% x1.5, Attack Speed cap +200%,
Combat Speed cap +50% (physical skills), Cast Speed cap +100% (magic: Staff, Grimoire), basic attacks never move the character and
you walk 30% slower while attacking. Melee range is 6 for every close weapon; ranged weapons are 30 (Bow range = reference value).

## 2. Skill structure (11 per weapon)
Slots 1-3 = damage, 4 = buff, 5 = defense. Per weapon: 3 single target (1 dash-to-target, 1 stun, 1 DoT), 3 AoE (plain, DoT, stun),
3 buffs, 2 defenses. Exactly ONE dash-to-target skill per weapon. Defense = **dodge chance (EvadeChance), not invulnerability**
(Fade Step 100% for 3 s, Evasive Roll 80% for 3 s; boss signature moves can still hit).

## 3. Dual Daggers (Shadow) - 11 skills
| อาวุธ | ประเภท (ช่อง) | สกิล | MP | Cooldown (วิ) | ดาเมจ (× อาวุธ) | ระยะ / รัศมี | ล็อกตัว (วิ) | ทำอะไร | ปลดล็อค Lv (ตอนนี้เปิดหมด) |
|---|---|---|---|---|---|---|---|---|---|
| Daggers | ดาเมจเดี่ยว · พุ่งใส่ (1-3) | Shadow Stab | 10 | 5 | 1.6 | 30 (เดินเข้าอัตโนมัติ หยุดห่าง 1.6) | 0.7 | พุ่งแบบนินจาเข้าหาเป้า แทง 2 ครั้ง (ที่ 0.28 / 0.36 วิ) = ท่าพุ่งเข้าหา 1 ท่าของมีดคู่ | 1 |
| Daggers | ดาเมจ AoE (1-3) | Dancing Blades | 14 | 8 | 1.3 | รอบตัว r11 (เดินเข้าอัตโนมัติถึง 9) | 1.2 | หมุนตัวต่ำ 2 รอบ 1.1 วิ ฟันรอบตัว ปล่อยดาเมจที่ 0.6 วิ | 5 |
| Daggers | ดาเมจเดี่ยว · สตั๊น (1-3) | Nerve Strike | 16 | 12 | 1.8 | 30 (เดินเข้าอัตโนมัติ หยุดห่าง 1.6 ไม่พุ่ง) | 1.0 | แทงต้นคอ ดาเมจที่ 0.5 วิ เป้าสตั๊น 5 วิ | 15 |
| Daggers | ดาเมจ AoE · DoT (1-3) | Venom Cyclone | 20 | 14 | 0.9 + พิษ 0.25 นาน 8 วิ | รอบตัว r11 (เดินเข้าอัตโนมัติถึง 9) | 1.4 | สะบัดมีดพิษรอบตัว ดาเมจที่ 0.7 วิ ทุกเป้าในวงติดพิษ (0.25 ×8 วิ) | 20 |
| Daggers | ดาเมจเดี่ยว · DoT (1-3) | Hemorrhage | 22 | 16 | 1.4 + เลือดไหล 0.25 นาน 10 วิ | 30 (กระโดดเข้า หยุดห่าง 1.6) | 1.2 | กระโดดแทงไขว้ 2 ครั้ง (0.6 / 0.78 วิ) เป้าเลือดไหล 10 วิ | 35 |
| Daggers | ดาเมจ AoE · สตั๊น (1-3) | Umbral Flash | 26 | 22 | 1.0 | รอบตัว r11 (เดินเข้าอัตโนมัติถึง 9) | 1.6 | กระโดดแล้วแสงเงาระเบิดที่ 0.8 วิ เป้าในวงสตั๊น 6 วิ | 40 |
| Daggers | บัพ (4) | Shadow Edge | 12 | 25 | - | - | 0.8 | คริติคอล +25% นาน 15 วิ | 10 |
| Daggers | บัพ (4) | Phantom Tempo | 18 | 35 | - | - | 1.0 | ตีเร็ว +40% และวิ่งเร็ว +30% นาน 20 วิ | 25 |
| Daggers | บัพ (4) | Shadow Dance | 28 | 60 | - | - | 1.2 | คริติคอล +35% และตีเร็ว +15% นาน 25 วิ มีร่างเงาเต้นตาม | 45 |
| Daggers | ป้องกัน (5) | Fade Step | 10 | 10 | - | พุ่งไปข้างหน้า ~9 | 0.5 | จางเป็นเงา ค่าหลบ 100% นาน 3 วิ (MISS ทุกฮิต ยกเว้นท่าเด่นของบอส ไม่ใช่อมตะจริง) | 8 |
| Daggers | ป้องกัน (5) | Smoke Veil | 14 | 16 | - | ควัน r9 · พุ่งหนีตามทิศ WASD (0.7 วิ) | 0.9 | ระเบิดควันที่เท้าแล้วพุ่งหนี หายตัว 5 วิ (โดนตรง/โจมตี/ใช้สกิล = เผย) | 30 |


## 4. Bow (Ranger) - 11 skills
| อาวุธ | ประเภท (ช่อง) | สกิล | MP | Cooldown (วิ) | ดาเมจ (× อาวุธ) | ระยะ / รัศมี | ล็อกตัว (วิ) | ทำอะไร | ปลดล็อค Lv (ตอนนี้เปิดหมด) |
|---|---|---|---|---|---|---|---|---|---|
| Bow | ดาเมจเดี่ยว · พุ่งใส่ (1-3) | Somersault Volley | 10 | 5 | 1.8 | 30 (พุ่งหาเป้า หยุดห่าง 2.5) | 0.8 | พุ่งเข้าหาเป้า ตีลังกาถอยหลัง ยิง 3 ดอก (0.38 / 0.44 / 0.50 วิ) = ท่าพุ่งเข้าหา 1 ท่าของธนู | 1 |
| Bow | ดาเมจ AoE (1-3) | Arrow Rain | 14 | 10 | 2.2 | วางไกลสุด 30 · วง r10 นาน 4.5 วิ (ตกทุก 0.5 วิ) | 1.2 | ยิงขึ้นฟ้า ฝนธนูตกคลุมจุดที่เล็ง เริ่มตกที่ 0.6 วิ | 5 |
| Bow | ดาเมจเดี่ยว · สตั๊น (1-3) | Pinning Shot | 12 | 12 | 1.4 | 30 | 0.9 | ยิงรัว 5 ดอก (0.30-0.62 วิ) เถาแสงมัดขาเป้า สตั๊น 5 วิ | 12 |
| Bow | ดาเมจ AoE · DoT (1-3) | Barbed Volley | 18 | 14 | 1.5 + เลือดไหล 0.25 นาน 8 วิ | พัด 120° ระยะ 30 (กวาด 110° · 7 ดอก ×3 ชุด) | 1.5 | กวาดยิงธนูหนาม 3 ชุด (0.42 / 0.76 / 1.10 วิ) ทุกตัวที่โดนเลือดไหล 8 วิ | 20 |
| Bow | ดาเมจเดี่ยว · DoT (1-3) | Serrated Arrow | 16 | 12 | 2.4 + เลือดไหล 0.35 นาน 5 วิ | 30 | 0.9 | น้าวลึกสุดยิงลูกธนูฟันเลื่อยดอกเดียว (0.52 วิ) ปักค้าง เลือดไหล 5 วิ | 24 |
| Bow | ดาเมจ AoE · สตั๊น (1-3) | Shockwave Arrow | 22 | 16 | 1.8 | วางไกลสุด 30 · วง r9.5 (ลูกธนูบิน 0.45 วิ) | 0.9 | ขว้างธนูหนักปักพื้นกลางฝูง ปล่อยที่ 0.5 วิ คลื่นกระแทกสตั๊น 5 วิ | 30 |
| Bow | บัพ (4) | Hawk Eye | 12 | 25 | - | - | 0.9 | คริติคอล +20% และระยะธนู +20% (30→36) นาน 15 วิ | 10 |
| Bow | บัพ (4) | Rapid Nock | 12 | 25 | - | - | 0.8 | ง้างสองดอกพร้อมกัน ตีเร็ว +30% นาน 15 วิ | 15 |
| Bow | บัพ (4) | Sniper's Focus | 18 | 40 | - | ธนูธรรมดาทะลุยาว 12 กว้าง 2.5 (ดาเมจ 60%) | 1.1 | 20 วิ: ยืนนิ่ง = คริดาเมจ +50% และธนูทะลุศัตรู (ขยับ = เหลือ 40% ของผล) | 35 |
| Bow | ป้องกัน (5) | Evasive Roll | 10 | 10 | - | ม้วนถอย 15 (ครึ่งหนึ่งของระยะธนู) | 0.6 | ม้วนหลบ ค่าหลบ 80% ทุกฮิต นาน 3 วิ (ท่าเด่นของบอสยังโดนได้) | 8 |
| Bow | ป้องกัน (5) | Mirage Step | 12 | 14 | - | พุ่งไปข้างเป้า (เดินไม่เกิน 32) · ตัวหลอกดึงเป้า 40 | 0.5 | ทิ้งภาพลวงตา ศัตรูหันไปตีตัวหลอก สูงสุด 4 วิ (แตกเมื่อโดนครั้งแรก) | 18 |


## 5. Durations used as the standard (from Dagger + Bow)
| Effect | Dagger | Bow |
|---|---|---|
| Single stun | 5 s (Nerve Strike) | 5 s (Pinning Shot) |
| AoE stun | 6 s (Umbral Flash) | 5 s (Shockwave Arrow) |
| AoE DoT | 8 s (Venom Cyclone, 0.25 x per tick) | 8 s (Barbed Volley, 0.25) |
| Single DoT | 10 s (Hemorrhage, 0.25) | 5 s (Serrated Arrow, 0.35) |
| Buffs | 15 / 20 / 25 s | 15 / 15 / 20 s |
| Defense | dodge 100% 3 s / hide 5 s | dodge 80% 3 s / decoy 4 s |

## 6. Drafts for the other weapons (NOT in the game yet, class-themed, numbers are the assistant's proposal, user has not approved)
| Weapon | Single stun | AoE stun | AoE DoT | Single DoT | Defense |
|---|---|---|---|---|---|
| Greatsword (Berserker, bleed) | 4 | 5 | 8 | 12 | block 2 s / armour 3 s (short) |
| Sword & Shield (tank) | 6 | 6 | 8 | 8 | block 4 s / wall 5 s (longest) |
| Spear (DEX melee) | 4 | 5 | 8 | 10 | dodge +80% 3 s / dodge 4 s |
| Staff (control mage) | 6 | 5 | 8 | 8 | magic shield 3 s / blink dodge 2 s (thin) |
| Grimoire (summoner) | 5 | 4 | 8 | 10 | shield 3 s / mist hide 4 s |
Buff durations per class are not tuned yet (still 15 / 20 / 25 everywhere). MP, cooldown, damage multiplier and unlock levels for the drafts are not filled in.
Draft detail (poses, VFX, sound ideas): `tools/design/skills_data.py` -> board "Skills plan" zone.

## 7. Known mismatches / leftovers
- `Config.Skills` still holds an old 11-skill "Sword" set (Power Slash ... Bulwark Block) bound to no weapon: dead data, not Sword & Shield.
- Spear basic attack range is 6, but its draft dash skill is 22 studs (standard dash = 30).

## 8. Update 2026-12-06
Skills are now live for 6 weapons (Bow, Daggers, SwordShield, Greatsword, Spear, Staff; only Grimoire has none). The full live numbers of all 66 skills are on the board tab "Skills" (tools/sheets/tables.json, read from Config.Skills 2026-12-06). Sections 6-7 above (drafts for the other weapons) are superseded by the built skills; the numbers of the 4 newer weapons are still unapproved drafts.
Greatsword: Blazing Blade now = +30% damage to a monster under your DoT (was: basic hits burn). The weapon key `Axe` was renamed `Greatsword`.
