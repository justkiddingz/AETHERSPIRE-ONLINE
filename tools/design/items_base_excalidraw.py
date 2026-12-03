"""
Board topic 8: BASE stats of weapons / rings (tier every 5 levels) and armour / necklaces (tier every 3 levels)
(user 2026-12-03). Every base stat is a RANGE rolled when the item drops; items in the same tier share the ranges.
No set bonus. Affixes come later. PROPOSAL, not in game.
Balance basis (game numbers): Config.Weapons Damage / AttackInterval, player HP 100 + 20/level, damage +8%/level,
Items.DefReduction = DEF / (DEF + 60 + 6 x level) cap 75%. gear_factor() is also used by monster_table_excalidraw.py
so planned monster HP grows with the expected weapon and the hours per floor stay as planned.
Writes docs/items_base.excalidraw; sheet_rows() feeds Sheet tab "Item Base (แผน)".
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "items_base.excalidraw"))

# type TH, EN, class base damage, attack interval (s), base crit (tier 1 mid), requirement
WEAPONS = [("ดาบใหญ่", "Greatsword", 14, 1.15, 0.045, "S"),
           ("หอก", "Spear", 11, 0.75, 0.055, "SD"),
           ("ธนู", "Bow", 9, 0.90, 0.065, "D"),
           ("ดาบโล่", "Sword & Shield", 11, 0.80, 0.045, "SI"),
           ("สมุด", "Grimoire", 10, 0.90, 0.055, "I"),
           ("คทา", "Staff", 10, 0.90, 0.055, "I"),
           ("ดาบสั้นคู่", "Daggers", 8, 0.60, 0.075, "D")]
REQ_NAME = {"S": "STR", "D": "DEX", "I": "INT", "SD": "STR+DEX", "SI": "STR+INT"}

# ---- knobs
W_STEP = 5            # weapon / ring tier = every 5 levels (20 tiers)
A_STEP = 3            # armour / necklace tier = every 3 levels (34 tiers)
ATK_START, ATK_GROW = 0.15, 0.12   # weapon ATK mid = class damage x (0.15 + 0.12 x (tier-1))
ROLL = 0.20           # ATK / defence rolled +-20% around the mid
SPEED_GROW = 0.01     # attack speed +1% per weapon tier (whole game +19%), rolled +-4%
CRIT_GROW = 0.0025    # base crit +0.25% per weapon tier, rolled +-1 point
RING_ATK = 0.25       # ring ATK = 25% of an average weapon's ATK of the same tier, + crit 1-2%
SET_REDUCTION = 0.40  # STR: helmet+armour+gloves+boots+necklace all at your level -> 40% less damage
GEAR_HP = 0.25        # the same 5 pieces add +25% of your level HP
# (name, defence share, HP share) - necklace has NO stat line: HP only, needs only a level (user 2026-12-03)
SHARE = [("เกราะ", 0.40, 0.30), ("หมวก", 0.20, 0.15), ("ถุงมือ", 0.20, 0.15), ("รองเท้า", 0.20, 0.15), ("สร้อย", 0, 0.25)]


def tiers(step):
    out, lo = [], 1
    while lo <= 100:
        hi = min(100, lo + step - 1)
        if 100 - hi < step and hi != 100:  # fold a short last tier into this one
            hi = 100
        out.append((lo, hi))
        lo = hi + 1
    return out


W_TIERS, A_TIERS = tiers(W_STEP), tiers(A_STEP)


def r(lo, hi, fmt="{:.0f}"):
    return f"{fmt.format(lo)}–{fmt.format(hi)}"


def atk_mid(base, t):
    return base * (ATK_START + ATK_GROW * (t - 1))


def req(kind, L):
    if kind in ("S", "D", "I"):
        return round(1.2 * (L - 1))
    return round(0.7 * (L - 1))


def K(L):
    return 60 + 6 * L


def hp(L):
    return 100 + 20 * (L - 1)


def wtier_of(L):
    return next(i for i, (a, b) in enumerate(W_TIERS, 1) if a <= L <= b)


def gear_factor(L):
    """expected damage multiplier from the weapon + ring of your tier, vs the bare-hand model in exp_curve.py
    (SwordShield class damage 11, the model's weapon)"""
    t = wtier_of(L)
    avg = sum(w[2] for w in WEAPONS) / len(WEAPONS)
    return (11 + atk_mid(11, t) + 2 * RING_ATK * atk_mid(avg, t)) / 11


def weapon_cell(w, t):
    th, en, base, itv, crit, kind = w
    m = atk_mid(base, t)
    sp = 1 / itv * (1 + SPEED_GROW * (t - 1))
    c = (crit + CRIT_GROW * (t - 1)) * 100
    return (f"ATK {r(max(1, m * (1 - ROLL)), max(1, m * (1 + ROLL)))}\n"
            f"ตี {r(sp * 0.96, sp * 1.04, '{:.2f}')} /วิ\n"
            f"คริ {r(max(1, c - 1), c + 1, '{:.1f}')}%")


def ring_cell(t):
    avg = sum(w[2] for w in WEAPONS) / len(WEAPONS)
    m = RING_ATK * atk_mid(avg, t)
    return f"ATK {r(max(1, m * (1 - ROLL)), max(1, m * (1 + ROLL)))}\nคริ 1–2%"


def armour_cell(L, share, hshare):
    d = SET_REDUCTION / (1 - SET_REDUCTION) * K(L) * share
    h = GEAR_HP * hp(L) * hshare
    top = f"{r(d * (1 - ROLL), d * (1 + ROLL))}" if share else "ไม่มีสาย"
    return f"{top}\nHP {r(h * (1 - ROLL), h * (1 + ROLL))}"


# ------------------------------------------------------------------ drawing
EL = []
rnd = random.Random(61)


def base_el(kind, x, y, w, h, **kw):
    e = {"id": f"e{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": None, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#adb5bd"):
    return base_el("rectangle", x, y, w, h, bg=bg, stroke=stroke)


def text(x, y, s, size=16, color="#1e1e1e"):
    lines = s.split("\n")
    e = base_el("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


FLOOR_BG = ["#ebfbee", "#e6fcf5", "#fff9db", "#e7f5ff", "#fff4e6", "#f3f0ff", "#fff0f6"]


def floor_of(L):
    return min(7, (L - 1) // 15 + 1)


def table(x0, y, cols, rows, head_bg, rh, floor_lv):
    x = x0
    for name, w in cols:
        rect(x, y, w, 52, head_bg, head_bg)
        text(x + 8, y + 7, name, 15, "#ffffff")
        x += w
    y += 52
    for row, L in zip(rows, floor_lv):
        x = x0
        for val, (_, w) in zip(row, cols):
            rect(x, y, w, rh, FLOOR_BG[floor_of(L) - 1])
            text(x + 8, y + 8, str(val), 14, "#1e1e1e")
            x += w
        y += rh
    return y


text(40, 0, "ค่าตั้งต้น (Base stat) อาวุธ · แหวน · ชุด · สร้อย", 30)
text(40, 48, "🕓 ข้อเสนอ ยังไม่ใส่ในเกม · ทุกค่าเป็น \"ช่วง\" สุ่มตอนดรอป · ไอเทมขั้นเดียวกันใช้ช่วงเดียวกัน · ไม่มีโบนัสเซ็ต · affix ค่อยคิด · สีพื้น = ชั้น", 17, "#868e96")
text(40, 76, "หน้าตา (model) ล็อคต่อชั้น: อาวุธชั้นละ 1 แบบต่อชนิด (7 แบบ) · ชุดชั้นละ 3 ชุด (STR / DEX / INT) → ทุกขั้นในชั้นเดียวกันหน้าตาเหมือนกัน ต่างแค่ค่าข้างในตามเลเวลไอเทม", 17, "#c92a2a")
Y = 120

# ---------------- weapons + ring
rect(40, Y, 1900, 44, "#c92a2a", "#c92a2a")
text(52, Y + 11, f"① อาวุธ + แหวน — ขั้นละ {W_STEP} เลเวล ({len(W_TIERS)} ขั้น) · แหวน = สายเพิ่มดาเมจ (ATK + คริ)", 19, "#ffffff")
Y += 60
cols = [("ขั้น / เลเวล", 120), ("ต้องใช้\nสายเดียว / คู่", 120)] + \
       [(f"{w[0]}\n{REQ_NAME[w[5]]}", 200) for w in WEAPONS] + [("แหวน\nต้องใช้แค่ Lv", 150)]
rows, lv = [], []
for t, (a, b) in enumerate(W_TIERS, 1):
    rows.append([f"ขั้น {t}\nLv {a}–{b}\nชั้น {floor_of(a)}", f"{req('S', a)} / {req('SD', a)}"] +
                [weapon_cell(w, t) for w in WEAPONS] + [ring_cell(t)])
    lv.append(a)
Y = table(40, Y, cols, rows, "#c92a2a", 70, lv)
Y += 60

# ---------------- armour + necklace
rect(40, Y, 1900, 44, "#1971c2", "#1971c2")
text(52, Y + 11, f"② ชุด + สร้อย — ขั้นละ {A_STEP} เลเวล ({len(A_TIERS)} ขั้น) · ตัวเลขบน = STR Defense / DEX Evasion / INT Aether Ward (เท่ากัน) + HP · สร้อย = HP อย่างเดียว ไม่มีสาย", 19, "#ffffff")
Y += 60
cols = [("ขั้น / เลเวล", 180), ("ต้องใช้ (ชุด)\nสายเดียว", 120)] + [(n if n != "สร้อย" else "สร้อย\nต้องใช้แค่ Lv", 178) for n, s, h in SHARE] + \
       [("ผลบวก 5 ช่อง (เลเวลเท่าตัว)\nSTR ลด / DEX หลบ / +HP", 330)]
rows, lv = [], []
for t, (a, b) in enumerate(A_TIERS, 1):
    tot = SET_REDUCTION / (1 - SET_REDUCTION) * K(a)
    rows.append([f"ขั้น {t} · Lv {a}–{b}", req("S", a)] + [armour_cell(a, s, h) for _, s, h in SHARE] +
                [f"ลด {tot / (tot + K(a)):.0%} · หลบ {tot / (tot + 2 * K(a)):.0%}\n+HP {GEAR_HP:.0%} ({round(GEAR_HP * hp(a))})"])
    lv.append(a)
Y = table(40, Y, cols, rows, "#1971c2", 52, lv)
Y += 24

rect(40, Y, 1900, 300, "#fff9db", "#f08c00")
text(56, Y + 12,
     "สูตรและสมดุล (แก้ที่ tools/design/items_base_excalidraw.py ส่วน knobs ที่เดียว)\n"
     "• อาวุธ ATK กลาง = ดาเมจสาย × (0.15 + 0.12 × (ขั้น − 1)) สุ่ม ±20% · ดาเมจจริง = (ดาเมจสาย + ATK) × (1 + 8% × (เลเวล − 1))\n"
     "• ความเร็วตี = ค่าของชนิดอาวุธ +1% ต่อขั้น (ทั้งเกมรวม +19%) สุ่ม ±4% · โตช้าเพราะมี Attack speed affix เพดาน +200% อยู่แล้ว\n"
     "• คริพื้นฐาน = ค่าของชนิด (ดาบสั้นคู่สูงสุด ดาบใหญ่ / ดาบโล่ ต่ำสุด) +0.25% ต่อขั้น สุ่ม ±1 · เพดานรวม 75%\n"
     "• แหวน ATK = 25% ของอาวุธเฉลี่ยขั้นเดียวกัน + คริ 1–2% · ใส่ได้ 2 วง · แหวน + สร้อย ไม่มีสาย ต้องใช้แค่เลเวล · สร้อยสุ่ม STR / DEX / INT 1 ตัวเพิ่ม (ค่าน้อย)\n"
     "• เกราะ หมวก ถุงมือ รองเท้า เลเวลเท่าตัวละคร: STR ลดดาเมจ 40% · DEX หลบ 25% · รวมสร้อย = +HP 25% (สร้อยได้ส่วน HP มากสุด 25%)\n"
     "• ต้องใช้ STR/DEX/INT: สายเดียว 1.2 × (เลเวล − 1) · สองสาย 0.7 × (เลเวล − 1) ต่อสาย (ได้ 2 แต้ม/เลเวล) → Lv 1 ใส่ได้เลย\n"
     "• ⚖ มอนชั้น 2–7 (หัวข้อ 5) คูณ HP ด้วย \"ตัวคูณอาวุธ\" ของขั้นนั้นแล้ว → เวลาเล่นต่อชั้นยัง ×2 ตามแผน (EXP ไม่เปลี่ยน)\n"
     "• ⚖ ชั้น 1 ในเกมยังไม่คูณ → ถ้าใส่อาวุธขั้น 1–3 จะฆ่าไวขึ้น 20–45% ปรับตอนทำระบบไอเทมจริง",
     15, "#495057")


def sheet_rows():
    R = [["หมวด", "ขั้น", "เลเวล", "ชื่อ", "ค่าตั้งต้น (ช่วงสุ่ม)", "ต้องใช้"]]
    for t, (a, b) in enumerate(W_TIERS, 1):
        for w in WEAPONS:
            R.append(["อาวุธ", t, f"{a}-{b}", f"{w[0]} ({w[1]})", weapon_cell(w, t).replace("\n", " · "), f"{REQ_NAME[w[5]]} {req(w[5], a)}"])
        R.append(["แหวน", t, f"{a}-{b}", "แหวน", ring_cell(t).replace("\n", " · "), f"Lv {a}"])
    for t, (a, b) in enumerate(A_TIERS, 1):
        for n, s, h in SHARE:
            R.append(["ชุด/สร้อย", t, f"{a}-{b}", n, ("DEF/Eva/Ward " if s else "") + armour_cell(a, s, h).replace("\n", " · "), f"STR/DEX/INT {req('S', a)}" if s else f"Lv {a}"])
    return R


if __name__ == "__main__":
    doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
           "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(EL))
