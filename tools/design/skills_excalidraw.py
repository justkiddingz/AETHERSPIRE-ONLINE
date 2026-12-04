"""
Excalidraw topic: the NEW skill design (user 2026-12-03: "all old skills deleted, design them again - names, cast motion,
one timing standard for every weapon, no damage numbers yet").  Status: DRAFT for the user to review.
Writes docs/skills_plan.excalidraw (merged into the one board by board_excalidraw.py).
Run: python tools/design/skills_excalidraw.py
"""
import json, os, random, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "skills_plan.excalidraw"))
EL = []
rnd = random.Random(23)
WARN = []


def vis(s):  # visible glyph count (Thai combining marks take no width)
    return sum(0 if unicodedata.combining(c) or unicodedata.category(c) == "Mn" else 1 for c in s)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": kw.get("sw", 2), "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": {"type": 3} if kw.get("round") else None,
         "seed": rnd.randrange(1 << 30), "version": 1, "versionNonce": rnd.randrange(1 << 30), "isDeleted": False,
         "boundElements": [], "updated": 1, "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#1e1e1e", sw=2):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke, round=True, sw=sw)


def text(x, y, s, size=16, color="#1e1e1e", maxw=None):
    lines = s.split("\n")
    if maxw:
        for l in lines:
            if vis(l) * size * 0.6 > maxw:
                WARN.append(f"too wide ({vis(l) * size * 0.6:.0f} > {maxw}): {l}")
    e = base("text", x, y, max(vis(l) for l in lines) * size * 0.6, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})
    return e


# ------------------------------------------------------------------ standard timing (identical for every weapon)
# slot, role, special effect, unlock mastery, cast seconds, cooldown, effect duration, target shape
STD = [
    ("S1", "โจมตีเดี่ยว #1", "ดาเมจล้วน", 1, 0.8, 4, "—", "เดี่ยว"),
    ("A1", "โจมตีหมู่ #1", "ดาเมจล้วน", 5, 1.2, 8, "—", "หมู่"),
    ("D1", "ป้องกัน #1", "บล็อก / หลบ", 8, 0.5, 12, "ค่าหลบ +80% 3 วิ", "ตัวเอง"),
    ("B1", "บัฟ #1", "เสริมพลัง", 10, 0.8, 30, "นาน 15 วิ", "ตัวเอง"),
    ("S2", "โจมตีเดี่ยว #2", "สตั๊น", 15, 1.0, 10, "สตั๊น 5 วิ", "เดี่ยว"),
    ("A2", "โจมตีหมู่ #2", "DoT", 20, 1.4, 14, "DoT 8 วิ", "หมู่"),
    ("B2", "บัฟ #2", "เสริมพลัง", 25, 1.0, 40, "นาน 20 วิ", "ตัวเอง"),
    ("D2", "ป้องกัน #2", "บล็อก / หลบ", 30, 0.5, 18, "ซ่อน/ล่อ 4-5 วิ", "ตัวเอง"),
    ("S3", "โจมตีเดี่ยว #3", "DoT", 35, 1.2, 12, "DoT 5 วิ ไกล · 10 วิ ใกล้", "เดี่ยว"),
    ("A3", "โจมตีหมู่ #3", "สตั๊นสั้น", 40, 1.6, 18, "สตั๊น 5 ไกล · 6 ใกล้", "หมู่"),
    ("B3", "บัฟ #3", "เสริมพลังสูงสุด", 45, 1.2, 50, "นาน 25 วิ", "ตัวเอง"),
]
STDI = {r[0]: r for r in STD}
MAGE_PERSIST = {"A1": 3.0, "A2": 5.0, "A3": 3.0}  # Staff / Grimoire AoE: the area lasts this long (their own duration)

# ================================================================== layout
PAGE_W = 3000
text(40, 75, "ร่างออกแบบ 2026-12-03 · ยังไม่ได้สร้างในเกม · ไม่มีตัวเลขดาเมจ/MP (ไว้ขั้นสมดุล) · รอผู้ออกแบบปรับแก้", 18, "#868e96")
text(40, 120, "มาตรฐานเดียวกันทุกอาวุธ: สกิลลำดับเดียวกัน = เวลาออกท่า / คูลดาวน์ / ระยะเวลาผล เท่ากัน (ต่างกันแค่ท่าทางและเอฟเฟกต์)", 24, "#1864ab")

# --- rule boxes
RY = 190
rect(40, RY, 1450, 300, "#e7f5ff", "#1971c2")
text(60, RY + 14, "กติกามาตรฐาน", 22, "#1864ab")
text(60, RY + 52,
     "• ทุกท่าแบ่งเป็น 3 ช่วงสัดส่วนเท่ากัน: เตรียม 50% → ปล่อย 10% → คืนท่า 40% (ของเวลาออกท่า)\n"
     "• 'เริ่มส่งผล' = จบช่วงเตรียม (จุดที่ดาเมจ/สตั๊น/บัฟเริ่มทำงาน)\n"
     "• ลำดับสกิล = ลำดับปลดล็อกของ Mastery (แผนหัวข้อ 2): S1 เริ่มต้น → A1 → D1 → B1 → S2 → A2 → B2 → D2 → S3 → A3 → B3\n"
     "• ปรับตามธนู+มีดคู่ (2026-12-05): สตั๊นเดี่ยว 5 วิ · สตั๊นหมู่ 5 วิ (ไกล) / 6 วิ (ใกล้) · DoT หมู่ 8 วิ · DoT เดี่ยว 5 วิ (ไกล) / 10 วิ (ใกล้) ติ๊กทุก 0.25 วิ\n"
     "• ป้องกันมีผลเฉพาะช่วงหน้าต่างป้องกัน · บัฟนับเวลาตั้งแต่เริ่มส่งผล\n"
     "• ผู้เล่นเลือกใช้ 3 โจมตี / 1 บัฟ / 1 ป้องกัน จาก 11 สกิลของอาวุธนั้น\n"
     "• Cast Speed / Combat Speed (สเตตัสในเกม) ยังย่นเวลาออกท่าได้ตามเดิม", 16, "#343a40", maxw=1400)

rect(1530, RY, 1430, 300, "#e3fafc", "#0c8599")
text(1550, RY + 14, "ข้อยกเว้น: สกิลหมู่ของสายเวท (Staff + Grimoire)", 22, "#0b7285")
text(1550, RY + 52,
     "• เวลาออกท่า (ท่าร่าย) ยังเป็นมาตรฐานเดียวกันเหมือนสายอื่น\n"
     "• แต่ 'พื้นที่เวท' ที่เกิดขึ้นอยู่ตามเวลาของมันเอง (ช่อง 'ผลอยู่') เช่น ฝนดาว 3 วิ · พายุหิมะ 5 วิ\n"
     "• ศัตรูที่เข้าพื้นที่ถูกผล (DoT/สตั๊น) ตามชนิดสกิลเหมือนเดิม — สตั๊นโดนครั้งเดียวต่อตัว\n"
     "• สกิลเดี่ยว / บัฟ / ป้องกัน ของสายเวทใช้เวลามาตรฐานตามปกติ\n"
     "• สายยิง (Bow) ไม่ใช่สายเวท: สกิลหมู่ใช้เวลามาตรฐาน\n"
     "• Spear = Spearmaster (อาวุธที่ 7 สาย DEX ยืนยัน 2026-12-04) · ชุดสกิลหอกเป็นร่าง รออนุมัติ", 16, "#343a40", maxw=1380)

# --- standard table
TY = RY + 340
text(40, TY, "ตารางมาตรฐาน (ใช้กับทุกอาวุธ)", 26, "#1864ab")
COLS = [("สล็อต", 60), ("บทบาท", 190), ("ผลพิเศษ", 190), ("ปลดที่ M", 90), ("เวลาออกท่า", 130), ("เตรียม/ปล่อย/คืนท่า", 260),
        ("เริ่มส่งผล", 120), ("คูลดาวน์", 110), ("ผลต่อเนื่อง", 330), ("เป้าหมาย", 130)]
TX = 40
tw = sum(w for _, w in COLS) + 20
rect(TX, TY + 50, tw, 50 + len(STD) * 44 + 10, "#f8f9fa", "#adb5bd")
x = TX + 12
for name, w in COLS:
    text(x, TY + 62, name, 17, "#495057", maxw=w - 6)
    x += w
for i, (slot, role, eff, unlock, cast, cd, dur, shape) in enumerate(STD):
    y = TY + 108 + i * 44
    bg = {"S": "#fff5f5", "A": "#fff9db", "D": "#e7f5ff", "B": "#ebfbee"}[slot[0]]
    rect(TX + 6, y - 4, tw - 12, 40, bg, "#dee2e6", 1)
    vals = [slot, role, eff, f"M{unlock}", f"{cast:.1f} วิ",
            f"{cast * .5:.2f} / {cast * .1:.2f} / {cast * .4:.2f} วิ", f"{cast * .5:.2f} วิ", f"{cd} วิ", dur, shape]
    x = TX + 12
    for (name, w), v in zip(COLS, vals):
        text(x, y + 4, v, 16, "#212529", maxw=w - 6)
        x += w

from skills_data import W, COMMON_SOUND

# --- weapon sections, stacked vertically, one per weapon, 4 columns per skill row
NL = chr(10)
WY = TY + 50 + 50 + len(STD) * 44 + 120
text(40, WY - 60, "สกิลของแต่ละอาวุธ (11 สกิล) — ชื่อ · ท่าทาง (อิง idle + ท่าตีธรรมดาจริง) · VFX 4 ขั้น · ลักษณะเสียง", 28, "#1864ab")
SW = 3000
BX, CX, DX = 250, 1010, 2240   # column x offsets inside a section
ROWH = 150
HDR = 410


def wrap(paras, width_px, size):
    per = max(10, int((width_px - 30) / (size * 0.6)))
    out = []
    for para in paras:
        cur = ""
        for ch in para:
            cur += ch
            if vis(cur) >= per:
                cut = max(cur.rfind(" "), cur.rfind("·"), cur.rfind(":"), cur.rfind(")"))
                if cut >= len(cur) * 0.5:
                    out.append(cur[:cut + 1].strip())
                    cur = cur[cut + 1:]
                else:
                    out.append(cur.strip())
                    cur = ""
        if cur.strip():
            out.append(cur.strip())
        out.append("")
    return NL.join(out).strip()


cy = WY
for w in W:
    H = HDR + 11 * ROWH + 20
    rect(40, cy, SW, H, w["bg"], w["fg"], 3)
    text(60, cy + 14, w["title"], 32, w["fg"], maxw=SW - 40)
    text(60, cy + 60, "โทนสี VFX: " + w["color"], 18, "#343a40", maxw=SW - 40)
    bw = (SW - 60 - 3 * 20) // 4
    boxes = [("IDLE (ท่ายืนปกติ)", [w["idle"]]), ("ท่าตีธรรมดา 3 ท่า", w["basic"]),
             ("VFX ตีธรรมดา (ฐานที่สกิลต้องเหนือกว่า)", w["basicfx"]),
             ("เสียงฐาน (โทนพื้นฐานของอาวุธ)", w["basicsnd"])]
    for bi, (bt, bl) in enumerate(boxes):
        bx = 60 + bi * (bw + 20)
        rect(bx, cy + 100, bw, 290, "#ffffff", w["fg"], 1)
        text(bx + 10, cy + 108, bt, 18, w["fg"], maxw=bw - 20)
        text(bx + 10, cy + 136, wrap(bl, bw, 14), 14, "#343a40")
    hy = cy + HDR - 8
    for off, name in ((12, "สกิล / เวลา"), (BX, "ท่าทางตัวละคร (เริ่มและจบที่ idle)"),
                      (CX, "VFX 4 ขั้น (ใหญ่/หนักกว่าตีธรรมดา)"), (DX, "ลักษณะเสียง (ร่าง)")):
        text(48 + off, hy - 6, name, 16, "#495057")
    for i, (slot, name, tag, motion, vfx, snd) in enumerate(w["skills"]):
        assert slot == STD[i][0], (w["key"], slot)
        _, role, eff, unlock, cast, cd, dur, shape = STD[i]
        y = cy + HDR + 18 + i * ROWH
        rect(48, y, SW - 16, ROWH - 8, "#ffffff", w["fg"], 1)
        x0 = 48
        text(x0 + 12, y + 8, slot + "  ·  M" + str(unlock), 17, w["fg"])
        text(x0 + 12, y + 32, name, 20 if vis(name) <= 15 else 16, "#212529", maxw=210)
        text(x0 + 12, y + 60, tag, 13, w["fg"], maxw=210)
        t = shape + " · ท่า " + format(cast, ".1f") + "s · ผล " + format(cast * .5, ".2f") + "s" + NL + "คูลดาวน์ " + str(cd) + "s"
        if w["mage"] and slot in MAGE_PERSIST:
            t += " · ผลอยู่ " + format(MAGE_PERSIST[slot], ".1f") + "s"
        elif dur != "—":
            t += NL + dur
        text(x0 + 12, y + 80, t, 12, "#868e96", maxw=215)
        text(x0 + BX, y + 8, NL.join(motion), 14, "#343a40", maxw=740)
        text(x0 + CX, y + 8, NL.join(vfx), 14, "#343a40", maxw=1210)
        text(x0 + DX, y + 8, snd, 14, "#5f3dc4", maxw=720)
    cy += H + 80

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for w_ in WARN:
    print("WARN:", w_)
print("wrote", OUT, len(EL), "elements,", len(WARN), "width warnings")
