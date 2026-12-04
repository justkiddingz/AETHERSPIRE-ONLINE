"""
Board topic: the STANDARD for status marks that orbit the head (user 2026-12-04 "เยี่ยม ใช้อันนี้เป็นมาตรฐาน").
One look per STATUS, shared by every weapon / skill that applies it. Blender: Assets/Blender/scripts/status_orbits.py
(scene StatusOrbits). Part of docs/aetherspire_board.excalidraw (tools/design/board_excalidraw.py).
Writes docs/status_marks.excalidraw.
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "status_marks.excalidraw"))
EL = []
rnd = random.Random(41)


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


text(40, 0, "สถานะรอบหัว — มาตรฐานกลางทุกอาวุธ ทุกสกิล", 30)
text(40, 50, "ตกลง 2026-12-04 · Blender: status_orbits.py (scene StatusOrbits) · ในเกมแล้ว (StatusMarksClient + ไอคอน HUD)", 18, "#868e96")

# ---- rules
RULES = [
    "1. 1 สถานะ = 1 รูป ใช้ร่วมกันทุกอาวุธ/สกิลที่ทำให้ติดสถานะนั้น (สกิลไม่ทำรูปสถานะของตัวเอง)",
    "2. ทุกชิ้นเป็นคู่: อันใหญ่ + อันเล็ก (55%) อยู่เฉียงขึ้นด้านบน (สูง 0.42) ไม่ทับกันทุกมุม (ยกเว้น Weaken = อันเดียว)",
    "3. ติดหลายสถานะ: ใช้วงเดียวกัน แบ่งเป็นช่วงต่อกัน ไม่วนทับ / ไม่ซ้อนชั้น (ซ้อนชั้นแล้วมุมกล้องเกมดูเหลื่อมกัน)",
    "   เรียงตามลำดับในตาราง (CC หนักก่อน → DoT) · สถานะละ 3 คู่ถ้าติดอย่างเดียว, 2 คู่ถ้าใช้วงร่วม · วงกว้างขึ้น+หมุนช้าลงเมื่อของเยอะ",
    "4. ดูออกทุกมุม: ไม่มีแผ่นพื้นหลัง · ทุกรายละเอียด (ไส้, รอยร้าว, แกน) ทะลุหน้า-หลัง · ชิ้นแบนหนาพอไม่บางเวลามองข้าง",
    "5. ขนาด: ไอคอนราว 0.6-0.8 studs (ICON 1.5) · วงรัศมี 1.25 studs · สูงจากหัว 0.75 studs · หมุน 1 รอบ / 2 วิ",
    "6. สไตล์: low-poly เหลี่ยม แบบเดียวกับเกม · สีอิ่ม มีจุดเรือง/ไฮไลต์ขาวเล็กๆ · ห้ามสีสถานะชนกัน",
    "8. กะพริบช้าๆ: ทุกชิ้นจางเข้า-ออกเบาๆ รอบละ 1.2 วิ (Transparency 0 → 0.55) ตลอดระยะสถานะ แล้วหายเมื่อหมดสถานะ",
    "10. ไอคอน HUD: เรนเดอร์จากโมเดลจริง (status_icons_3d.py) → แถบซ้ายล่าง (BuffBarClient, กรอบแดง = ติดลบ) + ป้ายบนหัวมอน · id ใน Shared.StatusIcons",
    "9. สถานะใหม่: เพิ่มแถวในตารางนี้ + ฟังก์ชันรูปใน status_orbits.py แล้วทำตามข้อ 1-6 + เรนเดอร์ไอคอน (ข้อ 10) · ให้ user ดูใน Blender ก่อนลงเกม",
]
rect(40, 100, 1480, 40 + len(RULES) * 30, "#fff9db", "#f08c00")
text(58, 112, "\n".join(RULES), 17, "#343a40")

# ---- table
COLS = [("สถานะ", 190), ("รูป", 430), ("สี", 230), ("การขยับ", 250), ("ใช้กับ / หมายเหตุ", 380)]
ROWS = [
    ("1 Stun มึน", "ดาว 5 แฉกเหลี่ยม + จุดขาว", "เหลือง", "หมุนรอบตัวเอง", "แทนดาวเหลืองเดิม + ลูกศรวนของ A3"),
    ("2 Freeze แช่แข็ง/ช้า", "เกล็ดหิมะ 6 แฉก มีกิ่ง", "ฟ้าน้ำแข็ง", "หมุนรอบตัวเอง", "ไม้เท้าน้ำแข็ง"),
    ("3 Root ตรึง", "โซ่ 3 ข้อ", "เงินเหล็ก", "แกว่งเบาๆ", "= Bound เดิม (Pinning Shot)"),
    ("4 Sleep หลับ", "Z หนาตัวเดียวต่อชิ้น ไส้ขาว (คู่เล็กใหญ่ = Zz)", "ฟ้าม่วง + ขาว", "ลอยขึ้นลง", "เผื่อสกิล INT"),
    ("5 Shock ช็อต", "สายฟ้าซิกแซกหนา ไส้ขาว (ไม่มีประกาย)", "ฟ้าไฟฟ้า", "สั่นกระตุก", "= Shocked เดิม (ธนูไม่ใช้)"),
    ("6 Curse คำสาป/กลัว", "กะโหลก ตาแดงเรือง ฟัน คิ้ว ควันม่วงบนหัว", "ม่วงดำ + แดง", "ลอยขึ้นลง", "สายมืด / Grimoire"),
    ("7 Weaken เกราะแตก", "โล่หนา 2 ซีก ขอบเงิน รอยร้าวแดงทะลุ เศษร่วง", "เหล็ก + แดงส้ม", "แกว่งเบาๆ", "อันเดียว ไม่มีคู่เล็ก"),
    ("8 Burn ไหม้", "เปลวไฟ 3 ชั้น ปลายหลัก + 2 แฉกข้าง", "แดงส้ม/ส้ม/เหลือง", "วูบวาบ (ขนาด)", "= Burning เดิม (ดาบไฟ)"),
    ("9 Poison พิษ", "ฟองกลมหลายขนาด + จุดขาว", "ม่วง", "ลอยขึ้นลง", "DoT พิษ"),
    ("10 Bleed เลือดไหล", "หยดเลือด หัวแหลมขึ้น + จุดขาว", "แดงเลือด", "หยดขึ้นลง", "S3 Serrated Arrow ฯลฯ"),
    ("11 Regen HP ฟื้นเลือด", "กากบาทแดงหนา ไส้แดงอ่อน (ไม่มีพื้นขาว)", "แดง", "ลอยออกจากตัว ขึ้นข้างบน", "ยาเลือด · ไม่วนหัว · แสงฟุ้งแดงรอบตัว"),
    ("12 Regen MP ฟื้นมานา", "ฟองกลมหลายขนาด + จุดขาว", "ฟ้า", "ลอยออกจากตัว ขึ้นข้างบน", "ยามานา · ไม่วนหัว · แสงฟุ้งฟ้ารอบตัว"),
]
X0, Y0 = 40, 140 + len(RULES) * 30 + 40
RH = 56
x = X0
for title, w in COLS:
    rect(x, Y0, w - 8, 46, "#e7f5ff", "#1971c2")
    text(x + 12, Y0 + 12, title, 18, "#1971c2")
    x += w
for r, row in enumerate(ROWS):
    y = Y0 + 54 + r * RH
    x = X0
    for c, (cell, (_, w)) in enumerate(zip(row, COLS)):
        rect(x, y, w - 8, RH - 8, "#f1f3f5" if c == 0 else "transparent", "#868e96")
        text(x + 12, y + 14, cell, 16, "#343a40")
        x += w

FY = Y0 + 54 + len(ROWS) * RH + 20
rect(X0, FY, 1480, 96, "#ebfbee", "#2f9e44")
text(X0 + 18, FY + 12,
     "ตัวอย่างวงร่วม: Stun+Poison+Bleed = ดาว ดาว | ฟอง ฟอง | หยด หยด (แต่ละอันมีคู่เล็ก) · Root+Burn = โซ่ โซ่ | ไฟ ไฟ\n"
     "ในเกม: ระบบกลางระบบเดียวอ่าน attribute สถานะของมอน/ผู้เล่น · ชิ้นแบน (ดาว, Z, โล่, สายฟ้า) หันหากล้องตลอด\n"
     "Regen (11-12): ลอยออกรอบตัว 1.1-1.5 studs จากอก-ขา ขึ้นไป 2.4 studs ใน 1.5 วิ · ตอนแรกถี่+ใหญ่ ใกล้หมดเวลาห่าง+เล็กลง = บอกเวลาที่เหลือ",
     17, "#2b8a3e")

json.dump({"type": "excalidraw", "version": 2, "source": "aetherspire", "elements": EL,
           "appState": {"viewBackgroundColor": "#ffffff"}, "files": {}}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print("wrote", OUT, len(EL))
