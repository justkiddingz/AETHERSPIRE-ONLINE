"""
LEFT ZONE of the board (user 2026-12-03: "ยกเลิกการบันทึกลง google sheet เอาเป็นบันทึกลง excalidraw แทน"):
every tab of tools/sheets/tables.json (the old Google Sheet data: system values, progress, publish checklist,
plans) drawn as tables. tables.json stays the data file - edit it, then run board_excalidraw.py. Nothing is pushed
to Google Sheets any more.
Tabs that are exact copies of a design topic on the right side are skipped (SKIP).
Writes docs/sheet_zone.excalidraw (placed LEFT of x = 0 by board_excalidraw.py).
"""
import json, os, random, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "sheets", "tables.json"))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "docs", "sheet_zone.excalidraw"))

# reading order: status first, then live game values, then plans
ORDER = ["📖 อ่านก่อน", "Progress", "Before Publish", "Player", "Weapons", "Skills", "สกิลมาตรฐาน (อ้างอิง)", "Monsters", "Bosses", "Floors",
         "Floor1 Zones", "DayNight", "Items", "Assets", "Stats (แผน)", "Skills (แผน)", "Gear (แผน)",
         "Passive Tree (แผน)", "Passive Balance (แผน)", "Mastery (แผน)", "Party (แผน)"]
SKIP = {"Items (แผน)": "หัวข้อ 6", "Monsters (แผน)": "หัวข้อ 5", "Item Base (แผน)": "หัวข้อ 8"}
GROUP = {"📖 อ่านก่อน": "สถานะ", "Progress": "สถานะ", "Before Publish": "สถานะ"}
GROUP_COL = {"สถานะ": "#e8590c", "ค่าในเกม": "#1971c2", "แผน": "#5f3dc4"}

FS = 14                     # font size
GW = FS * 0.6               # glyph width (same estimate as the board's readability check)
LH = FS * 1.25
MAX_COL = 460               # widest column (px); longer text wraps
COLUMN_H = 7000             # start a new column of tables past this height
COL_GAP, TAB_GAP = 120, 90

EL = []
rnd = random.Random(97)


def vis(s):
    return sum(0 if unicodedata.combining(c) or unicodedata.category(c) == "Mn" else 1 for c in s)


def wrap(s, width_px):
    max_g = max(4, int((width_px - 16) / GW))
    out = []
    for para in str(s).split("\n"):
        line = ""
        for ch in para:
            if vis(line + ch) > max_g and not (unicodedata.combining(ch) or unicodedata.category(ch) == "Mn"):
                cut = line.rfind(" ")
                if cut > len(line) * 0.5:          # break at a space when one is near
                    out.append(line[:cut])
                    line = line[cut + 1:]
                else:
                    out.append(line)
                    line = ""
            line += ch
        out.append(line)
    return "\n".join(out)


def base(kind, x, y, w, h, **kw):
    e = {"id": f"s{len(EL)}_{rnd.randrange(1 << 30)}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": kw.get("stroke", "#1e1e1e"), "backgroundColor": kw.get("bg", "transparent"),
         "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": None, "seed": rnd.randrange(1 << 30), "version": 1,
         "versionNonce": rnd.randrange(1 << 30), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    EL.append(e)
    return e


def rect(x, y, w, h, bg="transparent", stroke="#ced4da"):
    return base("rectangle", x, y, w, h, bg=bg, stroke=stroke)


def text(x, y, s, size=FS, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(vis(l) for l in lines) * size * 0.56, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "autoResize": True})


def group_of(name):
    return GROUP.get(name) or ("แผน" if "(แผน)" in name else "ค่าในเกม")


def draw_tab(x, y, name, tab):
    rows = [[("" if c is None else str(c)) for c in r] for r in tab["rows"]]
    ncol = max((len(r) for r in rows), default=1)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    widths = []
    for c in range(ncol):
        longest = max((max(vis(l) for l in r[c].split("\n")) for r in rows), default=4)
        widths.append(min(MAX_COL, max(70, longest * GW + 18)))
    total_w = max(sum(widths), 700)
    col = GROUP_COL[group_of(name)]
    rect(x, y, total_w, 46, col, col)
    text(x + 12, y + 11, f"{name}   ·   {group_of(name)}", 20, "#ffffff")
    y += 46
    if tab.get("note"):
        note = wrap(tab["note"], total_w)
        h = note.count("\n") * LH + LH + 14
        rect(x, y, total_w, h, "#f8f9fa")
        text(x + 8, y + 7, note, FS, "#868e96")
        y += h
    for i, r in enumerate(rows):
        if not any(v.strip() for v in r):
            y += 14
            continue
        cells = [wrap(v, w) for v, w in zip(r, widths)]
        h = max(c.count("\n") + 1 for c in cells) * LH + 14
        head = i == 0
        cx = x
        for v, w in zip(cells, widths):
            rect(cx, y, w, h, "#343a40" if head else ("#ffffff" if i % 2 else "#f8f9fa"), "#343a40" if head else "#ced4da")
            if v:
                text(cx + 8, y + 7, v, FS, "#ffffff" if head else "#1e1e1e")
            cx += w
        y += h
    return total_w, y


data = json.load(open(SRC, encoding="utf-8"))
names = [n for n in ORDER if n in data] + [n for n in data if n not in ORDER and n not in SKIP]

text(0, 0, "ข้อมูลระบบ + สถานะงาน (ย้ายมาจาก Google Sheet · 2026-12-03)", 30)
text(0, 46, "สีส้ม = สถานะ / งานที่ทำ · สีน้ำเงิน = ค่าในเกมตอนนี้ · สีม่วง = แผน · "
     + "ไม่ซ้ำกับฝั่งขวา: " + " · ".join(f"{k} → {v}" for k, v in SKIP.items()), 17, "#868e96")
x, y, col_w = 0, 110, 0
for n in names:
    if y > COLUMN_H:
        x += col_w + COL_GAP
        y, col_w = 110, 0
    w, y2 = draw_tab(x, y, n, data[n])
    col_w = max(col_w, w)
    y = y2 + TAB_GAP

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": EL,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(EL), "tabs", len(names))
