"""Floor 3 boss Eclipse Sphinx - new HEAD with a cool war mask (user 2026-12-11: "boss 3 ปั้นหน้าใหม่ให้เหมือนใส่หน้ากากเท่ๆ").
Three options on the same nemes headdress + eclipse crown (the rest of the body is unchanged, boss3_sphinx_final.py):
  A  SUN PHARAOH   - faceted gold war mask, black eye band with glowing slit eyes, lapis tear lines, sharp chin + braided beard
  B  FALCON VISOR  - black obsidian helm-mask, a gold beak-shaped nose guard, swept-back gold wing fins at the temples, one glowing visor slit
  C  JACKAL        - black jackal mask with a long snout, tall gold-edged ears, glowing eyes, gold muzzle bands
Front = -Y, metres. Run: exec(open(path, encoding="utf-8").read(), g); g["preview"]()
The chosen option becomes part_head() in boss3_sphinx_final.py (same pivot NECK), then re-export + new clips are not needed (rigid part).
"""
import os
os.environ.setdefault("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
_g = globals()
_g["SF_HELPERS_ONLY"] = True
exec(open(os.path.join(os.environ["AETHERSPIRE_REPO"], "Assets", "Blender", "scripts", "boss3_sphinx_final.py"), encoding="utf-8").read(), _g)

GOLD, LAPIS, BLACK, GLOW_G = "n_gold", "s_lapis", "x_black", "x_crack"


def mirror(pts):
    return [P(-p[0], p[1], p[2]) for p in pts]


def both(acc, col, pts_rel, H, th):
    """a plate and its mirror (points relative to the head centre, given for the +X side)."""
    plate(acc, col, [H + p for p in pts_rel], th)
    plate(acc, col, [H + p for p in mirror(pts_rel)], th)


def base_head(acc, H):
    rock(acc, "x_blackL", H, 0.36, (0.95, 0.9, 1.1), sub=2, jit=0.02, seed=8)
    nemes(acc, H, 1.08)
    crown_B2(acc, H)
    ring(acc, LAPIS, H + P(0, 0.52, 0.6), 1.02, 0.08, 32, 0.0)


def mask_A(acc, H):
    # faceted gold face: brow, two cheek planes angled back, nose ridge, chin point
    both(acc, GOLD, [P(0, -0.47, 0.32), P(0.36, -0.36, 0.3), P(0.38, -0.33, 0.05), P(0, -0.46, 0.08)], H, 0.05)       # brow/forehead
    both(acc, GOLD, [P(0, -0.5, 0.0), P(0.38, -0.33, 0.0), P(0.3, -0.3, -0.35), P(0, -0.45, -0.48)], H, 0.05)          # cheeks to chin
    plate(acc, GOLD, [H + P(-0.06, -0.52, 0.08), H + P(0.06, -0.52, 0.08), H + P(0.05, -0.6, -0.12), H + P(-0.05, -0.6, -0.12)], 0.05)  # nose
    # black eye band + glowing slit eyes (angled, fierce)
    both(acc, BLACK, [P(0.02, -0.5, 0.12), P(0.4, -0.37, 0.16), P(0.4, -0.37, 0.04), P(0.02, -0.51, 0.02)], H, 0.03)
    both(acc, GLOW_G, [P(0.08, -0.53, 0.085), P(0.3, -0.45, 0.12), P(0.3, -0.45, 0.09), P(0.09, -0.535, 0.06)], H, 0.02)
    # lapis tear lines (eye of the sun)
    for sx in (-1, 1):
        limb(acc, LAPIS, [H + P(sx * 0.2, -0.5, 0.04), H + P(sx * 0.22, -0.47, -0.12), H + P(sx * 0.3, -0.42, -0.2)], [0.022, 0.02, 0.015], 4)
        spike(acc, GOLD, H + P(sx * 0.36, -0.36, 0.26), H + P(sx * 0.62, -0.28, 0.5), 0.05, 4)                       # brow horns
    # braided beard
    limb(acc, LAPIS, [H + P(0, -0.46, -0.45), H + P(0, -0.48, -0.75), H + P(0, -0.44, -0.95)], [0.07, 0.06, 0.035], 5)
    for k in range(3):
        ring(acc, GOLD, H + P(0, -0.47, -0.55 - k * 0.13), 0.075 - k * 0.01, 0.02, 8, math.pi / 2)


def mask_B(acc, H):
    # obsidian helm-mask
    both(acc, BLACK, [P(0, -0.46, 0.4), P(0.4, -0.3, 0.35), P(0.42, -0.3, -0.2), P(0, -0.47, -0.3)], H, 0.06)
    # gold beak nose guard projecting forward and down
    plate(acc, GOLD, [H + P(0, -0.5, 0.3), H + P(0.09, -0.52, 0.05), H + P(0, -0.82, -0.18), H + P(-0.09, -0.52, 0.05)], 0.06)
    plate(acc, GOLD, [H + P(0, -0.52, 0.05), H + P(0.07, -0.55, -0.1), H + P(0, -0.72, -0.24), H + P(-0.07, -0.55, -0.1)], 0.05)
    # one wide glowing visor slit
    both(acc, GLOW_G, [P(0.06, -0.52, 0.12), P(0.38, -0.36, 0.16), P(0.38, -0.36, 0.11), P(0.06, -0.525, 0.07)], H, 0.02)
    # swept-back gold wing fins at the temples (3 feathers each side)
    for sx in (-1, 1):
        for k in range(3):
            leaf(acc, GOLD if k != 1 else LAPIS, H + P(sx * 0.38, -0.25 + k * 0.05, 0.2 - k * 0.12),
                 V((sx * 0.55, 0.8, 0.35 - k * 0.2)).normalized(), 0.85 - k * 0.15, 0.16, up=V((0, 0, 1)))
        limb(acc, GOLD, [H + P(sx * 0.42, -0.3, 0.38), H + P(sx * 0.42, -0.3, -0.22)], [0.03, 0.03], 4)            # mask edge trim
    # jaw guard
    plate(acc, GOLD, [H + P(-0.25, -0.42, -0.3), H + P(0.25, -0.42, -0.3), H + P(0.12, -0.46, -0.5), H + P(-0.12, -0.46, -0.5)], 0.05)


def mask_C(acc, H):
    # black jackal mask: long snout, tall ears, glowing eyes, gold muzzle bands
    both(acc, BLACK, [P(0, -0.44, 0.38), P(0.36, -0.3, 0.3), P(0.36, -0.32, -0.1), P(0, -0.46, -0.05)], H, 0.06)
    snout = [H + P(0, -0.48, -0.05), H + P(0, -0.75, -0.18), H + P(0, -1.02, -0.26)]
    limb(acc, BLACK, snout, [0.17, 0.13, 0.07], 6)
    for k, t in enumerate((0.3, 0.6)):
        ring(acc, GOLD, snout[0].lerp(snout[2], t) + P(0, 0, 0.0), 0.15 - k * 0.04, 0.025, 10, math.pi / 2 - 0.35)
    rock(acc, BLACK, H + P(0, -1.04, -0.27), 0.06, seed=3)                                                          # nose tip
    for sx in (-1, 1):
        # tall ears with gold edge + lapis inner
        e0, e1, e2 = H + P(sx * 0.18, -0.2, 0.36), H + P(sx * 0.42, -0.15, 0.36), H + P(sx * 0.36, -0.1, 1.05)
        plate(acc, BLACK, [e0, e1, e2], 0.07)
        plate(acc, LAPIS, [e0.lerp(e1, 0.2) + P(0, -0.04, 0.06), e0.lerp(e1, 0.8) + P(0, -0.04, 0.06), e2.lerp(e0.lerp(e1, 0.5), 0.15) + P(0, -0.04, 0)], 0.03)
        limb(acc, GOLD, [e1, e2], [0.025, 0.015], 4)
        limb(acc, GOLD, [e0, e2], [0.025, 0.015], 4)
        # glowing slanted eyes
        plate(acc, GLOW_G, [H + P(sx * 0.08, -0.5, 0.14), H + P(sx * 0.27, -0.42, 0.2), H + P(sx * 0.25, -0.43, 0.13)], 0.03)
    # gold collar band under the jaw
    plate(acc, GOLD, [H + P(-0.3, -0.42, -0.12), H + P(0.3, -0.42, -0.12), H + P(0.2, -0.45, -0.3), H + P(-0.2, -0.45, -0.3)], 0.05)


MASKS = {"A": mask_A, "B": mask_B, "C": mask_C}


def head_with(mask):
    def fn(acc):
        H = H_C
        base_head(acc, H)
        MASKS[mask](acc, H)
        rock(acc, SKIN, NECK + P(0, 0.05, 0.05), 0.24, (1, 1, 1.3), seed=9)
    return fn


def preview():
    scn = bpy.data.scenes.get("Boss3Masks") or bpy.data.scenes.new("Boss3Masks")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, k in enumerate("ABC"):
        acc = Acc("x3mask" + k)
        head_with(k)(acc)
        ob = new_ob("X3M_Head" + k, mesh_from_acc("X3M_Head" + k, acc, NECK))
        ob.location = ((i - 1) * 3.6, 0, 0)
    w = bpy.data.worlds.get("B3C_World")
    if w:
        scn.world = w
    for name, energy, colour, rot in (("key", 4.0, (1.0, 0.94, 0.84), (52, 0, -38)), ("rim", 3.0, (1.0, 0.8, 0.55), (68, 0, 145)),
                                      ("fill", 1.8, (0.75, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("X3M_" + name, bpy.data.lights.new("X3M_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    print("masks built")
