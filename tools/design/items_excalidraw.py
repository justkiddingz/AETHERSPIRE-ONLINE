"""
Board topic 6: the PLANNED item list (user 2026-12-03). Not the game's current test items.
  ของสวมใส่ (21 gear sets + 7 weapon types) · ของใช้งาน (potions + craft stones) · วัตถุดิบ (one per monster)
Gear / weapons: rarity by affix count (Normal white 0 / Magic blue 1-2 / Rare gold 3-6), affix options not decided yet.
Rarity names (Common ...) only for consumables and materials. Also exported as Sheet tab "Items (แผน)" via ITEMS_PLAN.
Writes docs/items.excalidraw (merged by board_excalidraw.py).
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "items.excalidraw"))

GEAR = [  # floor, levels, tier, STR, DEX, INT
    (1, "1–15", "Novice", "Sprout Guard", "Glade Runner", "Leafbound Apprentice"),
    (2, "16–30", "Adept", "Bogplate Warden", "Shadow Strider", "Mistweaver"),
    (3, "31–45", "Veteran", "Sunforged Sentinel", "Dune Stalker", "Mirage Seer"),
    (4, "46–60", "Elite", "Frost Bastion", "Rime Duelist", "Glacier Scholar"),
    (5, "61–75", "Champion", "Obsidian Berserker", "Ashrunner", "Ember Sage"),
    (6, "76–90", "Hero", "Tempest Vanguard", "Gale Ranger", "Starlight Oracle"),
    (7, "91–100", "Legend", "Aether Paladin", "Spirewalker", "Sovereign Archon"),
]
WEAPONS = [("ดาบใหญ่", "Greatsword"), ("หอก", "Spear"), ("ธนู", "Bow"), ("ดาบโล่", "Sword & Shield"),
           ("สมุด", "Grimoire"), ("คทา", "Staff"), ("ดาบสั้นคู่", "Daggers")]
POTIONS = [("Health Potion", "ฟื้น HP", "Common"), ("Mana Potion", "ฟื้น MP", "Common"),
           ("EXP Potion", "EXP x1.5 นาน 15 นาที (เริ่มต้นแค่นี้)", "Uncommon")]
STONES = [  # name, group, what, rarity (draft)
    ("Aether Seed", "เพิ่ม", "+1 affix สุ่ม (prefix หรือ suffix) · กดซ้ำได้จนเต็ม", "Common"),
    ("Dawn Seed", "เพิ่ม", "+1 prefix (สูงสุด 3)", "Uncommon"),
    ("Dusk Seed", "เพิ่ม", "+1 suffix (สูงสุด 3)", "Uncommon"),
    ("Void Shard", "ลบ", "ลบ affix สุ่ม 1 ตัว (ไม่ใส่แทน)", "Uncommon"),
    ("Dawn Void Shard", "ลบ", "ลบ prefix สุ่ม 1 ตัว", "Rare"),
    ("Dusk Void Shard", "ลบ", "ลบ suffix สุ่ม 1 ตัว", "Rare"),
    ("Chaos Prism", "เปลี่ยน", "ลบ affix สุ่ม 1 + สุ่มใหม่ 1 ทันที", "Rare"),
    ("Dawn Chaos Prism", "เปลี่ยน", "ลบ prefix สุ่ม 1 + สุ่ม prefix ใหม่ 1", "Epic"),
    ("Dusk Chaos Prism", "เปลี่ยน", "ลบ suffix สุ่ม 1 + สุ่ม suffix ใหม่ 1", "Epic"),
    ("Aether Tear", "ตัวเลข", "สุ่มตัวเลขทุก affix ใหม่ (affix เดิม)", "Epic"),
    ("Corrupt Ember", "Corrupt", "① ไม่เกิดอะไร ② ตัวเลขทะลุ/ลดลง ③ +1 affix แถวที่ 7 (ตัวทอง)\nแล้วล็อค ห้ามใช้หินอื่นอีก", "Legendary"),
]
MATS = [  # monster, material, in-game status, icon status (2026-12-03: all Floor 1 material icons are the new 3D style)
    ("Hornhare", "Hare Horn", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่"),
    ("Puff Slime", "Slime Gel", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่"),
    ("Sproutling", "Sprout Leaf", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่"),
    ("Thornback Bear", "Bear Claw", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่"),
    ("Capshroom", "Glowing Spore", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่ (แทนแบบแบน)"),
    ("Rotboar", "Rotboar Tusk", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่ (แทนแบบแบน)"),
    ("Mossguard", "Moss Core", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่"),
    ("Thornwolf", "Thornwolf Pelt", "มีในเกม · ดรอปแล้ว 40%", "✅ 3D ใหม่ (แทนแบบแบน)"),
    ("Grovewarden (บอส)", "Warden Heartwood", "ชื่อเสนอ · ยังไม่ทำ (บอสไว้ทีหลัง)", "❌ ยังไม่ทำ"),
]
RCOL = {"Common": "#868e96", "Uncommon": "#2f9e44", "Rare": "#1971c2", "Epic": "#7048e8", "Legendary": "#e8590c"}

EL = []
rnd = random.Random(41)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": None, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#adb5bd"):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke)


def text(x, y, s, size=16, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


def table(x0, y, cols, rows, head_bg, cell_bg, rh=34, color_col=None):
    x = x0
    for name, w in cols:
        rect(x, y, w, 34, head_bg, head_bg)
        text(x + 8, y + 8, name, 16, "#ffffff")
        x += w
    y += 34
    for row in rows:
        x = x0
        lines = max(str(v).count("\n") + 1 for v in row)
        h = rh + (lines - 1) * 19
        for c, (val, (_, w)) in enumerate(zip(row, cols)):
            rect(x, y, w, h, cell_bg[c] if isinstance(cell_bg, list) else cell_bg)
            col = RCOL.get(val, "#1e1e1e") if c == color_col else "#1e1e1e"
            text(x + 8, y + 8, str(val), 15, col)
            x += w
        y += h
    return y


def section(y, title, color):
    rect(40, y, 1720, 44, color, color)
    text(52, y + 11, title, 20, "#ffffff")
    return y + 60


text(40, 0, "ไอเทมที่วางแผนไว้ (ตกลง 2026-12-03)", 30)
text(40, 48, "🕓 ทั้งหมดเป็นแผน ยังไม่ได้สร้างในเกม · ของทดลอง / ของทดสอบในเกมตอนนี้ไม่นับ (ยังเก็บไว้ในเกมก่อน)", 17, "#868e96")
Y = 100

# ================= 1. equipment
Y = section(Y, "① ของสวมใส่ — ชุด + อาวุธ (ความหายากนับจากจำนวน affix · ไม่มีระดับในตาราง)", "#5f3dc4")
rect(40, Y, 1720, 150, "#f8f9fa", "#adb5bd")
text(56, Y + 12, "ความหายาก", 18, "#343a40")
for i, (n, col, d) in enumerate([("Normal", "#868e96", "0 affix"), ("Magic", "#1c7ed6", "1–2 affix"), ("Rare", "#e8a400", "3–6 affix (สูงสุด)")]):
    rect(56 + i * 290, Y + 46, 270, 44, "#ffffff", col)
    text(70 + i * 290, Y + 58, f"{n}  ·  {d}", 17, col)
text(56, Y + 104, "prefix ≤ 3 + suffix ≤ 3 (ยังไม่กำหนดว่ามี affix อะไรบ้าง — รอสรุปสเตตัส) · ตัวเลข affix ตามเลเวลไอเทม · ไม่มี Unique\n"
     "Corrupt: อาจได้ affix แถวที่ 7 ตัวหนังสือสีทอง = ออฟพิเศษ แล้วล็อคห้ามคราฟต่อ", 15, "#495057")
Y += 170
text(40, Y, "ชุด: 7 ชั้น × 3 สาย · ชุดละ 6 ชิ้น (หมวก เกราะ ถุงมือ รองเท้า สร้อย แหวน) = แค่หน้าตาเข้าชุด ไม่มีโบนัสเซ็ต ใส่ผสมได้อิสระ · base stat ตามสาย STR = Defense / DEX = Evasion / INT = Aether Ward (ชื่อเสนอ)", 16, "#343a40")
Y += 34
Y = table(40, Y, [("ชั้น", 80), ("เลเวล", 110), ("ระดับ", 140), ("STR", 430), ("DEX", 430), ("INT", 530)],
          GEAR, "#5f3dc4", ["#f3f0ff", "#f3f0ff", "#f3f0ff", "#fff5f5", "#ebfbee", "#e7f5ff"])
Y += 24
text(40, Y, "อาวุธ 7 ชนิด · แต่ละชนิดมีรูปลักษณ์ชั้นละ 1 แบบ (7 แบบต่อชนิด) · base stat (ATK, ความเร็วโจมตี, คริ, เลเวลขั้นต่ำ, STR/DEX/INT ขั้นต่ำ) + affix แบบเดียวกับชุด", 16, "#343a40")
Y += 34
Y = table(40, Y, [("ชนิด", 200), ("ชื่ออังกฤษ", 260), ("ชั้น 1 → 7", 1260)],
          [(th, en, "1 รูปลักษณ์ต่อชั้น (ยังไม่ได้ออกแบบ)") for th, en in WEAPONS], "#5f3dc4", "#f3f0ff")
Y += 40

# ================= 2. consumables
Y = section(Y, "② ของใช้งาน — ยา + หินคราฟ (มีระดับความหายาก)", "#e8590c")
Y = table(40, Y, [("ยา", 300), ("ผล", 900), ("ความหายาก", 200)], POTIONS, "#e8590c", "#fff4e6", color_col=2)
Y += 24
text(40, Y, "หินคราฟ (ใช้กับชุด / อาวุธ) · Dawn = prefix · Dusk = suffix · ไม่มีคำนำหน้า = สุ่มได้ทั้งหมด · ความหายาก = ร่าง", 16, "#343a40")
Y += 34
Y = table(40, Y, [("ชื่อหิน", 300), ("กลุ่ม", 140), ("ทำอะไร", 900), ("ความหายาก", 200)], STONES, "#e8590c", "#fff4e6", color_col=3)
Y += 20
text(40, Y, "ยังไม่ทำ: Essence · Omen", 15, "#868e96")
Y += 50

# ================= 3. materials
Y = section(Y, "③ วัตถุดิบ — มอนทุกตัวมีของตัวเอง (ไว้คราฟยา HP / MP / EXP และอื่นๆ ในอนาคต)", "#2f9e44")
Y = table(40, Y, [("มอนสเตอร์ (ชั้น 1)", 340), ("วัตถุดิบ", 340), ("สถานะในเกม", 400), ("ไอคอน", 400)], MATS, "#2f9e44", "#ebfbee")
text(40, Y + 16, "ชั้น 2–7: วัตถุดิบของทุกมอนอยู่ในตารางมอนสเตอร์ (หัวข้อ 5)", 15, "#868e96")
Y += 56
text(40, Y, "สถานะไอคอนทั้งเกม — แบบใหม่ (3D เรนเดอร์ใน Blender) vs แบบเก่า (แบน)  ·  ผู้ใช้สั่ง 2026-12-03: ไอคอนแบบแบนเก่าเอาออกทั้งหมด (ทำใหม่แล้วค่อยลบ)", 16, "#343a40")
Y += 34
ICONS_STATUS = [
    ("เกียร์ F1–F7 (126 ชิ้น)", "✅ แบบใหม่ 3D", "item_icons_3d.py · Assets/Icons/Items/F<n>/ · GEAR_ICON ใน Shared.ItemSystem"),
    ("วัตถุดิบ ชั้น 1 (8 ชนิด)", "✅ แบบใหม่ 3D", "mat_icons_3d.py · Assets/Icons/Items/Mats/ · Shared.Items · ไฟล์แบนเก่า 3 ชิ้นลบแล้ว"),
    ("ไอคอนมอนสเตอร์ ชั้น 1 (8 ตัว)", "✅ แบบใหม่ 3D", "mon_icons_3d.py (เรนเดอร์โมเดลจริง สีหลัก) · Assets/Icons/Monsters/ · Config.MonsterIcons · ใช้ในเกมแล้ว: หน้า AUTO (รายการเป้าหมาย) + หน้าหลอดเลือดเป้าหมายบนจอ · หน้า index ยังไม่ทำ"),
    ("ไอคอนอาวุธ (6 ชนิด x 7 ชั้น = 42)", "✅ แบบใหม่ 3D", "weapon_floors.py + weapon_icons_3d.py · Assets/Icons/Items/Weapons/ · WEAPON_ICON ใน Shared.ItemSystem · ไอคอนเก่า (sword_ember / bow_storm / spear_gale) ลบแล้ว 2026-12-03"),
    ("ยา HP / MP / ขวด EXP (4 ระดับ x 3 = 12)", "✅ 3D ใหม่", "Assets/Icons/Items/Consumables/ · t1-t4 · ในเกมมี item แล้ว (potion_hp/mp_2-4, potion_exp_1-4) ยังไม่ขาย/ไม่ดรอป"),
    ("ถุงทอง · ถุงดรอป (icon + โมเดล 3D ตอนดรอป)", "✅ 3D ใหม่", "icon 3D + โมเดล Assets.Loot.GoldPouch / LootSack ใช้ตอนไอเทมดรอป (ของเก่าเก็บใน ServerStorage.AssetPreview)"),
    ("ไอคอนสกิล (ดาบ / ธนู) + แดช", "⏸ เอาของเก่าออกแล้ว", "ลบไฟล์ + Config.Skills.*.Icon แล้ว · ยังไม่ทำใหม่ (ช่องสกิลว่างไว้ก่อน)"),
    ("ไอคอนดาเมจ 6 ธาตุ", "❓ มีชุด 3D แล้ว", "Assets/Icons/Damage/3d/ · ยังไม่ได้ตรวจว่าเกมใช้ชุดไหนอยู่"),
    ("ไอคอนสเตตัส", "🎨 แบบวาด (ตั้งใจ)", "medallion วาดมือ ตามที่ผู้ใช้เลือก (ASSET_ART_DIRECTION 4b) · ไม่นับเป็นแบบแบนเก่า"),
]
Y = table(40, Y, [("หมวด", 420), ("สถานะ", 300), ("รายละเอียด / ไฟล์", 1000)], ICONS_STATUS, "#2f9e44", "#ebfbee")

Y += 80
# ================= 4. enhancement (user 2026-12-03, plan only)
Y = section(Y, "④ ตีบวก +1 ถึง +10 (แผน 2026-12-03)", "#1971c2")
Y = table(40, Y, [("เรื่อง", 300), ("ที่ตกลงแล้ว", 1300)], [
    ("เพิ่มอะไร", "ค่า base (implicit) +3% ต่อขั้น (+10 = +30%) · affix ไม่เปลี่ยน"),
    ("แสดงผล", "ต่อท้ายบรรทัด base เช่น ATK 20 (+6) · ชื่อของมี +N"),
    ("โอกาสติด", "+1 100% · +2 90% · +3 80% · +4 70% · +5 60% · +6 50% · +7 40% · +8 30% · +9 20% · +10 10%"),
    ("ตีพลาด", "โอกาสลดลง 1 ขั้น: ตีไป +1–+4 = 10% · +5–+7 = 20% · +8–+10 = 30% · นอกนั้นขั้นเท่าเดิม · ของไม่แตก · เสียหิน 1 ก้อนทุกครั้ง"),
    ("หินตีบวก 3 ขั้น", "Temper Stone (Common) ตีไป +1–+4 · Temper Crystal (Rare) +5–+7 · Temper Heart (Epic) +8–+10 · ใช้ตามขั้นที่กำลังตีไป"),
    ("เฉลี่ยตี +0 → +10", "Stone ≈ 5 · Crystal ≈ 19 · Heart ≈ 47 ก้อน (รวม ≈ 71 · คำนวณรวมโอกาสลดขั้นแล้ว)"),
    ("ชิ้นที่ตีได้", "ทุกชิ้นที่มี base stat (ครบ 7 ชิ้น) · ผลกับมอน: อาจต้องเพิ่ม HP / เกราะมอนทีหลัง"),
    ("แหวน / สร้อย", "แหวน base ATK + คริ (ตามเดิม) · สร้อย base HP + สุ่ม STR หรือ DEX หรือ INT 1 ตัว ค่าไม่เยอะ · ตีบวกสร้อย: HP +3% และแต้ม +1 ต่อขั้น"),
], "#1971c2", "#e7f5ff")

Y += 80
# ================= 5. drops + affix rolls (user 2026-12-03)
import collections as _col
_PRE = {"ATK": "core", "Physical %": "core", "Magic %": "core", "Fire": "ele", "Thunder": "ele", "Wind": "ele", "Frost": "ele",
        "Fire %": "ele", "Thunder %": "ele", "Wind %": "ele", "Frost %": "ele", "Accuracy": "util", "Ward Break": "util"}
_SUF = {"Status chance": "ele", "Crit rate": "core2", "Crit damage": "core", "Attack speed": "core", "Combat speed": "core2",
        "Cast speed": "core2", "CDR": "core2"}
W_DROP = {"core": 10, "core2": 20, "ele": 35, "util": 100}
W_CRAFT = {"core": 40, "core2": 60, "ele": 80, "util": 100}
_r = random.Random(7)


def _pick(pool, k, W):
    names, out = list(pool), []
    for _ in range(k):
        n = _r.choices(names, [W[pool[x]] for x in names])[0]
        out.append(n)
        names.remove(n)
    return out


def _item(rar, W):
    if rar == "Magic":
        if _r.random() < 0.5:
            return _pick(_PRE, 1, W) if _r.random() < 0.5 else _pick(_SUF, 1, W)
        return _pick(_PRE, 1, W) + _pick(_SUF, 1, W)
    n = _r.choices([3, 4, 5, 6], [40, 30, 20, 10])[0]
    p = _r.randint(max(0, n - 3), min(3, n))
    return _pick(_PRE, p, W) + _pick(_SUF, n - p, W)


def _rates(rar, W, N=20000):
    c = _col.Counter()
    for _ in range(N):
        c.update(_item(rar, W))
    return {k: c[k] / N for k in list(_PRE) + list(_SUF)}


_m, _rd, _rc = _rates("Magic", W_DROP), _rates("Rare", W_DROP), _rates("Rare", W_CRAFT)
Y = section(Y, "⑤ ดรอป + สุ่ม affix (ตกลง 2026-12-03 · ✅ ในเกมแล้ว: Shared.ItemSystem)", "#c92a2a")
Y = table(40, Y, [("ขั้น", 300), ("กติกา", 1300)], [
    ("1 มอนตาย (ฐาน)", "ทอง 100% · อุปกรณ์ 10% · วัตถุดิบของมอนตัวนั้น 40% · สุ่มแยกกันทุกช่อง"),
    ("2 ชนิดของ", "อาวุธ 20% (7 ชนิดเท่ากัน) · หมวก / เกราะ / ถุงมือ / รองเท้า อย่างละ 15% (STR / DEX / INT เท่ากัน) · สร้อย 10% · แหวน 10%"),
    ("3 ความหายาก", "Magic 80% (1–2 affix) · Normal ขาว 12% (0 · ฐานไว้คราฟ) · Rare 8% (3–6) · ต่อมอน 1 ตัว: Rare 0.8% · ขาว 1.2%"),
    ("4 จำนวน affix", "Magic: 1 หรือ 2 (prefix ≤1 · suffix ≤1) · Rare: 3 = 40% · 4 = 30% · 5 = 20% · 6 = 10% (prefix ≤3 · suffix ≤3)"),
    ("5 สุ่ม affix", "สุ่มตามน้ำหนักจากรายการของชิ้นนั้น (หัวข้อ 7) · ไม่กรองตามชนิดอาวุธ (ดาบได้ Magic % / Cast speed ได้) · ไม่ซ้ำตัวเดิม"),
    ("ยา", "มอนไม่ดรอปยา · ซื้อจาก NPC ร้านค้า และคราฟจากวัตถุดิบ (อนาคต)"),
    ("กระเป๋า (stack)", "ยา HP / MP / EXP 100 ต่อช่อง ✅ · ของใช้อื่น (หินคราฟ ฯลฯ) 20 ✅ · วัตถุดิบ 20 ✅ · คลังฝากของ = อนาคต"),
    ("6 สุ่มค่า", "ค่าตามชั้นเลเวลของไอเทม · ในชั้นเดียวกันค่าสูงออกยากกว่า (ร่าง: ค่า = ต่ำสุด + ช่วง × สุ่ม²)"),
], "#c92a2a", "#fff5f5")
Y = table(40, Y, [("กลุ่ม affix", 300), ("ตัวอย่าง", 800), ("น้ำหนัก ดรอป", 180), ("น้ำหนัก คราฟ", 180)], [
    ("ดาเมจหลัก", "ATK · Physical % · Magic % · Crit damage · Attack speed", W_DROP["core"], W_CRAFT["core"]),
    ("ดาเมจรอง", "Crit rate · Combat / Cast speed · CDR · เจาะเกราะ / ธาตุ", W_DROP["core2"], W_CRAFT["core2"]),
    ("ธาตุ", "ดาเมจธาตุค่าคงที่ · ธาตุ % · Status chance", W_DROP["ele"], W_CRAFT["ele"]),
    ("ทั่วไป", "Accuracy · Ward Break · ป้องกัน · ฟื้นฟู · ยูทิลิตี้ · STR / DEX / INT", W_DROP["util"], W_CRAFT["util"]),
], "#c92a2a", "#fff5f5")
_show = ["ATK", "Physical %", "Crit damage", "Attack speed", "Fire", "Fire %", "Crit rate", "CDR", "Accuracy"]
Y = table(40, Y, [("อาวุธ 1 ชิ้นมี affix นี้ (จำลอง 20,000 ชิ้น)", 420)] + [(k, 125) for k in _show],
          [["Magic ดรอป"] + [f"{_m[k]:.0%}" for k in _show], ["Rare ดรอป"] + [f"{_rd[k]:.0%}" for k in _show],
           ["Rare คราฟ (หิน)"] + [f"{_rc[k]:.0%}" for k in _show]], "#c92a2a", "#fff5f5")

Y += 80
# ================= 6. affix values IN GAME (Shared.ItemSystem CAT, 2026-12-03) - DRAFT numbers, user has not set them
_K = {"pct": "%", "atk": "ATK", "flat": "flat", "hp": "HP", "mp": "MP", "def": "DEF", "regen": "HP", "mregen": "MP", "attr": "attr"}
_CAT = [("ATK", "P", "core", "atk", {"W": 0.5}), ("Physical %", "P", "core", "pct", {"W": .40, "G": .20, "R": .15}),
        ("Magic %", "P", "core", "pct", {"W": .40, "G": .20, "R": .15}), ("Element flat ×4", "P", "ele", "flat", {"W": .40, "R": .15}),
        ("Element % ×4", "P", "ele", "pct", {"W": .40, "R": .15}), ("Armor pen", "P", "core2", "pct", {"N": .15, "R": .08}),
        ("Element pen ×4", "P", "core2", "pct", {"N": .15, "R": .08}), ("Accuracy", "P", "util", "pct", {"W": .10, "G": .06, "N": .06, "R": .05}),
        ("Ward Break", "P", "util", "pct", {"W": .40, "N": .25, "R": .20}), ("Move speed", "P", "util", "pct", {"B": .20}),
        ("Max HP", "P", "util", "hp", {"H": .06, "A": .12, "N": .05, "R": .04}),
        ("Defense / Evasion", "P", "util", "def", {"H": .125, "A": .25, "G": .125, "B": .125, "N": .10}),
        ("Aether Ward", "P", "util", "def", {"H": .125, "A": .25, "G": .125, "B": .125}),
        ("Max MP", "P", "util", "mp", {"H": .06, "A": .12, "N": .06, "R": .05}), ("STR / DEX / INT", "P", "util", "attr", {"R": 1}),
        ("Gold find", "P", "util", "pct", {"N": .30, "R": .20}),
        ("Status chance", "S", "ele", "pct", {"W": .25, "R": .10}), ("Crit rate", "S", "core2", "pct", {"W": .10, "G": .05, "N": .06}),
        ("Crit damage", "S", "core", "pct", {"W": .50, "G": .25, "N": .30}), ("Attack speed", "S", "core", "pct", {"W": .20, "G": .10, "R": .08}),
        ("Combat speed", "S", "core2", "pct", {"W": .15, "G": .08, "N": .08, "R": .06}),
        ("Cast speed", "S", "core2", "pct", {"W": .30, "G": .15, "N": .15, "R": .10}), ("CDR", "S", "core2", "pct", {"W": .12, "G": .06, "N": .08}),
        ("Element res ×4", "S", "util", "pct", {"H": .15, "A": .30, "G": .15, "B": .15, "R": .12}),
        ("Crit res", "S", "util", "pct", {"N": .15, "R": .10}), ("Status res", "S", "util", "pct", {"H": .10, "A": .20, "G": .10, "B": .10}),
        ("HP regen /วิ", "S", "util", "regen", {"H": .003, "A": .006, "N": .003}),
        ("MP regen /วิ", "S", "util", "mregen", {"H": .005, "A": .01, "N": .005, "R": .004}),
        ("Item find", "S", "util", "pct", {"N": .20, "R": .15}), ("Potion duration", "S", "util", "pct", {"N": .30, "R": .20})]


def _cell(kind, v):
    if kind == "pct":
        return f"{v * 100:g}%"
    if kind == "atk":
        return "20–50% ATK ฐาน"
    if kind == "flat":
        return f"{v * 100:g}% ATK เฉลี่ย"
    if kind == "attr":
        return "1–3 → 7–15"
    if kind in ("hp", "regen"):
        return f"{v * 100:g}% HP เลเวล"
    if kind in ("mp", "mregen"):
        return f"{v * 100:g}% MP เลเวล"
    return f"{v * 100:g}% K"


Y = section(Y, "⑥ ค่า affix ในเกม ✔ ตกลง 2026-12-03 (ใช้ตามที่ทดสอบ) — ค่าสูงสุดของแต่ละชิ้น", "#5f3dc4")
_SL = ["W", "H", "A", "G", "B", "N", "R"]
_SN = {"W": "อาวุธ", "H": "หมวก", "A": "เกราะ", "G": "ถุงมือ", "B": "รองเท้า", "N": "สร้อย", "R": "แหวน"}
Y = table(40, Y, [("affix", 200), ("ฝั่ง", 90), ("กลุ่ม", 90)] + [(_SN[k], 150) for k in _SL],
          [[n, "prefix" if sd == "P" else "suffix", g] + [(_cell(k, m[x]) if x in m else "") for x in _SL] for n, sd, g, k, m in _CAT],
          "#5f3dc4", "#f3f0ff")
Y = table(40, Y, [("วิธีคิดค่า", 1430)], [
    ("% = ค่าสูงสุดที่ Lv 100 × (0.3 + 0.7 × ขั้นอาวุธ ÷ 20) · ต่ำสุด = 30% ของค่าสูงสุดในขั้นนั้น · สุ่ม = ต่ำ + ช่วง × สุ่ม² (ค่าสูงออกยาก)",),
    ("HP เลเวล = 100 + 20 × (Lv − 1) · MP เลเวล = 50 + 5 × (Lv − 1) · K = 60 + 6 × Lv · ATK ฐาน = ATK กลางของอาวุธขั้นนั้น · ใช้เลเวลของไอเทม",),
    ("ช่องข้อมูลของในเกมแสดง (min-max) ของขั้นนั้นหลังทุกบรรทัด · ฐานสุ่ม ±20% สุ่มเท่ากันทั้งช่วง · หน้า Status แสดงทุกสเตตัส (ตัวที่ยังไม่มีผล = สีจาง)",),
], "#5f3dc4", "#f3f0ff")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
