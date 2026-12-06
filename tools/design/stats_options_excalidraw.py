"""
Board topic 7: every stat that exists or is planned, so the user can pick the AFFIX pool per SLOT
(user 2026-12-03: one tick column per slot - weapon, helmet, armor, gloves, boots, necklace, ring).
Sources: game Shared.Items.StatOrder (live stats), Sheet "Stats (แผน)", passive_tree.py STATS.
Locked rule: prefix = damage / elements / conversion, suffix = speed / crit / defence / attributes.
Green ✔ cells = slots the user decided one stat at a time (2026-12-03).
Writes docs/stats_options.excalidraw (merged by board_excalidraw.py).
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "stats_options.excalidraw"))

OK, PLAN, NOSYS = "✅ ใช้ได้", "🕓 แผน", "✗ ยังไม่มีระบบ"
SLOTS = [("W", "อาวุธ"), ("H", "หมวก"), ("A", "เกราะ"), ("G", "ถุงมือ"), ("B", "รองเท้า"), ("N", "สร้อย"), ("R", "แหวน")]
# group, stat, kind, status, side, suggested slots (letters from SLOTS), note
ELEM = ["Fire", "Thunder", "Wind", "Frost"]
# group, stat, kind, status, side, suggested slots, floor (min), cap (max), note
# Caps agreed 2026-12-03: FIXED for the whole game (no passive raises them), crit 75%, move +50%.
ROWS = [
    ("โจมตี", "Attack (ATK)", "ค่าคงที่", OK, "prefix", "W", "0", "—", "อาวุธเท่านั้น · สุ่ม ≈20–50% ของ ATK ฐาน (ไม่ถึงครึ่ง)"),
    ("โจมตี", "Physical damage", "%", OK, "prefix", "WGR", "0", "—", "ถุงมือได้ค่าน้อยกว่าอาวุธ"),
    ("โจมตี", "Magic damage", "%", PLAN, "prefix", "WGR", "0", "—", "Staff / Grimoire · โดนเกราะเหมือนกายภาพ"),
] + [("โจมตี", f"{e} damage", "ค่าคงที่", OK, "prefix", "WR", "0", "—", "ไม่โดนเกราะ · โดนต้านธาตุ") for e in ELEM] + [
    ("โจมตี", f"{e} damage", "%", PLAN, "prefix", "WR", "0", "—", "ต้องมีดาเมจธาตุนั้นก่อน") for e in ELEM] + [
    ("โจมตี", "แปลงดาเมจ Physical → ธาตุ", "%", PLAN, "Passive", "", "0", "100%", "ไม่เป็น affix · มาจาก Passive เท่านั้น"),
    ("โจมตี", "Status chance (โอกาสติดสถานะ)", "%", PLAN, "suffix", "WR", "0", "75%", "สถานะมาจากสกิลโจมตี"),
    ("หักล้าง", "Armor penetration → หัก Defense", "% แต้ม", PLAN, "prefix", "NR", "0", "30%", "หักเกราะให้ทั้งกายภาพ + เวท"),
] + [("หักล้าง", f"{e} penetration → หักต้าน{e}", "% แต้ม", PLAN, "prefix", "NR", "0", "30%", "มอนชั้น 2–7 / ผู้เล่น (PvP)") for e in ELEM] + [
    ("หักล้าง", "Accuracy (ความแม่น) → หัก Evasion", "% แต้ม", PLAN, "prefix", "WGNR", "0", "25%", "ใช้ได้แค่ PvP (มอนไม่หลบ)"),
    ("หักล้าง", "Ward Break → ตีโล่ Ward แรงขึ้น", "%", PLAN, "prefix", "WNR", "0", "+100%", "ใช้ได้แค่ PvP (มอนไม่มีโล่)"),
    ("คริ", "Crit rate", "%", OK, "suffix", "WGN", "0", "100%", "✅ เพดาน 100% ในเกมแล้ว"),
    ("คริ", "Crit damage", "%", OK, "suffix", "WGN", "50% (×1.5)", "200% (×3)", "ไม่มีหักล้าง · ค่าในเกม = ตัวคูณ − 1"),
    ("ความเร็ว", "Attack speed (ตีธรรมดา)", "%", OK, "suffix", "WGR", "−50%", "+200%", "โดนทำช้า = ลบ %"),
    ("ความเร็ว", "Combat speed (สกิลกายภาพ)", "%", OK, "suffix", "WGNR", "−50%", "+50%", "โดนทำช้า = ลบ %"),
    ("ความเร็ว", "Cast speed (สกิลเวท)", "%", OK, "suffix", "WGNR", "−50%", "+100%", "+100% = ร่ายทันที"),
    ("ความเร็ว", "Cooldown reduction", "%", OK, "suffix", "WGN", "0", "40%", "✅ เพดานในเกมแล้ว"),
    ("ความเร็ว", "Move speed", "ค่าคงที่ / %", OK, "prefix", "B", "−50% (4.5)", "+50% (13.5)", "ฐาน 9 · ยังไม่มีเพดานในเกม"),
    ("ป้องกัน", "Max HP", "ค่าคงที่", OK, "prefix", "HANR", "—", "—", "โตตามเลเวล + ของ"),
    ("ป้องกัน", "Defense (DEF)", "ค่าคงที่", OK, "prefix", "HAGBN", "0", "ลด 75%", "ไม่ลดดาเมจธาตุ (แผน)"),
    ("ป้องกัน", "Evasion (หลบ)", "ค่าคงที่", NOSYS, "prefix", "HAGBN", "0", "50%", "ชุด DEX = base stat"),
    ("ป้องกัน", "Aether Ward", "ค่าคงที่", NOSYS, "prefix", "HAGB", "0", "—", "ชุด INT = base stat"),
] + [("ป้องกัน", f"{e} resistance (ต้าน{e})", "%", NOSYS, "suffix", "HAGBR", "0", "75%", "มอนชั้น 2–7 ตีธาตุ") for e in ELEM] + [
    ("ป้องกัน", "Crit resistance → หัก Crit rate", "%", NOSYS, "suffix", "NR", "0", "—", "หักแค่โอกาสคริ · PvP"),
    ("ป้องกัน", "Status resistance → ลดเวลาติดสถานะ", "%", OK, "suffix", "HAGB", "0", "50%", "✅ ใช้จริง 2026-12-05 (สตั๊นผู้เล่น) · บัฟสกิลคิดแยกนอกเพดาน"),
    ("ฟื้นฟู", "Max MP", "ค่าคงที่", OK, "prefix", "HANR", "—", "—", ""),
    ("ฟื้นฟู", "HP regen / วิ", "ค่าคงที่", PLAN, "suffix", "HAN", "0", "20% Max/วิ", "รวมทุกแหล่ง"),
    ("ฟื้นฟู", "MP regen / วิ", "ค่าคงที่", PLAN, "suffix", "HANR", "0", "20% Max/วิ", "รวมทุกแหล่ง"),
    ("ฟื้นฟู", "Lifesteal (ดูดเลือดจากดาเมจ)", "%", PLAN, "Passive", "", "0", "10%", "ไม่เป็น affix · Passive / สกิลเท่านั้น"),
    ("คุณสมบัติ", "STR / DEX / INT", "แต้ม", OK, "prefix", "R", "—", "—", "แหวนเท่านั้น · เพิ่มพลังนิดหน่อย (ดูกติกา)"),
    ("ยูทิลิตี้", "Gold find (ทองเพิ่ม)", "%", PLAN, "prefix", "NR", "0", "+100%", "ค่อยคิดค่า"),
    ("ยูทิลิตี้", "Item find (โอกาสดรอป)", "%", PLAN, "suffix", "NR", "0", "+100%", "ค่อยคิดค่า"),
    ("ยูทิลิตี้", "Potion duration (ยาอยู่นานขึ้น)", "%", PLAN, "suffix", "NR", "0", "+100%", "ยาที่มีเวลา เช่น EXP ×1.5"),
]
GROUP_BG = {"โจมตี": "#fff5f5", "คริ": "#fff4e6", "ความเร็ว": "#e7f5ff", "ป้องกัน": "#ebfbee", "ฟื้นฟู": "#e6fcf5",
            "คุณสมบัติ": "#f3f0ff", "หักล้าง": "#fff0f6", "ยูทิลิตี้": "#f8f9fa"}
STATUS_COL = {OK: "#2b8a3e", PLAN: "#1864ab", NOSYS: "#c92a2a"}
SUGGEST_BG = "#8ce99a"  # decided by the user 2026-12-03

EL = []
rnd = random.Random(53)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": kw.get("sw", 1), "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": None, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#adb5bd", sw=1):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke, sw=sw)


def text(x, y, s, size=16, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


SW = 76  # slot column width
COLS = [("กลุ่ม", 100), ("สเตตัส", 330), ("ชนิด", 100), ("ในเกม", 150), ("ฝั่ง", 80), ("พื้น", 100), ("เพดาน", 110)] + \
       [(name, SW) for _, name in SLOTS] + [("หมายเหตุ", 380)]
TOTAL = sum(w for _, w in COLS)
GAPX = 80
X0 = 40

text(X0, 0, "สเตตัสทั้งหมด → เลือก affix แยกตามช่องใส่", 30)
text(X0, 48, "affix แต่ละตัวออกได้ในชิ้นไหน (ตกลงครบ 45 ตัวแล้ว 2026-12-03)", 17, "#868e96")
rect(X0, 82, 30, 24, SUGGEST_BG, "#495057")
text(X0 + 40, 84, "= ✔ ช่องที่ตกลงแล้ว (user 2026-12-03 ไล่ทีละตัว) · ฝั่ง Passive / base = ไม่เป็น affix", 16, "#495057")

# base-stat box
rect(X0, 122, TOTAL * 2 + GAPX, 118, "#f8f9fa", "#adb5bd")
text(X0 + 16, 134, "Base stat (ติดมากับของทุกชิ้น ไม่ใช่ affix) — ตกลงไว้แล้ว", 18, "#343a40")
text(X0 + 16, 166, "อาวุธ: ATK · ความเร็วโจมตี · โอกาสคริ · เลเวลขั้นต่ำ · STR/DEX/INT ขั้นต่ำ\n"
     "ชุด: STR = Defense · DEX = Evasion · INT = Aether Ward (ชื่อเสนอ) · เลเวลขั้นต่ำ · STR/DEX/INT ขั้นต่ำ\n"
     "STR / DEX / INT = เงื่อนไขใส่ของ + เพิ่มพลังนิดหน่อย (ดูกติกา) · ค่าป้องกันหลักมาจากชุด", 15, "#495057")

RH = 34



def table(x0, y0, title, color, rows):
    """one table: header band + column heads + rows; returns bottom y"""
    rect(x0, y0, TOTAL, 46, color, color)
    text(x0 + 12, y0 + 11, title, 20, "#ffffff")
    y = y0 + 46
    x = x0
    for c, (name, w) in enumerate(COLS):
        hb = "#5f3dc4" if 7 <= c < 7 + len(SLOTS) else "#c92a2a" if c in (5, 6) else "#343a40"
        rect(x, y, w, 38, hb, hb)
        text(x + 8, y + 10, name, 15 if hb == "#5f3dc4" else 16, "#ffffff")
        x += w
    y += 38
    for g, stat, kind, st, side, sug, lo, hi, note in rows:
        x = x0
        vals = [g, stat, kind, st, side, lo, hi] + [None] * len(SLOTS) + [note]
        for c, (val, (_, w)) in enumerate(zip(vals, COLS)):
            if val is None:  # slot cell
                letter = SLOTS[c - 7][0]
                rect(x, y, w, RH, SUGGEST_BG if letter in sug else GROUP_BG[g])
                if letter in sug:
                    text(x + w / 2 - 6, y + 8, "✔", 16, "#2b8a3e")
            else:
                rect(x, y, w, RH, GROUP_BG[g])
                col = STATUS_COL.get(val, "#1e1e1e") if c == 3 else "#c92a2a" if c in (5, 6) else "#1e1e1e"
                text(x + 8, y + 9, str(val), 14 if c == len(COLS) - 1 else 15, col)
            x += w
        y += RH
    return y


PRE = [r for r in ROWS if r[4] == "prefix"]
SUF = [r for r in ROWS if r[4] == "suffix"]
NON = [r for r in ROWS if r[4] not in ("prefix", "suffix")]
Y0 = 264
y1 = table(X0, Y0, f"PREFIX ({len(PRE)}) · ค่าหลัก", "#c92a2a", PRE)
y2 = table(X0 + TOTAL + GAPX, Y0, f"SUFFIX ({len(SUF)}) · ตัวปรับ", "#1864ab", SUF)
y3 = table(X0 + TOTAL + GAPX, y2 + 40, f"ไม่เป็น affix ({len(NON)}) · ค่าฐาน / Passive / สกิล", "#495057", NON)
Y = max(y1, y3)
Y += 24
rect(X0, Y, TOTAL * 2 + GAPX, 514, "#fff9db", "#f08c00")
text(X0 + 16, Y + 12,
     "กติกาพื้น / เพดาน (ตกลง 2026-12-03)\n"
     "• ฝั่ง: prefix = ค่าหลัก (ดาเมจ ธาตุ เจาะ Accuracy Ward Break · HP MP Defense Evasion Ward · Move speed · STR/DEX/INT · Gold find) · suffix = ตัวปรับ (คริ ความเร็ว ต้าน ฟื้นฟู Status ดรอป เวลายา)\n"
     "• ค่าต่อชิ้น (✔ ตกลง): ชิ้นหลักได้ค่าเต็ม ชิ้นอื่นได้น้อยลง (คราฟยากขึ้น) · Defense / Evasion / Ward เกราะ 100% · หมวก ถุงมือ รองเท้า 50% · สร้อย 40% · สายโจมตีบนถุงมือ ≈ 50% ของอาวุธ\n"
     "• STR / DEX / INT (แหวน prefix · ✔ ตกลง): STR +1 Max HP/แต้ม · INT +0.25 Max MP/แต้ม · DEX +0.5 Stamina/แต้ม + Dash คูลดาวน์ −0.1 วิ ต่อ 50 แต้ม (ลดได้ไม่เกิน 0.5 วิ · Dash 4 วิ → ไม่ต่ำกว่า 3.5)\n"
     "• คุม 3 ชั้น: ① ช่วงค่า affix ต่อชิ้นตามเลเวลไอเทม ② เพดานรวมตัวละคร (ของ + Passive + บัฟ) เกินแล้วไม่มีผล ③ พื้น = โดนดีบัฟ / เจาะแล้วไม่ต่ำกว่านี้\n"
     "• เพดานตายตัวทั้งเกม: Passive / Keystone เพิ่มเพดานไม่ได้ · — = ไม่มีเพดาน (คุมด้วยช่วงค่า affix)\n"
     "• มอน: เกราะ 0–35% (บอส 50%) ลดแค่ Physical ✅ · ต้านธาตุ −30% (แพ้ธาตุ) ถึง 50% · ชั้น 1 ไม่มีธาตุ\n"
     "• หักล้าง = ลบแต้มตรงๆ: เกราะ 35% − เจาะ 15% = 20% · ลดได้ถึง 0 เท่านั้น · ต่อชิ้น 3–15% · เพดานหักล้าง ต่ำกว่าเพดานป้องกันเสมอ\n"
     "• หักล้าง: Defense ← Armor pen · Evasion ← Accuracy · Ward ← Ward Break · ต้านธาตุ ← Elemental pen · ต้านคริ ← Crit rate · เวลาติดสถานะ ← Status resistance\n"
     "• ไม่มีหักล้าง (คุมด้วยเพดานอย่างเดียว): Crit damage ≤ 200% (×3) · Lifesteal ≤ 10% (สกิล / Passive เท่านั้น) · Attack / Combat / Cast / Move speed\n"
     "• โดนทำช้า (สกิล / Chill) = ลบ % ตรงๆ จากค่าของคนที่โดน ณ ตอนนั้น เช่น เดินช้าลง 10% · ไม่ต่ำกว่าพื้น −50%\n"
     "• ช่องโหว่แต่ละสาย: Defense ไม่ลดดาเมจธาตุ (ใช้ต้านธาตุ) · Evasion หลบท่ามอน/บอสที่มีวงเตือนไม่ได้ · Ward โดนดาเมจต่อเนื่องทะลุโล่ + โดนรุมโล่ไม่ฟื้น\n"
     "• Block ไม่ใช่สเตตัส (ไม่มี affix / ไม่มีโอกาส %): เป็นผลของสกิลเท่านั้น เช่น สกิลบล็อก = ไม่โดนดาเมจช่วงสั้นๆ มีคูลดาวน์ · เจาะเกราะไม่หักล้าง Block\n"
     "• PvP (อนาคต): สเตตัสเดียวกับ PvE · ดาเมจระหว่างผู้เล่น ×0.5 · สกิลผู้เล่นไม่มีวงเตือน (ตอนนี้เปิดไว้ทดสอบ = Debug.ShowHitboxes) · มอนใช้ค่าหักล้างได้เหมือนผู้เล่น\n"
     "• ต้องแก้ในเกมตอนทำ affix: Move speed ใส่เพดาน +50% (13.5) / พื้น −50% (4.5) จากฐาน 9\n"
     "• Passive tree ก็ให้ % อยู่แล้ว → affix ซ้ำกันมากเกินบิลด์จะแรงเกิน · ✗ ยังไม่มีระบบ = เลือกแล้วต้องสร้างระบบก่อน",
     15, "#495057")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
