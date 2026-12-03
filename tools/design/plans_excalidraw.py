"""\nExcalidraw summary of the agreed (not built) plans: weapon mastery + party system (user 2026-12-03).\nSource of truth: Sheet tabs "Mastery (แผน)" / "Party (แผน)". Run: python tools/design/plans_excalidraw.py\nWrites docs/plans_mastery_party.excalidraw (open at https://excalidraw.com -> Open).\n"""
import json, os, random, sys

PART = sys.argv[1] if len(sys.argv) > 1 else "mastery"   # "mastery" | "party" (separate board topics)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", f"plan_{PART}.excalidraw")
OUT = os.path.normpath(OUT)
EL = []
rnd = random.Random(11)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": kw.get("sw", 2), "strokeStyle": "solid", "roughness": 1, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": {"type": 3} if kw.get("round") else None,
         "seed": rnd.randrange(1 << 30), "version": 1, "versionNonce": rnd.randrange(1 << 30), "isDeleted": False,
         "boundElements": [], "updated": 1, "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#1e1e1e"):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke, round=True)


def text(x, y, s, size=18, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})
    return e


def arrow(x1, y1, x2, y2, color="#1e1e1e"):
    e = base("arrow", x1, y1, x2 - x1, y2 - y1, stroke=color)
    e.update({"points": [[0, 0], [x2 - x1, y2 - y1]], "lastCommittedPoint": None, "startBinding": None,
              "endBinding": None, "startArrowhead": None, "endArrowhead": "arrow"})


def box(x, y, w, h, title, body, bg, stroke, tcolor, size=18):
    rect(x, y, w, h, bg, stroke)
    text(x + 18, y + 12, title, 22, tcolor)
    text(x + 18, y + 50, body, size, "#343a40")



# =============================================================== MASTERY
if PART == "mastery":
  text(40, 75, "ตกลงแล้ว 2026-12-03 · ยังไม่ได้สร้างในเกม · ตัวเลขละเอียดใน Sheet แท็บ \"Mastery (แผน)\"", 18, "#868e96")
  text(40, 130, "Weapon Mastery (แยกต่ออาวุธ, เลเวล 1 → 50, นับจากจำนวนมอนที่ฆ่า)", 28, "#5f3dc4")
  # timeline
  TX, TY, TW = 70, 320, 1500
  base("line", TX, TY, TW, 0, stroke="#adb5bd", sw=4).update(
      {"points": [[0, 0], [TW, 0]], "lastCommittedPoint": None, "startBinding": None, "endBinding": None,
       "startArrowhead": None, "endArrowhead": None})
  STEPS = [(1, "โจมตีเดี่ยว #1\n(เริ่มต้นทุกสาย)"), (5, "โจมตีหมู่ #1"), (8, "ป้องกัน #1"), (10, "บัฟ #1"),
           (15, "★ โบนัสขั้น 1\nเดี่ยว #2 (สตั๊น)"), (20, "หมู่ #2 (DoT)"), (25, "บัฟ #2"), (30, "ป้องกัน #2"),
           (35, "★ โบนัสขั้น 2\nเดี่ยว #3 (DoT)"), (40, "หมู่ #3 (สตั๊น)"), (45, "บัฟ #3\n(ครบ 11 สกิล)"),
           (50, "★ ขั้นสุดท้าย\nฉายา / กรอบไอคอน")]
  cum = {1: 0}
  c = 0
  for m in range(1, 50):
      c += round(20 + 3.5 * m)
      cum[m + 1] = c
  for i, (m, label) in enumerate(STEPS):
      x = TX + (m - 1) / 49 * TW
      star = label.startswith("★")
      r = 16 if star else 10
      base("ellipse", x - r, TY - r, 2 * r, 2 * r, bg="#fab005" if star else "#9775fa", stroke="#5f3dc4")
      up = i % 2 == 0
      text(x - 30, TY - 95 if up else TY + 30, f"M{m}\n" + label, 15, "#d9480f" if star else "#343a40")
      if star:
          text(x - 30, TY + (95 if up else 100), f"≈ {cum[m]:,} ตัว", 14, "#868e96")
  text(TX, TY + 170, "ฆ่าต่อเลเวล ≈ 20 + 3.5 × mastery · ★15 ≈ จบชั้น 1 · ★35 ≈ กลางชั้น 3 · ★50 ≈ ต้นชั้น 4 (รวม ≈ 5,270 ตัว)", 17, "#495057")

  MY = 540
  box(40, MY, 520, 290, "นับยังไง",
      "• ฆ่ามอน 1 ตัว = 1 → เข้าอาวุธที่ถืออยู่ตอนมอนตาย\n"
      "• บอส = 50 ตัว (ต้องดาเมจ ≥ 5% ของเลือดบอส)\n"
      "• ตีด้วยกันหลายคน: ทุกคนที่ตีโดนได้ 1\n"
      "• บอท AUTO นับด้วย\n"
      "• อาวุธที่สอง: mastery ต่ำกว่าอาวุธที่สูงสุด\n"
      "  → นับ ×2 จนตามทัน",
      "#f3f0ff", "#7048e8", "#5f3dc4")
  box(580, MY, 520, 290, "ไม่นับ ✗",
      "1. เลเวลเราเกินชั้นนั้นแล้ว\n"
      "   (เช่น Lv 16+ ฆ่ามอนชั้น 1)\n\n"
      "2. มอนเลเวลต่ำกว่าเราเกิน 5 เลเวล\n"
      "   (กันฟามมอนอ่อนด้วยสกิลหมู่)\n\n"
      "3. มอนในชั้นที่ยังไม่ปลดล็อค (โกง / บั๊ก)",
      "#fff5f5", "#e03131", "#c92a2a")
  box(1120, MY, 520, 290, "★ โบนัสอาวุธ (ร่าง, นิดๆ หน่อยๆ)",
      "Greatsword  ดาเมจ +3% → สตั๊น +15% → ดาเมจ +5% สตั๊น +25%\n"
      "Bow         คริ +2% → ระยะ +10% → คริ +4% ดาเมจคริ +10%\n"
      "Spear       ความเร็วตี +3% → เจาะเกราะ +5% → (รอคิด)\n"
      "Staff/Grim  ร่ายไว +3% → ดาเมจธาตุ +5% → คูลดาวน์ −5%\n"
      "SwordShield (รอคิด)\n\n"
      "ไม่มีความแม่น (ตัดออก) · ไม่ซ้ำกับ Passive tree",
      "#fff9db", "#f08c00", "#e67700", 15)

PY = 820
# =============================================================== PARTY
# layout in rows, nothing beside the bar chart (user 2026-12-03: text overlapped - keep every row clear)
if PART == "party":
  text(40, PY, "ระบบปาร์ตี้ (สูงสุด 4 คน)", 28, "#1864ab")
  text(40, PY + 48, "ตกลงแล้ว 2026-12-03 · ยังไม่ได้สร้างในเกม · ตัวเลขละเอียดใน Sheet แท็บ \"Party (แผน)\"", 18, "#868e96")
  # row 1: EXP share bars (full width row)
  BX, BY = 60, PY + 120
  text(BX, BY, "① EXP ต่อมอน 1 ตัว — ได้แค่อยู่ปาร์ตี้ + ชั้นเดียวกัน + ไม่ตาย (ไม่ต้องตีโดน)", 20, "#343a40")
  SCALE, RIGHT = 2.4, BX + 90 + 200 * 2.4 + 40     # right-hand text starts after the longest bar
  for i, (n, tot, each, speed) in enumerate([(1, 100, 100, "1×"), (2, 130, 65, "≈ 1.3×"), (3, 160, 53, "≈ 1.6×"), (4, 200, 50, "≈ 2×")]):
      y = BY + 50 + i * 60
      text(BX, y + 9, f"{n} คน", 18)
      rect(BX + 90, y, tot * SCALE, 40, "#a5d8ff", "#1971c2")
      text(BX + 102, y + 10, f"รวม {tot}%", 17, "#1864ab")
      text(RIGHT, y + 10, f"คนละ {each}%   →   เลเวลเร็วกว่าเล่นคนเดียว {speed}", 17, "#343a40")
  text(BX, BY + 300, "กติการายคนยังใช้ซ้อน: เลเวลเกินโซน = 50% ของส่วนแบ่ง · ชั้นที่ยังไม่ปลดล็อค = 0", 16, "#868e96")

  # row 2
  R2 = BY + 360
  box(40, R2, 800, 300, "② กันคนเลเวลสูงมาปั๊มเลเวล",
      "คนเลเวลเกินชั้น = เลเวล > เลเวลสูงสุดของชั้นนั้น (เช่น Lv 16+ ในชั้น 1)\n\n"
      "EXP + mastery ของมอนตัวนั้น\n"
      "   × (ดาเมจจากคนที่ไม่เกินชั้น ÷ ดาเมจทั้งหมด)\n\n"
      "• Lv 30 ตี 90% + Lv 1 ตี 10% → Lv 1 ได้ EXP แค่ 10%\n"
      "• Lv 30 ฆ่าคนเดียว → คนอื่นได้ 0\n"
      "• ใช้ทั้งในและนอกปาร์ตี้ (อุดช่อง \"ตีโดนทีเดียวได้ 100%\")\n"
      "• ยังช่วยล่อมอน / รับดาเมจได้ แค่ปั๊มเลเวลไม่ได้",
      "#fff5f5", "#e03131", "#c92a2a", 17)
  box(880, R2, 760, 410, "③ ของดรอป",
      "• มีสิทธิ์ได้ของ/ทอง = อยู่ห่างมอนไม่เกิน 120 studs ตอนมันตาย\n"
      "• มอน 1 ตัว ดรอป 1 รอบเสมอ · โอกาสดรอป ×1.3 / ×1.6 / ×2\n"
      "     (นับเฉพาะคนในระยะ 120)\n"
      "• ทอง (ทุกโหมด): ถุงเดียว ใครเก็บก็ได้ → หารเท่ากันอัตโนมัติ\n"
      "• หัวหน้าตั้งโหมด (มีผลแค่ไอเทม):\n"
      "     – ของใครของมัน: เหมือนนอกปาร์ตี้ คนดาเมจมากสุดได้\n"
      "       คนไม่ได้ตีได้แค่ EXP\n"
      "     – สุ่ม: ใครเก็บก็ได้ → สุ่มเข้าตัว แจ้ง \"B ได้ Iron Gloves\"\n"
      "• กระเป๋าเต็ม → คนถัดไป · เต็มทุกคน → อยู่บนพื้น\n"
      "• ออกจากปาร์ตี้ = หมดสิทธิ์เก็บถุงปาร์ตี้\n"
      "• อุปกรณ์มีเลเวลขั้นต่ำในการใส่อยู่แล้ว (ต้องตั้งเลเวลให้ของทุกชั้น)",
      "#ebfbee", "#2f9e44", "#2b8a3e", 17)

  # row 3
  R3 = R2 + 450
  box(40, R3, 800, 260, "④ บอส + Mastery ในปาร์ตี้",
      "• อยู่ในพื้นที่บอส → กดออกจากปาร์ตี้ไม่ได้ (กันชิ่งหนีตอนบอสใกล้ตาย)\n\n"
      "• รางวัลบอสคิดรายคน: ดาเมจ ≥ 5% ของเลือดบอส\n"
      "     ทั้ง EXP และ mastery (นับ 50 ตัว)\n\n"
      "• Mastery ในปาร์ตี้: ต้องตีโดนมอนตัวนั้นอย่างน้อย 1 ครั้งถึงนับ\n"
      "     (EXP แชร์ได้โดยไม่ต้องตี)",
      "#fff4e6", "#e8590c", "#d9480f", 17)
  box(880, R3, 760, 260, "⑤ บอท AUTO รองรับปาร์ตี้ (ทำพร้อมระบบ)",
      "• ตีมอนของเพื่อนในปาร์ตี้ได้ (ยกเว้นกฎไม่แย่งมอน)\n"
      "• เลือกมอนที่เพื่อนกำลังตี / มอนที่ตีเพื่อนก่อน\n"
      "• FOLLOW: ตามหัวหน้าปาร์ตี้ได้\n"
      "• ไม่วิ่งห่างปาร์ตี้เกินระยะ AUTO\n"
      "• ไม่ตามเพื่อนเข้าชั้นที่ตัวเองยังไม่ปลดล็อค\n"
      "• ข้ามมอนชั้นที่ยังไม่ปลดล็อค (มีแล้ว)",
      "#e7f5ff", "#1971c2", "#1864ab", 17)

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(doc, fh, ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL), "elements")
