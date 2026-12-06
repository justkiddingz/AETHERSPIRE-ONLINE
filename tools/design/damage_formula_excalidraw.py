"""
Board topic 9: the full damage logic (user 2026-12-03: "จดหลัก logic คำนวนดาเมจทั้งหมด อย่างละเอียด จะได้คำนวนได้ว่าทำถูกต้องไหม").
✅ part = read from the game code 2026-12-03: PlayerService.DamageMultiplier / DamagePlayer, Enemies.splitHit / Damage,
CombatService (basic attack), SkillService, MonsterService, Shared.Items.DefReduction, Config.
🕓 part = agreed plan (topic 7). The worked examples are computed here from the same formulas.
If the game code changes, change this file in the same turn. Writes docs/damage_formula.excalidraw.
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "damage_formula.excalidraw"))

EL = []
rnd = random.Random(73)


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


W = 1500


def box(y, title, color, bg, body, size=16):
    lines = body.count("\n") + 1
    h = 56 + lines * size * 1.25 + 24
    rect(40, y, W, h, bg, color)
    rect(40, y, W, 44, color, color)
    text(54, y + 11, title, 20, "#ffffff")
    text(56, y + 58, body, size, "#1e1e1e")
    return y + h + 30


text(40, 0, "สูตรคำนวณดาเมจทั้งหมด (ใช้ตรวจว่าเกมคิดถูก)", 30)
text(40, 46, "✅ = อ่านจากโค้ดในเกมจริง 2026-12-03 · 🕓 = แผนที่ตกลงแล้ว ยังไม่ได้ทำ · ทุกขั้นคิดบน server", 17, "#868e96")
Y = 100

Y = box(Y, "① ผู้เล่นตีมอน — ดาเมจกายภาพ ✅", "#c92a2a", "#fff5f5",
        "ขั้น 1  ATK ฐาน         = ดาเมจสายอาวุธ (Config.Weapons) + ATK จากของ (Gear_ATK)\n"
        "ขั้น 2  โบนัสเลเวล       = × (1 + 0.08 × (เลเวลผู้เล่น − 1))          Lv 1 = ×1 · Lv 10 = ×1.72 · Lv 100 = ×8.92\n"
        "ขั้น 3  Physical %       = × (1 + Gear_PhysDmg) · สายเวท (Staff / Grimoire) ใช้ Gear_MagicDmg แทน ✅\n"
        "ขั้น 4  Passive อาวุธ    = × Psv_Dmg_<อาวุธ>                            ไม่มี node = ×1\n"
        "ขั้น 5  ตัวคูณท่า          = ตีธรรมดา ×1 (ท่าปิดคอมโบบางอาวุธ ×1.3) · สกิล × DamageMult ÷ จำนวนครั้งที่โดน\n"
        "ขั้น 6  สุ่มแกว่ง          = ตีธรรมดา × 0.90–1.10 · สกิล × 0.95–1.05\n"
        "ขั้น 7  ชั้นยังไม่ปลดล็อค = × 0.10 (และไม่ได้ EXP / ทอง / ของ)\n"
        "ขั้น 8  เกราะมอน         = × (1 − max(0, min(35%, 1.2% × เลเวลมอน) − Armor pen ≤30%))   บอสเพดาน 50% · ลดกายภาพ / เวท ✅\n"
        "ขั้น 9  คริ (สุ่มทีเดียวต่อครั้ง ใช้กับทุกส่วนของดาเมจ) — ดู ③\n"
        "ขั้น 10 ปัดเศษ           = ปัดเป็นจำนวนเต็ม · กายภาพขั้นต่ำ 1")

Y = box(Y, "② ไม่มีดาเมจธาตุ (ตัดออกจากสเตตัสทั้งเกม 2026-12-07) ✅", "#e8590c", "#fff4e6",
        "• ไม่มีสเตตัส Fire / Thunder / Wind / Frost (ค่าคงที่, %, เจาะ, ต้าน) บนของ · ไม่มีโหนดธาตุ / ต้านธาตุ / Status chance ใน Passive tree\n"
        "• ทุกการตีผู้เล่น → มอน = ดาเมจกายภาพ / เวทก้อนเดียว (ขั้น 1–10) · ตัวเลขดาเมจบนหัวเป็นสีขาว (คริ = ทอง / ส้ม)\n"
        "• DoT / สถานะ (burn, bleed, poison, shock) เป็นสถานะของสกิลเอง — สเตตัสไม่เกี่ยวกับ DoT · ธีมสี / ไอคอนของสกิลเป็นแค่หน้าตา")

Y = box(Y, "③ คริ ✅", "#f08c00", "#fff9db",
        "โอกาสคริ  = 10% (พื้นฐาน) + Gear_CritRate + Psv_Crit (+ บัฟ Battle Focus ระหว่างมีผล) · เพดาน 100%\n"
        "ถ้าคริ    = ดาเมจ × (1.5 + Gear_CritDamage + Psv_CritDmg)\n"
        "หน้าสเตตัสโชว์ Crit damage = ตัวคูณ − 1 (×1.5 โชว์ 50%) · เพดาน 200% (×3) ✅ ใส่ในเกมแล้ว (Config.Caps)")

Y = box(Y, "④ มอนตีผู้เล่น ✅", "#1971c2", "#e7f5ff",
        "ดาเมจมอน  = Damage + PerLevel.Damage × (เลเวลมอน − เลเวลฐาน) · ท่าพิเศษ × DamageMul (เช่น Rotboar พุ่งชน ×1.3) · บอส = ค่าในสกิล\n"
        "ลำดับตอนโดน:\n"
        "  1. อยู่ในเมือง (Floor 0)           → ไม่โดนเลย\n"
        "  2. ท่ากัน / Parry ของสกิลกำลังทำงาน → 0 (ครั้งแรกที่กันได้ = สวนกลับ)\n"
        "  3. Defense ✅         → × (1 − DEF ÷ (DEF + 60 + 6 × เลเวลผู้เล่น)) · เพดานลด 75% · DEF = Gear_DEF × Psv_DEFMult\n"
        "  4. ปัดเศษ ขั้นต่ำ 1\n"
        "  5. Bulwark block (สกิล)             → 0 (นับยอดไว้ทำโล่)\n"
        "  6. โล่จากสกิล (Shield)               → ซับก่อน เหลือเท่าไรค่อยเข้าเลือด\n"
        "DamagePlayer(ผู้เล่น, ดาเมจ, มอน): Defense ลดดาเมจกายภาพ · พิษ / เลือดไหล (DoT) ไม่โดน Defense · ไม่มีธาตุในสเตตัสแล้ว (2026-12-07)")

# ---- worked examples (computed from the formulas above)
lv, gs, gatk, phys = 10, 14, 4, 0.10
mlv = 9
lvm = 1 + 0.08 * (lv - 1)
atk = (gs + gatk) * lvm * (1 + phys)
armor = min(0.35, 0.012 * mlv)
hit = atk * (1 - armor)
hit = atk * (1 - armor)
crit = 1.5
bear = 40 + 4.4 * (8 - 5)
pdef, plv = 20, 8
red = pdef / (pdef + 60 + 6 * plv)
Y = box(Y, "⑤ ตัวอย่างคำนวณ (ใช้เทียบกับเกม · ไม่นับสุ่มแกว่ง)", "#2f9e44", "#ebfbee",
        f"ก) ผู้เล่น Lv {lv} ถือดาบใหญ่ (ดาเมจสาย {gs}) + ของ ATK {gatk}, Physical {int(phys * 100)}% · ตีธรรมดาใส่มอน Lv {mlv}\n"
        f"   ATK = ({gs} + {gatk}) × {lvm:.2f} × {1 + phys:.2f} = {atk:.1f}   ← เลขนี้คือ ATK ในหน้าสเตตัส\n"
        f"   เกราะมอน Lv {mlv} = {armor:.1%} → กายภาพ {atk:.1f} × {1 - armor:.3f} = {hit:.1f} → ขึ้น {round(hit)}\n"
        f"   ถ้าคริ ×{crit}: {round(hit * crit)}\n"
        f"ข) Thornback Bear Lv 8 ตี: 40 + 4.4 × (8 − 5) = {bear:.1f} · ผู้เล่น Lv {plv} มี DEF {pdef}\n"
        f"   ลด = {pdef} ÷ ({pdef} + 60 + 6 × {plv}) = {red:.1%} → {bear:.1f} × {1 - red:.3f} = {bear * (1 - red):.1f} → โดน {int(bear * (1 - red))}")

# ================= ⑥ full planned formula with EVERY stat we agreed (topic 7) + a calculator for the examples
Y = box(Y, "⑥ สูตรเต็มตามแผน — ใช้ทุกสเตตัสที่ตกลงกัน (หัวข้อ 7) 🕓", "#5f3dc4", "#f3f0ff",
        "ฝั่งคนตี (ทำทีละขั้น)\n"
        "A1  ATK ฐาน      B = ดาเมจสายอาวุธ + ATK อาวุธ (base) + ATK แหวน (base) + ATK affix\n"
        "A2  ตัวคูณร่วม    M = (1 + 0.08 × (Lv − 1)) × ตัวคูณท่า (ตีธรรมดา 1 / สกิล DamageMult ÷ จำนวนครั้ง) × สุ่มแกว่ง\n"
                "A3  ดาเมจ          P = B × M × (1 + Physical %) × Passive อาวุธ        [สายเวท: Magic % แทน Physical %]\n"
                "A4  คริ             โอกาส = Crit rate − Crit resistance ของเป้า (0–100%) · ถ้าคริ: P × (1.5 + Crit damage) (สูงสุด ×3)\n"
        "ฝั่งคนโดน\n"
        "D1  หลบ            โอกาส = Eva ÷ (Eva + 2 × (60 + 6 × Lv คนโดน)) − Accuracy คนตี (0–50%) · หลบได้ = 0 ทั้งครั้ง · ท่ามีวงเตือนหลบไม่ได้ · มอนไม่หลบ\n"
        "D2  กายภาพ / เวท  P × (1 − max(0, ลด − Armor pen))   ลด = เกราะมอน (1.2% × Lv, ≤35%, บอส ≤50%) หรือ DEF ÷ (DEF + 60 + 6 × Lv) ผู้เล่น (≤75%) · เจาะ ≤30%\n"
                "D4  PvP             × 0.5 (ผู้เล่นตีผู้เล่นเท่านั้น)\n"
        "D5  รวม             ดาเมจ = ปัดเศษ (P) · ขั้นต่ำ 1\n"
        "D6  Ward (INT)     โล่ซับก่อน: โล่ลด = ดาเมจ × (1 + Ward Break คนตี, ≤ +100%) · โล่ไม่พอ → ส่วนที่เหลือ ÷ (1 + Ward Break) เข้าเลือด · DoT ข้ามโล่\n"
        "D7  เลือด           HP − ที่เหลือ\n"
        "หลังตี\n"
        "L1  ดูดเลือด        คนตีฟื้น = ดาเมจที่เข้า × Lifesteal (≤10%) · ฟื้นรวมทุกแหล่งไม่เกิน 20% Max HP ต่อวิ\n"
        "L2  สถานะ          สกิลที่มีสถานะ: โอกาส / ความแรง = ของสกิลเอง (สเตตัสไม่เกี่ยว) · เวลาติด × (1 − Status resistance คนโดน, ≤50%)\n"
        "ความถี่ (DPS)\n"
        "S1  ตีธรรมดา        ครั้ง/วิ = 1 ÷ ตีทุก (วิ) × (1 + Attack speed − โดนทำช้า)   (−50% ถึง +200%)\n"
        "S2  สกิล             ท่ากายภาพเร็วขึ้น ÷ (1 + Combat speed ≤ +50%) · ร่ายเวท ÷ (1 + Cast speed ≤ +100% = ทันที) · คูลดาวน์ × (1 − CDR ≤ 40%)\n"
        "✔ ตกลง 2026-12-03: ดาเมจพื้นฐานสายเวท (Staff / Grimoire) โดนเกราะมอน / Defense เหมือนกายภาพ (ขั้น D2) · ไม่มีสเตตัสป้องกันเวทแยก", 15)


def calc(B, lv, skill, c, phys, passive, flat_el, el_pct, crit_dmg, crit, armor_or_red, apen, res, epen, pvp=False,
         ward=0, wbreak=0):
    """returns step lines + final numbers (no random spread)"""
    M = (1 + 0.08 * (lv - 1)) * skill
    P = B * M * (1 + phys) * passive
    E = 0.0  # no element damage (user 2026-12-07)
    cm = (1.5 + crit_dmg) if crit else 1
    P = P * cm
    P2 = P * (1 - max(0, armor_or_red - apen))
    eres = 0.0
    E2 = 0.0
    tot = (P2 + E2) * (0.5 if pvp else 1)
    tot = max(1, round(tot))
    hp = tot
    if ward:
        need = tot * (1 + wbreak)
        if ward >= need:
            ward_left, hp = ward - need, 0
        else:
            ward_left, hp = 0, (need - ward) / (1 + wbreak)
        return M, P, E, P2, eres, E2, tot, ward_left, hp
    return M, P, E, P2, eres, E2, tot, None, hp


# attacker: Lv 50 greatsword (class 14) + weapon base ATK 17 + 2 rings 5 + affix ATK 6, Physical 30%, crit damage +80%, armor pen 15%
A = dict(B=14 + 17 + 5 + 6, lv=50, skill=1.0, c=0.0, phys=0.30, passive=1.0, flat_el=0, el_pct=0.0, crit_dmg=0.80,
         apen=0.15, epen=0.0)
lines = [f"คนตี: Lv 50 ดาบใหญ่ · B = 14 + 17 + 5 + 6 = {A['B']} · Physical 30% · Crit damage +80% · เจาะเกราะ 15%"]
M, P, E, P2, er, E2, tot, _, _ = calc(**A, crit=False, armor_or_red=0.35, res=0.20)
lines.append(f"ก) ตีมอน Lv 50 (เกราะ 35%) ตีธรรมดา ไม่คริ:  M = {M:.2f} · P = 42 × {M:.2f} × 1.3 = {P:.1f}")
lines.append(f"   เกราะ 35% − เจาะ 15% = 20% → P {P2:.1f} · รวม = {tot}")
M, P, E, P2, er, E2, tot, _, _ = calc(**A, crit=True, armor_or_red=0.35, res=0.20)
lines.append(f"   ถ้าคริ (×2.3): P {P2:.1f} = {tot}")
red = 0.40
M, P, E, P2, er, E2, tot, _, _ = calc(**A, crit=False, armor_or_red=red, res=0.45, pvp=True)
lines.append(f"ข) PvP ตีผู้เล่น STR Lv 50 (Defense ลด 40%): P × (1 − (40% − 15%)) = {P2:.1f}")
lines.append(f"   × 0.5 (PvP) = {tot}")
M, P, E, P2, er, E2, tot, wl, hp = calc(**A, crit=False, armor_or_red=0.0, res=0.0, pvp=True, ward=300, wbreak=0.40)
lines.append(f"ค) PvP ตีผู้เล่น INT (ไม่มี Defense, โล่ Ward 300) + Ward Break 40%: ดาเมจ {tot} → โล่ลด {tot * 1.4:.0f} เหลือ {wl:.0f} · เลือดไม่ลด")
lines.append(f"ง) DPS ตีธรรมดาดาบใหญ่ (ตีทุก 1.15 วิ) + Attack speed 40%: 1 ÷ 1.15 × 1.4 = {1 / 1.15 * 1.4:.2f} ครั้ง/วิ · ดูดเลือด 5% จากข้อ ก = ฟื้น {0.05 * calc(**A, crit=False, armor_or_red=0.35, res=0.20)[6]:.1f} ต่อครั้ง")
Y = box(Y, "⑦ ตัวอย่างคำนวณด้วยสูตรเต็ม (ไม่นับสุ่มแกว่ง · คำนวณจากโค้ดในไฟล์นี้)", "#2f9e44", "#ebfbee", "\n".join(lines), 15)


doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
