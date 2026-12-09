"""
Aetherspire - CRAFT ORBS v6 "EMBLEM" (user 2026-12-09: "icon ในลูกแก้วให้มันมีความเท่ เข้าธีมเกมหน่อย ตอนนี้มันดูน่ารักเกินไป").
Keeps the approved v5 look (craft_stones_anime.py: cel-shaded glass, ink outline, painted highlights, no stand) and the
approved meaning (green STAR = any affix, gold SUN = prefix, violet MOON = suffix; stage 1/2/3 = birth / fall / shift),
but the pictures become sharp heraldic EMBLEMS in the game's navy + gold:
  - every symbol has a GOLD back plate (same shape, a bit bigger) = a gold edge like the UI kit's medallions
  - star  = long blade points (3 / 4 / 5), faceted, with a smaller rotated star behind it (compass-rose look)
  - sun   = small core + long sharp alternating rays; DAWN = the sun rising behind a gold blade horizon (no clouds)
  - moon  = thin blade crescent with sharp tips
  - Bloodsun = jagged uneven spikes; Astral = three mini emblems
GLASS = "milk" (v5 pale fill) or "dark" (deep tone inside, the symbol glows out of it).
Run: REPO = r"<repo>"; MODE = "show"; GLASS = "dark"; exec(open(REPO + r"/Assets/Blender/scripts/craft_stones_emblem.py", encoding="utf-8").read())
MODE "icons" -> Assets/Icons/Items/CraftStones/v6/<key>.png (256 px).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
_want_mode = globals().get("MODE", "show")
_want_glass = globals().get("GLASS", "dark")
_want_only = globals().get("ONLY")
MODE = "lib"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "craft_stones_anime.py"), encoding="utf-8").read())
MODE, GLASS, ONLY = _want_mode, _want_glass, _want_only
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", "v6")
os.makedirs(OUT, exist_ok=True)

# the symbols are designed at their final size: no extra INNER_SCALE
INNER_SCALE = {"aether": 1.0, "dusk": 1.0, "dawn": 1.0, "tear": 1.0, "ember": 1.0}
EMB_GOLD = lin((240, 196, 104))

THEME["aether"] = (lin((225, 255, 235)), lin((90, 245, 150)), lin((30, 200, 110)))
THEME["dawn"] = (lin((255, 240, 215)), lin((255, 196, 50)), lin((255, 140, 20)))
THEME["dusk"] = (lin((236, 226, 255)), lin((185, 140, 255)), lin((135, 75, 255)))
THEME["ember"] = (lin((140, 40, 55)), lin((255, 50, 60)), lin((230, 20, 50)))


# ------------------------------------------------------------------ shapes (centred at 0, facing -Y)
def blade_star(r=0.2, inner=0.24, pts=4, puff=0.045, rot=0.0):
    """sharp faceted star: long thin points, ridge down the middle of each point (front + back)"""
    bm = bmesh.new()
    rim = []
    for i in range(pts * 2):
        a = math.pi / 2 + rot + math.pi * i / pts
        rr = r if i % 2 == 0 else r * inner
        rim.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
    f = bm.verts.new((0, -puff, 0))
    b = bm.verts.new((0, puff, 0))
    n = len(rim)
    for i in range(n):
        bm.faces.new((f, rim[i], rim[(i + 1) % n]))
        bm.faces.new((b, rim[(i + 1) % n], rim[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def spike_sun(core=0.065, rays=12, long=0.13, short=0.075, width=0.03, jag=0.0, seed=1, upper=False):
    """small core + flat sharp rays (alternating long / short). jag > 0 = uneven lengths (Bloodsun).
    upper = rays only on the top half (rising sun)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=core)
    bmesh.ops.scale(bm, vec=(1, 0.6, 1), verts=bm.verts)
    for i in range(rays):
        if upper:
            a = math.pi * (0.02 + 0.96 * i / max(1, rays - 1))
        else:
            a = 2 * math.pi * i / rays + math.pi / 2
        L = long if i % 2 == 0 else short
        if jag:
            L *= 1 + rnd.uniform(-jag, jag)
        base = core * 0.75
        tip = Vector((math.cos(a), 0, math.sin(a))) * (base + L)
        side = Vector((-math.sin(a), 0, math.cos(a))) * width * (1.0 if i % 2 == 0 else 0.8)
        c = Vector((math.cos(a), 0, math.sin(a))) * base
        v = [bm.verts.new(c + side), bm.verts.new(tip), bm.verts.new(c - side),
             bm.verts.new(c + Vector((0, -0.022, 0))), bm.verts.new(c + Vector((0, 0.022, 0)))]
        # ridge: front point (v3) and back point (v4) make it a faceted blade
        bm.faces.new((v[0], v[1], v[3]))
        bm.faces.new((v[3], v[1], v[2]))
        bm.faces.new((v[1], v[0], v[4]))
        bm.faces.new((v[2], v[1], v[4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def horizon_blade(w=0.24, h=0.018, depth=0.03):
    """long gold blade line with pointed ends (the horizon the dawn sun rises from)"""
    bm = bmesh.new()
    pts = [(-w, 0), (-w * 0.55, h), (w * 0.55, h), (w, 0), (w * 0.55, -h), (-w * 0.55, -h)]
    fr = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    bk = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    n = len(pts)
    for i in range(n):
        bm.faces.new((fr[i], fr[(i + 1) % n], bk[(i + 1) % n], bk[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def gold_plate(key, bm_fn, scale, parent, loc=(0, 0, 0), rot=None):
    """the gold edge: the same shape, a little bigger, just behind the symbol"""
    ob = to_obj(key + "_gold", bm_fn(), cel("emb_gold", EMB_GOLD), parent, smooth=False,
                loc=(loc[0], loc[1] + 0.018, loc[2]))
    ob.scale = (scale, 1.0, scale)
    if rot:
        ob.rotation_euler = rot
    return ob


MOON_CUT = {1: 0.28, 2: 0.62, 3: 1.05}  # thin blade crescent -> half -> nearly full
SUN_RISE = {1: -0.035, 2: 0.03, 3: 0.085}  # dawn: sun centre above the horizon blade


def blade_moon(key, m, parent, r=0.17, stage=1, loc=(0, 0, 0), name="_moon"):
    def mk(rr, nm, mt, y=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=rr)
        bmesh.ops.scale(bm, vec=(1, 0.32, 1), verts=bm.verts)
        ob = to_obj(key + nm, bm, mt, parent, loc=(loc[0], loc[1] + y, loc[2]))
        cb = bmesh.new()
        bmesh.ops.create_uvsphere(cb, u_segments=40, v_segments=20, radius=r * 0.97)
        bmesh.ops.scale(cb, vec=(1, 3.0, 1), verts=cb.verts)
        d = MOON_CUT[stage]
        cut = to_obj(key + nm + "_moonCut", cb, mt, ob, loc=(r * d, 0, r * d * 0.42))
        cut.hide_render = cut.hide_viewport = True
        mod = ob.modifiers.new("crescent", "BOOLEAN")
        mod.operation, mod.object, mod.solver = "DIFFERENCE", cut, "EXACT"
        ob.rotation_euler = (0, math.radians(-20), 0)
        return ob

    mk(r * 1.09, name + "_gold", cel("emb_gold", EMB_GOLD), y=0.02)
    return mk(r, name, m)


def body(key, theme, parent, scale=1.0, loc=(0, 0, 0), stage=3, plain=False):
    tint, col, glow = THEME[theme]
    m = cel(key + "_body", col)
    s = scale
    if theme == "ember":
        fn = lambda: spike_sun(core=0.07, rays=14, long=0.15, short=0.09, width=0.026, jag=0.35, seed=7)
        gold_plate(key, fn, 1.1, parent, loc)
        ob = to_obj(key + "_sun", fn(), m, parent, smooth=False, loc=loc)
    elif theme == "dawn" and plain:
        fn = lambda: spike_sun(core=0.06, rays=10, long=0.11, short=0.065)
        gp = gold_plate(key, fn, 1.12, parent, loc)
        gp.scale = (s * 1.12, 1, s * 1.12)
        ob = to_obj(key + "_sun", fn(), m, parent, smooth=False, loc=loc)
    elif theme == "dawn" and not globals().get("DAWN_HORIZON", False):
        # radiant sun emblem, no horizon (user 2026-12-09: liked this on Dawnshift, "ปรับสีส้มอื่นให้เป็นธีมเดียวกัน"):
        # gold outer rays offset behind the gold-edged sun; the family = ray count 6 / 8 / 12 (like the star's 3 / 4 / 5)
        n = (6, 8, 12)[stage - 1]
        back = to_obj(key + "_back", spike_sun(core=0.05, rays=n, long=0.2, short=0.2, width=0.022 * 12 / n * 0.75 + 0.006),
                      cel("emb_gold", EMB_GOLD), parent, smooth=False, loc=(loc[0], loc[1] + 0.03, loc[2]))
        back.rotation_euler = (0, math.radians(180 / n), 0)
        w = 0.032 * (12 / n) ** 0.5
        fn = lambda: spike_sun(core=0.085, rays=n, long=0.115, short=0.115 if n < 12 else 0.07, width=w)
        gold_plate(key, fn, 1.12, parent, loc)
        ob = to_obj(key + "_sun", fn(), m, parent, smooth=False, loc=loc)
    elif theme == "dawn":
        z = SUN_RISE[stage]
        rays = (7, 9, 13)[stage - 1]
        fn = lambda: spike_sun(core=0.075, rays=rays, long=0.13, short=0.08, width=0.03, upper=True)
        holder = bpy.data.objects.new(key + "_dawnpic", None)
        COLL.objects.link(holder)
        holder.parent = parent
        gold_plate(key, fn, 1.1, holder, (0, 0.01, z))
        sun = to_obj(key + "_sun", fn(), m, holder, smooth=False, loc=(0, 0.01, z))
        # everything below the horizon is cut away (sun + its gold plate)
        for ob_ in (sun, holder.children[0]):
            cb = bmesh.new()
            bmesh.ops.create_cube(cb, size=1.0)
            cut = to_obj(ob_.name + "_cutBox", cb, m, holder, loc=(0, 0, -0.5 - 0.005))
            cut.scale = (1.0, 1.0, 1.0)
            cut.hide_render = cut.hide_viewport = True
            mod = ob_.modifiers.new("horizon", "BOOLEAN")
            mod.operation, mod.object, mod.solver = "DIFFERENCE", cut, "EXACT"
        hz = to_obj(key + "_horizon", horizon_blade(), cel("emb_gold", EMB_GOLD), holder, smooth=False, loc=(0, -0.03, -0.01))
        hz2 = to_obj(key + "_horizon2", horizon_blade(w=0.15, h=0.011), cel(key + "_hzb", col), holder, smooth=False, loc=(0, -0.05, -0.045))
        holder.scale = (1.3, 1.3, 1.3)
        return holder
    elif theme == "dusk":
        ob = blade_moon(key, m, parent, stage=1 if plain else stage, loc=loc, r=0.17 * s)
        # a small sharp star beside the moon: the suffix side's mark
        st = to_obj(key + "_mstar", blade_star(r=0.05 * s, inner=0.22, pts=4, puff=0.02), cel(key + "_ms", lin((255, 255, 255))), parent,
                    smooth=False, loc=(loc[0] + 0.08 * s, loc[1] - 0.03, loc[2] + 0.1 * s))
        return ob
    else:  # aether star
        pts = stage + 2
        inner = (0.2, 0.24, 0.32)[stage - 1]
        fn = lambda: blade_star(r=0.21, inner=inner, pts=pts)
        back = to_obj(key + "_back", blade_star(r=0.15, inner=0.3, pts=pts, rot=math.pi / pts), cel("emb_gold", EMB_GOLD), parent,
                      smooth=False, loc=(loc[0], loc[1] + 0.03, loc[2]))
        back.scale = (s, s, s)
        gp = gold_plate(key, fn, 1.13, parent, loc)
        gp.scale = (s * 1.13, s, s * 1.13)
        ob = to_obj(key + "_star", fn(), m, parent, smooth=False, loc=loc)
    ob.scale = (s, s, s)
    return ob


def fam_tear(key, theme, root):
    for i, th in enumerate(("dawn", "dusk", "aether")):
        a = math.radians(90 + 120 * i)
        body("%s_%s" % (key, th), th, root, scale=0.55, loc=(math.cos(a) * 0.13, -0.02, math.sin(a) * 0.13), plain=True, stage=2)


FAM["tear"] = fam_tear


# ------------------------------------------------------------------ glass: "dark" = deep tone inside, symbol glows out of it
def glass_dark(key, tint, glow):
    m, nt = _new(key + "_glassD")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*tuple(x * 0.5 + 0.1 for x in glow), 1)
    e[1].position, e[1].color = 0.66, (*tuple(min(1, x * 1.1 + 0.08) for x in glow), 1)
    e.new(0.8).color = (*_shade(glow, 0.45), 1)
    aramp = nt.nodes.new("ShaderNodeValToRGB")
    aramp.color_ramp.interpolation = "CONSTANT"
    a = aramp.color_ramp.elements
    a[0].position, a[0].color = 0.0, (0.0, 0.0, 0.0, 1)
    a[1].position, a[1].color = 0.66, (0.55, 0.55, 0.55, 1)
    a.new(0.8).color = (1, 1, 1, 1)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(lw.outputs["Facing"], aramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(aramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    # far half inside: deep navy-tinted tone, a bit lighter at the bottom (bounce) -> the symbol pops
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -R
    mr.inputs["From Max"].default_value = R
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    deep = nt.nodes.new("ShaderNodeValToRGB")
    deep.color_ramp.interpolation = "CONSTANT"
    d = deep.color_ramp.elements
    navy = lin((18, 24, 52))
    d[0].position, d[0].color = 0.0, (*tuple(g * 0.38 + n * 0.6 for g, n in zip(glow, navy)), 1)
    d[1].position, d[1].color = 0.42, (*tuple(g * 0.2 + n * 0.8 for g, n in zip(glow, navy)), 1)
    nt.links.new(mr.outputs["Result"], deep.inputs["Fac"])
    em2 = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(deep.outputs["Color"], em2.inputs["Color"])
    side = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], side.inputs["Fac"])
    nt.links.new(mix.outputs[0], side.inputs[1])
    nt.links.new(em2.outputs[0], side.inputs[2])
    nt.links.new(side.outputs[0], out.inputs["Surface"])
    return m


def glass_mat(key, tint, glow):
    return glass_dark(key, tint, glow) if GLASS == "dark" else glass_anime(key, tint, glow)


_orb_v5 = orb


def orb(key, family, theme, loc):
    root = _orb_v5(key, family, theme, loc)
    for ob in list(root.children_recursive):  # boolean cutters never get an outline / render
        if "_cutBox" in ob.name or "_moonCut" in ob.name:
            ob.hide_render = ob.hide_viewport = True
    return root


for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

if MODE == "show":
    layout = [STONES[0:3], STONES[3:6], STONES[6:9], STONES[9:11]]
    lab = flat("label", (0.9, 0.9, 0.95))
    for r_, row in enumerate(layout):
        for c_, (key, name, fam, th) in enumerate(row):
            x, z = c_ * 1.0, -r_ * 1.05
            orb(key, fam, th, (x, 0, z))
            cu = bpy.data.curves.new("lbl_" + key, "FONT")
            cu.body, cu.size, cu.align_x = name, 0.1, "CENTER"
            lb = bpy.data.objects.new("lbl_" + key, cu)
            lb.location = (x, 0, z - 0.5)
            lb.rotation_euler = (math.radians(90), 0, 0)
            lb.data.materials.append(lab)
            COLL.objects.link(lb)
    setup_render(1280, 1280)
    print("show ok", GLASS)
elif MODE == "icons":
    setup_render(256, 256)
    for key, name, fam, th in STONES:
        if ONLY and key not in ONLY:
            continue
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        orb(key, fam, th, (0, 0, 0))
        cd = bpy.data.cameras.new("AN_Cam")
        cd.type, cd.ortho_scale = "ORTHO", 0.95
        cam = bpy.data.objects.new("AN_Cam", cd)
        COLL.objects.link(cam)
        cam.location = CAM_DIR * 10
        cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
