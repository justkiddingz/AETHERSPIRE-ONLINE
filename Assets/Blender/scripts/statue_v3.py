"""
Aetherspire Online - Dawnhollow fountain statue v3: 3 options in SMOOTH STYLIZED FANTASY SCULPTURE (user 2026-12-01).
Keeps the v2 concept (fountain_v2.py): a warrior raising a sword to the sky (aether blade), shield on the left arm,
cape, crested helmet, an aether crystal floating above the sword tip. Faces -Y; origin = top of its plinth.

Art direction (no blocks): the body is ONE organic mesh grown from a skeleton (Skin + Subdivision), armour plates are
shaped smooth surfaces, the shield / crest / guard / cape are smooth curves with rounded edges, smooth shading,
only as many polygons as the curves need. Materials: marble / aged bronze / weathered stone (+ gold trims).
  A  Marble Sentinel  - classic, noble: sword straight up, cape falling in calm folds         (marble + gold)
  B  Bronze Vanguard  - heroic lunge: sword thrust skyward, round shield, cape whipped by wind (aged bronze)
  C  Winged Guardian  - sacred guardian: half-open wings instead of a cape, long tabard        (weathered stone + gold)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/statue_v3.py", encoding="utf-8").read())
Builds scene "StatueV3" (3 statues side by side + plinths + light) for review.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

# STATUE_LIB_ONLY = True before exec() (with `scn` set): load the helpers only (knight_statues.py)
if not globals().get("STATUE_LIB_ONLY"):
    scn = bpy.data.scenes.get("StatueV3") or bpy.data.scenes.new("StatueV3")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass


# ---------------------------------------------------------------- materials
def mat(name, base, metal=0.0, rough=0.5, noise_col=None, noise_scale=6.0, emit=0.0):
    m = bpy.data.materials.get("ST_" + name) or bpy.data.materials.new("ST_" + name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if noise_col:  # veins / patina / weathering
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 8
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.45
        ramp.color_ramp.elements[0].color = (*base, 1)
        ramp.color_ramp.elements[1].position = 0.62
        ramp.color_ramp.elements[1].color = (*noise_col, 1)
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if emit:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*base, 1)
                break
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*base, 1)
    return m


MARBLE = mat("Marble", (0.86, 0.84, 0.8), rough=0.35, noise_col=(0.7, 0.68, 0.66), noise_scale=9)
GOLD = mat("Gold", (0.85, 0.62, 0.22), metal=0.9, rough=0.3)
BRONZE = mat("Bronze", (0.45, 0.3, 0.16), metal=0.8, rough=0.45, noise_col=(0.25, 0.55, 0.45), noise_scale=5)
STONE = mat("Stone", (0.62, 0.62, 0.6), rough=0.8, noise_col=(0.48, 0.5, 0.47), noise_scale=7)
PLINTH = mat("Plinth", (0.45, 0.43, 0.48), rough=0.8, noise_col=(0.38, 0.37, 0.41), noise_scale=4)
AETHER = mat("Aether", (0.3, 0.85, 0.8), rough=0.2, emit=1.1)
DARK = mat("Dark", (0.08, 0.08, 0.1), rough=0.9)
RED = mat("ClothRed", (0.62, 0.16, 0.14), rough=0.7)
COLL = scn.collection


# ---------------------------------------------------------------- helpers
def finish(ob, material, subd=0, smooth=True):
    if subd:
        m = ob.modifiers.new("Sub", "SUBSURF")
        m.levels = m.render_levels = subd
    bpy.context.view_layer.objects.active = ob
    for mo in list(ob.modifiers):
        with bpy.context.temp_override(object=ob):
            bpy.ops.object.modifier_apply(modifier=mo.name)
    ob.data.materials.clear()
    ob.data.materials.append(material)
    for p in ob.data.polygons:
        p.use_smooth = smooth
    return ob


def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    return ob


def skin_body(name, joints, bones, material, subd=2):
    """organic body: skeleton (joint positions + radii) -> Skin modifier -> Subdivision"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([j[0] for j in joints], bones, [])
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    ob.modifiers.new("Skin", "SKIN")
    for v, (p, r) in zip(me.skin_vertices[0].data, joints):
        v.radius = (r, r * 0.9)
    me.skin_vertices[0].data[0].use_root = True
    return finish(ob, material, subd)


def blob(name, c, r, material, rot=(0, 0, 0), segs=24, rings=16, squash=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        k = squash(z) if squash else 1.0
        v.co = Vector((v.co.x * r[0] * k, v.co.y * r[1] * k, z * r[2]))
    ob = mesh_obj(name, bm)
    ob.rotation_euler = rot
    ob.location = c
    return finish(ob, material)


def lathe(name, profile, material, segs=32, c=(0, 0, 0), waves=0, amp=0.0):
    """revolve [(r, z)]; waves = vertical folds (cos wave on the radius, stronger toward the bottom)"""
    bm = bmesh.new()
    rings = []
    zmax = max(z for _, z in profile)
    zmin = min(z for _, z in profile)
    for r, z in profile:
        w = (zmax - z) / max(1e-6, zmax - zmin)
        rings.append([bm.verts.new((math.cos(a) * r * (1 + amp * w * math.cos(waves * a)),
                                    math.sin(a) * r * (1 + amp * w * math.cos(waves * a)), z))
                      for a in [i * math.tau / segs for i in range(segs)]])
    for A, B in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((A[i], A[(i + 1) % segs], B[(i + 1) % segs], B[i]))
    ob = mesh_obj(name, bm)
    ob.location = c
    return finish(ob, material, 1)


def curve_obj(name, pts, material, bevel=0.02, closed=False, extrude=0.0, fill=False, res=12, taper=None):
    """smooth bezier through points (auto handles) -> rounded tube / filled extruded shape"""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D" if not fill else "2D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p if not fill else (p[0], p[1], 0)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = closed
    cu.resolution_u = res
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.extrude = extrude
    if fill:
        cu.fill_mode = "BOTH"
    if taper:
        sp_r = [taper(i / max(1, len(pts) - 1)) for i in range(len(pts))]
        for bp, r in zip(sp.bezier_points, sp_r):
            bp.radius = r
    ob = bpy.data.objects.new(name, cu)
    COLL.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active or ob  # convert() keeps the object; a name lookup can hit a same-named object in another scene
    return finish(ob, material)


def cloth(name, top_l, top_r, length, material, segs=(10, 14), billow=0.12, wind=(0.0, 0.0), flare=1.35, thick=0.025):
    """cape: sheet hanging from a top edge, flaring + soft vertical folds; wind pushes the bottom (x, y)"""
    bm = bmesh.new()
    nu, nv = segs
    grid = []
    for j in range(nv + 1):
        v = j / nv
        row = []
        for i in range(nu + 1):
            u = i / nu
            top = Vector(top_l).lerp(Vector(top_r), u)
            mid = (Vector(top_l) + Vector(top_r)) / 2
            spread = (top - mid) * (1 + (flare - 1) * v)
            p = mid + spread + Vector((0, 0, -length * v))
            fold = math.sin(u * math.pi * 4.5 + v * 1.3) * billow * v
            p += Vector((0, fold + 0.12 * v * v, 0))
            p += Vector((wind[0] * v * v, wind[1] * v * v, 0.25 * abs(wind[1]) * v * v))
            row.append(bm.verts.new(p))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ob = mesh_obj(name, bm)
    s = ob.modifiers.new("Sol", "SOLIDIFY")
    s.thickness = thick
    return finish(ob, material, 2)


def sword(prefix, grip, direction, length, blade_mat, metal_mat, x_axis=(1, 0, 0)):
    d = Vector(direction).normalized()
    xa = Vector(x_axis)
    xa = (xa - d * xa.dot(d)).normalized()
    ya = d.cross(xa)
    g = Vector(grip)
    # blade: diamond section, slight leaf swell, sharp tip
    bm = bmesh.new()
    prof = [(0.0, 0.05), (0.15, 0.06), (0.55, 0.055), (0.85, 0.035), (1.0, 0.0)]
    rings = []
    for f, w in prof[:-1]:
        c = g + d * (0.12 + f * length)
        rings.append([bm.verts.new(c + xa * w), bm.verts.new(c + ya * w * 0.25), bm.verts.new(c - xa * w), bm.verts.new(c - ya * w * 0.25)])
    tip = bm.verts.new(g + d * (0.12 + length))
    for A, B in zip(rings, rings[1:]):
        for i in range(4):
            bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
    for i in range(4):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % 4], tip))
    bm.faces.new(list(reversed(rings[0])))
    finish(mesh_obj(prefix + "Blade", bm), blade_mat, 0, smooth=False)
    # cross-guard: swept smooth curve, grip, pommel
    curve_obj(prefix + "Guard", [g + d * 0.1 + xa * -0.2 + d * 0.06, g + d * 0.1 + xa * -0.08, g + d * 0.1, g + d * 0.1 + xa * 0.08,
                                 g + d * 0.1 + xa * 0.2 + d * 0.06], metal_mat, bevel=0.022)
    curve_obj(prefix + "Grip", [g - d * 0.14, g, g + d * 0.09], metal_mat, bevel=0.024)
    blob(prefix + "Pommel", g - d * 0.18, (0.04, 0.04, 0.045), metal_mat)
    return g + d * (0.12 + length)


def shield_kite(prefix, c, normal_y, scale, face_mat, rim_mat, curved=0.08):
    """kite shield: filled smooth outline, curved forward, raised rim + boss (all rounded)"""
    pts = [(0, 0.55), (0.34, 0.45), (0.36, 0.1), (0.2, -0.35), (0, -0.62), (-0.2, -0.35), (-0.36, 0.1), (-0.34, 0.45)]
    pts = [(x * scale, y * scale) for x, y in pts]
    face = curve_obj(prefix + "Shield", pts, face_mat, bevel=0.015, closed=True, extrude=0.025, fill=True, res=10)
    for v in face.data.vertices:  # curve it (convex toward the front)
        v.co.z += -curved * (v.co.x / (0.36 * scale)) ** 2 * scale
    rim = curve_obj(prefix + "ShieldRim", [(x * 1.02, y * 1.02, -curved * scale * (x / (0.36 * scale)) ** 2 * 0.9) for x, y in pts],
                    rim_mat, bevel=0.03, closed=True, res=10)
    boss = blob(prefix + "ShieldBoss", (0, 0.05 * scale, 0.04), (0.11 * scale, 0.11 * scale, 0.06), rim_mat)
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(normal_y), 4, "Y")
    for ob in (face, rim, boss):
        ob.matrix_world = M @ ob.matrix_world


def shield_round(prefix, c, yaw, r, face_mat, rim_mat):
    face = lathe(prefix + "Shield", [(0.0, 0.07), (r * 0.5, 0.06), (r * 0.9, 0.02), (r, 0.0), (r * 0.98, -0.03), (0.0, -0.02)], face_mat, segs=40)
    rim = curve_obj(prefix + "ShieldRim", [(math.cos(a) * r, math.sin(a) * r, 0.0) for a in [i * math.tau / 16 for i in range(16)]],
                    rim_mat, bevel=0.03, closed=True)
    boss = blob(prefix + "ShieldBoss", (0, 0, 0.08), (0.12, 0.12, 0.08), rim_mat)
    rings = curve_obj(prefix + "ShieldRing", [(math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, 0.05) for a in [i * math.tau / 16 for i in range(16)]],
                      rim_mat, bevel=0.012, closed=True)
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
    for ob in (face, rim, boss, rings):
        ob.matrix_world = M @ ob.matrix_world


def wing(prefix, root, side, material, spread=0.6):
    """sculpted wing: 3 tiers of long smooth feathers fanning from an arm curve"""
    bone = [root, root + Vector((side * 0.35, 0.25, 0.35)), root + Vector((side * 0.75 * spread + side * 0.2, 0.35, 0.55)),
            root + Vector((side * 1.05 * spread + side * 0.25, 0.42, 0.35))]
    curve_obj(prefix + "WingArm", bone, material, bevel=0.05)
    feathers = []
    for tier, (n, L, w) in enumerate(((9, 1.2, 0.11), (8, 0.75, 0.1), (7, 0.42, 0.09))):
        for i in range(n):
            f = i / (n - 1)
            a = bone[1].lerp(bone[3], f) if f > 0.3 else bone[0].lerp(bone[1], f / 0.3)
            ang = math.radians(-100 + 72 * f + tier * 8)
            d = Vector((side * math.cos(ang) * 0.4, 0.1 + 0.04 * tier, math.sin(ang))).normalized()
            ln = L * (0.7 + 0.3 * f)
            c = a + d * ln * 0.5 - Vector((0, -0.015 * tier, tier * 0.03))
            # flat leaf-shaped feather: flattened ellipsoid aligned to d, broad side facing back (+Y)
            ob = blob(f"{prefix}Feather{tier}_{i}", (0, 0, 0), (w, 0.018, ln * 0.5), material, segs=12, rings=10,
                      squash=lambda z: (1 - z * z) ** 0.15 * (1.0 if z < 0.6 else 1 - (z - 0.6) * 1.2))
            z = d
            x = Vector((0, 1, 0)).cross(z).normalized()
            y = z.cross(x)
            ob.matrix_world = Matrix.Translation(c) @ Matrix((x, y, z)).transposed().to_4x4()
            feathers.append(ob)
    return feathers


def helmet(prefix, head, mat_main, mat_trim, crest_mat, crest="plume"):
    # dome (slightly elongated), cheek guards + brow ridge, smooth crest
    blob(prefix + "Helm", head + Vector((0, 0.01, 0.0)), (0.155, 0.17, 0.2), mat_main,
         squash=lambda z: 1.0 if z > -0.3 else 0.9 + 0.1 * (z + 1) / 0.7)
    # visor: horizontal eye slit + vertical breath slit (dark insets) and a raised nose ridge
    curve_obj(prefix + "VisorSlit", [head + Vector((-0.11, -0.12, 0.03)), head + Vector((0, -0.165, 0.04)), head + Vector((0.11, -0.12, 0.03))],
              DARK, bevel=0.012)
    curve_obj(prefix + "BreathSlit", [head + Vector((0, -0.168, 0.0)), head + Vector((0, -0.16, -0.1))], DARK, bevel=0.008)
    curve_obj(prefix + "NoseRidge", [head + Vector((0, -0.16, 0.14)), head + Vector((0, -0.178, 0.05)), head + Vector((0, -0.17, -0.14))],
              mat_main, bevel=0.014)
    curve_obj(prefix + "Brow", [head + Vector((-0.16, -0.06, 0.02)), head + Vector((0, -0.17, 0.05)), head + Vector((0.16, -0.06, 0.02))],
              mat_trim, bevel=0.025)
    if crest == "plume":
        curve_obj(prefix + "Crest", [head + Vector((0, -0.12, 0.17)), head + Vector((0, 0.02, 0.24)), head + Vector((0, 0.2, 0.2)),
                                     head + Vector((0, 0.34, 0.06)), head + Vector((0, 0.38, -0.12))], crest_mat, bevel=0.045,
                  taper=lambda t: 1.0 - 0.6 * t)
    else:  # winged circlet
        for s in (-1, 1):
            curve_obj(prefix + f"HelmWing{s}", [head + Vector((s * 0.15, 0.02, 0.06)), head + Vector((s * 0.24, 0.08, 0.16)),
                                               head + Vector((s * 0.27, 0.16, 0.3))], crest_mat, bevel=0.03, taper=lambda t: 1 - 0.8 * t)


def plinth(prefix, x):
    lathe(prefix + "Plinth", [(0.0, -0.62), (0.7, -0.62), (0.72, -0.55), (0.6, -0.48), (0.55, -0.15), (0.62, -0.08), (0.66, 0.0),
                              (0.0, 0.0)], PLINTH, segs=40, c=(x, 0, 0))


# ---------------------------------------------------------------- the figure (shared anatomy, per-variant pose)
def figure(prefix, x, pose, skin_mat, armor_mat, trim_mat):
    O = Vector((x, 0, 0))
    P = {k: O + Vector(v) for k, v in pose.items()}
    J = [("pelvis", 0.18), ("waist", 0.16), ("chest", 0.24), ("neck", 0.08), ("headbase", 0.075),
         ("shR", 0.105), ("elR", 0.066), ("wrR", 0.05), ("shL", 0.105), ("elL", 0.066), ("wrL", 0.05),
         ("hipR", 0.125), ("knR", 0.08), ("anR", 0.055), ("toeR", 0.05), ("hipL", 0.125), ("knL", 0.08), ("anL", 0.055), ("toeL", 0.05)]
    MID = {("shR", "elR"): 0.088, ("elR", "wrR"): 0.07, ("shL", "elL"): 0.088, ("elL", "wrL"): 0.07,
           ("hipR", "knR"): 0.118, ("knR", "anR"): 0.088, ("hipL", "knL"): 0.118, ("knL", "anL"): 0.088}
    idx = {n: i for i, (n, _) in enumerate(J)}
    bones = [("pelvis", "waist"), ("waist", "chest"), ("chest", "neck"), ("neck", "headbase"), ("chest", "shR"), ("shR", "elR"),
             ("elR", "wrR"), ("chest", "shL"), ("shL", "elL"), ("elL", "wrL"), ("pelvis", "hipR"), ("hipR", "knR"), ("knR", "anR"),
             ("anR", "toeR"), ("pelvis", "hipL"), ("hipL", "knL"), ("knL", "anL"), ("anL", "toeL")]
    joints = [(P[n], r) for n, r in J]
    edges = []
    for a, b in bones:
        if (a, b) in MID:  # muscle bulge a little toward the upper end
            joints.append((P[a].lerp(P[b], 0.42), MID[(a, b)]))
            m = len(joints) - 1
            edges += [(idx[a], m), (m, idx[b])]
        else:
            edges.append((idx[a], idx[b]))
    skin_body(prefix + "Body", joints, edges, skin_mat)
    head = P["headbase"] + Vector((0, 0, 0.14))
    blob(prefix + "Head", head, (0.12, 0.13, 0.15), skin_mat)
    # armour: cuirass (smooth, chest swell + waist taper), abdomen bands, pauldrons, gauntlets, greaves, skirt
    ch = P["chest"]
    blob(prefix + "Cuirass", ch + Vector((0, -0.02, -0.02)), (0.27, 0.2, 0.28), armor_mat,
         squash=lambda z: 1.0 - 0.18 * max(0, -z) ** 1.5)
    for i in range(3):
        z = -0.24 - i * 0.07
        lathe(prefix + f"Band{i}", [(0.205 - i * 0.008, z - 0.03), (0.215 - i * 0.008, z), (0.205 - i * 0.008, z + 0.03)], armor_mat,
              segs=28, c=ch)
    curve_obj(prefix + "Belt", [ch + Vector((math.cos(a) * 0.2, math.sin(a) * 0.16, -0.48)) for a in [i * math.tau / 12 for i in range(12)]],
              trim_mat, bevel=0.03, closed=True)
    for s, sh in ((1, "shR"), (-1, "shL")):
        p = P[sh] + Vector((s * 0.03, 0, 0.04))
        blob(prefix + f"Pauldron{s}a", p, (0.16, 0.15, 0.1), armor_mat, rot=(0, s * -0.45, 0))
        blob(prefix + f"Pauldron{s}b", p + Vector((s * 0.04, 0, -0.08)), (0.15, 0.14, 0.08), armor_mat, rot=(0, s * -0.6, 0))
        curve_obj(prefix + f"PauldronTrim{s}", [p + Vector((s * 0.02, -0.14, 0.02)), p + Vector((s * 0.12, 0, 0.0)), p + Vector((s * 0.02, 0.14, 0.02))],
                  trim_mat, bevel=0.018)
    for s, el, wr in ((1, "elR", "wrR"), (-1, "elL", "wrL")):
        a, b = P[el], P[wr]
        curve_obj(prefix + f"Vambrace{s}", [a.lerp(b, 0.15), a.lerp(b, 0.85)], armor_mat, bevel=0.07, taper=lambda t: 1.0 - 0.15 * t)
        blob(prefix + f"Gauntlet{s}", b + (b - a).normalized() * 0.05, (0.06, 0.06, 0.07), armor_mat)
    for s, kn, an in ((1, "knR", "anR"), (-1, "knL", "anL")):
        a, b = P[kn], P[an]
        curve_obj(prefix + f"Greave{s}", [a.lerp(b, 0.12), a.lerp(b, 0.9)], armor_mat, bevel=0.085, taper=lambda t: 1.0 - 0.25 * t)
        blob(prefix + f"Knee{s}", a + Vector((0, -0.045, 0.01)), (0.085, 0.05, 0.09), armor_mat,
             squash=lambda z: 1.0 if z > -0.3 else 0.8)
        curve_obj(prefix + f"KneeTrim{s}", [a + Vector((-0.07, -0.06, 0.06)), a + Vector((0, -0.1, 0.075)), a + Vector((0.07, -0.06, 0.06))],
                  trim_mat, bevel=0.012)
        blob(prefix + f"Boot{s}", P["toe" + ("R" if s == 1 else "L")].lerp(b, 0.45) + Vector((0, 0, -0.02)), (0.075, 0.15, 0.07), armor_mat)
    return head


# per-variant poses (character space, metres; faces -Y; right hand = +X, raised with the sword)
POSE_A = {"pelvis": (0, 0, 1.0), "waist": (0, 0, 1.2), "chest": (0, 0.01, 1.45), "neck": (0, 0.01, 1.7), "headbase": (0, 0, 1.78),
          "shR": (0.27, 0.0, 1.62), "elR": (0.36, 0.0, 1.92), "wrR": (0.32, -0.02, 2.2),
          "shL": (-0.27, 0.0, 1.62), "elL": (-0.38, -0.16, 1.38), "wrL": (-0.3, -0.38, 1.36),
          "hipR": (0.12, 0, 0.95), "knR": (0.14, 0.04, 0.52), "anR": (0.14, 0.06, 0.1), "toeR": (0.15, -0.12, 0.04),
          "hipL": (-0.12, 0, 0.95), "knL": (-0.14, -0.16, 0.54), "anL": (-0.15, -0.2, 0.1), "toeL": (-0.16, -0.38, 0.04)}
POSE_B = {"pelvis": (0, 0.05, 0.86), "waist": (0, 0.0, 1.07), "chest": (0, -0.08, 1.32), "neck": (0, -0.12, 1.55), "headbase": (0, -0.14, 1.62),
          "shR": (0.27, -0.06, 1.48), "elR": (0.42, -0.2, 1.76), "wrR": (0.4, -0.38, 2.02),
          "shL": (-0.27, -0.06, 1.48), "elL": (-0.42, -0.22, 1.26), "wrL": (-0.3, -0.42, 1.2),
          "hipR": (0.13, 0.08, 0.82), "knR": (0.16, 0.38, 0.42), "anR": (0.17, 0.62, 0.1), "toeR": (0.18, 0.5, 0.03),
          "hipL": (-0.13, 0.02, 0.82), "knL": (-0.15, -0.42, 0.55), "anL": (-0.16, -0.48, 0.1), "toeL": (-0.16, -0.66, 0.04)}
POSE_C = {"pelvis": (0, 0, 1.0), "waist": (0, 0, 1.2), "chest": (0, 0.0, 1.45), "neck": (0, 0.0, 1.7), "headbase": (0, -0.01, 1.78),
          "shR": (0.27, 0.0, 1.62), "elR": (0.32, -0.08, 1.95), "wrR": (0.18, -0.12, 2.22),
          "shL": (-0.27, 0.0, 1.62), "elL": (-0.3, -0.1, 1.95), "wrL": (-0.12, -0.12, 2.22),
          "hipR": (0.12, 0, 0.95), "knR": (0.13, -0.02, 0.52), "anR": (0.13, 0.0, 0.1), "toeR": (0.14, -0.18, 0.04),
          "hipL": (-0.12, 0, 0.95), "knL": (-0.13, -0.02, 0.52), "anL": (-0.13, 0.0, 0.1), "toeL": (-0.14, -0.18, 0.04)}


def crystal(prefix, p):
    bm = bmesh.new()
    top, bot = bm.verts.new(p + Vector((0, 0, 0.26))), bm.verts.new(p + Vector((0, 0, -0.2)))
    ring = [bm.verts.new(p + Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, 0.04))) for a in [i * math.tau / 6 for i in range(6)]]
    for i in range(6):
        bm.faces.new((ring[i], ring[(i + 1) % 6], top))
        bm.faces.new((ring[(i + 1) % 6], ring[i], bot))
    finish(mesh_obj(prefix + "Crystal", bm), AETHER, 0, smooth=False)


def build():
    # ---- A: Marble Sentinel
    xa = 0.0
    plinth("A_", xa)
    head = figure("A_", xa, POSE_A, MARBLE, MARBLE, GOLD)
    helmet("A_", head, MARBLE, GOLD, GOLD, "plume")
    lathe("A_Skirt", [(0.2, 1.06), (0.24, 0.98), (0.3, 0.82), (0.33, 0.7)], MARBLE, waves=8, amp=0.12, c=(xa, 0, 0))
    tip = sword("A_", (xa + 0.32, -0.04, 2.26), (0, -0.05, 1), 0.85, AETHER, GOLD)
    crystal("A_", tip + Vector((0, 0, 0.35)))
    shield_kite("A_", Vector((xa - 0.32, -0.5, 1.32)), -10, 1.0, MARBLE, GOLD)
    sc = Vector((xa - 0.32, -0.565, 1.36))
    for i in range(8):  # gold sun rays around the boss
        ang = i * math.tau / 8
        d = Vector((math.cos(ang), 0, math.sin(ang)))
        curve_obj(f"A_Ray{i}", [sc + d * 0.13, sc + d * 0.24 - Vector((0, 0.01, 0))], GOLD, bevel=0.014, taper=lambda t: 1 - 0.7 * t)
    cloth("A_Cape", (xa - 0.25, 0.14, 1.66), (xa + 0.25, 0.14, 1.66), 1.55, MARBLE, billow=0.07, flare=1.6)
    # ---- B: Bronze Vanguard
    xb = 3.0
    plinth("B_", xb)
    head = figure("B_", xb, POSE_B, BRONZE, BRONZE, GOLD)
    helmet("B_", head, BRONZE, GOLD, BRONZE, "plume")
    lathe("B_Skirt", [(0.2, 0.92), (0.25, 0.84), (0.32, 0.68), (0.36, 0.56)], BRONZE, waves=7, amp=0.16, c=(xb, 0.04, 0))
    tip = sword("B_", (xb + 0.4, -0.42, 2.08), (0.05, -0.45, 1), 0.85, AETHER, GOLD)
    crystal("B_", tip + Vector((0.0, -0.12, 0.35)))
    shield_round("B_", Vector((xb - 0.34, -0.5, 1.2)), 15, 0.36, BRONZE, GOLD)
    cloth("B_Cape", (xb - 0.25, 0.08, 1.5), (xb + 0.25, 0.08, 1.5), 1.35, BRONZE, billow=0.1, wind=(-0.55, 0.65), flare=1.5)
    # ---- C: Winged Guardian (two-handed sword raised high, small shield on the back strap -> keeps the shield)
    xc = 6.0
    plinth("C_", xc)
    head = figure("C_", xc, POSE_C, STONE, STONE, GOLD)
    helmet("C_", head, STONE, GOLD, GOLD, "wings")
    lathe("C_Tabard", [(0.2, 1.1), (0.25, 0.95), (0.33, 0.6), (0.4, 0.25), (0.43, 0.12)], STONE, waves=10, amp=0.1, c=(xc, 0, 0))
    curve_obj("C_TabardTrim", [Vector((xc + math.cos(a) * 0.44, math.sin(a) * 0.44, 0.14)) for a in [i * math.tau / 16 for i in range(16)]],
              GOLD, bevel=0.022, closed=True)
    tip = sword("C_", (xc + 0.03, -0.14, 2.28), (0, 0.02, 1), 0.95, AETHER, GOLD)
    crystal("C_", tip + Vector((0, 0, 0.35)))
    shield_kite("C_", Vector((xc - 0.02, 0.32, 1.38)), 180, 0.8, STONE, GOLD, curved=0.05)
    wing("C_L", Vector((xc - 0.12, 0.2, 1.6)), -1, STONE)
    wing("C_R", Vector((xc + 0.12, 0.2, 1.6)), 1, STONE)

    sun = bpy.data.objects.new("ST_Sun", bpy.data.lights.new("ST_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("ST_Fill", bpy.data.lights.new("ST_Fill", "AREA"))
    fill.data.energy = 300
    fill.data.size = 5
    fill.location = (3, -6, 3)
    fill.rotation_euler = (math.radians(70), 0, 0)
    COLL.objects.link(fill)
    if not scn.world:
        scn.world = bpy.data.worlds.get("PV2_World") or bpy.data.worlds.new("ST_World")
    cam = bpy.data.objects.new("ST_Cam", bpy.data.cameras.new("ST_Cam"))
    COLL.objects.link(cam)
    cam.location = (3.0, -9.5, 2.4)
    cam.rotation_euler = (Vector((3.0, 0, 1.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 38
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1800, 1000
    tris = 0
    for ob in scn.objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("[STATUE V3] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris", tris)


if not globals().get("STATUE_LIB_ONLY"):
    build()
