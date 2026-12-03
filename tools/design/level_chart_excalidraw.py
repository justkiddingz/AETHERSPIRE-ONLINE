"""
Level progression chart as an Excalidraw file (user 2026-12-03: "ทำไฟล์ .excalidraw ผัง lv ให้ดูง่ายๆ").
Writes docs/level_chart.excalidraw -> open https://excalidraw.com and drag the file in (or File > Open).
Numbers = the CURRENT game formula Config.ExpToNext(L) = 30 + 4*L^2 and the Floor 1 monsters in Config.Monsters
(EXP / HP per level); above Lv15 the Floor 1 trend is extended (EXP ~ 11.6 x level). Same model as the chat estimate:
basic attack SwordShield (11 dmg / 0.8 s) +30% for skills, +8% damage per level, +8 s per kill to find / walk / respawn.
Run:  python tools/design/level_chart_excalidraw.py
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp_curve   # the game's EXP table (Config.ExpTable)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "level_chart.excalidraw")

# ---------------------------------------------------------------- model (same as the estimate)
MONS = {"Hornhare": (1, 15, 8, 40, 12), "PuffSlime": (1, 12, 7, 32, 10), "Sproutling": (5, 45, 10, 70, 14),
        "Bear": (5, 60, 10, 100, 15), "Capshroom": (9, 80, 12, 80, 14), "Rotboar": (9, 95, 12, 150, 20),
        "Mossguard": (13, 150, 15, 260, 30), "Thornwolf": (13, 130, 14, 170, 20)}   # base lv, exp, exp/lv, hp, hp/lv
OVERHEAD = 8.0


def need(L):
    return exp_curve.NEED[L]   # Config.ExpTable (was 30 + 4 x L^2 before 2026-12-03)


def exp_at(L):
    v = [e + p * (L - b) for b, e, p, h, hp in MONS.values() if b <= L <= b + 3]
    return sum(v) / len(v) if v else 11.6 * L


def hp_at(L):
    v = [h + hp * (L - b) for b, e, p, h, hp in MONS.values() if b <= L <= b + 3]
    return sum(v) / len(v) if v else 18 * L + 20


def dps(L):
    return 11 / 0.8 * (1 + 0.08 * (L - 1)) * 1.3


ROWS, cum = {}, 0.0
for L in range(1, 100):
    kills = need(L) / exp_at(L)
    t = kills * (hp_at(L) / dps(L) + OVERHEAD)
    cum += t
    ROWS[L] = dict(need=need(L), exp=exp_at(L), kills=kills, t=t, cum=cum)


def fmt_time(s):
    if s < 3600:
        return f"{s / 60:.0f} นาที" if s >= 60 else f"{s:.0f} วิ"
    return f"{s / 3600:.1f} ชม."


# ---------------------------------------------------------------- excalidraw helpers
EL = []
rnd = random.Random(7)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": kw.get("sw", 2), "strokeStyle": kw.get("style", "solid"),
         "roughness": kw.get("rough", 1), "opacity": 100, "groupIds": [], "frameId": None,
         "roundness": {"type": 3} if kw.get("round") else None, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#1e1e1e", round=True, **kw):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke, round=round, **kw)


def text(x, y, s, size=20, color="#1e1e1e", align="left", w=None):
    lines = s.split("\n")
    tw = w or max(len(l) for l in lines) * size * 0.56
    th = len(lines) * size * 1.25
    if align == "center":
        x = x - tw / 2
    e = base("text", x, y, tw, th, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": align,
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})
    return e


def line(x1, y1, x2, y2, color="#1e1e1e", sw=2, arrow=False, style="solid"):
    e = base("arrow" if arrow else "line", x1, y1, x2 - x1, y2 - y1, stroke=color, sw=sw, style=style)
    e.update({"points": [[0, 0], [x2 - x1, y2 - y1]], "lastCommittedPoint": None, "startBinding": None,
              "endBinding": None, "startArrowhead": None, "endArrowhead": "arrow" if arrow else None})
    return e


# ---------------------------------------------------------------- layout
text(40, 20, "Aetherspire — ผังเลเวล 1 → 100", 40)
text(40, 75, f"ตาราง EXP ใหม่: ชั้น 1 ≈ {exp_curve.FLOOR1_HOURS:g} ชม. แล้ว ×{exp_curve.FLOOR_MULT:g} ทุกชั้น   ·   รวมทั้งหมด ≈ "
     f"{sum(r['need'] for r in ROWS.values()):,} EXP  ·  ฆ่า ≈ {sum(r['kills'] for r in ROWS.values()):,.0f} ตัว  ·  "
     f"≈ {fmt_time(ROWS[99]['cum'])}", 20, "#495057")

# --- section 1: bar chart (EXP needed per level)
SX, SY, CH = 60, 170, 360          # chart origin x, top y, chart height
text(SX - 20, SY - 45, "① EXP ที่ต้องใช้ต่อ 1 เลเวล  (ตัวเลขในแท่ง = ต้องฆ่ามอนเลเวลเดียวกันกี่ตัว)", 24)
LEVELS = [1, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 99]
BW, GAP = 88, 26
mx = max(ROWS[L]["need"] for L in LEVELS)
base_y = SY + CH
for i, L in enumerate(LEVELS):
    r = ROWS[L]
    h = max(6, r["need"] / mx * CH)
    x = SX + i * (BW + GAP)
    floor1 = L <= 15
    rect(x, base_y - h, BW, h, bg="#b2f2bb" if floor1 else "#a5d8ff", stroke="#2f9e44" if floor1 else "#1971c2",
         round=False)
    text(x + BW / 2, base_y - h - 30, f"{r['need']:,}", 18, align="center")
    text(x + BW / 2, base_y + 8, f"Lv {L}", 20, align="center")
    text(x + BW / 2, base_y + 34, f"{r['kills']:.1f} ตัว", 16, "#495057", align="center")
    text(x + BW / 2, base_y + 54, fmt_time(r["t"]), 16, "#868e96", align="center")
chart_w = len(LEVELS) * (BW + GAP)
line(SX - 10, base_y, SX + chart_w, base_y, sw=2)
rect(SX + chart_w - 330, SY - 10, 18, 18, bg="#b2f2bb", stroke="#2f9e44", round=False)
text(SX + chart_w - 305, SY - 12, "ชั้น 1 (มีมอนจริงแล้ว)", 16)
rect(SX + chart_w - 330, SY + 18, 18, 18, bg="#a5d8ff", stroke="#1971c2", round=False)
text(SX + chart_w - 305, SY + 16, "ชั้นถัดไป (ประมาณการ)", 16)

# --- section 2: cumulative play-time timeline
TY = base_y + 150
text(SX - 20, TY - 60, "② เวลาเล่นสะสมจากเลเวล 1  (ถึงเลเวลนี้ใช้เวลารวมเท่าไร)", 24)
TL_W = chart_w - 20
line(SX, TY + 40, SX + TL_W, TY + 40, color="#1e1e1e", sw=3, arrow=True)
MILES = [(15, "#e8590c"), (30, "#1971c2"), (50, "#1971c2"),
         (75, "#1971c2"), (99, "#c92a2a")]
total = ROWS[99]["cum"]
for L, col in MILES:
    x = SX + ROWS[L]["cum"] / total * (TL_W - 40)
    base("ellipse", x - 9, TY + 31, 18, 18, bg=col, stroke=col)
    lbl = "Lv 100" if L == 99 else f"Lv {L if L != 99 else 100}"
    up = MILES.index((L, col)) % 2 == 0
    yy = TY - 10 if up else TY + 62
    text(x, yy, f"{lbl}\n{fmt_time(ROWS[L]['cum'])}", 16, col, align="center")
text(SX, TY + 110, "เลเวล 1–15 (ชั้น 1) ผ่านไปใน ≈ " + fmt_time(ROWS[15]["cum"])
     + " — แทบชิดจุดเริ่มต้นของเส้น = ชั้น 1 สั้นมาก", 18, "#e8590c")

# --- section 3: Floor 1 zones
ZY = TY + 190
text(SX - 20, ZY - 50, "③ ชั้น 1 — 4 โซน (เลเวลมอนสุ่มในช่วงของโซน)", 24)
ZONES = [("Sunlit Meadow", "Lv 1–4", "Hornhare · Puff Slime", 1, 4, "#d3f9d8"),
         ("Mosswood", "Lv 5–8", "Sproutling · Thornback Bear", 5, 8, "#b2f2bb"),
         ("Sporecap Hollow", "Lv 9–12", "Capshroom · Rotboar", 9, 12, "#ffec99"),
         ("Rootbound Ruins", "Lv 13–15", "Mossguard · Thornwolf", 13, 15, "#ffd8a8")]
ZW, ZG = 330, 40
for i, (name, lv, mobs, a, b, col) in enumerate(ZONES):
    x = SX + i * (ZW + ZG)
    rect(x, ZY, ZW, 150, bg=col)
    tsum = sum(ROWS[L]["t"] for L in range(a, min(b, 15) + 1))
    ksum = sum(ROWS[L]["kills"] for L in range(a, min(b, 15) + 1))
    text(x + 18, ZY + 14, name, 24)
    text(x + 18, ZY + 48, lv, 20, "#495057")
    text(x + 18, ZY + 78, mobs, 16, "#495057")
    text(x + 18, ZY + 108, f"ฆ่า ≈ {ksum:.0f} ตัว · {fmt_time(tsum)}", 18, "#c92a2a")
    if i < len(ZONES) - 1:
        line(x + ZW + 4, ZY + 75, x + ZW + ZG - 4, ZY + 75, arrow=True)

# --- section 4: assumptions
NY = ZY + 210
rect(SX - 20, NY, chart_w + 20, 200, bg="#f8f9fa", stroke="#adb5bd")
text(SX, NY + 14, "ข้อสมมติ", 22)
text(SX, NY + 48,
     "• EXP/HP มอนเลเวล 1–15 = ค่าจริงใน Config.Monsters · เลเวล 16+ ต่อเส้นเดิม (EXP ≈ 11.6 × เลเวล)\n"
     "• ฆ่ามอนเลเวลเท่าตัวเอง · ดาเมจ = SwordShield (11 / 0.8 วิ) + สกิล 30% + 8% ต่อเลเวล\n"
     "• +8 วินาทีต่อตัว (หามอน / เดิน / รอเกิดใหม่) · ยังไม่รวมของสวมใส่ + Passive (จะเร็วขึ้นอีก)\n"
     "• ยังไม่รวมเวลาเดินทาง / เควส / บอส / ไอเทม EXP x2-x3 / บอท · เลเวลเกินโซน = EXP 50%\n"
     "• ตีมอนในชั้นที่ยังไม่ปลดล็อค (โกง/บั๊ก) = ดาเมจ 10% ไม่ได้ EXP/ของ · ในชั้นตัวเองตีได้ปกติทุกเลเวล",
     17, "#495057")

# --- section 5: levelling rules (user 2026-12-03) + time per floor (exp_curve.py)
RY = NY + 240
half = (chart_w - 20) / 2
rect(SX - 20, RY, half + 10, 360, bg="#fff4e6", stroke="#e8590c")
text(SX, RY + 14, "กติกาเลเวล (ตกลงแล้ว 2026-12-03)", 24, "#d9480f")
text(SX, RY + 56,
     "1. ในชั้นที่ปลดล็อคแล้ว ตีมอนได้ทุกเลเวลตามปกติ\n"
     "   เช่น Lv 1 ตีมอน Lv 15 ในชั้น 1 ได้ ดาเมจเต็ม EXP เต็ม\n"
     "   ความยากมาจากเลือด + พลังโจมตีของมอนเอง\n\n"
     "2. เลเวลเกินโซน (เช่น Lv 16 ยังฟามโซน Lv 13–15) = EXP 50%\n\n"
     "3. ตีมอน/บอสในชั้นที่ยังไม่ปลดล็อค (โกง / บั๊กหลุดประตู)\n"
     "   = ดาเมจ 10% · ไม่ได้ EXP ทอง ไอเทม · ไม่นับเคลียร์บอส\n"
     "   บอท AUTO ข้ามมอนพวกนี้ · ปกติประตูบล็อคทางอยู่แล้ว\n\n"
     "4. ไอเทม / อีเวนต์ EXP x2 x3 → ตัวคูณ ExpMult (เตรียมไว้แล้ว)",
     18, "#343a40")

TX = SX + half + 10
rect(TX, RY, half + 10, 360, bg="#e7f5ff", stroke="#1971c2")
text(TX + 20, RY + 14, f"เวลาต่อชั้น (ชั้น 1 ≈ {exp_curve.FLOOR1_HOURS:g} ชม. แล้ว ×{exp_curve.FLOOR_MULT:g})", 24, "#1864ab")
text(TX + 20, RY + 56, "ชั้น   เลเวล      ใช้เวลา     ต่อเลเวล     รวมสะสม", 18, "#495057")
for k, (f, a, b, h, per, cum, kills) in enumerate(exp_curve.summary()):
    text(TX + 20, RY + 86 + k * 32,
         f"{f}      {a}–{b + 1 if b == 99 else b}".ljust(16) + f"{h:6.1f} ชม.   {fmt_time(per * 60):>10}   {cum:6.1f} ชม.",
         18, "#c92a2a" if f == 7 else "#343a40")
text(TX + 20, RY + 86 + 7 * 32 + 6, "ไม่รวมไอเทม EXP / บอท / ของ + Passive (จะเร็วขึ้นอีก)", 15, "#868e96")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(doc, fh, ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL), "elements; Lv100 total", fmt_time(ROWS[99]["cum"]))
