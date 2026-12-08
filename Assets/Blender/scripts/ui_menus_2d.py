"""UI KIT - the game menus in the style of card design 2 "Ring Gauge" (picked by the user 2026-12-09).
Draft pictures only: Bag, Settings, Skills, Wardrobe, laid out like the real in-game windows. Nothing goes in game before the OK.
Shapes / palette come from ui_card_2d.py. 1 unit = 1 screen pixel, coordinates inside a window are (x right, y DOWN).
    exec(open(r"<repo>/Assets/Blender/scripts/ui_menus_2d.py", encoding="utf-8").read())
Output: scenes "UIM_<name>", Assets/Blender/UIKit/menu_<name>.png
"""
import bpy, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
ICONS = os.path.join(REPO, "Assets", "Icons")
OUT = os.path.join(REPO, "Assets", "Blender", "UIKit")

_card = open(os.path.join(SCR, "ui_card_2d.py"), encoding="utf-8").read()
KIT = _card[:_card.index("# ------------------------------------------------------------------ the three structures")]


def build(name, W, H, draw):
    """one window per scene, rendered at 1.25x."""
    G = {"__name__": "uim"}
    exec(KIT.replace('SCENE = "UICard2D"', 'SCENE = "UIM_%s"' % name), G)
    _widgets(G, H)
    G["ORIGIN"][:] = [0, 0, 1]
    G["poly"]([(0, 0), (W, 0), (W, H), (0, H)], "7C9A77", "A9C3D6")
    draw(G)
    scn = G["scn"]
    cam = bpy.data.cameras.new("UIM_cam")
    cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", max(W, H), 5000
    co = bpy.data.objects.new("UIM_cam", cam)
    co.location = (W / 2, H / 2, 2000)
    scn.collection.objects.link(co)
    scn.camera = co
    r = scn.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 125
    r.image_settings.file_format = "PNG"
    scn.view_settings.view_transform = "Standard"
    scn.eevee.taa_render_samples = 24
    r.filepath = os.path.join(OUT, "menu_%s.png" % name)
    bpy.ops.render.render(write_still=True, scene=scn.name)
    print("[UI MENUS]", r.filepath)


def _widgets(G, H):
    poly, rrect, grow, circle, framed, diamond, shadow, text, pill_bar = (G[k] for k in (
        "poly", "rrect", "grow", "circle", "framed", "diamond", "shadow", "text", "pill_bar"))
    GT, GB, INK, CREAM, NT, NB = (G[k] for k in ("GOLD_T", "GOLD_B", "INK", "CREAM", "NAVY_T", "NAVY_B"))
    scn = G["scn"]

    def box(x, y, w, h, r=7):
        return rrect(x, H - y - h, x + w, H - y, r)

    def T(s, x, y, size=14, color=CREAM, align="CENTER", outline=0.9):
        text(s, x, H - y, size, color, align=align, outline=outline)

    def panel(x, y, w, h, r=9, face=("1B2547", "121A34")):
        p = box(x, y, w, h, r)
        poly(grow(p, 1.6), INK)
        poly(grow(p, 0.8), GT, GB, a=0.55)
        poly(p, face[0], face[1])

    STYLES = {"plain": ((NT, NB), CREAM), "gold": (("F6D58E", "C8963F"), "2A1B05"), "red": (("8E3446", "55202C"), CREAM),
              "green": (("2F8F63", "1C5C40"), CREAM), "blue": (("3F6FC4", "24427F"), CREAM), "key": (("101730", "18213D"), CREAM),
              "off": (("232B45", "1A2036"), "7F89A8")}

    def button(label, x, y, w, h, style="plain", size=14):
        face, ink = STYLES[style]
        p = box(x, y, w, h, 7)
        framed(p, face=face, face_a=1.0, rim=1.3, inner=False)
        poly(box(x + 3, y + 2, w - 6, h * 0.42, 5), "FFFFFF", a=0.10, ab=0.0)
        if style == "gold":  # same-colour outline = bolder letters on gold
            text(label, x + w / 2, H - y - h / 2, size + 1, ink, outline=0)
            for dx in (-0.45, 0.45):
                text(label, x + w / 2 + dx, H - y - h / 2, size + 1, ink, outline=0)
        else:
            T(label, x + w / 2, y + h / 2, size, ink)

    def image(path, cx, cy, size, a=1.0):
        if not os.path.exists(path):
            return
        G["Z"][0] += 0.01
        img = bpy.data.images.load(path, check_existing=True)
        m = bpy.data.materials.get("UIM_img_" + img.name)
        if not m:
            m = bpy.data.materials.new("UIM_img_" + img.name)
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = img
            em, tr = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent")
            mix, out = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(tx.outputs["Color"], em.inputs["Color"])
            nt.links.new(tx.outputs["Alpha"], mix.inputs["Fac"])
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
            m.surface_render_method = "BLENDED"
        me = bpy.data.meshes.new("i")
        s, by = size / 2, H - cy
        me.from_pydata([(cx - s, by - s, 0), (cx + s, by - s, 0), (cx + s, by + s, 0), (cx - s, by + s, 0)], [], [[0, 1, 2, 3]])
        uv = me.uv_layers.new()
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = c
        me.materials.append(m)
        o = bpy.data.objects.new("i", me)
        o.location.z = G["Z"][0]
        scn.collection.objects.link(o)

    def medallion(cx, cy, r, icon):
        """the Ring Gauge badge: segmented gold ring round the menu icon, gem on top."""
        c = circle(cx, H - cy, r)
        shadow(c)
        poly(circle(cx, H - cy, r + 1), INK)
        poly(c, GT, GB)
        poly(circle(cx, H - cy, r - 2.2), "0B1124")
        poly(circle(cx, H - cy, r - 3.6), "FFE08A", "D99B2E")
        poly(circle(cx, H - cy, r - 8.4), INK)
        for i in range(10):
            a = math.pi / 2 - 2 * math.pi * i / 10
            ca, sa, y0 = math.cos(a), math.sin(a), H - cy
            r0, r1 = r - 8.4, r - 3.4
            poly([(cx + r0 * ca - 0.9 * sa, y0 + r0 * sa + 0.9 * ca), (cx + r0 * ca + 0.9 * sa, y0 + r0 * sa - 0.9 * ca),
                  (cx + r1 * ca + 0.9 * sa, y0 + r1 * sa - 0.9 * ca), (cx + r1 * ca - 0.9 * sa, y0 + r1 * sa + 0.9 * ca)], INK)
        image(os.path.join(ICONS, icon), cx, cy, (r - 8.4) * 2.18)
        diamond(cx, H - cy + r, 5.0)

    def window(x, y, w, h, title, icon):
        framed(box(x, y, w, h, 14), face=("1D2850", "0F162E"), face_a=0.98, rim=3.0)
        tw = 120 + len(title) * 14
        framed(box(x + 24, y - 14, tw, 38, 9), face=("33477C", "1B2750"), face_a=1.0, rim=2.0)
        T(title, x + 74, y + 5, 22, GT, align="LEFT")
        medallion(x + 20, y + 6, 40, icon)
        c = circle(x + w - 8, H - y - 8, 17)
        framed(c, face=("33477C", "101730"), face_a=1.0, rim=2.2, inner=False)
        T("X", x + w - 8, y + 8, 16)

    def heading(label, x, y, w):
        T(label, x, y, 16, GT, align="LEFT")
        poly(box(x, y + 12, w, 1.4, 0.7), GT, GB, a=0.55)
        diamond(x + w, H - y - 12.7, 2.6)

    def slot(x, y, s, icon=None, rim=None, count=None):
        p = box(x, y, s, s, 8)
        poly(grow(p, 2.0), INK)
        if rim:
            poly(grow(p, 1.2), rim)
            poly(box(x + 1.4, y + 1.4, s - 2.8, s - 2.8, 7), "222C4E", "10172F")
            poly(box(x + 2, y + s * 0.55, s - 4, s * 0.43, 6), rim, a=0.0, ab=0.34)
        else:
            poly(grow(p, 0.8), GT, GB, a=0.32)
            poly(p, "141C38", "0D1329")
        if icon:
            image(os.path.join(ICONS, "Items", icon), x + s / 2, y + s / 2, s * 0.96)
        if count:
            T(str(count), x + s - 5, y + s - 10, 13, align="RIGHT", outline=1.3)

    def slider(x, y, w, frac):
        pill_bar(x, H - y - 5, x + w, H - y + 5, frac, ("7FC4FF", "2F6FD0"))
        diamond(x + w * frac, H - y, 8.0, gem=("FFF0BF", "E0A233"))

    G.update(box=box, T=T, panel=panel, button=button, image=image, medallion=medallion, window=window, heading=heading,
             slot=slot, slider=slider, H=H)


def floor_glow(G, cx, cy, rx):
    """flat ellipse of light under the 3D character preview."""
    for i in range(12, 0, -1):
        k = i / 12
        G["poly"]([(cx + rx * k * math.cos(a / 48 * 2 * math.pi), G["H"] - cy + rx * 0.24 * k * math.sin(a / 48 * 2 * math.pi))
                   for a in range(48)], "4C8DFF", a=0.045)


# ------------------------------------------------------------------ the four windows (same content as the game today)
def bag(G):
    box, T, panel, button, window, heading, slot, image = (G[k] for k in ("box", "T", "panel", "button", "window", "heading", "slot", "image"))
    pill_bar, H, GT = G["pill_bar"], G["H"], G["GOLD_T"]
    window(50, 50, 1160, 610, "CHARACTER & INVENTORY", "menu_bag.png")
    # status
    panel(70, 104, 262, 536)
    heading("STATUS", 86, 124, 230)
    T("JKDz", 86, 156, 18, align="LEFT")
    T("Lv.5   EXP 60%", 86, 180, 14, "B9C4E6", align="LEFT")
    pill_bar(88, H - 200, 314, H - 192, 0.6, ("FFE08A", "E0A233"))
    for i, (k, v) in enumerate((("Max HP", "180"), ("Max MP", "70"), ("Attack", "15"), ("Defense", "0"), ("Damage taken", "-0%"),
                                ("Crit rate", "10%"), ("Crit damage", "50%"), ("Attack speed", "0%"), ("Combat speed", "0%"))):
        y = 220 + i * 27
        if i % 2 == 0:
            G["poly"](box(82, y - 12, 238, 24, 5), "FFFFFF", a=0.035)
        T(k, 90, y, 14, "C9D2EE", align="LEFT")
        T(v, 312, y, 16, align="RIGHT")
    for i, k in enumerate(("STR", "DEX", "INT")):
        y = 470 + i * 34
        T(k, 90, y + 13, 14, align="LEFT")
        T("0", 168, y + 13, 14, align="RIGHT")
        button("1", 180, y, 40, 26, "key")
        button("+", 228, y, 30, 26, "gold", 18)
        button("MAX", 266, y, 50, 26)
    T("Stat points: 8", 86, 584, 14, GT, align="LEFT")
    button("Reset stats  (0 Gold)", 84, 600, 234, 30, "red")
    # equipment
    panel(344, 104, 366, 536)
    heading("EQUIPMENT", 360, 124, 334)
    for i, k in enumerate(("Helmet", "Armor", "Gloves", "Boots")):
        slot(360, 150 + i * 98, 62)
        T(k, 391, 226 + i * 98, 13, "9FB0DA")
    for i, k in enumerate(("Weapon", "Necklace", "Bracelet", "Bracelet")):
        slot(632, 150 + i * 98, 62, "Weapons/F1_Daggers.png" if i == 0 else None, "E9EDF7" if i == 0 else None)
        T(k, 663, 226 + i * 98, 13, "9FB0DA")
    panel(434, 148, 186, 400, 12, ("0F1730", "1B2750"))
    floor_glow(G, 527, 522, 70)
    button("Cape  ON", 444, 158, 92, 28)
    T("drag to rotate", 527, 566, 13, "8F9BC4")
    T("Combat Power", 527, 592, 14, "C9D2EE")
    T("192", 527, 618, 22, GT)
    # bag
    panel(722, 104, 468, 536)
    heading("BAG", 738, 124, 436)
    T("37 / 200", 1160, 122, 14, align="RIGHT")
    for i, k in enumerate(("All", "Equipment", "Use", "Material")):
        button(k, 736 + i * 111, 148, 106, 30, "gold" if i == 0 else "plain")
    W_, C_ = "Weapons/", "Consumables/"
    RED, BLUE, WHITE, PUR, YEL, GRN = "D9566B", "5A93F0", "D7DEF0", "B568F0", "F2C94C", "52D67E"
    items = [(W_ + "F1_Spear.png", BLUE), (W_ + "F2_Daggers.png", BLUE), (W_ + "F3_Spear.png", BLUE), (W_ + "F1_Daggers.png", BLUE),
             (W_ + "F2_Spear.png", BLUE), (W_ + "F4_Spear.png", BLUE), (W_ + "F1_Bow.png", RED), (W_ + "F1_Axe.png", RED),
             (W_ + "F1_Staff.png", WHITE), (W_ + "F1_SwordShield.png", WHITE), (W_ + "F1_Grimoire.png", WHITE), ("boots_leather.png", WHITE),
             ("gloves_leather.png", WHITE), ("helm_leather.png", WHITE), ("armor_leather.png", WHITE), ("neck_wolf.png", WHITE),
             (C_ + "potion_exp_t3.png", PUR, 11), (C_ + "potion_hp_t3.png", PUR, 57), (C_ + "potion_exp_t2.png", YEL, 5),
             (C_ + "potion_hp_t2.png", YEL, 26), (C_ + "potion_mp_t1.png", GRN, 10), (C_ + "potion_exp_t1.png", WHITE, 10),
             ("Mats/mat_boar_tusk.png", WHITE, 2), ("Mats/mat_slime_gel.png", WHITE), ("Mats/mat_moss_core.png", WHITE, 5),
             ("Mats/mat_wolf_pelt.png", WHITE)]
    for i in range(40):
        it = items[i] if i < len(items) else None
        x, y = 738 + (i % 8) * 54.8, 190 + (i // 8) * 56
        slot(x, y, 50, it and it[0], it and it[1], it and len(it) > 2 and it[2])
    T("Double-click / right-click: equip     Drag: move", 738, 492, 13, "9FB0DA", align="LEFT")
    T("L: lock / unlock     Delete: delete item     (locked items are safe)", 738, 512, 13, "9FB0DA", align="LEFT")
    image(os.path.join(ICONS, "Items", C_ + "gold_pouch.png"), 758, 612, 40)
    T("4700 Gold", 786, 612, 18, GT, align="LEFT")
    for i, k in enumerate(("Lock", "Delete", "Sort")):
        button(k, 892 + i * 98, 596, 90, 32, "red" if k == "Delete" else "plain")


def settings(G):
    T, panel, button, window, heading, slider = (G[k] for k in ("T", "panel", "button", "window", "heading", "slider"))
    window(50, 50, 560, 540, "SETTINGS", "menu_settings.png")
    panel(70, 104, 520, 396)

    def pct(label, y, v):
        T(label, 90, y, 14, align="LEFT")
        slider(300, y, 200, v)
        T("%d%%" % round(v * 100), 566, y, 16, align="RIGHT")

    heading("Sound", 88, 126, 482)
    pct("Skill / sound effects", 162, 1.0)
    pct("Music", 200, 0.5)
    heading("Screen", 88, 240, 482)
    pct("Screen shake", 276, 1.0)
    for i, label in enumerate(("Minimap (top right)", "Compass (top centre)")):
        T(label, 90, 318 + i * 40, 14, align="LEFT")
        button("ON", 390, 302 + i * 40, 180, 32, "green")
    heading("Controls - Movement", 88, 400, 482)
    for i, (label, key) in enumerate((("Move forward", "W"), ("Move back", "S"))):
        T(label, 90, 438 + i * 40, 14, align="LEFT")
        button(key, 390, 422 + i * 40, 180, 32, "key", 16)
    G["panel"](580, 112, 5, 380, 2, ("0B1124", "0B1124"))
    G["poly"](G["box"](580.6, 114, 3.8, 90, 2), "F6D58E", "B98A3E")
    button("Reset to default", 76, 526, 180, 40, "red")
    button("Cancel", 322, 526, 124, 40)
    button("Save", 458, 526, 124, 40, "gold", 16)


def skills(G):
    T, panel, window, heading, box, poly, grow, diamond, H = (G[k] for k in ("T", "panel", "window", "heading", "box", "poly", "grow", "diamond", "H"))
    window(50, 50, 800, 610, "SKILLS", "menu_passive.png")
    T("Dual Daggers", 298, 78, 18, "F6D58E", align="LEFT")
    T("Drag a skill into a slot  -  or click a skill, then a slot  -  or double-click it.   K closes", 78, 102, 14, "B9C4E6", align="LEFT")
    RED, GOLD, BLUE = "F0707A", "F2C94C", "66A8FF"

    def skill(x, y, s, code, col, name=None, badge=None):
        d = box(x, y, s, s, 12)
        poly(grow(d, 3.0), G["INK"])
        poly(grow(d, 2.0), col)
        poly(d, "222C4E", "0E1428")
        poly(box(x + 3, y + 3, s - 6, s * 0.4, 8), "FFFFFF", a=0.09, ab=0.0)
        T(code, x + s / 2, y + s / 2, 20, col)
        if badge:
            G["framed"](G["circle"](x + s - 3, H - y - 3, 11), face=("33477C", "101730"), face_a=1.0, rim=1.6, inner=False)
            T(str(badge), x + s - 3, y + 3, 13)
        if name:
            for i, line in enumerate(name.split("\n")):
                T(line, x + s / 2, y + s + 15 + i * 16, 13)

    for (x0, y0, w, title, col, rows) in (
            (70, 122, 372, "DAMAGE  -  AREA", RED, (("DB", "Dancing\nBlades", 1), ("VC", "Venom\nCyclone", 2), ("UF", "Umbral Flash", 3))),
            (458, 122, 372, "DAMAGE  -  SINGLE TARGET", RED, (("SS", "Shadow Stab", None), ("NS", "Nerve Strike", None), ("H", "Hemorrhage", None))),
            (70, 290, 372, "BUFF", GOLD, (("SE", "Shadow Edge", None), ("PT", "Phantom\nTempo", 5), ("SD", "Shadow\nDance", 4))),
            (458, 290, 372, "DEFENSE", BLUE, (("FS", "Fade Step", None), ("SV", "Smoke Veil", "Q")))):
        panel(x0, y0, w, 154)
        heading(title, x0 + 16, y0 + 18, w - 34)
        for i, (code, name, badge) in enumerate(rows):
            skill(x0 + 30 + i * 115, y0 + 44, 66, code, col, name, badge)
    panel(70, 464, 760, 176, 10, ("26325E", "141C38"))
    heading("YOUR HOTBAR", 88, 486, 724)
    for i, (code, col, key, kind) in enumerate((("DB", RED, "1", "Damage"), ("VC", RED, "2", "Damage"), ("UF", RED, "3", "Damage"),
                                                ("SD", GOLD, "4", "Buff"), ("PT", GOLD, "5", "Buff"), ("SV", BLUE, "Q", "Defense"))):
        x = 96 + i * 122
        skill(x, 516, 86, code, col)
        diamond(x + 43, H - 516, 4.0)
        G["framed"](G["circle"](x + 4, H - 520, 14), face=("F6D58E", "C8963F"), face_a=1.0, rim=1.4, inner=False)
        T(key, x + 4, 520, 14, "2A1B05", outline=0)
        T(kind, x + 43, 622, 14, col)


def wardrobe(G):
    T, panel, button, window, box, poly, grow, image, H = (G[k] for k in ("T", "panel", "button", "window", "box", "poly", "grow", "image", "H"))
    window(50, 50, 1130, 620, "SKINS / WARDROBE", "menu_wardrobe.png")
    button("ARMOR", 400, 74, 112, 30, "gold")
    button("WEAPONS", 520, 74, 112, 30)
    button("Take off all", 984, 74, 130, 30)
    panel(70, 116, 300, 534, 12, ("0F1730", "1B2750"))
    button("Cape  ON", 86, 130, 92, 28)
    floor_glow(G, 220, 556, 100)
    T("drag to rotate", 220, 598, 13, "8F9BC4")
    T("Skins change the look only.", 220, 618, 13, "B9C4E6")
    T("Stats come from your real equipment.", 220, 634, 13, "B9C4E6")
    panel(386, 116, 774, 534)
    PARTS = (("HELM", "Helmet"), ("ARMOR", "Armor"), ("GLOVES", "Gloves"), ("BOOTS", "Boots"), ("NECK", "Necklace"), ("BRACE", "Ring"))

    def floor(y, text_):
        G["framed"](box(398, y, 740, 30, 8), face=("33477C", "1B2750"), face_a=1.0, rim=1.2, inner=False)
        T(text_, 418, y + 15, 14, "F6D58E", align="LEFT")

    def row(y, tag, col, name, code):
        panel(398, y, 740, 76, 8, ("202B52", "182042"))
        G["framed"](box(412, y + 10, 46, 22, 6), face=("101730", "18213D"), face_a=1.0, rim=1.0, inner=False)
        T(tag, 435, y + 21, 13, col)
        T(name, 412, y + 52, 15, align="LEFT")
        for i, (label, part) in enumerate(PARTS):
            x = 590 + i * 68
            G["slot"](x, y + 8, 60)
            if code:
                image(os.path.join(ICONS, "Items", code[:2], "%s_%s.png" % (code, part)), x + 30, y + 32, 46)
            T(label if code else "OWN", x + 30, y + (60 if code else 38), 11, "B9C4E6")
        button("Wear set", 1014, y + 22, 108, 32, "blue")

    floor(128, "STARTER")
    row(164, "-", "B9C4E6", "Starter Outfit", None)
    floor(248, "FLOOR 1   -   Verdant Glade   -   Lv 1-15")
    row(284, "STR", "F0707A", "Sprout Guard", "F1S")
    row(366, "DEX", "6FE39A", "Glade Runner", "F1D")
    row(448, "INT", "B89BFF", "Leafbound Apprentice", "F1I")
    floor(532, "FLOOR 2   -   Mistfen Marsh   -   Lv 16-30")
    row(568, "STR", "F0707A", "Bogplate Warden", "F2S")


WINDOWS = {"bag": (1260, 710, bag), "settings": (660, 640, settings), "skills": (900, 710, skills), "wardrobe": (1230, 720, wardrobe)}
for _n in globals().get("ONLY", list(WINDOWS)):
    build(_n, *WINDOWS[_n])
