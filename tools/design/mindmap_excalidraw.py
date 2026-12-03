"""
Board topic 0: mind map of the WHOLE game - genre + every system and how play flows (user 2026-12-03).
✅ = in the game now · 🕓 = planned. Must match the game (feedback-one-excalidraw-board). Writes docs/mindmap.excalidraw.
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "mindmap.excalidraw"))

LEFT = [
    ("🗺 โลก / แผนที่", "#2f9e44", "#ebfbee", [
        "หอคอยไต่ขึ้น 7 ชั้น เดินต่อกันด้วยสะพาน (ไม่มีโหลดฉาก)",
        "ชั้น 0 Dawnhollow = เมืองปลอดภัย จุดเกิด ✅",
        "ชั้น 1 Verdant Glade (Lv 1–15) ✅ · ชั้น 2–7 🕓",
        "ประตูชั้นถัดไปเปิดเมื่อชนะบอสชั้นนั้น ✅",
        "วาร์ป E: ต้องเดินไปค้นพบแท่นก่อน ✅",
        "กลางวัน / กลางคืน 20 นาที · เพลงตามชั้น ✅",
        "แคมป์ไฟฟื้น HP / MP + เขตปลอดมอน ✅",
    ]),
    ("🧍 ตัวละคร", "#1971c2", "#e7f5ff", [
        "เมนูเลือกตัวละคร → PLAY ✅ (ฟรี 1 ช่อง)",
        "Lv 1–100 · EXP ×2 ต่อชั้น (รวม ≈ 216 ชม.) ✅",
        "STR / DEX / INT +2 แต้ม/เลเวล = เงื่อนไขใส่ของ ✅ + พลังนิดหน่อย 🕓",
        "Passive tree (P) แบบ POE2 ✅ ทดสอบ (ฟรี)",
        "ตู้เสื้อผ้า / สกิน (U) ✅",
        "Weapon Mastery 1–50 ปลดล็อคสกิล 🕓",
    ]),
    ("⚔ ต่อสู้", "#e03131", "#fff5f5", [
        "คลิกขวาเดิน (หาทางเอง) · คลิกซ้ายล็อคเป้า · X ยกเลิก ✅",
        "Q Dash หลบ (มีช่วงอมตะ) ✅",
        "อาวุธ 7: ดาบใหญ่ หอก ธนู ดาบโล่ สมุด คทา ดาบสั้นคู่",
        "ตีธรรมดาครบ ✅ · สกิล 11 ท่า: ดาบใหญ่ + ธนู ✅ อื่น 🕓",
        "ธาตุ 5: Physical Fire Thunder Wind Frost ✅",
        "คริ · Attack / Combat / Cast speed ✅",
        "ตัวเลขดาเมจแยกธาตุ + TOTAL บนหัวมอน ✅",
    ]),
]
RIGHT = [
    ("👹 มอนสเตอร์ + บอส", "#e8590c", "#fff4e6", [
        "ชั้น 1: 8 ชนิด 4 โซน สุ่มเลเวลตามโซน ✅",
        "ไล่ตามแค่ในโซน · หลุดระยะ 60 → กลับจุดเกิด ✅",
        "บอสท้ายชั้น · เกิดใหม่ 15 นาที ✅ (Grovewarden)",
        "ชั้น 2–7: 8 ชนิด + บอส ต่อชั้น 🕓 (หัวข้อ 5)",
    ]),
    ("🎁 รางวัล / แบ่งของ", "#f08c00", "#fff9db", [
        "EXP ตาม % ดาเมจของตัวเอง ✅",
        "เลเวลเกินโซน EXP ×0.5 · ชั้นยังไม่ปลดล็อค ดาเมจ 10% ไม่ได้อะไร ✅",
        "ทอง + ของ: ดรอป 1 รอบ → คนดาเมจมากสุด ✅",
        "บอส: ทุกคนที่ดาเมจ ≥ 5% ได้ EXP / ทองหาร / สุ่มของ ✅",
        "ถุงของมีชื่อไอเทม · [V] เก็บ · หาย 3 นาที ✅",
    ]),
    ("🎒 ไอเทม + คราฟ", "#7048e8", "#f3f0ff", [
        "กระเป๋า: ล็อค / ลบหลายชิ้น / ลากทิ้ง ✅",
        "ฐานทุกเลเวล 1–100 · ใส่ได้ตาม Lv + STR/DEX/INT ✅",
        "ความหายากนับจาก affix: Normal / Magic / Rare ✅",
        "หินคราฟ 11 ชนิด (เพิ่ม / ลบ / เปลี่ยน / Corrupt) 🕓",
        "ยา HP / MP ✅ · ยา EXP ×1.5 15 นาที 🕓",
        "วัตถุดิบ 1 ชนิดต่อมอน (ไว้คราฟยา) 🕓",
    ]),
    ("🤖 AUTO hunt (G)", "#0c8599", "#e3fafc", [
        "วงระยะ · STAY / FOLLOW · เลือกสกิล + เก็บ MP % ✅",
        "ไม่แย่งมอนคนอื่น · ไม่ตีมอนชั้นที่ยังล็อค ✅",
        "รองรับปาร์ตี้ 🕓",
    ]),
    ("👥 ผู้เล่นด้วยกัน", "#5f3dc4", "#f3f0ff", [
        "ปาร์ตี้ 4 คน: EXP รวม 130/160/200% หาร 🕓",
        "โหมดของ: ของใครของมัน / สุ่ม · ทองหารเท่า 🕓",
        "PvP (อนาคต · ใช้สเตตัสเดียวกับ PvE · ของ + บิลด์ → PvP) 🕓",
        "ยังไม่ทำ: เทรด · ตลาด · กิลด์",
    ]),
    ("💎 รายได้ + UI", "#a61e4d", "#fff0f6", [
        "ขายของแต่งตัว (สกินเรืองแสง ปีก) · ไม่ pay-to-win 🕓",
        "ช่องตัวละครเพิ่มด้วย Robux 🕓",
        "HUD · Settings (O) · F ยืนยันทุกหน้าต่าง ✅",
    ]),
]

EL = []
rnd = random.Random(7)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": kw.get("sw", 2), "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": {"type": 3} if kind == "rectangle" else None,
         "seed": rnd.randrange(1 << 30), "version": 1, "versionNonce": rnd.randrange(1 << 30), "isDeleted": False,
         "boundElements": [], "updated": 1, "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg, stroke, sw=2):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke, sw=sw)


def text(x, y, s, size=16, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


def arrow(x1, y1, x2, y2, color):
    e = base("arrow", x1, y1, x2 - x1, y2 - y1, stroke=color, sw=2)
    e.update({"points": [[0, 0], [x2 - x1, y2 - y1]], "lastCommittedPoint": None, "startBinding": None,
              "endBinding": None, "startArrowhead": None, "endArrowhead": "arrow"})


BW, LH, GAP = 640, 21, 30
CX, CW = 760, 560           # centre box x / width
LX, RX = 40, CX + CW + 120  # branch columns


def branch_h(items):
    return 56 + len(items) * LH + 16


def column(x, branches, side):
    total = sum(branch_h(b[3]) for b in branches) + GAP * (len(branches) - 1)
    return total


TOTAL_H = max(column(LX, LEFT, "L"), column(RX, RIGHT, "R"))
Y0 = 90
text(40, 0, "แผนผังระบบเกม Aetherspire Online", 30)
text(40, 46, "✅ = มีในเกมแล้ว · 🕓 = วางแผนไว้ · รายละเอียดแต่ละเรื่องอยู่ในหัวข้อ 1–7 ทางขวา", 17, "#868e96")

# centre
CH = 380
CY = Y0 + TOTAL_H / 2 - CH / 2
rect(CX, CY, CW, CH, "#212529", "#212529", 3)
text(CX + 24, CY + 22, "AETHERSPIRE ONLINE", 30, "#ffd43b")
text(CX + 24, CY + 72,
     "แนว: Action MMORPG บน Roblox\n"
     "มุมกล้องเอียงจากบน · คลิกเดินแบบ MOBA\n"
     "ไต่หอคอย 7 ชั้น ชั้นละธีม ชนะบอสเพื่อขึ้นชั้นถัดไป\n"
     "ฟาร์มมอน → เลเวล → ของ + ทอง → แต่งบิลด์\n"
     "ไอเทม + Passive tree แบบ POE2 (ง่ายกว่า)\n"
     "อาวุธ 7 สาย · STR / DEX / INT\n"
     "เล่นคนเดียวได้ · ปาร์ตี้เร็วกว่า · มี AUTO\n"
     "สไตล์ Low-poly แบบอนิเมะ",
     18, "#f8f9fa")
# loop strip under centre
LY = CY + CH + 30
rect(CX, LY, CW, 120, "#fff9db", "#f08c00")
text(CX + 18, LY + 12, "วงจรการเล่นหลัก", 18, "#e67700")
text(CX + 18, LY + 44, "ตีมอน → EXP / ของ / ทอง → ใส่ของ + อัป Passive\n→ ตีมอนโซนสูงขึ้น → ชนะบอส → ปลดล็อคชั้นถัดไป ↺", 16, "#495057")


def draw(x, branches, side):
    y = Y0
    for title, col, bg, items in branches:
        h = branch_h(items)
        rect(x, y, BW, h, bg, col)
        rect(x, y, BW, 44, col, col)
        text(x + 14, y + 11, title, 20, "#ffffff")
        text(x + 14, y + 56, "\n".join("• " + i for i in items), 15, "#343a40")
        ty = y + 22
        if side == "L":
            arrow(CX, CY + CH / 2, x + BW + 4, ty, col)
        else:
            arrow(CX + CW, CY + CH / 2, x - 4, ty, col)
        y += h + GAP


draw(LX, LEFT, "L")
draw(RX, RIGHT, "R")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
