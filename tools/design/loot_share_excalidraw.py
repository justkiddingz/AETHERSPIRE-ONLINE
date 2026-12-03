"""
Board topic: who gets EXP / gold / items / mastery when several players hit one monster (user 2026-12-03).
Part of docs/aetherspire_board.excalidraw (tools/design/board_excalidraw.py). Writes docs/loot_share.excalidraw.
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "loot_share.excalidraw"))
EL = []
rnd = random.Random(23)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": {"type": 3}, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg, stroke):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke)


def text(x, y, s, size=18, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True, "roundness": None})


text(40, 0, "หลายคนตีมอนตัวเดียวกัน — ใครได้อะไร", 30, "#1e1e1e")
text(40, 50, "ตกลง 2026-12-03 · ✅ = ใช้ในเกมแล้ว · 🕓 = รอระบบปาร์ตี้ / mastery", 18, "#868e96")

# ---- table: rows = reward, columns = situation
COLS = [("ตีคนเดียว / คนนอกปาร์ตี้ ✅", "#e7f5ff", "#1971c2"),
        ("ในปาร์ตี้ (สูงสุด 4) 🕓", "#ebfbee", "#2f9e44"),
        ("บอส ✅", "#fff4e6", "#e8590c")]
ROWS = [
    ("EXP", ["ทุกคนได้ตาม % ดาเมจ\nของตัวเอง\n(A ตี 70% → ได้ 70%)",
             "EXP รวม 130 / 160 / 200%\nหารเท่ากันทุกคน\n(แค่อยู่ชั้นเดียวกัน ไม่ต้องตี)",
             "ได้เต็มทุกคน\nที่ดาเมจ ≥ 5%"]),
    ("ทอง", ["คนที่ดาเมจมากสุด\nได้ทั้งหมด",
             "ถุงเดียว หารเท่ากัน\nทุกคนในระยะ 120 studs\n(ทุกโหมด)",
             "หารเท่ากันในคน\nที่ดาเมจ ≥ 5%"]),
    ("ไอเทม", ["ดรอป 1 รอบต่อตัว\nคนที่ดาเมจมากสุดได้",
               "ดรอป 1 รอบ โอกาส ×1.3/×1.6/×2\nของใครของมัน: คนดาเมจมากสุดได้\nสุ่ม: สุ่มเข้าคนในระยะ 120",
               "ดรอป 1 รอบ\nสุ่มเข้าตัวคนที่ดาเมจ ≥ 5%\n(อยากได้หมด = ตีคนเดียว)"]),
    ("Mastery 🕓", ["คนที่ดาเมจมากสุด\nได้ 1 ตัว",
                    "ต้องตีโดนอย่างน้อย 1 ครั้ง",
                    "นับ 50 ตัว\nถ้าดาเมจ ≥ 5%"]),
]
X0, Y0, HW, CW, HH, RH = 40, 110, 170, 420, 60, 130
for c, (title, bg, st) in enumerate(COLS):
    x = X0 + HW + c * CW
    rect(x, Y0, CW - 10, HH, bg, st)
    text(x + 16, Y0 + 18, title, 20, st)
for r, (name, cells) in enumerate(ROWS):
    y = Y0 + HH + 10 + r * RH
    rect(X0, y, HW - 10, RH - 10, "#f1f3f5", "#868e96")
    text(X0 + 16, y + 40, name, 22, "#343a40")
    for c, cell in enumerate(cells):
        x = X0 + HW + c * CW
        rect(x, y, CW - 10, RH - 10, "transparent", COLS[c][2])
        text(x + 16, y + 14, cell, 17, "#343a40")

# ---- rules that sit on top of every cell
FY = Y0 + HH + 10 + len(ROWS) * RH + 20
W = HW + 3 * CW - 10
rect(X0, FY, W, 190, "#fff5f5", "#e03131")
text(X0 + 18, FY + 12, "กติกาที่ใช้ซ้อนทุกช่อง", 22, "#c92a2a")
text(X0 + 18, FY + 52,
     "• ดาเมจเกินเลือดที่เหลือไม่นับ (ตีตัวเหลือ 5 HP แรง 500 = นับ 5) ✅\n"
     "• เลเวลเกินโซน → EXP ของส่วนตัวเอง × 50% ✅\n"
     "• คนเลเวลเกินชั้นมาช่วยตี → เขาได้แค่ส่วน % ดาเมจของตัวเอง (× 50% เกินโซน) คนอื่นไม่ได้ส่วนของเขา ✅\n"
     "• ชั้นที่ยังไม่ปลดล็อค → ดาเมจ 10% ไม่ได้อะไรเลย ✅",
     17, "#343a40")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
