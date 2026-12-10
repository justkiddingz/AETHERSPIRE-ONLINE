"""
Angel Cat IDLE SET in the Poling pet standard (user 2026-12-10). Run AFTER pet_angelcat_rigs.py (rigs A = IA_, B = IB_).
Same structure as pet_poling_anim.py: sparse key dicts per clip on one timeline, groups of channels, REST defaults, loop clips,
JSON for the later Roblox port, floating hearts, one Play button per move (N panel > "AngelCat"), contact sheets.
  Idle  1-48    (loop, calm): breathing, slow head sway, ear flicks, wing breathing, tail sway with follow-through, halo float, blink
  IdleB 150-202 (happy wiggle, alternates with Idle): crouch, two little hops, head tilt L / R, ears spread, wings flap, fast tail wag, ^ ^ eyes
Rotations are written in ARMATURE axes (x = side, y = front/back, z = up; the cat faces -Y), converted per bone, so the numbers mean the same on every bone:
  head pitch +  = nod down | roll + = top toward +x | ear out + = tip outward | wing flap + = tip up | tail yaw = sway.
Face states = 3 textures (open / closed = blink / happy = ^ ^) mixed in the decal material by two keyed factors (Roblox: swap the Decal texture).
"""
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix, Quaternion

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS

# ------------------------------------------------------------------ clip data (t in frames; sparse; every key set only lists what changes)
REST = dict(z=0, sq=1.0, roll=0, pitch=0, yaw=0, br=0, hp=0, hr=0, hy=0, eo=0, ep=0, wf=0, wy=0, t1=0, t2=0, t3=0, tr=0, hz=0, hrot=0, blink=0, happy=0)
GROUPS = {
    "root": ("z", "sq", "roll", "pitch", "yaw"), "body": ("br",), "head": ("hp", "hr", "hy"), "ear": ("eo", "ep"), "wing": ("wf", "wy"),
    "tail": ("t1", "t2", "t3", "tr"), "halo": ("hz", "hrot"), "face": ("blink", "happy"),
}
IDLE = [
    (0, {}),
    (14, dict(br=1.0, hp=-2.5, hr=3, hy=4, wf=4, t1=7, t2=12, t3=16, tr=1, hz=0.018, hrot=5, roll=0.8)),
    (20, dict(br=0.5, hp=-1.0, hr=1.5, hy=2, wf=2, eo=0, t1=2, t2=6, t3=11, hz=0.008, hrot=3, roll=0.4)),
    (24, dict(ep=-5, eo=5, br=0.1, hp=0, hr=0, hy=0, wf=0, t1=-3, t2=-1, t3=3, hz=0, hrot=0, roll=0)),
    (27, dict(ep=0, eo=0)),
    (30, dict(blink=0)), (32, dict(blink=1)), (35, dict(blink=0)),
    (38, dict(br=-0.6, hp=1.5, hr=-3, hy=-4, wf=-3, t1=-7, t2=-12, t3=-16, tr=-1, hz=-0.012, hrot=-5, roll=-0.8)),
    (48, {}),
]
IDLE_B = [
    (0, {}),
    (5, dict(sq=0.93, hp=6, hr=0, ep=-8, wf=-8, t1=0, t2=-6, t3=-10, tr=-6, br=0.5, hz=-0.02)),
    (10, dict(sq=1.06, z=0.16, hr=9, hy=10, hp=-4, blink=0, happy=1, eo=12, ep=6, wf=26, wy=0, t1=12, t2=22, t3=30, tr=8, hz=0.05, hrot=10, roll=3, br=1.5)),
    (15, dict(sq=0.93, z=0.0, hr=9, hy=10, hp=3, eo=6, ep=-4, wf=-6, t1=-8, t2=-16, t3=-22, tr=-3, hz=-0.02, hrot=-6, roll=3, br=0.5)),
    (19, dict(sq=0.91, hr=0, hy=0, hp=6, ep=-8, eo=0, wf=-10, t1=0, t2=-4, t3=-8, tr=-6, hz=-0.02, roll=0, br=0.4)),
    (24, dict(sq=1.07, z=0.18, hr=-9, hy=-10, hp=-4, happy=1, eo=12, ep=6, wf=28, t1=-12, t2=-22, t3=-30, tr=8, hz=0.05, hrot=-10, roll=-3, br=1.5)),
    (29, dict(sq=0.93, z=0.0, hr=-9, hy=-10, hp=3, eo=6, ep=-4, wf=-6, t1=8, t2=16, t3=22, tr=-3, hz=-0.02, hrot=6, roll=-3, br=0.5)),
    (36, dict(sq=1.02, z=0.01, hr=0, hy=0, hp=-1, happy=1, eo=3, ep=0, wf=6, t1=-4, t2=-6, t3=-8, tr=0, hz=0.01, hrot=0, roll=0, br=0.8)),
    (44, dict(sq=0.99, happy=0, wf=-2, t1=2, t2=3, t3=4, hz=0, br=0.2)),
    (52, {}),
]
CLIPS = {"Idle": (1, IDLE), "IdleB": (150, IDLE_B)}
SPAN = {"Idle": (1, 48), "IdleB": (150, 202)}

# ------------------------------------------------------------------ bone helpers
BONE_EULER = {}   # filled per rig


def arm_rot(arm, bone, rx=0.0, ry=0.0, rz=0.0):
    """pose-bone basis for a rotation given in armature axes (applied about the bone head)"""
    m3 = arm.data.bones[bone].matrix_local.to_3x3()
    r = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X"))
    return (m3.inverted() @ r @ m3).to_quaternion()


def arm_loc(arm, bone, d):
    return arm.data.bones[bone].matrix_local.to_3x3().inverted() @ Vector(d)


def pose_for(arm, v):
    """channel dict -> {bone: (quaternion, location, scale)}"""
    P = {}
    P["Root"] = (arm_rot(arm, "Root", v["pitch"], v["roll"], v["yaw"]), arm_loc(arm, "Root", (0, 0, v["z"])), (1 / math.sqrt(v["sq"]), v["sq"], 1 / math.sqrt(v["sq"])))
    b = v["br"]
    P["Body"] = (arm_rot(arm, "Body", -0.4 * b * 0), Vector(), (1 + 0.012 * b, 1.0, 1 + 0.016 * b))
    P["Head"] = (arm_rot(arm, "Head", v["hp"], v["hr"], v["hy"]), Vector(), (1, 1, 1))
    for s_, n in ((-1, "L"), (1, "R")):
        P["Ear_" + n] = (arm_rot(arm, "Ear_" + n, v["ep"], s_ * v["eo"], 0), Vector(), (1, 1, 1))
        # wing: flap + = tip up (rotation about Y, sign by side); wy = small sweep back / forward about Z
        P["Wing_" + n] = (arm_rot(arm, "Wing_" + n, 0, -s_ * v["wf"], -s_ * v["wy"]), Vector(), (1, 1, 1))
    P["Tail1"] = (arm_rot(arm, "Tail1", -v["tr"], 0, v["t1"]), Vector(), (1, 1, 1))
    P["Tail2"] = (arm_rot(arm, "Tail2", -v["tr"] * 0.8, 0, v["t2"]), Vector(), (1, 1, 1))
    P["Tail3"] = (arm_rot(arm, "Tail3", -v["tr"] * 0.8, 0, v["t3"]), Vector(), (1, 1, 1))
    P["Halo"] = (arm_rot(arm, "Halo", 0, 0, v["hrot"]), arm_loc(arm, "Halo", (0, 0, v["hz"])), (1, 1, 1))
    return P


def keyframes(arm, tag):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    for p in pb:
        p.rotation_mode = "QUATERNION"
    # fresh action
    arm.animation_data_create()
    act = bpy.data.actions.new(tag + "_Idles")
    arm.animation_data.action = act
    for name, (f0, keys) in CLIPS.items():
        for i, (t, d) in enumerate(keys):
            f = f0 + t
            full = (i == 0 or i == len(keys) - 1)
            use = {g: full or any(k in d for k in fs) for g, fs in GROUPS.items()}
            v = dict(REST); v.update(d)
            P = pose_for(arm, v)
            bones_by_group = {"root": ["Root"], "body": ["Body"], "head": ["Head"], "ear": ["Ear_L", "Ear_R"], "wing": ["Wing_L", "Wing_R"],
                              "tail": ["Tail1", "Tail2", "Tail3"], "halo": ["Halo"]}
            for g, bl in bones_by_group.items():
                if not use[g]:
                    continue
                for bn in bl:
                    q, loc, scl = P[bn]
                    p = pb[bn]
                    p.rotation_quaternion = q; p.location = loc; p.scale = scl
                    p.keyframe_insert("rotation_quaternion", frame=f)
                    p.keyframe_insert("location", frame=f)
                    p.keyframe_insert("scale", frame=f)
    bpy.ops.object.mode_set(mode="OBJECT")
    return act


# ------------------------------------------------------------------ eye-socket repaint (copies only): the sculpted eyeballs carry their own vertex colour; under the open-eye decal it is hidden,
# but in blink / ^ ^ it would show -> paint those vertices with the surrounding fur colour (the prototype cat is not touched)
def repaint_eyes(decal, mesh_objs):
    dm = decal.data
    uv = dm.uv_layers.active.data
    uvof = {}
    for lp in dm.loops:
        uvof[lp.vertex_index] = uv[lp.index].uv.copy()
    def ell(u, v):                       # elliptical radius in units of the eye (88 x 104 px of 1024 x 820)
        px, py = u * 1024, (1 - v) * 820
        r = 1e9
        for sx in (-1, 1):
            r = min(r, math.hypot((px - (512 + sx * 224)) / 88.0, (py - (410 - 40)) / 104.0))
        return r
    pos_in, pos_ring, wts = [], [], []
    for i, p in enumerate(dm.vertices):
        r = ell(*uvof[i])
        if r < 1.9:
            pos_in.append((decal.matrix_world @ p.co, r))
        if 1.5 < r < 2.2 and uvof[i].y > 0.35:
            pos_ring.append(decal.matrix_world @ p.co)
    kd_all = []
    for mo in mesh_objs:
        me = mo.data
        col = me.color_attributes["Col"]
        # ring colour = average of the mesh colour around the eyes
        ring_c, n = [0.0, 0.0, 0.0], 0
        kd = KDTree(len(me.vertices))
        for i, v in enumerate(me.vertices):
            kd.insert(mo.matrix_world @ v.co, i)
        kd.balance()
        for wp in pos_ring:
            _, i, d = kd.find(wp)
            if d < 0.02:
                c = col.data[i].color
                ring_c = [ring_c[k] + c[k] for k in range(3)]; n += 1
        ring_c = [x / max(1, n) for x in ring_c]
        done = set()
        for wp, r in pos_in:
            for _, i, d in kd.find_range(wp, 0.012):
                if i in done:
                    continue
                done.add(i)
                w = 1.0 if r < 1.25 else max(0.0, (1.9 - r) / 0.65)
                c = col.data[i].color
                col.data[i].color = tuple(c[k] * (1 - w) + ring_c[k] * w for k in range(3)) + (c[3],)
        me.update()
    return ring_c


from mathutils.kdtree import KDTree
# ------------------------------------------------------------------ face states (3 textures mixed in the decal material)
def face_material(decal, tag):
    base = decal.data.materials[0]
    m = base.copy(); m.name = tag + "_Face"
    decal.data.materials[0] = m
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t0 = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    tex = [t0]
    for suf in ("_closed", "_happy"):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(OUT, "angelcat_face2%s.png" % suf), check_existing=True)
        tex.append(t)
    mixes = []
    for k in range(2):
        mc = nt.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"
        ma = nt.nodes.new("ShaderNodeMix"); ma.data_type = "FLOAT"
        mixes.append((mc, ma))
    fac_blink, fac_happy = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
    fac_blink.label, fac_happy.label = "blink", "happy"
    def col_in(n): return n.inputs[6], n.inputs[7], n.outputs[2]       # RGBA mix: A, B, Result
    def flt_in(n): return n.inputs[2], n.inputs[3], n.outputs[0]       # FLOAT mix: A, B, Result
    L = nt.links
    (mc1, ma1), (mc2, ma2) = mixes
    for mc, ma, fa, tb in ((mc1, ma1, fac_blink, tex[1]), (mc2, ma2, fac_happy, tex[2])):
        L.new(fa.outputs[0], mc.inputs[0]); L.new(fa.outputs[0], ma.inputs[0])
        L.new(tb.outputs["Color"], col_in(mc)[1]); L.new(tb.outputs["Alpha"], flt_in(ma)[1])
    L.new(tex[0].outputs["Color"], col_in(mc1)[0]); L.new(tex[0].outputs["Alpha"], flt_in(ma1)[0])
    L.new(col_in(mc1)[2], col_in(mc2)[0]); L.new(flt_in(ma1)[2], flt_in(ma2)[0])
    for lk in list(nt.links):
        if lk.to_node == bsdf and lk.to_socket.name in ("Base Color", "Alpha", "Emission Color"):
            nt.links.remove(lk)
    L.new(col_in(mc2)[2], bsdf.inputs["Base Color"]); L.new(flt_in(ma2)[2], bsdf.inputs["Alpha"]); L.new(col_in(mc2)[2], bsdf.inputs["Emission Color"])
    return fac_blink.outputs[0], fac_happy.outputs[0], m


def key_face(m, fb, fh):
    nt = m.node_tree
    ad = nt.animation_data_create(); ad.action = bpy.data.actions.new(m.name + "_Act")
    for name, (f0, keys) in CLIPS.items():
        for i, (t, d) in enumerate(keys):
            f = f0 + t
            if i == 0 or i == len(keys) - 1 or "blink" in d or "happy" in d:
                v = dict(REST); v.update(d)
                for node, val in ((fb.node, v["blink"]), (fh.node, v["happy"])):
                    node.outputs[0].default_value = val
                    node.outputs[0].keyframe_insert("default_value", frame=f)


# ------------------------------------------------------------------ hearts (4 small hearts rising + fading around each cat, a loose 48-frame loop, code-driven in game)
HEART_CYCLE, HEART_PHASES, HEART_ANGLES = 48, (0, 12, 24, 36), (35, 150, 215, 320)


def heart_mesh():
    bm = bmesh.new(); pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append(bm.verts.new((x / 34.0, 0, (y + 2.0) / 34.0)))
    bm.faces.new(pts)
    bmesh.ops.solidify(bm, geom=bm.faces[:] + bm.edges[:] + bm.verts[:], thickness=0.30)
    me = bpy.data.meshes.new("HeartMesh"); bm.to_mesh(me); bm.free()
    return me


def make_hearts(tag, cx):
    m = bpy.data.materials.get("AC_HeartMat")
    if not m:
        m = bpy.data.materials.new("AC_HeartMat"); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        lin = lambda c: [x ** 2.2 for x in c]
        b.inputs["Base Color"].default_value = (*lin((1.0, 0.36, 0.58)), 1); b.inputs["Roughness"].default_value = 0.25
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*lin((1.0, 0.36, 0.58)), 1); break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = 0.9
    for hi, (ph, ang0) in enumerate(zip(HEART_PHASES, HEART_ANGLES)):
        h = bpy.data.objects.new(f"{tag}_Heart{hi}", heart_mesh()); sc.collection.objects.link(h)
        h.data.materials.append(m)
        for pl in h.data.polygons:
            pl.use_smooth = True
        bev = h.modifiers.new("Bev", "BEVEL"); bev.width, bev.segments = 0.012, 3
        h.rotation_euler = (0, 0, math.radians(22))
        for f in range(1, 206, 2):
            u = ((f - 1 + ph) % HEART_CYCLE) / HEART_CYCLE
            ang = math.radians(ang0 + 28 * u)
            r = 0.80 + 0.06 * math.sin(2 * math.pi * u)
            h.location = (cx + r * math.cos(ang), r * math.sin(ang) * 0.55 - 0.1, 0.42 + 1.0 * u)
            s = 0.17 * (math.sin(math.pi * u) ** 1.5)
            h.scale = (s, s, s)
            h.keyframe_insert("location", frame=f); h.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ run
for ob in [o for o in bpy.data.objects if "_Heart" in o.name]:
    bpy.data.objects.remove(ob, do_unlink=True)
for tag, cx in (("IA", 1.30), ("IB", 2.60)):
    arm = bpy.data.objects[tag + "_Rig"]
    act = keyframes(arm, tag)
    body_objs = [bpy.data.objects["IA_Body"]] if tag == "IA" else [bpy.data.objects["IB_Head"]]
    print(tag, "eye repaint colour", repaint_eyes(bpy.data.objects[tag + "_FaceDecal"], body_objs))
    fb, fh, mat_ = face_material(bpy.data.objects[tag + "_FaceDecal"], tag)
    key_face(mat_, fb, fh)
    make_hearts(tag, cx)
sc.frame_set(1)

# JSON for the later Roblox port (channels are in the table above; bone conventions in the docstring)
with open(os.path.join(OUT, "angelcat_clips.json"), "w") as fh_:
    json.dump({"fps": FPS, "rest": REST, "groups": {k: list(v) for k, v in GROUPS.items()},
               "clips": {n: {"length": SPAN[n][1] - SPAN[n][0], "loop": True, "keys": [[t, d] for t, d in ks]} for n, (_, ks) in CLIPS.items()},
               "hearts": {"cycle": HEART_CYCLE, "phases": list(HEART_PHASES), "angles": list(HEART_ANGLES), "radius": 0.80, "rise": 1.0, "base": 0.42, "size": 0.17}}, fh_, indent=1)

# ------------------------------------------------------------------ panel: one button per move
LABELS = [("Idle", "Idle 1 (calm)"), ("IdleB", "Idle 2 (happy wiggle)")]


class ANGELCAT_OT_play(bpy.types.Operator):
    bl_idname = "angelcat.play"
    bl_label = "Play move"
    move: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        s = context.scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b = (1, 202) if self.move == "All" else SPAN[self.move]
        s.frame_start, s.frame_end = a, b
        s.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class ANGELCAT_PT_panel(bpy.types.Panel):
    bl_label = "Angel Cat: idle moves"
    bl_idname = "ANGELCAT_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AngelCat"

    def draw(self, context):
        col = self.layout.column(align=True); col.scale_y = 1.4
        for key, label in LABELS:
            col.operator("angelcat.play", text=label, icon="PLAY").move = key
        col.separator()
        col.operator("angelcat.play", text="Play all", icon="PLAY").move = "All"
        self.layout.label(text="Space = pause")
        self.layout.label(text="Middle = A (one skinned mesh), right = B (split parts)")


for nm in ("ANGELCAT_PT_panel", "ANGELCAT_OT_play"):
    old = getattr(bpy.types, nm, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (ANGELCAT_OT_play, ANGELCAT_PT_panel):
    bpy.utils.register_class(cls)
sc.sync_mode = "FRAME_DROP"
sc.frame_start, sc.frame_end = SPAN["Idle"]
for a_ in bpy.context.window_manager.windows[0].screen.areas:
    if a_.type == "VIEW_3D":
        a_.spaces.active.show_region_ui = True
        for rg in a_.regions:
            if rg.type == "UI":
                try:
                    rg.active_panel_category = "AngelCat"
                except Exception:
                    pass
print("angel cat idle set ready")
