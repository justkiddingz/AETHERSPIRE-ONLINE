"""B2 Rapid Nock FX mesh: the RAPID EMBLEM over the archer's head when the buff starts (user 2026-12-04 chose
"ลูกศรคู่ + เส้นความเร็ว": two arrows side by side pointing forward, wind speed-lines streaming behind them =
"two arrows nocked at once" + "fast").
Same build as hawk_emblem.py: flat in the X/Z plane (normal = Y), authored in studs, one object per colour, white core
+ a thin sky aura copy so it reads from the front AND the back. Arrows point +X.
Run AFTER bow_skills.py inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/rapid_emblem.py", encoding="utf-8").read())
If the preview rig exists it is placed above the head and animated over the BowRapid segment (pops at Strike 0.52).
"""
import bpy
import math

SKY = (0.43, 0.67, 1.0)
WHITE = (0.92, 0.96, 1.0)
COLL = "RapidEmblem"
T = 0.06          # plate thickness
L = 2.1           # arrow length (studs) - about the hawk's wingspan
GAP = 0.62        # vertical spacing of the two arrows
BUFF_EMBLEM_Y = 10.6   # user 2026-12-04: every buff emblem floats at the SAME height as Hawk Eye (feet + 10.6 studs)
SEG_START = 6 * 1.6   # BowRapid = 7th move of the preview strip (INTERVAL 1.6)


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


def _arrow(x0, z):
    """one arrow outline pieces (shaft, faceted head, two swept fletchings), tail at x0, tip at x0 + L"""
    tip = x0 + L
    w = 0.05
    shaft = [(x0 - 0.02, z - w), (tip - 0.42, z - w), (tip - 0.42, z + w), (x0 - 0.02, z + w)]   # runs out past the feathers
    head = [(tip - 0.50, z - 0.20), (tip, z), (tip - 0.50, z + 0.20), (tip - 0.40, z)]   # faceted barbed head
    # v3 (user 2026-12-04: plate feathers "หางยังดูแปลก"): classic arrow-icon FLETCHING = three slanted feather strokes
    # on each side, leaning back from the shaft (\\ above, /// below), a short bare shaft end behind them
    strokes = []
    for k in range(3):
        xs = x0 + 0.50 - 0.17 * k                 # where the stroke leaves the shaft
        up = [(xs, z + w), (xs - 0.20, z + 0.24), (xs - 0.29, z + 0.24), (xs - 0.09, z + w)]
        strokes.append(up)
        strokes.append([(x, 2 * z - zz) for x, zz in reversed(up)])
    return [shaft, head] + strokes


def _speed(x_end, z):
    """three wind dashes trailing behind an arrow (tapered slivers, longest in the middle)"""
    out = []
    for dz, ln, off in ((0.0, 1.0, 0.0), (0.17, 0.62, 0.22), (-0.17, 0.62, 0.22)):
        x1 = x_end - 0.20 - off   # starts behind the tail
        x0 = x1 - ln
        zc = z + dz
        out.append([(x0, zc), (x1 - 0.1, zc - 0.035), (x1, zc), (x1 - 0.1, zc + 0.035)])
    return out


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
    root = bpy.data.objects.new("RapidEmblemRoot", None)
    root.empty_display_size = 0.4
    coll.objects.link(root)
    # the top arrow sits a little ahead of the bottom one (staggered = "one right after the other")
    arrows = [(-L / 2 + 0.18, GAP / 2), (-L / 2 - 0.18, -GAP / 2)]
    core, aura, lines = ([], []), ([], []), ([], [])
    for x0, z in arrows:
        for pi, poly in enumerate(_arrow(x0, z)):
            _plate(core[0], core[1], poly, -0.05)
            if pi >= 2:          # feathers + nock: no aura copy (a blown-up copy hid the notches -> read as a 2nd arrowhead)
                continue
            cx = sum(p[0] for p in poly) / len(poly)
            cz = sum(p[1] for p in poly) / len(poly)
            big = [(cx + (px - cx) * 1.06 + (0.04 if px > cx else -0.04), cz + (pz - cz) * 1.35) for px, pz in poly]
            _plate(aura[0], aura[1], big, -0.05, T * 0.4)
        for poly in _speed(x0, z):
            _plate(lines[0], lines[1], poly, -0.05, T * 0.6)
    parts = [_obj(coll, "RapidEmblem_Arrows", core[0], core[1], _mat("Emb_White", WHITE, 5.0)),
             _obj(coll, "RapidEmblem_Aura", aura[0], aura[1], _mat("Emb_Sky", SKY, 4.0)),
             _obj(coll, "RapidEmblem_Speed", lines[0], lines[1], _mat("Emb_Sky", SKY, 4.0))]
    for p in parts:
        p.parent = root
    return root, parts


def animate_on_preview(root, parts):
    scn = bpy.context.window.scene
    if not scn.objects.get("BowC_Head"):
        return False
    fps = scn.render.fps
    scn.frame_set(int((SEG_START + 0.52) * fps))
    lt = scn.objects["BowC_LowerTorso"].matrix_world.translation
    base = (lt.x, lt.y, BUFF_EMBLEM_Y)   # STANDARD buff emblem height = the Hawk Eye hawk (feet + 10.6 studs)
    root.animation_data_clear()
    # (t, scale, x-offset) - darts in from behind at the strike, small overshoot, holds, darts off forward + shrinks
    for t, sc, dx in [(0.0, 0.0, -1.2), (0.46, 0.0, -1.2), (0.52, 0.8, -0.4), (0.58, 1.12, 0.12), (0.64, 1.0, 0.0),
                      (1.15, 1.0, 0.0), (1.35, 0.0, 1.4)]:
        root.scale = (sc, sc, sc)
        root.location = (base[0] + dx, base[1], base[2])
        f = (SEG_START + t) * fps
        root.keyframe_insert("scale", frame=f)
        root.keyframe_insert("location", frame=f)
    return True


_root, _parts = build_emblem()
print("[RAPID EMBLEM] parts", len(_parts), "preview", animate_on_preview(_root, _parts))
