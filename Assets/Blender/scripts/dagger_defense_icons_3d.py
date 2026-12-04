"""HUD STATUS icons for the DAGGER DEFENCE skills (user 2026-12-05): Fade Step (blink, 3 s) and Smoke Veil (vanish, 5 s).
Same method as dagger_buff_icons_3d.py: emblem (centre shape) + dagger frame from dagger_emblems.py, violet haze, Cycles render.
Sculpted in Blender FIRST for the user to look at; used only as the HUD status icon (no in-game emblem).
-> Assets/Icons/Buffs/Dagger/<Key>.png   (crop later: python tools/icons/buff_icons_crop.py Dagger)
"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "Dagger")
os.makedirs(OUT, exist_ok=True)
RES = 256

g = {"__name__": "dagger_emblems_lib"}
exec(open(os.path.join(SCRIPTS, "dagger_emblems.py"), encoding="utf-8").read(), g)

_xf, dagger, star4, crescent = g["_xf"], g["dagger"], g["star4"], g["crescent"]
_old_shapes = g["shapes"]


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


def _shapes(key):
    if key == "FadeStep":
        # "attacks pass through you": a HOLLOW ghost (head + shoulders, outline only) with a dagger flying straight through its chest
        head = _ring(_circle(0.34, 0.0, 0.62), _circle(0.22, 0.0, 0.62))
        dome = [(-0.80 + 1.6 * i / 30, -0.55 + 0.85 * math.sqrt(max(0.0, 1 - ((-0.80 + 1.6 * i / 30) / 0.80) ** 2))) for i in range(31)]
        body = _ring(dome, _shrink(dome, 0.72))
        polys = [head, body]
        polys += _xf(dagger(1.45, 0.17), -88, -0.10, 0.02)         # horizontal, tip to the right: in one side, out the other
        return polys
    if key == "SmokeVeil":
        # "you vanish": an EYE crossed out (hidden) sitting on a smoke cloud
        eye = _ring(_lens(0.92, 0.46, 0.34), _lens(0.72, 0.30, 0.34))
        polys = [eye, _circle(0.25, 0.0, 0.34)]                    # outline + the pupil
        polys.append(_bar(2.0, 0.13, -38, 0.0, 0.34))              # the slash
        polys.append(_cloud([(-0.5, -0.74, 0.30), (0.0, -0.62, 0.38), (0.5, -0.74, 0.30)], -0.96, cx=0.0, cz=-0.7))
        return polys
    return _old_shapes(key)


g["shapes"] = _shapes
g["KEYS"] = ["FadeStep", "SmokeVeil"]

sc = bpy.data.scenes.get("DaggerDefenceIcons") or bpy.data.scenes.new("DaggerDefenceIcons")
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
    em.inputs["Color"].default_value = (0.32, 0.12, 0.75, 1)      # deep violet haze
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
bg.inputs[0].default_value = (0.36, 0.32, 0.45, 1)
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
rim = light("DBI_rim", 60, (0.85, 0.78, 1.0), 1.5)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    bpy.context.view_layer.update()
    c = rt.matrix_world.translation.copy()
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
print("[DaggerDefenceIcons] done ->", OUT)
