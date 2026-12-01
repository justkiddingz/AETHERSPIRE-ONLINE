"""
Aetherspire Online - fountain centrepiece: 3 GUARDIAN CREATURE statue options (user 2026-12-02 picked "bird / guardian
beast"). Smooth stylized carved stone (statue_v3.py helpers: skin bodies, smooth curves, sculpted feathers), gold
trims, aether glow accents. Faces -Y, origin = plinth top, metres.
  G1 Aether Phoenix  - perched, wings raised high, head to the sky, long tail plumes cascading down the plinth
  G2 Aether Stag     - proud stag, head up, branching aether-crystal antlers
  G3 Coil Dragon     - serpentine dragon spiralling up the plinth, small wings, head raised toward the sky
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/guardian_statues.py", encoding="utf-8").read())
REFINED ANGULAR variant (user 2026-12-02: "ridges, corners, sharp edges, but still beautiful"): set
GUARDIAN_STYLE = "angular" before exec() -> scene "GuardianAngular". Same sculpted forms, then every piece is
re-faceted: planar-decimated into broad flat planes, triangulated, flat shaded with crisp edges (like ref/crystals.jpg),
feathers / plumes / horns become sharp blade-shaped facets.
"""
import os, math
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
STYLE = globals().get("GUARDIAN_STYLE", "smooth")
SCENE_NAME = "GuardianAngular" if STYLE == "angular" else "GuardianStatues"
scn = bpy.data.scenes.get(SCENE_NAME) or bpy.data.scenes.new(SCENE_NAME)
bpy.context.window.scene = scn
for _ob in list(scn.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
STATUE_LIB_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "statue_v3.py"), encoding="utf-8").read())
COLL = scn.collection
V = Vector


def body(name, chain, material, subd=2):
    """chain of (pos, radius) joined in order -> one smooth skin body"""
    skin_body(name, chain, [(i, i + 1) for i in range(len(chain) - 1)], material, subd)


def branchy(name, joints, edges, material):
    skin_body(name, joints, edges, material, 2)


# ---------------------------------------------------------------- G1 phoenix
def phoenix(x):
    O = V((x, 0, 0))
    plinth("G1_", x)
    # body: tail root -> belly -> chest -> neck (S-curve up) -> head
    chain = [(O + V((0, 0.32, 0.55)), 0.09), (O + V((0, 0.12, 0.62)), 0.2), (O + V((0, -0.05, 0.8)), 0.23),
             (O + V((0, -0.12, 1.02)), 0.17), (O + V((0, -0.1, 1.22)), 0.1), (O + V((0, -0.16, 1.38)), 0.085)]
    body("G1_Body", chain, STONE)
    head = O + V((0, -0.2, 1.48))
    blob("G1_Head", head, (0.11, 0.13, 0.11), STONE)
    curve_obj("G1_Beak", [head + V((0, -0.1, 0.0)), head + V((0, -0.2, -0.02)), head + V((0, -0.26, -0.07))], GOLD, bevel=0.04,
              taper=lambda t: 1 - 0.9 * t)
    for s in (-1, 1):  # eyes as aether gems + flowing crest plumes
        blob(f"G1_Eye{s}", head + V((s * 0.085, -0.07, 0.03)), (0.022, 0.018, 0.022), AETHER)
    for i, (dx, h) in enumerate(((0, 0.42), (-0.06, 0.34), (0.06, 0.34))):
        curve_obj(f"G1_Crest{i}", [head + V((dx * 0.5, 0.0, 0.08)), head + V((dx, 0.12, 0.25)), head + V((dx * 1.4, 0.3, h))], GOLD,
                  bevel=0.035, taper=lambda t: 1 - 0.85 * t)
    # legs gripping the plinth top
    for s in (-1, 1):
        body(f"G1_Leg{s}", [(O + V((s * 0.1, -0.02, 0.62)), 0.07), (O + V((s * 0.12, -0.06, 0.32)), 0.045),
                            (O + V((s * 0.12, -0.1, 0.06)), 0.035)], STONE, 1)
        for k in (-1, 0, 1):
            curve_obj(f"G1_Talon{s}{k}", [O + V((s * 0.12, -0.1, 0.06)), O + V((s * 0.12 + k * 0.06, -0.2, 0.04)),
                                         O + V((s * 0.12 + k * 0.08, -0.25, 0.0))], GOLD, bevel=0.018, taper=lambda t: 1 - 0.8 * t)
    # wings raised high (sculpted feathers, statue_v3.wing), mirrored, swept up + back
    for s, nm in ((-1, "L"), (1, "R")):
        root = O + V((s * 0.17, 0.02, 0.95))
        fs = wing(f"G1_{nm}", root, s, STONE, spread=0.85)
        from mathutils import Matrix
        M = Matrix.Translation(root) @ Matrix.Rotation(math.radians(-s * 38), 4, "Y") @ Matrix.Translation(-root)
        for ob in list(fs) + [bpy.data.objects[f"G1_{nm}WingArm"]]:
            ob.matrix_world = M @ ob.matrix_world  # rotate the whole wing up around its root (raised, V shape)
    # tail plumes cascading down the back of the plinth, aether eye-spots at the tips
    for i, (dx, ln) in enumerate(((0, 1.0), (-0.16, 0.85), (0.16, 0.85), (-0.3, 0.65), (0.3, 0.65))):
        a = O + V((dx * 0.2, 0.32, 0.55))
        tip = O + V((dx * 1.6, 0.72 + 0.1 * ln, 0.55 - ln * 0.95))
        curve_obj(f"G1_Tail{i}", [a, a.lerp(tip, 0.35) + V((0, 0.25, 0.08)), a.lerp(tip, 0.7) + V((0, 0.1, -0.02)), tip], STONE,
                  bevel=0.07, taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * t * 0.85))
        blob(f"G1_TailGem{i}", tip + V((0, -0.02, 0.06)), (0.05, 0.03, 0.07), AETHER)
    blob("G1_ChestGem", O + V((0, -0.27, 0.86)), (0.07, 0.04, 0.09), AETHER)
    curve_obj("G1_Collar", [O + V((math.cos(a) * 0.17, -0.1 + math.sin(a) * 0.15, 1.08)) for a in [i * math.tau / 12 for i in range(12)]],
              GOLD, bevel=0.022, closed=True)


# ---------------------------------------------------------------- G2 stag
def stag(x):
    O = V((x, 0, 0))
    plinth("G2_", x)
    J = {"rump": (0, 0.46, 0.82), "back": (0, 0.12, 0.86), "chest": (0, -0.28, 0.84), "neck": (0, -0.45, 1.15), "head": (0, -0.56, 1.38),
         "muzzle": (0, -0.74, 1.32), "tail": (0, 0.62, 0.9),
         "shFL": (-0.13, -0.28, 0.72), "kFL": (-0.13, -0.3, 0.38), "hFL": (-0.13, -0.3, 0.05),
         "shFR": (0.13, -0.28, 0.72), "kFR": (0.14, -0.5, 0.5), "hFR": (0.14, -0.6, 0.3),   # right foreleg raised
         "hpBL": (-0.14, 0.44, 0.72), "kBL": (-0.15, 0.54, 0.36), "hBL": (-0.14, 0.44, 0.05),
         "hpBR": (0.14, 0.44, 0.72), "kBR": (0.15, 0.54, 0.36), "hBR": (0.14, 0.44, 0.05)}
    R = {"rump": 0.24, "back": 0.23, "chest": 0.26, "neck": 0.14, "head": 0.12, "muzzle": 0.075, "tail": 0.06,
         "shFL": 0.12, "kFL": 0.055, "hFL": 0.045, "shFR": 0.12, "kFR": 0.055, "hFR": 0.045,
         "hpBL": 0.15, "kBL": 0.065, "hBL": 0.045, "hpBR": 0.15, "kBR": 0.065, "hBR": 0.045}
    names = list(J)
    idx = {n: i for i, n in enumerate(names)}
    E = [("tail", "rump"), ("rump", "back"), ("back", "chest"), ("chest", "neck"), ("neck", "head"), ("head", "muzzle"),
         ("chest", "shFL"), ("shFL", "kFL"), ("kFL", "hFL"), ("chest", "shFR"), ("shFR", "kFR"), ("kFR", "hFR"),
         ("rump", "hpBL"), ("hpBL", "kBL"), ("kBL", "hBL"), ("rump", "hpBR"), ("hpBR", "kBR"), ("kBR", "hBR")]
    branchy("G2_Body", [(O + V(J[n]), R[n]) for n in names], [(idx[a], idx[b]) for a, b in E], STONE)
    for leg in ("hFL", "hFR", "hBL", "hBR"):
        blob(f"G2_Hoof{leg}", O + V(J[leg]) + V((0, -0.01, -0.01)), (0.045, 0.055, 0.04), GOLD)
    head = O + V(J["head"])
    for s in (-1, 1):
        blob(f"G2_Ear{s}", head + V((s * 0.11, 0.04, 0.07)), (0.03, 0.02, 0.07), STONE, rot=(0.3, s * 0.9, 0))
        blob(f"G2_Eye{s}", head + V((s * 0.075, -0.09, 0.02)), (0.018, 0.015, 0.018), AETHER)
        # branching aether-crystal antlers: main beam + 3 tines, glowing
        base = head + V((s * 0.06, 0.02, 0.09))
        beam = [base, base + V((s * 0.12, 0.05, 0.22)), base + V((s * 0.18, 0.12, 0.48)), base + V((s * 0.14, 0.2, 0.72))]
        curve_obj(f"G2_Antler{s}", beam, AETHER, bevel=0.03, taper=lambda t: 1 - 0.6 * t)
        for k, (f, d) in enumerate(((0.3, V((s * 0.02, -0.14, 0.14))), (0.6, V((s * 0.14, -0.06, 0.16))), (0.85, V((-s * 0.04, 0.02, 0.18))))):
            p = beam[1].lerp(beam[2], f) if f < 0.6 else beam[2].lerp(beam[3], (f - 0.6) / 0.4)
            curve_obj(f"G2_Tine{s}{k}", [p, p + d * 0.6 + V((0, 0, 0.03)), p + d], AETHER, bevel=0.022, taper=lambda t: 1 - 0.8 * t)
    # gold chest medallion + flowing mane ruff
    curve_obj("G2_Collar", [O + V(J["neck"]) + V((math.cos(a) * 0.13, math.sin(a) * 0.12, -0.08)) for a in [i * math.tau / 12 for i in range(12)]],
              GOLD, bevel=0.02, closed=True)
    blob("G2_Medal", O + V((0, -0.52, 0.98)), (0.05, 0.02, 0.05), AETHER)
    for i in range(5):
        a = O + V(J["neck"]) + V((0, 0.06, 0.12 - i * 0.07))
        curve_obj(f"G2_Mane{i}", [a, a + V((0, -0.05, -0.08)), a + V((0, -0.02, -0.17))], STONE, bevel=0.04, taper=lambda t: 1 - 0.8 * t)


# ---------------------------------------------------------------- G3 coil dragon
def dragon(x):
    O = V((x, 0, 0))
    plinth("G3_", x)
    pts = []
    n = 26
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(-60 + 520 * t)  # ~1.4 turns spiralling up
        r = 0.48 - 0.33 * t ** 1.5
        pts.append(O + V((math.cos(a) * r, math.sin(a) * r, 0.1 + 1.25 * t ** 1.15)))
    # neck rises straight up out of the coil and curves forward
    top = pts[-1]
    pts += [top + V((0, -0.05, 0.22)), top + V((0, -0.14, 0.42))]
    blob("G3_TailTip", pts[0], (0.05, 0.05, 0.05), STONE)
    pts[0] = pts[0] + (pts[0] - pts[1]) * 0.6
    curve_obj("G3_Body", pts, STONE, bevel=0.15, res=6, taper=lambda t: 0.35 + 0.75 * math.sin(math.pi * min(1, t * 1.05)) ** 0.6)
    # dorsal spines along the coil (gold) + belly plates line
    for i in range(2, len(pts) - 1, 2):
        p = pts[i]
        out = V((p.x - O.x, p.y - O.y, 0))
        out = out.normalized() if out.length > 1e-3 else V((0, 1, 0))
        up = V((0, 0, 1))
        curve_obj(f"G3_Spine{i}", [p + up * 0.08, p + up * 0.16 + out * 0.05, p + up * 0.2 + out * 0.12], GOLD, bevel=0.02,
                  taper=lambda t: 1 - 0.9 * t)
    head = pts[-1] + V((0, -0.08, 0.06))
    blob("G3_Head", head, (0.16, 0.21, 0.13), STONE)
    blob("G3_Snout", head + V((0, -0.2, -0.03)), (0.1, 0.14, 0.08), STONE)
    blob("G3_Jaw", head + V((0, -0.16, -0.1)), (0.08, 0.12, 0.04), STONE)
    for s in (-1, 1):
        curve_obj(f"G3_Horn{s}", [head + V((s * 0.07, 0.06, 0.06)), head + V((s * 0.12, 0.18, 0.14)), head + V((s * 0.14, 0.32, 0.2))],
                  GOLD, bevel=0.03, taper=lambda t: 1 - 0.85 * t)
        curve_obj(f"G3_Whisker{s}", [head + V((s * 0.06, -0.22, -0.03)), head + V((s * 0.18, -0.26, -0.06)), head + V((s * 0.26, -0.2, -0.16))],
                  GOLD, bevel=0.01, taper=lambda t: 1 - 0.7 * t)
        blob(f"G3_Eye{s}", head + V((s * 0.085, -0.06, 0.04)), (0.02, 0.02, 0.018), AETHER)
        # small swept wings at the shoulders
        root = pts[-4] + V((s * 0.08, 0.05, 0.02))
        fs = wing(f"G3_{'L' if s < 0 else 'R'}", root, s, STONE, spread=0.45)
        for ob in fs + [bpy.data.objects[f"G3_{'L' if s < 0 else 'R'}WingArm"]]:
            from mathutils import Matrix
            ob.matrix_world = (Matrix.Translation(root) @ Matrix.Scale(0.55, 4) @ Matrix.Rotation(math.radians(-s * 25), 4, "Y") @
                               Matrix.Translation(-root)) @ ob.matrix_world
    # aether pearl held in front of the mouth (the dragon's treasure)
    blob("G3_Pearl", head + V((0, -0.34, -0.12)), (0.09, 0.09, 0.09), AETHER)
    for s in (-1, 1):  # front claw reaching for the pearl
        c0 = pts[-5]
        body(f"G3_Arm{s}", [(c0 + V((s * 0.08, -0.05, 0)), 0.05), (c0 + V((s * 0.12, -0.2, 0.05)), 0.035),
                            (head + V((s * 0.07, -0.3, -0.18)), 0.028)], STONE, 1)


def facet_all():
    """Refined Angular: keep each sculpted silhouette, rebuild its surface as broad flat facets with sharp edges"""
    for ob in [o for o in scn.objects if o.type == "MESH"]:
        if "WingArm" in ob.name:  # the feathers' own roots read better without the tube bone
            bpy.data.objects.remove(ob, do_unlink=True)
            continue
        if "Plinth" in ob.name:  # preview plinth only (the game uses the fountain's own): keep it
            continue
        me = ob.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        nm = ob.name
        if max(ob.dimensions) < 0.12:
            target = 16  # gems / eyes / small claws: a few big cut facets
        elif any(k in nm for k in ("Feather", "Tine", "Talon", "Crest", "Horn", "Whisker", "Spine", "Ear", "Mane")):
            target = 40  # blade-like: sharp ridged shards
        elif any(k in nm for k in ("Collar", "Ring", "Trim")):
            target = 72
        elif "Body" in nm or "Tail" in nm:
            target = 260
        else:
            target = 120
        if n > target:
            d = ob.modifiers.new("Facet", "DECIMATE")
            d.decimate_type = "COLLAPSE"
            d.ratio = max(0.004, target / n)
            d.use_collapse_triangulate = True
            with bpy.context.temp_override(object=ob, active_object=ob):
                bpy.ops.object.modifier_apply(modifier="Facet")
        for poly in me.polygons:
            poly.use_smooth = False
        # crisp chiselled read: slightly stronger contrast on the stone
    for m in (STONE, PLINTH):
        b = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = 0.55


def build():
    phoenix(0.0)
    stag(3.0)
    dragon(6.0)
    sun = bpy.data.objects.new("GS_Sun", bpy.data.lights.new("GS_Sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    COLL.objects.link(sun)
    fill = bpy.data.objects.new("GS_Fill", bpy.data.lights.new("GS_Fill", "AREA"))
    fill.data.energy = 300
    fill.data.size = 5
    fill.location = (3, -6, 3)
    fill.rotation_euler = (math.radians(70), 0, 0)
    COLL.objects.link(fill)
    scn.world = bpy.data.worlds.get("PV2_World") or scn.world
    cam = bpy.data.objects.new("GS_Cam", bpy.data.cameras.new("GS_Cam"))
    COLL.objects.link(cam)
    cam.location = (4.4, -8.6, 2.6)
    cam.rotation_euler = (V((3.0, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 36
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1800, 1000
    if STYLE == "angular":
        facet_all()
    tris = 0
    for ob in scn.objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("[GUARDIANS] objects", len([o for o in scn.objects if o.type == "MESH"]), "tris", tris)


build()
