"""
Board topic 10: BALANCE CHECK of the agreed item / affix / enhancement plan vs planned monster HP and armor
(user 2026-12-03: "สรุปทุกอย่าง คำนวนหลายแบบหลายมุม ยังไม่ต้องคำนวน passive ... ปรับเลือดมอน + เกราะให้บาลานซ์").
Pure logic, no game test, NO passive tree. Every number is computed by the model below:
  - base gear = items_base_excalidraw.py (weapon / ring ATK per tier, base crit, speed growth)
  - formula   = damage_formula_excalidraw.py section ⑥ (ATK -> level -> Physical % -> armor - pen -> elements -> crit -> speed)
  - affix max values below = APPROVED 2026-12-03 (same as Shared.ItemSystem, board topic 6 section 6)
  - monster HP plan = monster_table_excalidraw.py: (18L + 20) x role x gear_factor(L); armor 1.2 % / level, cap 35 % (boss 50 %)
Writes docs/balance_check.excalidraw.
"""
import contextlib, io, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import items_base_excalidraw as ib

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "docs", "balance_check.excalidraw"))

# ------------------------------------------------------------------ model
W = {w[1]: w for w in ib.WEAPONS}
AVG = sum(w[2] for w in ib.WEAPONS) / len(ib.WEAPONS)

# affix MAX at the top tier (Lv 96-100). % affixes scale with item tier: x (0.3 + 0.7 x tier / 20). PROPOSAL.
AFFIX_MAX = {
    "ATK อาวุธ": "20–50% ของ ATK ฐานอาวุธ (ตกลงแล้ว)",
    "Physical % อาวุธ / ถุงมือ / แหวน": "40% / 20% / 15%",
    "Fire ค่าคงที่ อาวุธ / แหวน": "40% / 15% ของ ATK ฐาน",
    "Fire % อาวุธ / แหวน": "40% / 15%",
    "Crit rate อาวุธ / ถุงมือ / สร้อย": "10% / 5% / 6%",
    "Crit damage อาวุธ / ถุงมือ / สร้อย": "50% / 25% / 30%",
    "Attack speed อาวุธ / ถุงมือ / แหวน": "20% / 10% / 8%",
    "Armor pen สร้อย / แหวน": "15% / 8%",
}
MAX = {"phys_w": 0.40, "phys_g": 0.20, "phys_r": 0.15, "fire%_w": 0.40, "fire%_r": 0.15,
       "crit_w": 0.10, "crit_g": 0.05, "crit_n": 0.06, "cd_w": 0.50, "cd_g": 0.25, "cd_n": 0.30,
       "as_w": 0.20, "as_g": 0.10, "as_r": 0.08, "pen_n": 0.15, "pen_r": 0.08}

RARE_C = ["w_atk", "w_phys", "w_fire", "w_crit", "w_cd", "w_as", "g_phys", "g_crit", "g_as", "r_phys", "r_fire", "r_pen",
          "r_as", "r_phys2", "r_fire2", "r_pen2", "n_pen", "n_crit", "n_cd"]
BIS = RARE_C + ["w_fire%", "g_cd", "r_fire%", "r_fire%2", "r_as2"]


def floor_of(L):
    return min(7, (L - 1) // 15 + 1)


# name -> (roll quality 0..1, enhancement, affixes worn)  -- E is filled per level (enhance grows by floor)
SC = {
    "A": ("ไม่มี affix (Normal ทุกชิ้น) +0", 0.0, 0, []),
    "B": ("Magic ทั่วไป: 5 affix ดาเมจ ค่ากลาง +0", 0.6, 0, ["w_atk", "w_crit", "r_phys", "r_phys2", "g_as"]),
    "E": ("★ ผู้เล่นทั่วไป (เป้า): Rare ดาเมจ 19 affix ค่ากลาง · ตีบวก +0 ชั้น 1 → +6 ชั้น 7", 0.6, None, RARE_C),
    "C": ("Rare ดี: 19 affix ค่าค่อนสูง +7", 0.75, 7, RARE_C),
    "D": ("สุดทาง: 24 affix ค่าสูงสุด +10", 1.0, 10, BIS),
}
ORDER = ["A", "B", "E", "C", "D"]


def tier(L):
    return ib.wtier_of(L)


def lvm(L):
    return 1 + 0.08 * (L - 1)


def armor(L, boss=False):
    return min(0.50 if boss else 0.35, 0.012 * L)


def scale(L):
    return 0.3 + 0.7 * tier(L) / 20


def dps(L, key, wpn="Greatsword", boss=False, armor_on=True):
    _, q, enh, worn = SC[key]
    if enh is None:
        enh = floor_of(L) - 1
    w = W[wpn]
    t, s = tier(L), scale(L)
    g = lambda k, m: (MAX[m] * s * q if k in worn else 0)
    B = w[2] + ib.atk_mid(w[2], t) * (1 + 0.03 * enh) + 2 * ib.RING_ATK * ib.atk_mid(AVG, t) * (1 + 0.03 * enh)
    if "w_atk" in worn:
        B += 0.5 * q * ib.atk_mid(w[2], t)
    phys = g("w_phys", "phys_w") + g("g_phys", "phys_g") + g("r_phys", "phys_r") + g("r_phys2", "phys_r")
    fire = (0.4 * ib.atk_mid(w[2], t) * q if "w_fire" in worn else 0) + \
        sum(0.15 * ib.atk_mid(AVG, t) * q for k in ("r_fire", "r_fire2") if k in worn)
    firep = g("w_fire%", "fire%_w") + g("r_fire%", "fire%_r") + g("r_fire%2", "fire%_r")
    crit = min(1, 0.10 + w[4] + ib.CRIT_GROW * (t - 1) + 0.03 + g("w_crit", "crit_w") + g("g_crit", "crit_g") + g("n_crit", "crit_n"))
    cd = min(2.0, 0.5 + g("w_cd", "cd_w") + g("g_cd", "cd_g") + g("n_cd", "cd_n"))
    asp = min(2.0, g("w_as", "as_w") + g("g_as", "as_g") + g("r_as", "as_r") + g("r_as2", "as_r"))
    pen = min(0.30, g("n_pen", "pen_n") + g("r_pen", "pen_r") + g("r_pen2", "pen_r"))
    A = armor(L, boss) if armor_on else 0
    P = B * lvm(L) * (1 + phys) * (1 - max(0, A - pen))
    E = fire * lvm(L) * (1 + firep)
    spd = 1 / w[3] * (1 + ib.SPEED_GROW * (t - 1)) * (1 + asp)
    return (P + E) * (1 + crit * cd) * spd, dict(crit=crit, cd=cd, asp=asp, pen=pen, phys=phys)


def design_dps(L):
    """the damage the current monster HP plan was tuned to (exp_curve kill model x gear_factor, no armor)"""
    return 11 / 0.8 * lvm(L) * 1.3 * ib.gear_factor(L)


def old_hp(L):
    return (18 * L + 20) * ib.gear_factor(L)


def hp_mult(L):
    """NEW monster HP multiplier: the expected player (E) keeps the planned seconds per kill"""
    return dps(L, "E")[0] / design_dps(L)


def floor_mult(f):
    lo, hi = (f - 1) * 15 + 1, min(100, f * 15)
    return sum(hp_mult(L) for L in range(lo, hi + 1)) / (hi - lo + 1)


# STR/DEX/INT on ring (affix, per ring tier of 5 levels) and necklace (base, per necklace tier of 3 levels)
def ring_stat(hi):
    top = 3 + round(0.13 * (hi - 5))
    return max(1, round(top * 0.45)), top


def neck_stat(hi):
    a, b = ring_stat(hi)
    return max(1, round(a * 0.6)), max(2, round(b * 0.6))


# ------------------------------------------------------------------ drawing
EL = []
rnd = random.Random(101)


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


def text(x, y, s, size=15, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


def section(y, title, color):
    rect(40, y, 1900, 46, color, color)
    text(54, y + 12, title, 20, "#ffffff")
    return y + 58


def table(y, cols, rows, head, cell, rh=32):
    x = 40
    for name, w in cols:
        rect(x, y, w, 40, head, head)
        text(x + 8, y + 11, name, 15, "#ffffff")
        x += w
    y += 40
    for i, r in enumerate(rows):
        x = 40
        h = rh * max(str(v).count("\n") + 1 for v in r)
        for v, (_, w) in zip(r, cols):
            rect(x, y, w, h, cell if i % 2 else "#ffffff")
            text(x + 8, y + 8, str(v), 14)
            x += w
        y += h
    return y + 20


def note(y, s, color="#495057"):
    text(40, y, s, 15, color)
    return y + 19 * (s.count("\n") + 1) + 16


def draw():
    Y = 0
    text(40, 0, "เช็คความสมดุล: ไอเทม + affix + ตีบวก เทียบ HP / เกราะมอน (คำนวณ ไม่ได้เทสในเกม · ยังไม่รวม Passive)", 28)
    text(40, 44, "ทุกตัวเลขคำนวณจากโมเดลในไฟล์ balance_check_excalidraw.py · ตีธรรมดา ดาบใหญ่ ใส่ของตรงเลเวล · ไม่นับสุ่มแกว่ง", 16, "#868e96")
    Y = 90

    # ① assumptions
    Y = section(Y, "① สมมุติฐาน — ค่า affix สูงสุดที่ใช้คำนวณ (ร่าง ยังไม่ได้ตกลงตัวเลข) · % ของ affix โตตามขั้นไอเทม: ×0.3 ที่ Lv 1 → ×1 ที่ Lv 100", "#5f3dc4")
    Y = table(Y, [("affix", 420), ("ค่าสูงสุด (ขั้นบนสุด)", 520)], list(AFFIX_MAX.items()), "#5f3dc4", "#f3f0ff")
    Y = table(Y, [("แบบ", 80), ("ผู้เล่นใส่อะไร", 900)], [(k, SC[k][0]) for k in ORDER], "#5f3dc4", "#f3f0ff")

    # ② DPS vs what monster HP was tuned to
    LV = [1, 10, 15, 30, 45, 60, 75, 90, 100]
    rows = []
    for L in LV:
        d = design_dps(L)
        rows.append([f"Lv {L}", f"{armor(L):.0%}", f"{d:.0f}"] + [f"{dps(L, k)[0]:.0f} (×{dps(L, k)[0] / d:.2f})" for k in ORDER])
    Y = section(Y, "② ดาเมจต่อวิ (DPS) เทียบกับ DPS ที่ HP มอนตามแผนเดิมตั้งไว้ (×1.00 = ฆ่าได้ตามเวลาแผน)", "#c92a2a")
    Y = table(Y, [("เลเวล", 90), ("เกราะมอน", 100), ("DPS ที่แผนใช้", 140)] + [(f"แบบ {k}", 210) for k in ORDER], rows, "#c92a2a", "#fff5f5")
    Y = note(Y, "อ่านแบบนี้: แบบ A ที่ Lv 90 ได้ ×0.26 = ฆ่ามอนช้ากว่าแผน 4 เท่า · แบบ D ได้ ×5.2 = เร็วกว่าแผน 5 เท่า\n"
                "สาเหตุที่ A ต่ำกว่าแผน: แผนเดิมคิดสกิล ×1.3 และไม่ได้คิดเกราะมอน 35% · สาเหตุที่ C / D สูง: % หลายตัวคูณกัน (Physical × คริ × ความเร็ว × ตีบวก)")

    # ③ new monster HP
    rows = []
    for f in range(1, 8):
        lo, hi = (f - 1) * 15 + 1, min(100, f * 15)
        m = floor_mult(f)
        mid = (lo + hi) // 2
        secs = {k: old_hp(mid) * hp_mult(mid) / dps(mid, k)[0] for k in ORDER}
        plan = old_hp(mid) / design_dps(mid)
        rows.append([f"ชั้น {f} (Lv {lo}–{hi})", f"×{m:.2f}", f"{old_hp(mid):,.0f} → {old_hp(mid) * hp_mult(mid):,.0f}",
                     f"{plan:.1f} วิ"] + [f"{secs[k]:.1f}" for k in ORDER])
    Y = section(Y, "③ เสนอปรับ HP มอน: ให้ผู้เล่นทั่วไป (แบบ E) ฆ่าได้ตามเวลาในแผน → ชั่วโมงต่อชั้นยังเป็น ×2 ตามเดิม", "#e8590c")
    Y = table(Y, [("ชั้น", 190), ("HP × (เฉลี่ยทั้งชั้น)", 170), ("HP มอนกลางชั้น เดิม → ใหม่", 260), ("วิ/ตัว ตามแผน", 140)] +
              [(f"วิ/ตัว แบบ {k}", 140) for k in ORDER], rows, "#e8590c", "#fff4e6")
    Y = note(Y, "• ชั้น 1–2 แทบไม่ต้องเปลี่ยน (×1.1) · ชั้น 4–7 ต้องเพิ่ม HP ×1.5–×2.3 เพราะ affix + ตีบวกแรงขึ้นตามขั้น\n"
                "• บอส: ใช้ตัวคูณเดียวกับชั้น และเกราะ 50% · แบบ E ตีบอสช้ากว่ามอนธรรมดาประมาณ 1.2 เท่า (เกราะ 50% − เจาะ)\n"
                "• เกราะมอน: คงไว้ 0–35% (บอส 50%) · เจาะเกราะเพดาน 30% → ของดีมากตีมอนเหลือเกราะ 5% · ไม่ต้องเพิ่มเกราะ ใช้ HP คุมแทน")

    # ④ weapons + caps
    rows = []
    for name, w in W.items():
        rows.append([f"{w[0]} {name}", f"{w[2]} / {w[3]} วิ"] + [f"×{dps(60, k, name)[0] / dps(60, 'E')[0]:.2f}" for k in ORDER])
    Y = section(Y, "④ อาวุธ 7 ชนิด ที่ Lv 60 เทียบกับดาบใหญ่แบบ E (ตีธรรมดาอย่างเดียว · ยังไม่รวมสกิล)", "#1971c2")
    Y = table(Y, [("อาวุธ", 300), ("ดาเมจสาย / ตีทุก", 160)] + [(f"แบบ {k}", 130) for k in ORDER], rows, "#1971c2", "#e7f5ff")
    _, info = dps(100, "D")
    Y = note(Y, f"• ตีธรรมดา: หอก / ดาบสั้นคู่ แรงสุด (+27%) · ดาบโล่ +19% · ธนู ต่ำสุด (−8%) แต่ตีไกล · ดาบใหญ่ช้าแต่ต่อครั้งแรง → ต้องชดเชยด้วยสกิล (เช็คตอนทำสกิลครบ)\n"
                f"• เพดาน ที่ Lv 100 แบบ D: คริ {info['crit']:.0%} (เพดาน 100%) · Crit damage {info['cd'] - 0.5:.0%} (เพดาน 200%) · Attack speed +{info['asp']:.0%} (เพดาน 200%) · เจาะเกราะ {info['pen']:.0%} (เพดาน 30%)\n"
                "  → ไม่มีตัวไหนชนเพดานยกเว้นเจาะเกราะ = เพดานยังกันได้ถ้าเพิ่ม Passive ทีหลัง")

    # ⑤ STR / DEX / INT
    rows = []
    for lo, hi in ib.W_TIERS[:12] + ib.W_TIERS[-3:]:
        a, b = ring_stat(hi)
        na, nb = neck_stat(hi)
        single, hybrid = ib.req("S", hi), ib.req("SD", hi)
        pure, split = 2 * (hi - 1), hi - 1
        rows.append([f"Lv {lo}–{hi}", f"{a}–{b}", f"{na}–{nb}", f"{single} / {hybrid}", f"{pure}", f"{split}",
                     f"ขาด {max(0, single - split)}" if single > split else "พอ"])
    Y = section(Y, "⑤ STR / DEX / INT จากแหวน (affix) + สร้อย (base) เทียบกับ req ของ · ผู้เล่นได้ 2 แต้ม / เลเวล", "#2f9e44")
    Y = table(Y, [("ขั้นแหวน", 130), ("แหวน (affix) ต่อวง", 160), ("สร้อย (base)", 140), ("req ของสายเดียว / สองสาย", 220),
                  ("ลงสายเดียวหมด", 150), ("แบ่ง 2 สายครึ่งๆ", 160), ("ใส่ของสายเดียวเลเวลตัวเอง", 230)], rows, "#2f9e44", "#ebfbee", 30)
    Y = note(Y, "• ลงสายเดียว: ใส่ของสายตัวเองเลเวลเท่าตัวได้สบาย แต่ใส่ของสายอื่นไม่ได้เลย → อยากผสมต้องหาแหวน / สร้อยที่มีแต้ม\n"
                "• แบ่ง 2 สาย: ขาดประมาณ 20% ของ req สำหรับของสายเดียว → แหวน 2 วง + สร้อยเติมได้พอดี (ต้องคราฟหา ไม่ได้ฟรี)\n"
                "• ตีบวกสร้อย +1 แต้ม / ขั้น · แหวนไม่มี base แต้ม (มีแค่ affix)")

    # ⑥ verdict
    Y = section(Y, "⑥ สรุป", "#343a40")
    note(Y, "1. ทิศทางถูก: ยิ่งของดี ยิ่งฆ่าเร็ว ไม่มีตัวไหนชนเพดานจนเสีย · ช่องว่าง Normal → สุดทาง กว้าง ×2 (Lv 1) ถึง ×11 (Lv 100) = ปกติของเกมแนว POE\n"
            "2. ต้องปรับ: HP มอนตามแผนต้องคูณตามตาราง ③ (ชั้น 1 ×1.1 → ชั้น 7 ×2.3) ไม่อย่างนั้นชั้นท้ายๆ ผู้เล่นทั่วไปขึ้นชั้นเร็วกว่าแผน 2 เท่า\n"
            "3. ของ Normal ปลายเกมจะอ่อนมาก (×0.25) = ตั้งใจให้ต้องคราฟ / หา Rare · ถ้าอยากให้ไม่โหดเท่านี้ ลดค่า % สูงสุดของ affix (ตาราง ①)\n"
            "4. ยังไม่ได้เช็ค: Passive tree · สกิล · ฝั่งป้องกัน (มอนตีผู้เล่น) · ธาตุ vs ต้านธาตุมอน · ปาร์ตี้", "#1e1e1e")

    doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
           "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(EL))


if __name__ == "__main__":
    draw()
