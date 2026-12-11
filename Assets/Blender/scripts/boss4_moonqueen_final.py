"""
Aetherspire Online - Floor 4 boss MOON QUEEN IDOL, final jointed model (user 2026-12-11: "ทำเลย" after the detailed concept
boss4_moonqueen.py). Same look, rebuilt as rigid parts in a hierarchy so the clips can move every piece:
  Q4_Root > Mask (mask, crown, spiked collar) > Halo (three crescents + drops)
                                              > VeilA (back strips)  > VeilB (front strips with silver bands)
          > HandR (palm, back plates, floating forearm) > HandR_Claw (4 fingers + thumb, blade claws)
          > HandL (same)                                > HandL_Claw
          > Motes (floating frost shards)
The hands float free of the body (no arms), so they can rake, stab and slam anywhere round the idol.
Front = -Y, metres (x 2.85 = studs).
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss4_moonqueen_final.py", encoding="utf-8").read(), {})
Scene "Boss4MoonQueenFinal"; renders Boss4Rework/Boss4_final_front/side/back.png (Q4_RENDER = True)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B4MQ_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss4_moonqueen.py"), encoding="utf-8").read(), _ns)
V = Vector
SCENE_Q = "Boss4MoonQueenFinal"


def mesh_from_acc(name, acc, pivot=V((0, 0, 0))):
    bm_all = bmesh.new()
    mats = []
    for col, data in acc.acc.items():
        me = bpy.data.meshes.new("tmp")
        if isinstance(data, tuple):
            me.from_pydata([tuple(v) for v in data[0]], [], data[1])
        else:
            data.to_mesh(me)
        idx = len(mats)
        mats.append(material(col))
        for p in me.polygons:
            p.material_index = idx
        bm_all.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.translate(bm_all, vec=-pivot, verts=bm_all.verts)
    me = bpy.data.meshes.new(name)
    bm_all.to_mesh(me)
    bm_all.free()
    for m in mats:
        me.materials.append(m)
    return me


def new_ob(name, me, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, me)
    bpy.context.window.scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- joints (world, rest pose)
MASK_P = MQ_M
HALO_P = MQ_M + P(0, 1.0, -0.6)
VEIL_P = MQ_M + P(0, 0.45, 0.9)
PALM = {k: v[0] for k, v in HANDS.items()}
KNUCK = {k: v[0] + v[2].normalized() * 0.45 * v[1] for k, v in HANDS.items()}
PIVOT = {}


def mkpart(name, fn, pivot, parent):
    acc = Acc("q4" + name)
    fn(acc)
    ob = new_ob("Q4_" + name, mesh_from_acc("Q4_" + name, acc, pivot))
    ob.parent = parent
    ob.location = pivot - PIVOT.get(parent.name, V((0, 0, 0)))
    PIVOT[ob.name] = V(pivot)
    return ob


def build_queen(at=V((0, 0, 0))):
    root = new_ob("Q4_Root", None)
    PIVOT[root.name] = V((0, 0, 0))
    mask = mkpart("Mask", lambda a: (mq_mask(a), mq_crown(a), mq_collar(a)), MASK_P, root)
    mkpart("Halo", mq_crescents, HALO_P, mask)
    va = mkpart("VeilA", lambda a: mq_veil(a, only=0), VEIL_P, mask)
    mkpart("VeilB", lambda a: mq_veil(a, only=1), VEIL_P, va)
    for k, (p, sc, up, face, sp, cu) in HANDS.items():
        claw_acc = Acc("q4claw" + k)
        hand = mkpart("Hand" + k, lambda a: weapon_hand(a, p, sc, up=up, face=face, spread=sp, curl=cu, cacc=claw_acc), PALM[k], root)
        ob = new_ob("Q4_Hand" + k + "_Claw", mesh_from_acc("Q4_Hand" + k + "_Claw", claw_acc, KNUCK[k]))
        ob.parent = hand
        ob.location = KNUCK[k] - PALM[k]
        PIVOT[ob.name] = V(KNUCK[k])
    mkpart("Motes", lambda a: mq_motes(a, random.Random(83)), V((0, 0, 0)), root)
    root.location = at
    return root


def build_final():
    scn = bpy.data.scenes.get(SCENE_Q) or bpy.data.scenes.new(SCENE_Q)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    acc = Acc("q4dais")
    dais4(acc, random.Random(83))
    hero(acc, -3.9, -3.4)
    new_ob("Q4_Dais", mesh_from_acc("Q4_Dais", acc))
    root = build_queen()
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.48, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 4.0, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 1.6, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("Q4_" + name, bpy.data.lights.new("Q4_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = name == "key"
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("Q4_Cam", bpy.data.cameras.new("Q4_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam, root


def render_views(scn, cam):
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1000
    for tag, off in (("front", V((-4.5, -13.5, 2.4))), ("side", V((14.0, -2.0, 2.6))), ("back", V((6.0, 13.0, 3.5)))):
        aim(cam, V((0, -0.3, 3.9)), off, 40)
        scn.render.filepath = os.path.join(OUT4, f"Boss4_final_{tag}.png")
        bpy.ops.render.render(write_still=True)


if not globals().get("Q4_HELPERS_ONLY"):
    scn_, cam_, root_ = build_final()
    if globals().get("Q4_RENDER", True):
        render_views(scn_, cam_)
    print("moon queen final built:", sorted(o.name for o in scn_.objects if o.name.startswith("Q4_") and (o.type == "MESH" or o.type == "EMPTY")))
