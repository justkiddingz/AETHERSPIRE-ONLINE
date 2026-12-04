"""
ONE Excalidraw board with every design chart side by side (user 2026-12-03: "ใช้ไฟล์เดียวกันทั้งหมด แบ่งพื้นที่ข้างๆ กัน").
Each topic script writes its own .excalidraw; this runs them, places them left -> right with a gap and a big
section title above each, and writes docs/aetherspire_board.excalidraw. The per-topic files are deleted.
New topic: add (script, output, title) to TOPICS - it lands to the right of the last one.
LEFT of x = 0: the old Google Sheet data (sheet_zone_excalidraw.py reads tools/sheets/tables.json).
Run: python tools/design/board_excalidraw.py
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(HERE, "..", "..", "docs"))
OUT = os.path.join(DOCS, "aetherspire_board.excalidraw")
GAP = 300

TOPICS = [
    ("mindmap_excalidraw.py", "mindmap.excalidraw", "0 · แผนผังระบบเกม"),
    ("level_chart_excalidraw.py", "level_chart.excalidraw", "1 · เลเวล + EXP"),
    ("plans_excalidraw.py mastery", "plan_mastery.excalidraw", "2 · Weapon Mastery"),
    ("plans_excalidraw.py party", "plan_party.excalidraw", "3 · ระบบปาร์ตี้"),
    ("loot_share_excalidraw.py", "loot_share.excalidraw", "4 · แบ่ง EXP / ทอง / ของ"),
    ("monster_table_excalidraw.py", "monster_table.excalidraw", "5 · ตารางมอนสเตอร์"),
    ("items_excalidraw.py", "items.excalidraw", "6 · ไอเทม (แผน)"),
    ("stats_options_excalidraw.py", "stats_options.excalidraw", "7 · สเตตัส + ตัวเลือก affix"),
    ("items_base_excalidraw.py", "items_base.excalidraw", "8 · ค่าตั้งต้นอาวุธ + ชุด ต่อชั้น"),
    ("damage_formula_excalidraw.py", "damage_formula.excalidraw", "9 · สูตรคำนวณดาเมจ"),
    ("balance_check_excalidraw.py", "balance_check.excalidraw", "10 · เช็คความสมดุล"),
    ("skills_excalidraw.py", "skills_plan.excalidraw", "11 · สกิลใหม่ (ร่าง)"),
    ("status_marks_excalidraw.py", "status_marks.excalidraw", "12 · สถานะรอบหัว (มาตรฐาน)"),
]


def bbox(els):
    xs, ys = [], []
    for e in els:
        xs += [e["x"], e["x"] + max(0, e["width"])]
        ys += [e["y"], e["y"] + max(0, e["height"])]
        for px, py in e.get("points") or []:
            xs.append(e["x"] + px)
            ys.append(e["y"] + py)
    return min(xs), min(ys), max(xs), max(ys)


merged, cursor = [], 0
for script, out, title in TOPICS:
    name, *args = script.split()   # "script.py arg" = one script drawing several topics
    subprocess.run([sys.executable, os.path.join(HERE, name), *args], check=True, stdout=subprocess.DEVNULL)
    path = os.path.join(DOCS, out)
    els = json.load(open(path, encoding="utf-8"))["elements"]
    x0, y0, x1, y1 = bbox(els)
    dx, dy = cursor - x0, 140 - y0
    for e in els:
        e["x"] += dx
        e["y"] += dy
        e["id"] = f"{out[:-11]}_{e['id']}"
    # section banner above the topic
    w = x1 - x0
    banner = dict(els[0])
    banner.update({"id": f"banner_{out[:-11]}", "type": "rectangle", "x": cursor - 20, "y": 0, "width": w + 40,
                   "height": 100, "backgroundColor": "#343a40", "strokeColor": "#343a40", "roundness": {"type": 3},
                   "seed": len(merged) + 1})
    for k in ("text", "originalText", "fontSize", "fontFamily", "textAlign", "verticalAlign", "containerId",
              "lineHeight", "autoResize", "points", "lastCommittedPoint", "startBinding", "endBinding",
              "startArrowhead", "endArrowhead"):
        banner.pop(k, None)
    label = {k: v for k, v in banner.items()}
    label.update({"id": f"bannertext_{out[:-11]}", "type": "text", "x": cursor + 10, "y": 22, "width": len(title) * 30,
                  "height": 60, "backgroundColor": "transparent", "strokeColor": "#ffffff", "roundness": None,
                  "text": title, "originalText": title, "fontSize": 48, "fontFamily": 2, "textAlign": "left",
                  "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})
    merged += [banner, label] + els
    cursor += w + GAP
    os.remove(path)

# ---- LEFT ZONE: the old Google Sheet data (tools/sheets/tables.json), kept apart from the design topics
LEFT_SCRIPT, LEFT_OUT, LEFT_TITLE = "sheet_zone_excalidraw.py", "sheet_zone.excalidraw", "ข้อมูลระบบ · สถานะงาน · ค่าในเกม (แทน Google Sheet)"
subprocess.run([sys.executable, os.path.join(HERE, LEFT_SCRIPT)], check=True, stdout=subprocess.DEVNULL)
lpath = os.path.join(DOCS, LEFT_OUT)
lels = json.load(open(lpath, encoding="utf-8"))["elements"]
x0, y0, x1, y1 = bbox(lels)
dx, dy = -GAP * 3 - x1, 140 - y0
for e in lels:
    e["x"] += dx
    e["y"] += dy
    e["id"] = "zone_" + e["id"]
lb = {k: v for k, v in lels[0].items() if k not in ("text", "originalText", "fontSize", "fontFamily", "textAlign",
      "verticalAlign", "containerId", "lineHeight", "autoResize")}
lb.update({"id": "banner_zone", "type": "rectangle", "x": x0 + dx - 20, "y": 0, "width": x1 - x0 + 40, "height": 100,
           "backgroundColor": "#1864ab", "strokeColor": "#1864ab", "roundness": {"type": 3}})
lt = dict(lb)
lt.update({"id": "bannertext_zone", "type": "text", "x": x0 + dx + 10, "y": 22, "width": len(LEFT_TITLE) * 30, "height": 60,
           "backgroundColor": "transparent", "strokeColor": "#ffffff", "roundness": None, "text": LEFT_TITLE,
           "originalText": LEFT_TITLE, "fontSize": 48, "fontFamily": 2, "textAlign": "left", "verticalAlign": "top",
           "containerId": None, "lineHeight": 1.25, "autoResize": True})
merged = [lb, lt] + lels + merged
os.remove(lpath)

# ---- readability check: text over text, or text sticking out of the box it starts in
import unicodedata


def text_box(e):
    # visible width: Thai vowel / tone marks (combining) take no width; ~0.6 x font size per glyph
    lines = e["text"].split("\n")
    w = max(sum(0 if unicodedata.combining(c) or unicodedata.category(c) == "Mn" else 1 for c in l) for l in lines)
    return e["x"], e["y"], e["x"] + w * e["fontSize"] * 0.6, e["y"] + len(lines) * e["fontSize"] * 1.25


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


texts = [(e, text_box(e)) for e in merged if e["type"] == "text"]
rects = [(e["x"], e["y"], e["x"] + e["width"], e["y"] + e["height"]) for e in merged if e["type"] == "rectangle"]
problems = 0
for i, (ea, a) in enumerate(texts):
    for eb, b in texts[i + 1:]:
        if overlap(a, b):
            problems += 1
            print("OVERLAP:", ea["text"][:40].replace("\n", " "), "|", eb["text"][:40].replace("\n", " "))
    for r in rects:
        inside_start = r[0] <= a[0] <= r[2] and r[1] <= a[1] <= r[3]
        if inside_start and (a[2] > r[2] + 2 or a[3] > r[3] + 2) and r[3] - r[1] > 60:   # (bars are short: skip)
            problems += 1
            print("SPILLS OUT OF BOX:", ea["text"][:50].replace("\n", " "))
print("readability problems:", problems)

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": merged,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(merged), "elements,", len(TOPICS), "topics")
