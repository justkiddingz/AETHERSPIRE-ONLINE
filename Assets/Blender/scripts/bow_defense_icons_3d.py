"""HUD STATUS icons for the BOW DEFENCE skills (user 2026-12-05, after the dagger pair): Evasive Roll (attacks pass through you, 3 s)
and Mirage Step (a decoy mirage soaks the hits, 4 s). Bow colour family (sky / white / blue frame), same render setup as
bow_buff_icons_3d.py. Sculpted in Blender FIRST for the user; HUD icon only.  -> Assets/Icons/Buffs/Bow/<Key>.png
"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.environ.get("AETHERSPIRE_ICON_OUT") or os.path.join(REPO, "Assets", "Icons", "Buffs", "Bow")
os.makedirs(OUT, exist_ok=True)
RES = 256

g = {"__name__": "dagger_emblems_lib"}
exec(open(os.path.join(SCRIPTS, "dagger_emblems.py"), encoding="utf-8").read(), g)

_xf, dagger, star4, crescent, blade_arc = g["_xf"], g["dagger"], g["star4"], g["crescent"], g["blade_arc"]
_old_shapes = g["shapes"]
g["LILAC"], g["VIOLET"], g["WHITE"] = (0.43, 0.67, 1.0), (0.11, 0.24, 0.69), (0.92, 0.96, 1.0)   # bow family: sky / blue / white
for _n in ("DgEmb_Lilac", "DgEmb_Violet", "DgEmb_RingOuter", "DgEmb_RingHalfWhite", "DgEmb_RingHalfDeep"):
    if _n in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[_n])


def _cloud(circles, base, n=96, cx=0.0, cz=-0.45):
    """cumulus outline: the UNION of several circles seen from a point inside all of them (star-shaped), flat underside at z = base"""
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        ux, uz = math.cos(a), math.sin(a)
        best = 0.0
        for (x, z, r) in circles:
            dx, dz = cx - x, cz - z
            bb = dx * ux + dz * uz
            disc = bb * bb - (dx * dx + dz * dz - r * r)
            if disc >= 0:
                best = max(best, -bb + math.sqrt(disc))
        px, pz = cx + ux * best, cz + uz * best
        pts.append((px, max(pz, base)))
    return pts


def _circle(r, cx, cz, n=40):
    return [(cx + r * math.cos(i / n * 2 * math.pi), cz + r * math.sin(i / n * 2 * math.pi)) for i in range(n)]


def _ring(outer, inner):
    """a hollow outline as ONE polygon: outer (ccw) + bridge + inner (cw)"""
    return outer + [outer[0]] + inner[::-1] + [inner[0]]


def _shrink(poly, k):
    cx = sum(p[0] for p in poly) / len(poly)
    cz = sum(p[1] for p in poly) / len(poly)
    return [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in poly]


def _lens(w, h, cz, n=26):
    top = [(-w + 2 * w * i / n, cz + h * (1 - ((-w + 2 * w * i / n) / w) ** 2)) for i in range(n + 1)]
    bot = [(x, cz - (z - cz)) for x, z in top[::-1]]
    return top + bot[1:-1]


def _bar(length, width, ang, dx, dz):
    return _xf([[(-length / 2, -width / 2), (length / 2, -width / 2), (length / 2, width / 2), (-length / 2, width / 2)]], ang, dx, dz)[0]


def _arrow(length, ang, dx, dz, w=0.07):
    h = length / 2
    shaft = [(-h, -w), (h - 0.28, -w), (h - 0.28, w), (-h, w)]
    head = [(h, 0), (h - 0.34, 0.2), (h - 0.34, -0.2)]
    fl = [(-h, 0), (-h - 0.22, 0.2), (-h + 0.2, 0.2), (-h + 0.34, 0), (-h + 0.2, -0.2), (-h - 0.22, -0.2)]
    return _xf([shaft, head, fl], ang, dx, dz)


def _bow(cx, cz, s=1.0, dashed=False):
    limb = crescent(1.0 * s, 0.84 * s, math.radians(-62), math.radians(62), 18)
    parts = [[(x + cx, z + cz) for x, z in limb]]
    top = (cx + math.cos(math.radians(62)) * 0.92 * s, cz + math.sin(math.radians(62)) * 0.92 * s)
    bot = (top[0], 2 * cz - top[1])
    parts.append(_xf([[(-0.03, -(top[1] - cz)), (0.03, -(top[1] - cz)), (0.03, (top[1] - cz)), (-0.03, (top[1] - cz))]], 0, top[0], cz)[0])
    return parts


def _figure(cx, cz, k=1.0, hollow=False):
    """a standing archer silhouette (head, torso, legs, bow in front); hollow = outline only (the mirage)"""
    def P(poly):
        return [(cx + x * k, cz + z * k) for x, z in poly]
    head = _circle(0.2, 0.0, 0.66)
    torso = [(-0.30, 0.40), (0.30, 0.40), (0.22, -0.18), (-0.22, -0.18)]
    legL = [(-0.20, -0.22), (-0.02, -0.22), (-0.06, -0.92), (-0.26, -0.92)]
    legR = [(0.02, -0.22), (0.20, -0.22), (0.26, -0.92), (0.06, -0.92)]
    parts = [head, torso, legL, legR]
    if hollow:
        out = []
        for q in parts[:4]:
            out.append(_ring(q, _shrink(q, 0.55)))
        return [P(q) for q in out]
    return [P(q) for q in parts]


def _band(r, w, a0, a1, n=48):
    """a ring band (annulus sector) as one polygon, like the standard bow buff frame"""
    o = [((r + w / 2) * math.cos(a0 + (a1 - a0) * i / n), (r + w / 2) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    i_ = [((r - w / 2) * math.cos(a0 + (a1 - a0) * i / n), (r - w / 2) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n, -1, -1)]
    return o + i_


def _frame_outer():
    r = 1.75
    full = [(r + 0.045) * math.cos(i / 72 * 2 * math.pi) for i in range(72)]
    return [_band(1.75, 0.09, 0.0, 2 * math.pi * 0.995, 72)]


# BOW FRAME (user 2026-12-05: same theme as the bow buff icons): outer full SKY ring + half WHITE ring + half BLUE ring, thin and smooth
g["frame_outer"] = _frame_outer
g["frame_mid"] = lambda: [_band(1.52, 0.07, math.radians(25), math.radians(205), 40)]
g["frame_inner"] = lambda: [_band(1.32, 0.08, math.radians(-55), math.radians(125), 40)]


def _shapes(key):
    if key == "EvasiveRoll":
        # "roll back + 80% dodge": the archer curled in a ball, two arrows curling round it (the roll) and an enemy arrow whizzing past
        polys = [_circle(0.30, 0.0, -0.1)]
        polys.append(blade_arc(0.72, 0.30, math.radians(60), math.radians(400), 40, 0.92))   # one big rolling arrow circling the ball
        polys += _arrow(1.1, 30, -0.55, 0.75, 0.05)      # the enemy arrow whizzing past, not touching
        return polys
    if key == "MirageStep":
        # "leave a mirage, enemies hit it instead": hollow cracked ghost archer with an arrow stuck in it + the real archer dashing away
        polys = _figure(-0.62, -0.05, 1.3, hollow=True)
        polys.append(_bar(1.0, 0.08, -62, -0.62, 0.1))                 # crack
        polys += _arrow(0.8, 0, -1.0, 0.1, 0.05)                        # enemy arrow stuck in the ghost
        polys += _figure(0.68, -0.05, 1.3)
        return polys
    return _old_shapes(key)


g["shapes"] = _shapes
g["KEYS"] = ["EvasiveRoll", "MirageStep"]

sc = bpy.data.scenes.get("BowDefenceIcons") or bpy.data.scenes.new("BowDefenceIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)


def haze_mat():
    m = bpy.data.materials.get("DBI_Haze") or bpy.data.materials.new("DBI_Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.12, 0.3, 0.95, 1)      # deep blue haze
    em.inputs["Strength"].default_value = 1.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], gr.inputs["Vector"])
    L.new(gr.outputs["Color"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], mix.inputs["Fac"])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def haze(parent):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=2.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    me = bpy.data.meshes.new("DBI_haze")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("DBI_haze", me)
    me.materials.append(haze_mat())
    sc.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (0, 0.25, 0)
    return ob


roots = {}
for i, key in enumerate(g["KEYS"]):
    r = g["build"](key, sc.collection, i * 8)
    haze(r)
    roots[key] = r

try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 64
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("DBI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("DBI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("DBI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key_l = light("DBI_key", 80, (1.0, 0.96, 0.92), 3.0)
rim = light("DBI_rim", 60, (0.75, 0.85, 1.0), 1.5)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    bpy.context.view_layer.update()
    c = rt.location.copy()
    cam.location = c + Vector((-0.22, -1.0, 0.16)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = 1.85 * 2 * 1.08
    key_l.location = c + Vector((-2.5, -3.0, 3.0))
    aim(key_l, c)
    rim.location = c + Vector((2.0, 2.5, 1.5))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
for ob in [o for r in roots.values() for o in [r] + list(r.children_recursive)]:
    ob.hide_render = False
print("[BowDefenceIcons] done ->", OUT)
