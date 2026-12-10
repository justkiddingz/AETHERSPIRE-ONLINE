"""
Aetherspire - SHARED "LOCKED" PICTURES (user 2026-12-10), made once and reused by every system:
  lock_chain       : two crossed chains + a padlock in the middle (locked fashion / skin / warp / any locked slot)
  lock_chain_robux : the same crossed chains + a GOLD Robux hexagon in the middle (socket "Extra" slot, Robux-gated things)
Style = asset-art-direction (same rig as gems_set.py / socket_icons.py).
Run in Blender:
    CHAIN_PREVIEW = True      # (optional) only build both side by side, no render - the user looks in Blender
    exec(open(r"<repo>/Assets/Blender/scripts/chain_lock_icons.py", encoding="utf-8").read())
Output (no preview): Assets/Icons/Items/Lock/raw/<name>.png (512 px)
"""
import math
import os

SOCK_NORENDER = True   # reuse socket_icons.py helpers (mk, group, cyl, box, ring_prism, ...) without rendering its icons
try:
    exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\socket_icons.py", encoding="utf-8").read(), globals())
except SystemExit:
    pass

OUTL = os.path.join(REPO, "Assets", "Icons", "Items", "Lock", "raw")
os.makedirs(OUTL, exist_ok=True)

LINK = mat("chain_link", lin("7FA8F0"), metal=0.55, rough=0.3)
LINK_DK = mat("chain_link_dk", lin("4F78C8"), metal=0.55, rough=0.34)
LGOLD = mat("lock_gold", lin("FFC21A"), metal=0.6, rough=0.26, emit=lin("FF9A10"), emit_k=0.18)
LGOLD_DK = mat("lock_gold_dk", lin("F29A12"), metal=0.6, rough=0.3, emit=lin("C97A0A"), emit_k=0.12)
SLOT = mat("lock_slot", lin("1A1626"), rough=0.6)


def bevel_box(name, sx, sy, sz, m, loc, b=0.09):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=3, profile=0.5, affect="EDGES")
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return mk(name, bm, m, True)


def chain_links(length, pitch=0.40, flip=False):
    """links along local X, centred on 0. even links face the camera (lie in XZ), odd links are edge-on (lie in XY)"""
    n = max(3, int(length / pitch))
    objs = []
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        facing = (i % 2 == 0) != flip
        t = torus("link", 0.21, 0.07, LINK if facing else LINK_DK, loc=(x, 0, 0),
                  rot=((math.pi / 2) if facing else 0.0, 0, 0))
        t.scale = (1.4, 1.0, 1.0)
        objs.append(t)
    return objs


def crossed_chains(span=4.6):
    """two chains crossing corner to corner in the picture plane (XZ), the second one slightly behind"""
    out = []
    for k, ang in enumerate((42, -42)):
        ch = chain_links(span, flip=(k == 1))
        g = group(ch, loc=(0, 0.14 if k == 0 else 0.30, 0), rot=(0, ang, 0))
        out.append(g)
    return out


def padlock():
    body = bevel_box("lk_body", 1.02, 0.5, 0.84, LGOLD, (0, 0, -0.12), 0.1)
    face = bevel_box("lk_face", 0.8, 0.06, 0.62, LGOLD_DK, (0, -0.25, -0.12), 0.03)
    sh = torus("lk_shackle", 0.31, 0.085, LINK, loc=(0, 0, 0.3), rot=(math.pi / 2, 0, 0))
    sh.scale = (1.0, 1.0, 1.25)
    hole = cyl("lk_hole", 0.1, 0.1, 0.05, SLOT, 16, loc=(0, 0, 0))
    hole.rotation_euler = (math.pi / 2, 0, 0)
    hole.location = (0, -0.29, -0.02)
    slot = box("lk_slot", 0.075, 0.05, 0.3, SLOT, (0, -0.29, -0.2))
    return [body, face, sh, hole, slot]


def robux_emblem():
    """gold hexagon ring with a rotated hexagon in the middle: reads as the Robux mark, in gold"""
    ring = ring_prism("rx_ring", 6, 0.8, 0.46, 0.3, LGOLD, math.pi / 6, z0=-0.15)
    inner = ring_prism("rx_inner", 6, 0.3, 0.0001, 0.3, LGOLD, 0.0, z0=-0.15)
    back = cyl("rx_back", 0.5, 0.5, 0.04, SLOT, 6, loc=(0, 0, -0.17))
    back.rotation_euler = (0, 0, math.pi / 6)
    rim = ring_prism("rx_rim", 6, 0.86, 0.8, 0.34, LGOLD_DK, math.pi / 6, z0=-0.17)
    parts = [ring, inner, back, rim]
    g = group(parts, rot=(90, 0, 0))   # axis -> Y, face looks at the camera
    return [g]


def b_lock_chain():
    chains = crossed_chains()
    pl = group(padlock(), loc=(0, -0.08, 0.0), scale=1.3)
    return [group(chains + [pl], loc=(0, 0, 1.45), rot=(-30, 0, 0))]


def b_lock_chain_robux():
    chains = crossed_chains()
    rx = group(robux_emblem(), loc=(0, -0.1, 0.0), scale=1.28)
    return [group(chains + [rx], loc=(0, 0, 1.45), rot=(-30, 0, 0))]


CH_BUILDERS = [("lock_chain", b_lock_chain), ("lock_chain_robux", b_lock_chain_robux)]

if globals().get("CHAIN_PREVIEW"):
    clear()
    sp = globals().get("CHAIN_SPACING", 4.0)
    for i, (nm, fn) in enumerate(CH_BUILDERS):
        group(fn(), loc=((i - (len(CH_BUILDERS) - 1) / 2) * sp, 0, 0))
    cd.ortho_scale = 4.2 + sp * len(CH_BUILDERS) * 0.55
    cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.4)
    print("CHAIN PREVIEW READY")
else:
    sc.render.resolution_x = sc.render.resolution_y = 512
    cd.ortho_scale = 5.2
    cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.4)
    for nm, fn in CH_BUILDERS:
        clear()
        fn()
        sc.render.filepath = os.path.join(OUTL, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("rendered", nm)
