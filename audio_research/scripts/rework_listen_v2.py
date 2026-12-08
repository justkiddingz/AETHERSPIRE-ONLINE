"""Listening pages for rework v2: one page per weapon (basics = the recipes the user had picked before; skills = rework_sounds_v2.py)
+ an index. LISTENING ONLY - nothing goes in the game before the user's OK. Needs the approved basic rounds rebuilt first
(basic_attack_sounds_v1/v2, greatsword_basic_sounds_v3, sws/spear/staff_skill_sounds_v1).
    .venv/Scripts/python.exe scripts/rework_listen_v2.py
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preview
from dsp import OUTPUT

V2 = os.path.join(OUTPUT, "rework_v2")
LISTEN = os.path.join(V2, "_listen")
OLD = "เสียงที่คุณเคยเลือกไว้ (สูตรเดิม ไม่ได้แก้)"
NEW = "ทำใหม่ (ลม / ผ้า / ไม้ / ทราย / น้ำ ไม่มีโน้ต)"
NAMES = dict(p.split("=", 1) for p in (
    "BarbedVolley=Barbed Volley|Blizzard=Blizzard|BastionSlam=Scales of Judgment|FrostBarrier=Frost Barrier|BlinkAway=Blink Away|"
    "GaleLunge=Dragon Pierce|ShieldCharge=Aegis Surf|LeapSlam=Leap Slam|HoldTheLine=Holy Portcullis|RazorGale=Dragon Fangs|"
    "Consecration=Chains of Verdict|CycloneSweep=Dragon Circle|GnawingShade=Gnawing Shade|MagmaCrusher=Magma Crusher|AetherOrb=Aether Orb|"
    "GuardedRetreat=Knight's Echo|VenomCyclone=Venom Cyclone|UmbralVeil=Umbral Veil|Skyfall=Heaven Dive|GiantsEmbrace=Giant's Embrace|"
    "SmokeVeil=Smoke Veil|IceShackle=Ice Shackle|NightClap=Night Clap|DevouringMire=Devouring Mire|GiantsFist=Giant's Fist|"
    "CinderCleave=Cinder Cleave|ShadowSwap=Shadow Swap|ShockwaveArrow=Shockwave Arrow|WindVault=Lightning Step|ShieldBash=Gavel of Law|"
    "GreatParry=Parry|UmbralFlash=Umbral Flash|MirageStep=Mirage Step|PinningShot=Pinning Shot|EvasiveRoll=Evasive Roll|ArrowRain=Arrow Rain|"
    "SomersaultVolley=Somersault Volley|ShadowBind=Shadow Bind|GaleWall=Coiling Guard|SanguineBulwark=Sanguine Bulwark|FadeStep=Fade Step|"
    "FlameWave=Flame Wave|RadiantSmite=Sentence Blade|RimeNeedle=Rime Needle|PowerSlash=Volcanic Plunge|ArcaneComet=Arcane Comet|"
    "SearingUppercut=Molten Twist|RendingFlurry=Dragon Coil|PinningThrust=Heaven Nail|NerveStrike=Nerve Strike|GlacialSlam=Glacial Slam|"
    "Hemorrhage=Hemorrhage|DancingBlades=Dancing Blades|SerratedArrow=Serrated Arrow|ShadowStab=Shadow Stab").split("|"))

# weapon -> (page title, [(config key, approved file or None = from rework_v2)])
BASIC = {
    "Bow": ("ธนู", [("Bow_Shot%d" % i, "basic_attacks_v2/Bow_D1_DrawThup") for i in (1, 2, 3)]),
    "Grimoire": ("คัมภีร์", [("Grimoire_Cast%d" % i, None) for i in (1, 2, 3)]),
    "SwordShield": ("ดาบโล่", [("SwordShield_Slash1", "sws_v1/B1B_Slash1_Heavy"), ("SwordShield_Slash2", "sws_v1/B2B_Slash2_Heavy"), ("SwordShield_Bash", "sws_v1/B3B_Bash_Crunch")]),
    "Spear": ("หอก", [("Spear_Thrust%d" % i, "spear_v1/B%dB_Thrust%d" % (i, i)) for i in (1, 2, 3)]),
    "Daggers": ("มีดคู่", [("Dagger_Slash%d" % i, "basic_attacks_v1/Dagger_A_ThinCut") for i in (1, 2, 3)]),
    "Greatsword": ("ดาบใหญ่", [("Greatsword_Chop", "greatsword_v3/A1_Chop"), ("Greatsword_Sweep", "greatsword_v3/A2_Sweep"), ("Greatsword_Slam", "greatsword_v3/A3_Slam")]),
    "Staff": ("คทา", [("Staff_OrbLight", "staff_v1/B1B_OrbLight"), ("Staff_OrbCurve", "staff_v1/B2B_OrbCurve"), ("Staff_OrbBig", "staff_v1/B3B_OrbBig")]),
}

links = []
for weapon, (thai, basics) in BASIC.items():
    folder = os.path.join(LISTEN, weapon)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    recipes, taken, n = [], set(), 0

    def add(src, stem, title, note):
        shutil.copy(src, os.path.join(folder, stem + ".wav"))
        recipes.append({"id": stem, "title": title, "approach": note, "sources": [], "processing": []})

    for i, (key, approved) in enumerate(basics, 1):
        # the finished set keeps one file per config key in rework_v2/<Weapon>/
        dst = os.path.join(V2, weapon, key + ".wav")
        if approved:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(os.path.join(OUTPUT, approved + ".wav"), dst)
        add(dst, "%02d_%s" % (i, key), "ตีธรรมดา จังหวะ %d" % i, OLD if approved else NEW)
        taken.add(key + ".wav")
    n = len(basics)
    for name in sorted(os.listdir(os.path.join(V2, weapon))):
        if name.endswith(".wav") and name not in taken:
            n += 1
            sid = name[:-4].replace("_Skill", "")
            title = "Parry สวนกลับ" if sid == "GreatParry_Counter" else NAMES.get(sid, sid)
            add(os.path.join(V2, weapon, name), "%02d_%s" % (n, name[:-4]), title, NEW)
    with open(os.path.join(folder, "recipes.json"), "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=1)
    page = preview.main(folder)
    links.append((thai, os.path.relpath(page, LISTEN).replace("\\", "/"), len(recipes)))

with open(os.path.join(LISTEN, "index.html"), "w", encoding="utf-8") as f:
    f.write("<meta charset='utf-8'><body style='background:#161820;color:#e8ecf5;font:20px sans-serif;padding:40px'>"
            "<h1>ฟังเสียงอาวุธ รอบ 2</h1><p>ยังไม่เข้าเกม รอคุณฟังก่อน</p><ul>"
            + "".join("<li style='margin:14px'><a style='color:#78c8ff' href='%s'>%s</a> (%d เสียง)</li>" % (h, t, c) for t, h, c in links)
            + "</ul></body>")
print(os.path.join(LISTEN, "index.html"))
