"""B3 Sniper's Focus FX mesh: the SNIPER EMBLEM over the archer's head when the focus locks (user 2026-12-04 "แล้วบนหัวล่ะ").
Centre shape = a SCOPE RETICLE (= "steady aim / plant and shoot"): scope ring, 4 crosshair posts with a gap in the middle,
small range ticks and a diamond centre dot. Frame = the buff-emblem standard (feedback-buff-emblem-height): outer full ring
SKY r1.75 + half rings WHITE r1.52 / BLUE r1.32 turning opposite ways. Same build as hawk / rapid: flat in the X/Z plane
(normal = Y, faces -Y = the front), studs, one object per colour, white core + thin sky aura copy (reads front AND back).
Run AFTER bow_skills.py inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sniper_emblem.py", encoding="utf-8").read())
If the preview rig exists it is placed above the head and animated over the BowSniper segment (pops at Strike 0.56).
"""
import bpy
import math

SKY = (0.43, 0.67, 1.0)
WHITE = (0.92, 0.96, 1.0)
BLUE = (0.11, 0.24, 0.69)
COLL = "SniperEmblem"
T = 0.06
BUFF_EMBLEM_Y = 10.6      # standard buff emblem height (feet + 10.6 studs)
SEG_START = 10 * 1.6      # BowSniper = 11th move of the preview strip (INTERVAL 1.6)
STRIKE = 0.56
SCOPE_R = 0.78            # reticle ring radius (inside the frame rings)


def _mat(name, rgb, emit):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    for key in ("Emission Color", "Emission"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = (*rgb, 1)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def _plate(verts, faces, outline, y, t=T):
    i0 = len(verts)
    n = len(outline)
    for x, z in outline:
        verts.append((x, y - t / 2, z))
    for x, z in outline:
        verts.append((x, y + t / 2, z))
    faces.append(tuple(range(i0, i0 + n)))
    faces.append(tuple(reversed(range(i0 + n, i0 + 2 * n))))
    for k in range(n):
        a, b = i0 + k, i0 + (k + 1) % n
        faces.append((a, b, b + n, a + n))


def _arc(verts, faces, r, w, a0, a1, y, t=T, segs=None):
    """a band from angle a0 to a1 (radians) as quads, closed ends; full circle when a1 - a0 == 2 pi."""
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    segs = segs or max(8, int(64 * (a1 - a0) / (2 * math.pi)))
    n = segs if full else segs + 1
    rows = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / segs
        c, s = math.cos(a), math.sin(a)
        i0 = len(verts)
        for rr, yy in ((r - w / 2, y - t / 2), (r + w / 2, y - t / 2), (r + w / 2, y + t / 2), (r - w / 2, y + t / 2)):
            verts.append((c * rr, yy, s * rr))
        rows.append(i0)
    for i in range(n if full else n - 1):
        A, B = rows[i], rows[(i + 1) % n]
        for k in range(4):
            faces.append((A + k, A + (k + 1) % 4, B + (k + 1) % 4, B + k))
    if not full:
        faces.append(tuple(rows[0] + k for k in (3, 2, 1, 0)))
        faces.append(tuple(rows[-1] + k for k in range(4)))


def _reticle(scale=1.0, grow=0.0):
    """outline polygons of the crosshair posts, range ticks and centre diamond (x, z)."""
    polys = []
    R, g = SCOPE_R * scale, grow
    for ang in (0, 90, 180, 270):            # 4 posts: thick at the rim, tapering in, stopping short of the centre
        a = math.radians(ang)
        ux, uz = math.cos(a), math.sin(a)
        px, pz = -uz, ux
        r0, r1 = 0.22 * scale, R * 1.12
        w0, w1 = 0.025 * scale + g, 0.07 * scale + g
        polys.append([(ux * r0 + px * w0, uz * r0 + pz * w0), (ux * r1 + px * w1, uz * r1 + pz * w1),
                      (ux * r1 - px * w1, uz * r1 - pz * w1), (ux * r0 - px * w0, uz * r0 - pz * w0)])
    for ang in (0, 90, 180, 270):            # range ticks across each post, halfway in
        a = math.radians(ang)
        ux, uz = math.cos(a), math.sin(a)
        px, pz = -uz, ux
        rm, h, w = 0.48 * scale, 0.12 * scale + g, 0.022 * scale + g
        polys.append([(ux * (rm - w) + px * h, uz * (rm - w) + pz * h), (ux * (rm + w) + px * h, uz * (rm + w) + pz * h),
                      (ux * (rm + w) - px * h, uz * (rm + w) - pz * h), (ux * (rm - w) - px * h, uz * (rm - w) - pz * h)])
    d = 0.075 * scale + g                    # centre diamond dot
    polys.append([(0, -d), (d, 0), (0, d), (-d, 0)])
    return polys


def _obj(coll, name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_emblem():
    old = bpy.data.collections.get(COLL)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLL)
    bpy.context.window.scene.collection.children.link(coll)
    root = bpy.data.objects.new("SniperEmblemRoot", None)
    root.empty_display_size = 0.4
    coll.objects.link(root)
    core, aura = ([], []), ([], [])
    _arc(core[0], core[1], SCOPE_R, 0.09, 0, 2 * math.pi, -0.05)               # scope ring
    for poly in _reticle():
        _plate(core[0], core[1], poly, -0.05)
    _arc(aura[0], aura[1], SCOPE_R, 0.20, 0, 2 * math.pi, -0.05, T * 0.4)      # sky glow rim round every white piece
    for poly in _reticle(1.0, 0.035):
        _plate(aura[0], aura[1], poly, -0.05, T * 0.4)
    parts = [_obj(coll, "SniperEmblem_Reticle", core[0], core[1], _mat("Emb_White", WHITE, 5.0)),
             _obj(coll, "SniperEmblem_Aura", aura[0], aura[1], _mat("Emb_Sky", SKY, 4.0))]
    # the standard frame: outer full ring + 2 half rings (they turn opposite ways in the animation)
    rings = []
    for name, r, w, a0, a1, rgb, e in (("Outer", 1.75, 0.09, 0, 2 * math.pi, SKY, 3.0),
                                       ("HalfWhite", 1.52, 0.07, 0.6, 0.6 + math.pi, WHITE, 4.0),
                                       ("HalfBlue", 1.32, 0.08, 2.2, 2.2 + math.pi, BLUE, 2.5)):
        vs, fs = [], []
        _arc(vs, fs, r, w, a0, a1, 0.0, 0.08)
        ob = _obj(coll, "SniperEmblem_Ring" + name, vs, fs, _mat("Emb_Ring" + name, rgb, e))
        rings.append(ob)
    for p in parts + rings:
        p.parent = root
    return root, parts, rings


def animate_on_preview(root, rings):
    scn = bpy.context.window.scene
    if not scn.objects.get("BowC_Head"):
        return False
    fps = scn.render.fps
    scn.frame_set(int((SEG_START + STRIKE) * fps))
    lt = scn.objects["BowC_LowerTorso"].matrix_world.translation
    root.location = (lt.x, lt.y, BUFF_EMBLEM_Y)
    root.animation_data_clear()
    # (t, scale) - pops in as the focus locks, small overshoot, holds while the archer holds the aim, shrinks as he rises
    for t, sc in [(0.0, 0.0), (STRIKE - 0.04, 0.0), (STRIKE + 0.02, 0.7), (STRIKE + 0.08, 1.12), (STRIKE + 0.14, 1.0),
                  (1.05, 1.0), (1.30, 0.0)]:
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=(SEG_START + t) * fps)
    # half rings turn opposite ways (the outer ring is a full circle, its turn would not show)
    for ob, turns in ((rings[1], 0.5), (rings[2], -0.5)):
        ob.animation_data_clear()
        for t in (STRIKE - 0.04, 1.30):
            ob.rotation_euler = (0, turns * 2 * math.pi * (t - STRIKE + 0.04), 0)
            ob.keyframe_insert("rotation_euler", frame=(SEG_START + t) * fps)
        for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return True


_root, _parts, _rings = build_emblem()
print("[SNIPER EMBLEM] parts", len(_parts) + len(_rings), "preview", animate_on_preview(_root, _rings))
