"""
New hairstyle "Silver" (user 2026-12-07, ref/hair/Untitled.png + method sheets 1-10): silver medium-length anime hair,
middle parting, swept sides with flicked tips, long pointed layers at the back, loose strands over the face, one ahoge.
Method from the ref: every lock is one leaf-shaped ribbon on a curve (pointed ends, ridge down the middle), laid in
layers: back curtain -> second back layer -> side sweeps -> front curtains -> face wisps -> crown pieces + ahoge.
Space = ROBLOX head-local (head centre origin, +X character's right, +Y up, -Z front, studs). Head = 1.2 round head.
Run inside Blender: scene "HairSilver" = hair alone (left) next to the same hair on the real character (right).
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Hair")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ the surface the locks lie on
C = Vector((0.0, 0.02, 0.02))
H = Vector((0.655, 0.665, 0.665))
P = 6.0


def surf(phi, y, lift=0.0, fluff=1.0):
    """point at azimuth phi (degrees: 0 front, 90 character's right, 180 back) and height y, `lift` studs off the head"""
    a = math.radians(phi)
    dx, dz = math.sin(a), -math.cos(a)
    k = max(0.0, 1.0 - min(1.0, abs((y - C.y) / H.y)) ** P)
    s = (abs(dx) / H.x) ** P + (abs(dz) / H.z) ** P
    r = (k / s) ** (1.0 / P) if k > 0 else 0.0
    if y < C.y:  # below the middle the hair hangs, it does not curl in under the chin
        r = max(r, (1.0 / s) ** (1.0 / P))
    # the head is a box, the hair is not: a rounded, fluffy dome on top (highest just behind the middle)
    dome = max(0.0, 1.0 - (r / 0.80) ** 2) * min(1.0, max(0.0, (y - 0.35) / 0.25)) if y > 0.35 else 0.0
    puff = dome * (0.27 + 0.04 * -dz)
    r += lift
    return Vector((C.x + dx * r, y + puff * fluff + (lift * 0.45 if y > 0.55 else 0.0), C.z + dz * r))


def spline(ctrl, n):
    """Catmull-Rom through the control points, n samples (even in parameter)"""
    pts = [ctrl[0] * 2 - ctrl[1]] + list(ctrl) + [ctrl[-1] * 2 - ctrl[-2]]
    out = []
    segs = len(ctrl) - 1
    for i in range(n):
        u = i / (n - 1) * segs
        s = min(int(u), segs - 1)
        t = u - s
        a, b, c, d = pts[s], pts[s + 1], pts[s + 2], pts[s + 3]
        out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return out


class Mesh:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, verts, faces, mat):
        base = len(self.v)
        self.v += verts
        self.f += [[i + base for i in face] for face in faces]
        self.m += [mat] * len(faces)


# cross-section: (across -1..1, height as a fraction of thickness) - a ridge down the middle like the ref
SECTION = [(-1.0, 0.0), (-0.55, 0.55), (0.0, 1.0), (0.55, 0.55), (1.0, 0.0), (0.0, -0.15)]


def lock(m, ctrl, width, mat=0, n=16, root=0.35, belly=0.38, thick=0.28, face=None):
    """one leaf-shaped lock along the control points. width = full half-width at the belly."""
    n = n + 6
    pts = spline(ctrl, n)
    verts, faces, rings = [], [], []
    for i, p in enumerate(pts[:-1]):
        t = i / (n - 1)
        tan = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        out = (face if face else p - C).normalized()
        if out.length < 1e-4:
            out = Vector((0, 1, 0))
        bi = tan.cross(out)
        if bi.length < 1e-4:
            bi = tan.cross(Vector((0, 0, 1)))
        bi.normalize()
        nn = bi.cross(tan).normalized()
        if nn.dot(out) < 0:
            nn = -nn
        if t < belly:
            w = width * (root + (1 - root) * math.sin(t / belly * math.pi / 2))
        else:
            w = width * (1 - ((t - belly) / (1 - belly)) ** 1.7)
        w = max(w, 0.006)
        th = w * thick + 0.004
        rings.append(len(verts))
        verts += [p + bi * (w * s) + nn * (th * h) for s, h in SECTION]
    tip = len(verts)
    verts.append(pts[-1])
    ns = len(SECTION)
    for a, b in zip(rings, rings[1:]):
        faces += [[a + j, b + j, b + (j + 1) % ns, a + (j + 1) % ns] for j in range(ns)]
    faces += [[rings[-1] + j, tip, rings[-1] + (j + 1) % ns] for j in range(ns)]
    faces.append([rings[0] + j for j in range(ns)])
    base = len(m.f)
    m.add(verts, faces, mat)
    for k in range((len(rings) - 1) * ns):
        if k % ns >= 4:
            m.m[base + k] = 1


def path(*keys):
    """keys = (phi, y, lift)"""
    return [surf(*k) for k in keys]


def skull_cap(m, front=0.50, side=0.0, back=-0.38, res_a=48, res_y=18, part=0.0):
    """the shell under the locks (no scalp between them), with a lip tucked into the head along its whole rim"""
    def hairline(phi):
        a = abs(((phi + 180) % 360) - 180)
        d = abs(((phi - part + 180) % 360) - 180)
        if a < 55:
            return front + 0.04 * max(0.0, 1 - d / 24)
        if a < 100:
            return front - (a - 55) / 45 * (front - side)
        return back

    grid, verts, faces = {}, [], []
    for j in range(res_a):
        phi = j * 360 / res_a
        low = hairline(phi)
        top = C.y + H.y - 0.002
        for i in range(res_y + 1):
            u = max(0.0, (i - 1) / (res_y - 1))
            y = low + (top - low) * math.sin(u * math.pi / 2)
            grid[(i, j)] = len(verts)
            # first ring = a lip tucked into the head; the dome only rises further up, so the rim never floats
            fluff = min(1.0, u / 0.55)
            verts.append(surf(phi, y, -0.085 if i == 0 else -0.012, fluff * fluff * (3 - 2 * fluff)))
    for j in range(res_a):
        k = (j + 1) % res_a
        faces += [[grid[(i, j)], grid[(i, k)], grid[(i + 1, k)], grid[(i + 1, j)]] for i in range(res_y)]
    faces.append([grid[(res_y, j)] for j in range(res_a)])
    m.add(verts, faces, 0)


def build_hair(seed=5):
    rnd = random.Random(seed)
    J = lambda a: (rnd.random() * 2 - 1) * a
    m = Mesh()

    skull_cap(m)

    # ---- 1. back curtain: long pointed locks from the crown, outer ones flick out (ref 2-3)
    for s in (-1, 1):
        for off, end, flick, w in ((16, -0.98, 0.10, 0.17), (34, -0.88, 0.17, 0.165), (52, -0.78, 0.21, 0.15),
                                   (70, -0.62, 0.23, 0.135), (86, -0.46, 0.22, 0.11)):
            phi = 180 - s * off
            out = -s  # sideways direction of the flick (away from the back seam)
            lock(m, path((180 - s * off * 0.35, 0.67, 0.02), (180 - s * off * 0.8, 0.42, 0.07),
                         (phi, 0.0, 0.09), (phi + J(3), -0.38, 0.05),
                         (phi + out * 3, end + 0.14, flick * 0.35), (phi + out * 11, end, flick)), w, n=18)
    lock(m, path((180, 0.67, 0.02), (180, 0.42, 0.08), (180, 0.0, 0.10), (180, -0.45, 0.07), (180, -0.8, 0.06),
                 (180, -1.08, 0.04)), 0.18, n=18)

    # ---- 2. second back layer: shorter flowing locks over the curtain (ref 7)
    for phi, end, sway, w, lf in ((180, -0.56, 5, 0.18, 0.14), (156, -0.50, -6, 0.17, 0.16), (204, -0.50, 6, 0.17, 0.16),
                                  (134, -0.36, -7, 0.15, 0.17), (226, -0.36, 7, 0.15, 0.17)):
        lock(m, path((180 + (phi - 180) * 0.2, 0.69, 0.03), (180 + (phi - 180) * 0.65, 0.46, 0.12),
                     (phi - sway * 0.5, 0.10, 0.14), (phi, -0.20, 0.11), (phi + sway, end, lf)), w, n=18)

    # ---- 3. side sweeps: from the parting, back and down over the ears, tips flicking out (ref 4, 6)
    for s in (-1, 1):
        for phi0, y0, p1, y1, p2, y2, p3, y3, w, lf in (
                (14, 0.66, 66, 0.55, 112, 0.30, 152, 0.10, 0.14, 0.17),
                (12, 0.66, 64, 0.47, 104, 0.16, 140, -0.12, 0.14, 0.20),
                (18, 0.65, 62, 0.40, 94, 0.04, 126, -0.30, 0.13, 0.20),
                (30, 0.64, 64, 0.34, 84, -0.06, 106, -0.44, 0.11, 0.18),
                (60, 0.63, 96, 0.52, 132, 0.28, 166, -0.02, 0.13, 0.19)):
            lock(m, path((s * phi0, y0, 0.03), (s * p1, y1, 0.10 + J(0.015)), (s * p2, y2, 0.11 + J(0.015)),
                         (s * (p3 - 10), y3 + 0.03, lf * 0.55), (s * (p3 + J(5)), y3 + 0.05 + J(0.02), lf + 0.06)), w, n=18)
        # short spikes under the sweeps that break the silhouette
        for p0, y0, p1, y1 in ((80, 0.18, 108, -0.22), (118, 0.20, 152, -0.20)):
            lock(m, path((s * (p0 - 14), y0 + 0.22, 0.02), (s * p0, y0, 0.09), (s * (p1 - 8), y1 - 0.01, 0.13),
                         (s * p1, y1, 0.21)), 0.095, n=12)

    # ---- 4. front curtains: middle parting, sweeping out across the forehead (ref 8)
    for s in (-1, 1):
        for p0, p1, y1, p2, y2, p3, y3, w, lf in (
                (4, 17, 0.62, 34, 0.40, 55, 0.20, 0.13, 0.16),
                (6, 26, 0.66, 50, 0.46, 72, 0.12, 0.14, 0.17),
                (8, 36, 0.68, 64, 0.50, 90, 0.20, 0.13, 0.18),
                (3, 10, 0.60, 20, 0.44, 34, 0.30, 0.095, 0.13),
                (20, 52, 0.66, 70, 0.34, 80, -0.14, 0.10, 0.15)):
            lock(m, path((s * p0, 0.665, 0.015), (s * p1, y1, 0.105), (s * p2, y2, 0.11), (s * (p3 - 4), y3 + 0.01, lf * 0.7),
                         (s * (p3 + 5), y3 - 0.01, lf)), w, n=18, root=0.25)
    # roots at the parting: the two sides overlap in the middle, so the parting is a crease in hair, not a gap
    for s in (-1, 1):
        lock(m, [surf(-s * 4, 0.665, 0.03), surf(s * 5, 0.62, 0.045, 0.75), surf(s * 17, 0.53, 0.05, 0.35),
                 surf(s * 34, 0.43, 0.06, 0.15), surf(s * 52, 0.30, 0.09, 0.0)], 0.15, n=16, root=0.8)
        lock(m, [surf(0, 0.66, 0.02), surf(s * 4, 0.57, 0.03, 0.5), surf(s * 11, 0.49, 0.045, 0.1),
                 surf(s * 24, 0.38, 0.075, 0.0)], 0.085, n=12, root=0.7)
    # one longer lock falling between the eyes, off centre
    lock(m, path((-4, 0.665, 0.02), (-14, 0.56, 0.12), (-9, 0.34, 0.12), (2, 0.14, 0.10), (7, 0.02, 0.11)), 0.062, n=16)

    # ---- 5. thin loose strands over the face (ref 9)
    for p0, p1, y1, p2, y2, p3, y3, w in ((3, 22, 0.56, 28, 0.28, 18, 0.02, 0.030), (6, 30, 0.58, 40, 0.24, 34, -0.10, 0.026),
                                          (-3, -22, 0.56, -34, 0.30, -26, 0.00, 0.032), (-8, -40, 0.55, -52, 0.18, -62, -0.22, 0.03),
                                          (10, 46, 0.57, 56, 0.20, 66, -0.24, 0.028)):
        lock(m, path((p0, 0.665, 0.03), (p1, y1, 0.15), (p2, y2, 0.15), (p3, y3, 0.12)), w, n=14, root=0.5, thick=0.5)

    # ---- 6. crown pieces + ahoge (ref 5)
    for s in (-1, 1):
        for p0, p1, p2, y2, p3, y3, w in ((40, 80, 105, 0.48, 120, 0.44, 0.15), (130, 118, 108, 0.40, 112, 0.30, 0.12),
                                          (160, 150, 142, 0.44, 138, 0.34, 0.13)):
            lock(m, path((s * p0 * 0.4, 0.66, 0.03), (s * p0, 0.655, 0.07), (s * p2, y2 + 0.08, 0.10), (s * p3, y3, 0.21)),
                 w, n=14, root=0.5)
    # fluffy tufts lifting off the top, swept back and to the sides (the ref's airy volume)
    for p0, y0, p1, y1, p2, y2, lf, w in ((20, 0.66, 75, 0.64, 128, 0.52, 0.22, 0.10), (-20, 0.66, -70, 0.66, -122, 0.56, 0.20, 0.11),
                                          (60, 0.665, 130, 0.66, 168, 0.52, 0.21, 0.12), (-70, 0.665, -135, 0.65, -176, 0.46, 0.22, 0.12),
                                          (6, 0.665, 40, 0.67, 82, 0.60, 0.17, 0.075), (150, 0.66, 180, 0.62, 196, 0.40, 0.24, 0.10)):
        lock(m, path((p0, y0, 0.03), (p1, y1, 0.12), (p2, y2, lf)), w, n=12, root=0.5)
    base = Vector((0.03, 0.94, 0.08))
    lock(m, [base, base + Vector((0.02, 0.24, -0.03)), base + Vector((-0.10, 0.34, -0.20)), base + Vector((-0.20, 0.24, -0.34)),
             base + Vector((-0.20, 0.12, -0.40))], 0.045, n=18, root=0.8, belly=0.3, thick=0.4, face=Vector((0.4, 0.2, 1)))
    return m


# ------------------------------------------------------------------ Blender preview
def to_bl(v, off=Vector()):  # roblox (x, y, z) -> blender (-x, z, y)
    return Vector((-v.x, v.z, v.y)) + off


def mat(name, rgb, rough=0.55, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple((c / 255) ** 2.2 for c in rgb)
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*lin, 1)
    return m


def obj(name, verts, faces, mats, coll, off, midx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([to_bl(Vector(v), off) for v in verts], [], faces)
    me.validate()
    for mt in mats:
        me.materials.append(mt)
    if midx:
        for p, k in zip(me.polygons, midx):
            p.material_index = k
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(22))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def add_character(coll, off, og, gm, fg, skin, shirt, pants):
    """the real game character; `off` = where the head centre goes (blender)"""
    head_at = Vector(og["REST"]["Head"])
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "Assets", "Blender", "Character", "RoundHead.glb"))
    heads = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in heads:
        pts = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        k = 1.2 / max(hi - lo)
        o.data.transform(Matrix.Translation(off) @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2) @ o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.materials.clear()
        o.data.materials.append(skin)
        o.name = "HS_Head"
    for o in list(set(bpy.data.objects) - before):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    for fp in fg["faces"]()["Calm"]:
        obj("HS_Face", [Vector(v) for v in fp.v], [list(f) for f in fp.f],
            [mat("HS_face_%s" % str(fp.color), tuple(fp.color))], coll, off)

    for part, size in og["SIZES"].items():
        if part in ("HRP", "Head"):
            continue
        path_m = os.path.join(gm["MESH_DIR"], part + ".mesh")
        centre = Vector(og["REST"][part]) - head_at
        if os.path.exists(path_m):
            verts, fcs = gm["read_mesh_v2"](path_m)
            lo = [min(v[k] for v in verts) for k in range(3)]
            hi = [max(v[k] for v in verts) for k in range(3)]
            c = [(lo[k] + hi[k]) / 2 for k in range(3)]
            sc = [size[k] / max(1e-6, hi[k] - lo[k]) for k in range(3)]
            pts = [centre + Vector(((x - c[0]) * sc[0], (y - c[1]) * sc[1], (z - c[2]) * sc[2])) for x, y, z in verts]
            faces = [list(f) for f in fcs]
        else:
            v, f = og["rbox"](size, centre, 0.02, 1)
            pts, faces = [Vector(p) for p in v], [list(x) for x in f]
        mt = skin if "Hand" in part else shirt if ("Arm" in part or part == "UpperTorso") else pants
        obj("HS_" + part, pts, faces, [mt], coll, off)


def lights_and_camera(scn):
    coll = scn.collection
    scn.world = bpy.data.worlds.get("HS_World") or bpy.data.worlds.new("HS_World")
    scn.world.use_nodes = True
    bg = next(n for n in scn.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.045, 0.05, 0.065, 1)
    bg.inputs["Strength"].default_value = 1.0
    for nm, energy, rot, col in (("HS_Key", 2.8, (48, 0, -35), (1, 0.97, 0.93)), ("HS_Fill", 0.8, (65, 0, 55), (0.8, 0.86, 1)),
                                 ("HS_Rim", 2.2, (55, 0, 165), (0.85, 0.9, 1))):
        light = bpy.data.lights.new(nm, "SUN")
        light.energy, light.color = energy, col
        lo = bpy.data.objects.new(nm, light)
        lo.rotation_euler = [math.radians(a) for a in rot]
        coll.objects.link(lo)
    cam = bpy.data.cameras.new("HS_Cam")
    cam.type = "ORTHO"
    co = bpy.data.objects.new("HS_Cam", cam)
    coll.objects.link(co)
    scn.camera = co
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass

def build_scene():
    name = "HairSilver"
    scn = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    for ob in list(scn.collection.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn
    coll = scn.collection

    og = {"OG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "outfit_gen.py"), encoding="utf-8").read(), og)
    gm = {}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "game_mannequin.py"), encoding="utf-8").read(), gm)
    fg = {"FG_NO_RUN": True}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "face_gen.py"), encoding="utf-8").read(), fg)

    hair = build_hair()
    silver = mat("HS_Silver", (200, 206, 222), 0.38)
    under = mat("HS_Under", (128, 136, 162), 0.6)
    skin = mat("HS_Skin", (232, 192, 154), 0.7)
    shirt = mat("HS_Shirt", (40, 150, 160), 0.8)
    pants = mat("HS_Pants", (92, 60, 160), 0.8)

    # left: the hair alone
    alone = Vector((2.9, 0, 0))     # blender +X is screen right in the front view
    obj("HS_HairAlone", hair.v, hair.f, [silver, under], coll, Vector((-1.9, 0, 0)), hair.m)
    # right: on the real character
    off = Vector((1.9, 0, 0))
    obj("HS_HairOn", hair.v, hair.f, [silver, under], coll, off, hair.m)

    add_character(coll, off, og, gm, fg, skin, shirt, pants)

    lights_and_camera(scn)
    tris = sum(len(f) - 2 for f in hair.f)
    print("hair: %d verts, %d tris" % (len(hair.v), tris))
    return scn


def render_views(prefix="hair"):
    """front / 3-4 / side / back: each image = hair alone (left) + on the character (right), turned the same way"""
    scn = bpy.context.window.scene
    cam = scn.camera
    scn.render.resolution_x, scn.render.resolution_y = 1000, 620
    movable = [o for o in scn.collection.objects if o.type == "MESH"]
    centres = {o: (Vector((-1.9, 0, 0)) if o.name.startswith("HS_HairAlone") else Vector((1.9, 0, 0))) for o in movable}
    out = []
    for name, yaw in (("front", 0), ("three", 38), ("side", 90), ("back", 180)):
        R = Matrix.Rotation(math.radians(yaw), 4, "Z")
        for o in movable:  # turntable: each figure turns about its own head axis
            c = centres[o]
            o.matrix_world = Matrix.Translation(c) @ R @ Matrix.Translation(-c)
        cam.data.ortho_scale = 7.0
        cam.location = (0, -12, 0.0)          # the character faces blender -Y
        cam.rotation_euler = (math.radians(90), 0, 0)
        scn.render.filepath = os.path.join(OUT, "%s_%s.png" % (prefix, name))
        bpy.ops.render.render(write_still=True)
        out.append(scn.render.filepath)
    for o in movable:
        o.matrix_world = Matrix.Identity(4)
    return out




def render_closeup(out_path):
    scn = bpy.context.window.scene
    cam = scn.camera
    cam.data.ortho_scale = 2.4
    scn.render.resolution_x, scn.render.resolution_y = 900, 760
    for yaw, suffix in ((0, "_front"), (22, "_turned")):
        a = math.radians(yaw)
        head = Vector((1.9, 0, 0.2))
        cam.location = head + Vector((12 * math.sin(a), -12 * math.cos(a), 1.6))
        cam.rotation_euler = (head - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = out_path.replace(".png", suffix + ".png")
        bpy.ops.render.render(write_still=True)


def contact_sheet(paths, out_path):
    import numpy as np
    imgs = [bpy.data.images.load(q, check_existing=False) for q in paths]
    w, h = imgs[0].size
    sheet = np.zeros((h * 2, w * 2, 4), np.float32)
    for i, im in enumerate(imgs):
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        r, c = divmod(i, 2)
        sheet[(1 - r) * h:(2 - r) * h, c * w:(c + 1) * w] = a.reshape(h, w, 4)
    out = bpy.data.images.new("hs_sheet", w * 2, h * 2, alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = out_path, "PNG"
    out.save()
    for im in imgs + [out]:
        bpy.data.images.remove(im)


if not globals().get("HS_NO_RUN"):
    build_scene()
