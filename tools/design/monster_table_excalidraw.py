"""
Board topic: monster table per floor / zone (user 2026-12-03) - name, level range, look, behaviour, HP, EXP, gold, drops.
Numbers = the game's Config.Monsters / Config.MonsterZones / Config.Loot (read from Studio 2026-12-03). Change them
there AND here (board must match the game). Writes docs/monster_table.excalidraw (merged by board_excalidraw.py).
"""
import json, os, random

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "monster_table.excalidraw"))

# ---- game data (Config)
ZONES = [("Meadow", "Sunlit Meadow", 1, 4), ("Mosswood", "Mosswood", 5, 8), ("Hollow", "Sporecap Hollow", 9, 12),
         ("Ruins", "Rootbound Ruins", 13, 15)]
# key: name, base level, HP, PerLevel HP, EXP, PerLevel EXP, look, aggressive (True / False / chance), zone, count
MONS = [
    ("Hornhare", 1, 44, 13.1, 15, 8, "กระต่ายมีเขา\nน้ำตาล / เทา / ขาว", False, "Meadow", 14),
    ("Puff Slime", 1, 35, 10.9, 12, 7, "สไลม์กลมพอง มีหน้าตา\nฟ้า / เขียว / ม่วง", 0.3, "Meadow", 6),
    ("Sproutling", 5, 76, 15.3, 45, 10, "ต้นอ่อนเดินได้\nSpring / Autumn / Blossom", 0.5, "Mosswood", 10),
    ("Thornback Bear", 5, 109, 16.4, 60, 10, "หมีหลังหนาม\nน้ำตาล / ดำ / ขาว", True, "Mosswood", 5),
    ("Capshroom", 9, 87, 15.3, 80, 12, "เห็ดหมวก\nแดง / ฟ้า / ม่วง", True, "Hollow", 7),
    ("Rotboar", 9, 164, 21.8, 95, 12, "หมูป่าเหลี่ยม มีหนาม\nUmber / Ashen / Dusk", 0.7, "Hollow", 8),
    ("Mossguard", 13, 283, 32.7, 150, 15, "ยามหินมีมอส\nGranite / Sandstone / Basalt", True, "Ruins", 5),
    ("Thornwolf", 13, 185, 21.8, 130, 14, "หมาป่าเหลี่ยม มีหนาม\nเทา / น้ำตาล / เงา", True, "Ruins", 6),
]
MATS = {"Capshroom": "สปอร์ 50% (1–3)", "Rotboar": "เขี้ยวหมูป่า 50% (1–2)", "Thornwolf": "หนังหมาป่า 50% (1–2)"}
GOLD = (6, 3, 0.3)          # Base, PerLevel, Spread
ITEM, POTION = 0.30, 0.15     # IN GAME now (Floor 1, temporary). PLAN base per kill (user 2026-12-03): gold 100% · item 10% · own material 40%
BOSS = ("Grovewarden", 15, 4000, 1500, 20, 3)   # name, level, HP, EXP, gold x, chance x

# ---- Floor 1 materials: names proposed in the items plan (topic 6); 3 already exist in game
F1_MAT = {"Hornhare": "Hare Horn", "Puff Slime": "Slime Gel", "Sproutling": "Sprout Leaf", "Thornback Bear": "Bear Claw",
          "Mossguard": "Moss Core"}

# ---- attack moves (column "ท่าโจมตี"). Floor 1 = game Config (Attacks / AttackRange); others = plan, several moves
# can mix melee (ใกล้) and ranged (ไกล).
ATTACKS = {
    "Hornhare": "ใกล้: พุ่งชน", "Puff Slime": "ใกล้: เด้งทับ", "Sproutling": "ใกล้: ฟาดกิ่ง",
    "Thornback Bear": "ใกล้: ตะปบ", "Capshroom": "ไกล: ยิง (26 studs)",
    "Rotboar": "ใกล้: ขวิดวงกลม\nใกล้: พุ่งชน (CD 7 วิ)", "Mossguard": "ไกล: ยิง (26 studs)",
    "Thornwolf": "ใกล้: กัด", "Grovewarden": "ไกล: Spore Breath (กรวย)\nใกล้: Ground Explosion",
    # floor 2
    "Bogtoad": "ใกล้: กระโดดทับ\nไกล: แลบลิ้นดึง", "Mire Leech": "ใกล้: ดูดเลือด",
    "Mistwisp": "ไกล: ลูกหมอก", "Swamp Lurker": "ใกล้: งับ\nใกล้: ม้วนตัวฟาดหาง",
    "Bloatcap": "ใกล้: ระเบิดสปอร์ (วง)", "Marsh Stalker": "ใกล้: จิกแทง",
    "Bog Golem": "ใกล้: ทุบ\nไกล: ปาก้อนโคลน", "Voltgill Eel": "ไกล: ช็อตไฟฟ้า (เส้น)",
    "Bogmaw": "ใกล้: งับกวาด\nไกล: พ่นโคลน (กรวย)\nเรียก Bogtoad",
    # floor 3
    "Dune Scuttler": "ใกล้: หนีบ", "Sand Jerboa": "ใกล้: เตะกระโดด",
    "Pricklet": "ไกล: ยิงหนาม 3 ทาง", "Sunscale Lizard": "ใกล้: ข่วน\nไกล: พ่นไฟ (กรวย)",
    "Dust Jackal": "ใกล้: กัด (มาเป็นฝูง)", "Scorch Scorpion": "ใกล้: หนีบ\nใกล้: แทงหางไฟ",
    "Sandstone Sentinel": "ใกล้: ทุบพื้น (วง)", "Mirage Djinn": "ไกล: ลมหมุน\nวาร์ปหลบ",
    "Sandcoil": "ใกล้: รัด\nไกล: มุดทรายโผล่ใต้เท้า\nไกล: พายุทราย",
    # floor 4
    "Yetling": "ใกล้: ทุบ", "Frostquill": "ไกล: ยิงหนามน้ำแข็ง",
    "Rime Elk": "ใกล้: พุ่งขวิด", "Frost Lynx": "ใกล้: ตะปบ 2 ครั้ง\nกระโจนเข้าหา",
    "Shardback Tortoise": "ใกล้: หดตัวหมุนชน", "Icicle Bat": "ใกล้: โฉบกัด",
    "Glacier Brute": "ใกล้: ทุบพื้นน้ำแข็ง (วง)\nไกล: ปาก้อนน้ำแข็ง", "Rime Wraith": "ไกล: ลูกบอลหิมะ (ทำช้า)",
    "Rimefang": "ใกล้: ตะปบ\nไกล: หอนลมหนาว (กรวย)\nกระโจนข้ามลาน",
    # floor 5
    "Cinder Imp": "ไกล: ลูกไฟ", "Ember Beetle": "ใกล้: ชน\nระเบิดตอนตาย",
    "Magma Slug": "ใกล้: พ่นลาวา\nทิ้งพื้นไฟ", "Salamander": "ใกล้: ฟาดหางไฟ",
    "Obsidian Golem": "ใกล้: ทุบ 2 มือ", "Forge Hound": "ใกล้: กัด\nไกล: พ่นถ่านไฟ",
    "Flame Wraith": "ไกล: ลูกไฟตามตัว", "Magma Drake": "ใกล้: งับ\nไกล: พ่นไฟ (กรวย)",
    "Magmaw": "ใกล้: งับ\nไกล: ฝนลาวา (วงสุ่ม)\nไกล: มุดดินโผล่",
    # floor 6
    "Ruin Crawler": "ใกล้: กัด\nไกล: ยิงใยหิน (ทำช้า)", "Gale Harpy": "ไกล: ขนนกลม\nใกล้: โฉบ",
    "Thunderhorn Ram": "ใกล้: พุ่งชนสายฟ้า", "Storm Sprite": "ไกล: สายฟ้าเด้ง",
    "Rune Sentinel": "ใกล้: ฟันดาบ\nใกล้: โล่ป้องกัน", "Galehawk": "ไกล: ดิ่งโจมตีจากฟ้า",
    "Voltaic Construct": "ไกล: เลเซอร์ไฟฟ้า (เส้น)\nใกล้: ช็อตรอบตัว", "Tempest Knight": "ใกล้: ฟันหอก\nไกล: คลื่นลม (เส้น)",
    "Tempest Roc": "ไกล: ฟ้าผ่าวงสุ่ม\nไกล: ลมพัดกระเด็น\nใกล้: ตะปบ",
    # floor 7
    "Aether Wisp": "ไกล: ลำแสงอีเธอร์", "Prism Sentinel": "ใกล้: ฟาด\nไกล: ลำแสงหักเห",
    "Echo Phantom": "ใกล้/ไกล: เลียนท่าอาวุธผู้เล่น", "Astral Hound": "ใกล้: กัด\nวาร์ปเข้าหา",
    "Starbloom Treant": "ใกล้: ฟาดราก\nไกล: ดอกดาวระเบิด", "Seraph Guardian": "ใกล้: ฟันดาบแสง\nฮีลพวกเดียวกัน",
    "Void Herald": "ไกล: ลูกบอลความมืด\nเรียกมอนเสริม", "Aether Colossus": "ใกล้: ทุบพื้น (วงใหญ่)\nไกล: ปาผลึก",
    "The Spire Sovereign": "หลายเฟส · ใช้ธาตุครบ 5\nใกล้ + ไกล ผสม",
}

# ---- Floors 2-7: PLANNED by Claude (user 2026-12-03: "คิดชื่อตามตีม ยังไม่ปั้นจริง แก้ทีหลังได้"). Floor names / bosses
# are the approved ones (design-decisions). 4 zones x 2 monsters per floor like Floor 1. Numbers not designed yet.
# floor, name, theme, gear tier, [(zone, lo, hi, [(monster, look, behaviour, element, material)])], boss (name, look, element, material)
FLOORS = [
    (2, "Mistfen Marsh", "หนองน้ำ / หมอก", "Adept", [
        ("Reedmire Shallows", 16, 19, [("Bogtoad", "คางคกยักษ์ตัวปุ่ม ลิ้นยาว", "ไม่ตีก่อน", "—", "Toad Wart"),
                                       ("Mire Leech", "ปลิงยักษ์ ตัวเงาลื่น", "ตีก่อน 30%", "—", "Leech Slime")]),
        ("Drowned Grove", 20, 23, [("Mistwisp", "ดวงวิญญาณหมอก ลอยได้", "ตีก่อน 50%", "Wind", "Mist Essence"),
                                   ("Swamp Lurker", "จระเข้หนองน้ำ หลังมีตะไคร่", "ตีก่อนเสมอ", "—", "Lurker Scale")]),
        ("Fungal Bog", 24, 27, [("Bloatcap", "เห็ดพองพิษ ระเบิดสปอร์", "ตีก่อนเสมอ", "—", "Bloat Spore"),
                                ("Marsh Stalker", "นกกระสายักษ์ ขายาว จะงอยแหลม", "ตีก่อน 70%", "—", "Stalker Plume")]),
        ("Sunken Shrine", 28, 30, [("Bog Golem", "โกเลมโคลน มีรากพัน", "ตีก่อนเสมอ", "—", "Bog Clay"),
                                   ("Voltgill Eel", "ปลาไหลไฟฟ้า ครีบเรืองแสง", "ตีก่อนเสมอ", "Thunder", "Volt Gill")])],
     ("Bogmaw", "อสูรปากหนองยักษ์ (คางคก + งู)", "—", "Bogmaw Fang")),
    (3, "Sunscar Dunes", "ทะเลทราย", "Veteran", [
        ("Golden Flats", 31, 34, [("Dune Scuttler", "ปูทราย กระดองหิน", "ไม่ตีก่อน", "—", "Scuttler Shell"),
                                  ("Sand Jerboa", "หนูกระโดดหูยาว มีเขาเล็ก", "ไม่ตีก่อน", "Wind", "Jerboa Tail")]),
        ("Cactus Wastes", 35, 38, [("Pricklet", "กระบองเพชรเดินได้ ยิงหนาม", "ตีก่อน 50%", "—", "Cactus Needle"),
                                   ("Sunscale Lizard", "กิ้งก่าเกล็ดส้ม พ่นไฟ", "ตีก่อน 70%", "Fire", "Sunscale")]),
        ("Bone Canyon", 39, 42, [("Dust Jackal", "หมาจิ้งจอกทะเลทราย มาเป็นฝูง", "ตีก่อนเสมอ", "—", "Jackal Hide"),
                                 ("Scorch Scorpion", "แมงป่องหางไฟ", "ตีก่อนเสมอ", "Fire", "Scorch Stinger")]),
        ("Mirage Ruins", 43, 45, [("Sandstone Sentinel", "รูปปั้นหินทรายเดินได้", "ตีก่อนเสมอ", "—", "Sandstone Core"),
                                  ("Mirage Djinn", "ภูตลมร่างโปร่ง ครึ่งตัว", "ตีก่อนเสมอ", "Wind", "Mirage Dust")])],
     ("Sandcoil", "งูทรายยักษ์ ขดตัวมุดทราย", "Wind", "Sandcoil Scale")),
    (4, "Frostveil Peaks", "ภูเขาหิมะ", "Elite", [
        ("Snowdrift Slopes", 46, 49, [("Yetling", "ลูกเยติขนฟู", "ไม่ตีก่อน", "Frost", "Yeti Fluff"),
                                      ("Frostquill", "เม่นหนามน้ำแข็ง", "ตีก่อน 30%", "Frost", "Frost Quill")]),
        ("Pine Hollow", 50, 53, [("Rime Elk", "กวางเขาน้ำแข็ง", "ตีก่อน 50%", "Frost", "Rime Antler"),
                                 ("Frost Lynx", "แมวป่าขนขาว ลายฟ้า", "ตีก่อนเสมอ", "—", "Lynx Pelt")]),
        ("Crystal Caves", 54, 57, [("Shardback Tortoise", "เต่ากระดองผลึกน้ำแข็ง", "ตีก่อน 70%", "Frost", "Ice Shard"),
                                   ("Icicle Bat", "ค้างคาวปีกน้ำแข็ง มาเป็นฝูง", "ตีก่อนเสมอ", "Frost", "Bat Wing")]),
        ("Summit Ridge", 58, 60, [("Glacier Brute", "ยักษ์น้ำแข็งแขนใหญ่", "ตีก่อนเสมอ", "Frost", "Glacier Heart"),
                                  ("Rime Wraith", "วิญญาณพายุหิมะ", "ตีก่อนเสมอ", "Frost", "Wraith Frost")])],
     ("Rimefang", "เสือเขี้ยวดาบน้ำแข็งยักษ์", "Frost", "Rimefang Tusk")),
    (5, "Cinder Depths", "ลาวา", "Champion", [
        ("Ashen Tunnels", 61, 64, [("Cinder Imp", "ภูตตัวเล็ก หางไฟ", "ตีก่อน 50%", "Fire", "Imp Horn"),
                                   ("Ember Beetle", "ด้วงกระดองถ่านเรืองแดง", "ไม่ตีก่อน", "Fire", "Ember Carapace")]),
        ("Lava Rivers", 65, 68, [("Magma Slug", "ทากลาวา ทิ้งรอยไฟ", "ตีก่อน 70%", "Fire", "Magma Gel"),
                                 ("Salamander", "ซาลาแมนเดอร์ ตัวลุกเป็นไฟ", "ตีก่อนเสมอ", "Fire", "Salamander Tail")]),
        ("Obsidian Forge", 69, 72, [("Obsidian Golem", "โกเลมหินออบซิเดียน รอยแตกลาวา", "ตีก่อนเสมอ", "—", "Obsidian Chunk"),
                                    ("Forge Hound", "หมาหินภูเขาไฟ", "ตีก่อนเสมอ", "Fire", "Hound Cinder")]),
        ("Molten Core", 73, 75, [("Flame Wraith", "วิญญาณเปลวไฟ", "ตีก่อนเสมอ", "Fire", "Living Flame"),
                                 ("Magma Drake", "มังกรเล็กลาวา", "ตีก่อนเสมอ", "Fire", "Drake Scale")])],
     ("Magmaw", "หนอนลาวายักษ์ ปากใหญ่", "Fire", "Magmaw Core")),
    (6, "Stormreach Ruins", "ซากปรักหักพัง / พายุ", "Hero", [
        ("Broken Causeway", 76, 79, [("Ruin Crawler", "แมงมุมหิน ขาเหล็ก", "ตีก่อน 50%", "—", "Crawler Leg"),
                                     ("Gale Harpy", "ฮาร์ปี้ปีกลม", "ตีก่อนเสมอ", "Wind", "Harpy Feather")]),
        ("Shattered Plaza", 80, 83, [("Thunderhorn Ram", "แกะเขาสายฟ้า", "ตีก่อน 70%", "Thunder", "Thunder Horn"),
                                     ("Storm Sprite", "ภูตพายุตัวเล็ก ประกายไฟฟ้า", "ตีก่อนเสมอ", "Thunder", "Sprite Spark")]),
        ("Windswept Towers", 84, 87, [("Rune Sentinel", "ชุดเกราะว่างเปล่า มีรูน", "ตีก่อนเสมอ", "—", "Rune Plate"),
                                      ("Galehawk", "เหยี่ยวพายุ", "ตีก่อนเสมอ", "Wind", "Galehawk Talon")]),
        ("Eye of the Storm", 88, 90, [("Voltaic Construct", "หุ่นกลไกไฟฟ้า", "ตีก่อนเสมอ", "Thunder", "Volt Coil"),
                                      ("Tempest Knight", "อัศวินวิญญาณพายุ", "ตีก่อนเสมอ", "Wind", "Tempest Sigil")])],
     ("Tempest Roc", "นกยักษ์พายุ ปีกสายฟ้า", "Thunder", "Roc Stormfeather")),
    (7, "Aether Sanctum", "ยอดหอคอย", "Legend", [
        ("Starlit Approach", 91, 93, [("Aether Wisp", "ดวงแสงอีเธอร์ลอยได้", "ตีก่อน 50%", "ผสม", "Aether Mote"),
                                      ("Prism Sentinel", "ยามผลึกปริซึม", "ตีก่อนเสมอ", "—", "Prism Fragment")]),
        ("Hall of Echoes", 94, 96, [("Echo Phantom", "ภาพลวงร่างผู้เล่น", "ตีก่อนเสมอ", "ผสม", "Echo Shard"),
                                    ("Astral Hound", "หมาดวงดาว ตัวโปร่งแสง", "ตีก่อนเสมอ", "Frost", "Astral Fur")]),
        ("Celestial Garden", 97, 98, [("Starbloom Treant", "ต้นไม้ดอกดาว", "ตีก่อนเสมอ", "Wind", "Starbloom Petal"),
                                      ("Seraph Guardian", "ผู้พิทักษ์ปีกแสง", "ตีก่อนเสมอ", "Fire", "Seraph Halo")]),
        ("Throne Steps", 99, 100, [("Void Herald", "ทูตความมืด ถือคทา", "ตีก่อนเสมอ", "Thunder", "Void Ink"),
                                   ("Aether Colossus", "ยักษ์อีเธอร์ ตัวใหญ่", "ตีก่อนเสมอ", "ผสม", "Colossus Core")])],
     ("The Spire Sovereign", "เจ้าแห่งหอคอย ร่างมนุษย์สวมมงกุฎ", "ผสม", "Sovereign Crown Shard")),
]

# ---- Floors 2-7 HP / EXP: taken from the SAME model the EXP table (tools/design/exp_curve.py) was built on, so the
# planned hours per floor (x2 each floor) hold: zone-average monster at level L has HP = 18L + 20, EXP = 11.6L.
# Each monster gets a role multiplier (tank / light), normalised so every zone still averages 1.0.
# Bosses use Floor 1's ratio (Grovewarden Lv15: HP 4000 = 13.8x, EXP 1500 = 8.6x a normal Lv15 monster).
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp_curve as _ec
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location('_ib', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'items_base_excalidraw.py'))
_ib = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_ib)
import balance_check_excalidraw as _bc   # monster HP x per floor (topic 10, user approved 2026-12-03)
def _hpx(L):
    return _bc.floor_mult(min(7, (L - 1) // 15 + 1))
TANK = {"Swamp Lurker", "Bog Golem", "Sandstone Sentinel", "Scorch Scorpion", "Shardback Tortoise", "Glacier Brute",
        "Obsidian Golem", "Magma Drake", "Thunderhorn Ram", "Rune Sentinel", "Prism Sentinel", "Aether Colossus",
        "Rime Elk", "Starbloom Treant"}
LIGHT = {"Mire Leech", "Mistwisp", "Sand Jerboa", "Icicle Bat", "Cinder Imp", "Storm Sprite", "Aether Wisp",
         "Gale Harpy", "Dust Jackal", "Galehawk", "Flame Wraith", "Rime Wraith", "Echo Phantom", "Frostquill"}
BOSS_HP_X = 4000 / (18 * 15 + 20)
BOSS_EXP_X = 1500 / (11.6 * 15)


def role(n):
    return 1.3 if n in TANK else 0.75 if n in LIGHT else 1.0


def nice(v):
    return _ec.nice(v)


def plan_stats(n, lo, hi, zone_mons):
    m = role(n) / (sum(role(x[0]) for x in zone_mons) / len(zone_mons))
    hp = lambda L: nice((18 * L + 20) * m * _ib.gear_factor(L) * _hpx(L))   # x weapon + rings of that tier x affix/enhance balance
    ex = lambda L: nice(11.6 * L * m)
    return f"{hp(lo):,}–{hp(hi):,}", f"{ex(lo):,}–{ex(hi):,}"


def boss_stats(L):
    return f"{nice((18 * L + 20) * BOSS_HP_X * _ib.gear_factor(L) * _hpx(L)):,}", f"{nice(11.6 * L * BOSS_EXP_X):,}"

EL = []
rnd = random.Random(31)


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


def gold(lo, hi):
    b, p, s = GOLD
    return f"{b + p * lo}–{b + p * hi}\n(±30%)"


def behave(a):
    if a is True:
        return "ตีก่อนเสมอ"
    if a is False:
        return "ไม่ตีก่อน"
    return f"ตีก่อน {int(a * 100)}%"


text(40, 0, "ตารางมอนสเตอร์ทั้ง 7 ชั้น", 30)
text(40, 48, "ชั้น 1 = ค่าจริงในเกม ✅ (เรทดรอปยังเป็นค่าชั่วคราว) · ชั้น 2–7 = 🕓 แผนของ Claude ยังไม่ปั้น ชื่อ/รูปลักษณ์แก้ได้ · ดรอป 1 รอบต่อตัว → คนดาเมจมากสุด", 17, "#868e96")

COLS = [("ชั้น / โซน", 200), ("มอนสเตอร์", 170), ("เลเวล", 80), ("รูปลักษณ์ (3 สี)", 270), ("นิสัย", 130), ("ท่าโจมตี", 260), ("ธาตุ", 100),
        ("HP", 150), ("EXP / ตัว", 140), ("ทอง", 110), ("ดรอปต่อตัว (ฐาน)", 330)]
X0, Y = 40, 100
HH, RH = 44, 64
x = X0
for name, w in COLS:
    rect(x, Y, w, HH, "#343a40", "#343a40")
    text(x + 10, Y + 12, name, 17, "#ffffff")
    x += w
Y += HH
ZONE_BG = {"Meadow": "#ebfbee", "Mosswood": "#e6fcf5", "Hollow": "#f3f0ff", "Ruins": "#fff4e6"}
for zid, zname, lo, hi in ZONES:
    rows = [m for m in MONS if m[8] == zid]
    zh = RH * len(rows)
    rect(X0, Y, COLS[0][1], zh, ZONE_BG[zid])
    text(X0 + 10, Y + 10, f"ชั้น 1\n{zname}\nLv {lo}–{hi}", 16, "#343a40")
    for k, (n, bl, hp, php, ex, pex, look, ag, _, cnt) in enumerate(rows):
        y = Y + k * RH
        cells = [f"{n}\n({cnt} จุดเกิด)", f"{lo}–{hi}", look, behave(ag), ATTACKS[n], "ไม่มี",
                 f"{round(hp + php * (lo - bl))}–{round(hp + php * (hi - bl))}", f"{ex + pex * (lo - bl)}–{ex + pex * (hi - bl)}",
                 gold(lo, hi),
                 f"ทอง 100% · อุปกรณ์ 10% · วัตถุดิบ 40%\n{MATS[n].split()[0] if n in MATS else F1_MAT[n]} (ในเกมตรงแผนแล้ว)"]
        xx = X0 + COLS[0][1]
        for c, cell in enumerate(cells):
            w = COLS[c + 1][1]
            rect(xx, y, w, RH, ZONE_BG[zid])
            text(xx + 10, y + 10, cell, 15 if c != 1 else 16, "#1e1e1e" if c != 7 else "#1864ab")
            xx += w
    Y += zh

# boss row
bn, bl, bhp, bex, gx, cx = BOSS
cells = [f"ชั้น 1 · ห้องบอส\n(ต้อง Lv 15)", f"{bn} (บอส)", f"{bl}", "ผู้พิทักษ์ป่า ตัวใหญ่ 10×14", "ตีก่อนเสมอ\nเกิดใหม่ 15 นาที", ATTACKS[bn], "ไม่มี",
         f"{bhp:,}", f"{bex:,}\n(ดาเมจ ≥ 5%)", f"≈{(GOLD[0] + GOLD[1] * bl) * gx}\nหารเท่ากัน",
         f"ดรอป 1 รอบ โอกาส ×{cx} (ชั่วคราว)\nสุ่มคนดาเมจ ≥ 5% · Warden Heartwood 🕓"]
xx = X0
for c, cell in enumerate(cells):
    w = COLS[c][1]
    rect(xx, Y, w, RH, "#ffe3e3", "#e03131")
    text(xx + 10, Y + 10, cell, 15, "#c92a2a" if c < 2 else "#1e1e1e")
    xx += w
Y += RH + 30

TW = sum(w for _, w in COLS)
rect(X0, Y, TW, 70, "#f8f9fa", "#adb5bd")
text(X0 + 16, Y + 12,
     "ความหายากอุปกรณ์ในเกม (ชั่วคราว): Common 60 · Uncommon 25 · Rare 10 · Epic 4 · Legendary 1 → แผนใหม่ = นับจาก affix (หัวข้อ 6)\n"
     "ยา = HP หรือ MP Potion 1–3 ขวด · Moss Slime (Lv 3) มีใน Config แต่ไม่ได้วางในแผนที่", 15, "#495057")
Y += 110

FLOOR_BG = {2: "#e6fcf5", 3: "#fff9db", 4: "#e7f5ff", 5: "#fff4e6", 6: "#f3f0ff", 7: "#f8f0fc"}
FLOOR_HEAD = {2: "#0c8599", 3: "#e67700", 4: "#1971c2", 5: "#d9480f", 6: "#5f3dc4", 7: "#a61e4d"}
PR = 60
for fl, fname, theme, tier, zones, boss in FLOORS:
    lo_f, hi_f = zones[0][1], zones[-1][2]
    rect(X0, Y, TW, 44, FLOOR_HEAD[fl], FLOOR_HEAD[fl])
    text(X0 + 12, Y + 11, f"ชั้น {fl} · {fname} · {theme} · Lv {lo_f}–{hi_f} · ชุด {tier}   🕓 แผน (ยังไม่ปั้น)", 19, "#ffffff")
    Y += 44
    bg = FLOOR_BG[fl]
    for zname, lo, hi, mons in zones:
        zh = PR * len(mons)
        rect(X0, Y, COLS[0][1], zh, bg)
        text(X0 + 10, Y + 10, f"{zname}\nLv {lo}–{hi}", 15, "#343a40")
        for k, (n, look, beh, el, mat) in enumerate(mons):
            y = Y + k * PR
            php, pex = plan_stats(n, lo, hi, mons)
            cells = [n, f"{lo}–{hi}", look, beh, ATTACKS[n], el, php, pex, gold(lo, hi), f"ทอง 100% · อุปกรณ์ 10% · วัตถุดิบ 40%\n{mat}"]
            xx = X0 + COLS[0][1]
            for c, cell in enumerate(cells):
                w = COLS[c + 1][1]
                rect(xx, y, w, PR, bg)
                text(xx + 10, y + 10, cell, 15, "#1864ab" if c == 7 else "#1e1e1e" if c != 5 or cell in ("—", "") else "#c2255c")
                xx += w
        Y += zh
    bn, blook, bel, bmat = boss
    bhp_, bex_ = boss_stats(hi_f)
    cells = [f"ห้องบอส\n(ต้อง Lv {hi_f})", f"{bn}\n(บอส)", f"{hi_f}", blook, "ตีก่อนเสมอ\nเกิดใหม่ 15 นาที", ATTACKS[bn], bel,
             "🕓", "🕓\n(ดาเมจ ≥ 5%)", "หารเท่ากัน", f"สุ่มคนดาเมจ ≥ 5%\nวัตถุดิบ: {bmat}"]
    xx = X0
    for c, cell in enumerate(cells):
        w = COLS[c][1]
        rect(xx, Y, w, 80, "#ffe3e3", "#e03131")
        text(xx + 10, Y + 10, cell, 15 if c != 1 else 14, "#c92a2a" if c < 2 else "#1e1e1e")
        xx += w
    Y += 80 + 30

rect(X0, Y, TW, 140, "#fff9db", "#f08c00")
text(X0 + 16, Y + 12,
     "หมายเหตุแผนชั้น 2–7\n"
     "• ชื่อชั้น + ชื่อบอส = ที่ตกลงไว้แล้ว · ชื่อโซน / มอน / รูปลักษณ์ / ธาตุ / วัตถุดิบ = ข้อเสนอของ Claude แก้ได้ทุกช่อง\n"
     "• HP / EXP คำนวณจากโมเดลเดียวกับตาราง EXP (หัวข้อ 1): มอนเฉลี่ยเลเวล L = HP (18L+20) × ตัวคูณอาวุธ (หัวข้อ 8) · EXP 11.6L → ชั่วโมงต่อชั้น ×2 ตรงแผน\n"
     "• ตัวถึก (โกเลม เต่า ยักษ์) ×1.3 · ตัวเบา (ค้างคาว ภูต วิญญาณ) ×0.75 แล้วปรับให้เฉลี่ยในโซน = 1 · บอส = อัตราส่วนเดียวกับ Grovewarden\n"
     "• ทอง = สูตรเดียวกับชั้น 1 (6 + 3 × เลเวล) · ปรับสมดุลจริงอีกทีเมื่อมีอุปกรณ์ + สกิลครบ (ดาเมจผู้เล่นจะโตเร็วกว่าที่โมเดลคิด)",
     15, "#495057")

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL))
