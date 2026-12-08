"""PLAIN preview weapons (user 2026-12-08: "ปั้นใหม่เป็นสีแบบเงินด้ามไม้เรียบๆ เป็นเหมือนสกินธรรมดาๆ ทุกอัน เพื่อให้ดูง่าย").
Simple silver blades + wooden handles, NO glow, NO gold, so the skill previews read clearly. Preview only, never exported to the game.
Builds the SAME collection names, sizes and grip origins as class_weapons.py (Sword, Shield, DaggerR, DaggerL, Greatsword, Staff,
GrimoireBack, GrimoireFront), so every skill preview (sws_judge_all, dagger_rework_all, staff_rework_all, gs_all_fx, grim_skill_view ...)
picks them up instead of the ornate set. Run it BEFORE the previews:
    exec(open(r"<repo>/Assets/Blender/scripts/plain_weapons.py", encoding="utf-8").read())
Bow + Spear come from their own scripts; plain_recolor(scene) turns their baked copies silver + wood after a preview is built.
"""
import bpy, math, os
from mathutils import Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_weapons.py"), encoding="utf-8").read()
exec(_src[:_src.index('if __name__ == "__main__" or True:')])  # helpers only (Weapon, octa, hexsec, mirrored, GW/GH/GT/GB ...)

PALETTE.update({
    "silver": ((0.82, 0.84, 0.88), 0.85, 0),
    "silverDark": ((0.55, 0.57, 0.62), 0.85, 0),
    "woodPlain": ((0.52, 0.34, 0.19), 0.0, 0),
    "woodDark": ((0.36, 0.23, 0.13), 0.0, 0),
    "paper": ((0.93, 0.89, 0.78), 0.0, 0),
})


def p_sword(ox):
    w = Weapon("Sword", ox, pivot=(0.0, 0.0, -0.07))
    prof = [(0.10, 0.042, 0.014), (0.20, 0.046, 0.014), (0.55, 0.044, 0.012), (0.76, 0.037, 0.010), (0.87, 0.020, 0.008)]
    w.loft("silver", [(z, hexsec(wd, t)) for z, wd, t in prof], tip=(0, 0, 0.95))
    w.box("silverDark", (0, 0, 0.075), (0.26, 0.040, 0.040), bevel=0.006)          # straight cross bar
    w.loft("woodPlain", [(-0.20, octa(0.021)), (-0.07, octa(0.023)), (0.055, octa(0.021))])
    w.gem("silverDark", (0, 0, -0.23), (0.034, 0.034, 0.036), segs=6, rings=4)     # pommel
    return w.finish()


def p_shield(ox):
    w = Weapon("Shield", ox)  # front faces -Y, origin = centre
    outline = [(-0.27, 0.32), (0.0, 0.35), (0.27, 0.32), (0.29, 0.10), (0.21, -0.15), (0.0, -0.40), (-0.21, -0.15), (-0.29, 0.10)]
    inner = [(x * 0.86, z * 0.86 - 0.008) for x, z in outline]
    w.prism("silver", outline, -0.030, 0.030, bevel=0.008)                       # silver rim / back plate
    w.prism("woodPlain", inner, -0.044, -0.026, bevel=0.004)                      # wooden face
    w.gem("silver", (0, -0.050, 0.02), (0.070, 0.030, 0.070), segs=8, rings=4)   # boss
    w.box("woodDark", (0, 0.060, 0.0), (0.22, 0.034, 0.030), bevel=0.005)         # hand bar on the back
    return w.finish()


def p_dagger(name, ox):
    w = Weapon(name, ox)
    prof = [(0.085, 0.036, 0.011), (0.14, 0.042, 0.011), (0.25, 0.040, 0.010), (0.35, 0.030, 0.008), (0.41, 0.014, 0.006)]
    w.loft("silver", [(z, hexsec(wd, t)) for z, wd, t in prof], tip=(0, 0, 0.46))
    w.box("silverDark", (0, 0, 0.072), (0.15, 0.030, 0.026), bevel=0.004)
    w.loft("woodPlain", [(-0.10, octa(0.017)), (-0.02, octa(0.019)), (0.06, octa(0.017))])
    w.gem("silverDark", (0, 0, -0.115), (0.024, 0.024, 0.026), segs=6, rings=4)
    return w.finish()


def p_greatsword(ox):
    w = Weapon("Greatsword", ox)
    w.loft("woodPlain", [(-0.24, octa(0.034)), (-0.05, octa(0.037)), (0.22, octa(0.034))])
    w.gem("silverDark", (0, 0, -0.30), (0.060, 0.060, 0.062), segs=6, rings=4)
    w.box("silverDark", (0, 0, 0.255), (0.58, 0.068, 0.060), bevel=0.008)        # straight cross bar
    prof = [(0.28, 0.130, 0.022), (1.00, 0.130, 0.022), (1.42, 0.130, 0.022), (1.66, 0.082, 0.016)]
    w.loft("silver", [(z, hexsec(wd, t)) for z, wd, t in prof], tip=(0.0, 0, 1.96), closed_base=True)
    tris = w.finish()
    for ob in w.coll.objects:
        ob.data.transform(Matrix.Scale(GREATSWORD_SCALE, 4))
    return tris


def p_staff(ox):
    w = Weapon("Staff", ox)
    w.loft("woodPlain", [(-0.78, octa(0.032)), (0.0, octa(0.034)), (1.02, octa(0.031))])  # straight plain shaft
    w.loft("woodDark", [(-0.17, octa(0.040)), (0.0, octa(0.042)), (0.17, octa(0.040))])  # grip wrap
    w.loft("silver", [(-0.78, octa(0.035)), (-0.84, octa(0.036))], tip=(0, 0, -0.92), bevel=0.003)  # foot cap
    w.loft("silver", [(0.98, octa(0.046)), (1.04, octa(0.058)), (1.09, octa(0.048))], bevel=0.004)  # collar
    w.gem("silver", (0, 0, 1.24), (0.090, 0.090, 0.110), segs=8, rings=6)        # plain silver orb head
    return w.finish()


def p_grimoire_back(ox):
    w = Weapon("GrimoireBack", ox, pivot=(-GW / 2, 0, 0))
    w.box("woodDark", (0, GT / 2 - GB / 2, 0), (GW, GB, GH), bevel=0.005)
    w.box("woodDark", (-GW / 2 - 0.004, 0, 0), (0.014, GT, GH), bevel=0.004)
    w.box("paper", (0.006, GT / 4 - 0.001, 0), (GW - 0.020, GT / 2 - GB - 0.002, GH - 0.030))
    for sz in (-1, 1):
        w.box("silver", (GW / 2 - 0.022, GT / 2 - GB / 2, sz * (GH / 2 - 0.022)), (0.050, GB + 0.010, 0.050), bevel=0.004)
    return w.finish()


def p_grimoire_front(ox, angle):
    w = Weapon("GrimoireFront", ox, pivot=(-GW / 2, 0, 0))
    w.box("woodDark", (0, -(GT / 2 - GB / 2), 0), (GW, GB, GH), bevel=0.005)
    w.box("paper", (0.006, -(GT / 4 - 0.001), 0), (GW - 0.020, GT / 2 - GB - 0.002, GH - 0.030))
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.box("silver", (sx * (GW / 2 - 0.022), -(GT / 2 - GB / 2), sz * (GH / 2 - 0.022)), (0.050, GB + 0.010, 0.050), bevel=0.004)
    w.box("silver", (GW / 2 + 0.004, 0, 0), (0.030, GT + 0.012, 0.062), bevel=0.004)  # clasp
    ob = w.finish()
    for o in w.coll.objects:
        o.rotation_euler = (0, 0, angle)
    return ob


# ---- Bow / Spear (built by their own scripts): recolour the baked copies in a preview scene
_BLADE_WORDS = ("steel", "blade", "caps", "gold", "jade", "crystal", "inlay", "tip", "iron", "head")
_STRING_WORDS = ("string",)


def _plain_mat(key):
    return material(key)


def plain_recolor(scene):
    """every object in `scene` that is a copy of the Bow / Spear / Quiver sources -> silver (metal parts) or wood (the rest)."""
    n = 0
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        low = ob.name.lower()
        if not any(k in low for k in ("_bow_", "_spear_", "spear_", "bow_")):
            continue
        if any(k in low for k in _STRING_WORDS):
            key = "paper"
        elif any(k in low for k in _BLADE_WORDS):
            key = "silver"
        else:
            key = "woodPlain"
        ob.data = ob.data.copy() if ob.data.users > 1 else ob.data
        ob.data.materials.clear()
        ob.data.materials.append(_plain_mat(key))
        n += 1
    return n


if __name__ == "__main__" or True:
    out = {
        "Greatsword": p_greatsword(10.0), "Sword": p_sword(12.0), "Shield": p_shield(13.0),
        "DaggerR": p_dagger("DaggerR", 15.0), "DaggerL": p_dagger("DaggerL", 15.4), "Staff": p_staff(17.0),
        "GrimoireBack": p_grimoire_back(19.0), "GrimoireFront": p_grimoire_front(19.0, GRIMOIRE_OPEN),
    }
    bpy.context.view_layer.update()
    print("[PLAIN WEAPONS] tris:", out)
