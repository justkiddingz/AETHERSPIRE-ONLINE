"""
Aetherspire Online - FLOOR 4 (Frostveil Peaks) two full candidate SETS (user 2026-12-09: "ลองปั้น A B ออกมาให้ดูเป็นชุดของมัน"):
  SET A  "ICE ELDERS"  - carved ice, stern old faces, drips, glowing heart.   Tall / vertical shapes.
  SET B  "DUMPLINGS"   - chunky cute bullies, all head, big mittens, cheeky faces. Round shapes, accessories (hats, pots, clouds).
Each set = 6 monsters with 6 different silhouettes (Alpine Village melee+ranged, Frozen Ruins melee+ranged, Glacier melee+ranged).
Uses the v3 helpers (one fused mass per monster, faceted, painted by region, face ray-cast onto the surface).
Output -> Assets/Blender/Floor4Rework/v4 : setA_1/2.png, setB_1/2.png, silhouettes_A/B.png, faces_A/B.png.
Run: exec(open(r"<repo>/Assets/Blender/scripts/f4_rework_concepts_v4.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v3 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v3.py"), encoding="utf-8").read()
exec(_v3[:_v3.index("# =========================================================================================================\n# A  TSURARA")].replace('SCENE = "F4V3"', 'SCENE = "F4V4"').replace('"v3")', '"v4")'))

# ---- helpers overriding v3 -------------------------------------------------------------------------
_surf0 = surf


def surf(ob, x, z, y_from=-8.0):
    try:
        return _surf0(ob, x, z, y_from)
    except RuntimeError:
        print("WARN no surface", ob.name, round(x, 2), round(z, 2))
        return Vector((x, -1.0, z)), Vector((0, -1, 0))


def smile(body, cx, cz, width, depth, mat, n=19, thick=0.034, open_glow=None):
    """continuous curved mouth line (dense overlapping capsules, not dots)"""
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        x, z = cx + t * width, cz - depth * (1 - t * t)
        loc, nr = surf(body, x, z)
        ell(loc + nr * 0.012, (width / n * 1.6, thick * 0.6, thick), mat, name="mouth")


def open_mouth(body, cx, cz, w, h, glow=GLOW, teeth=True, name="mouth"):
    loc, n = surf(body, cx, cz)
    ell(loc + n * 0.012, (w, 0.05, h), INK, name=name)
    ell(loc + n * 0.02 + Vector((0, 0, -h * 0.25)), (w * 0.7, 0.04, h * 0.5), glow, name=name + "_glow")
    if teeth:
        for s in (-1, 1):
            ell(loc + n * 0.03 + Vector((s * w * 0.35, 0, h * 0.55)), (w * 0.16, 0.035, h * 0.28), TOOTH, name="tooth")


def mitt(c, r, mat, thumb=True):
    ell(c, r, mat, name="mitt")
    if thumb:
        ell((c[0] + r[0] * 0.5, c[1] - r[1] * 0.6, c[2] + r[2] * 0.4), (r[0] * 0.35, r[1] * 0.35, r[2] * 0.35), mat, name="thumb")


HAT_R = M("hatRed", (0.92, 0.42, 0.42), 0.9)
HAT_Y = M("hatYellow", (0.96, 0.78, 0.35), 0.9)
HAT_T = M("hatTeal", (0.35, 0.75, 0.78), 0.9)
IRON = M("ironCold", (0.34, 0.40, 0.55), 0.5, 0.0, 0.0)
STEW = M("stew", (0.50, 0.92, 1.0), 0.3, 2.2)
BEARD = M("beard", (0.92, 0.97, 1.0), 0.6)


# ======================================================================================================
# SET A - ICE ELDERS
# ======================================================================================================
def a_tsurara(X):
    S = []
    for z, r in ((0.00, 0.06), (0.30, 0.12), (0.70, 0.22), (1.15, 0.36), (1.6, 0.5)):
        S.append(((X, 0.0, 0.1 + z), (r, r * 0.85, 0.3)))
    S += [((X, 0.0, 2.15), (0.78, 0.6, 0.45)), ((X, -0.02, 2.75), (0.62, 0.56, 0.58)), ((X, -0.05, 3.28), (0.14, 0.14, 0.42))]
    for s in (-1, 1):
        S.append(((X + s * 0.78, 0.0, 2.05), (0.26, 0.26, 0.26)))
        S.append(((X + s * 0.32, 0.0, 3.2), (0.1, 0.1, 0.34), 0, s * 14))
        for z, r, l in ((1.7, 0.13, 0.4), (1.2, 0.1, 0.38), (0.78, 0.065, 0.32), (0.5, 0.035, 0.22)):
            S.append(((X + s * (0.88 + 0.02 * (1.7 - z)), 0.0, z), (r, r, l)))
        for z, r, l in ((2.38, 0.12, 0.22), (1.95, 0.1, 0.34), (1.5, 0.07, 0.32), (1.2, 0.04, 0.22)):
            S.append(((X + s * 0.2, -0.52, z), (r, r, l)))
    b = ellipsoids(S, "A1")
    fuse(b, 0.04, 3, 2200, (ICE, ICE_L, ICE_D))
    paint(b, lambda c, n: 1 if c.z > 2.45 else (2 if c.z < 1.0 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.22, 2.78, 0.1, 0.085, 0.35, GLOW, 0.45)
        brow(b, X + s * 0.24, 2.98, 0.19, 0.06, 24, ICE_D)
    loc, n = surf(b, X, 2.55)
    ell(loc + n * 0.03, (0.07, 0.05, 0.1), ICE_D, name="nose")
    smile(b, X, 2.36, 0.15, -0.02, INK, thick=0.026)
    loc, n = surf(b, X, 1.85)
    ell(loc, (0.16, 0.05, 0.28), GLOW, name="heart")
    for k, z in enumerate((1.45, 1.1, 0.75)):
        loc, n = surf(b, X + (0.06 if k % 2 else -0.06), z)
        ell(loc, (0.014, 0.014, 0.15), GLOW_S, rot=(0, 18 if k % 2 else -18, 0), name="crack")
    ground(X, 1.7)


def a_gate(X):                                                       # ice torii: pi-shaped silhouette
    S = []
    for s in (-1, 1):
        for z, r in ((0.35, 0.5), (1.0, 0.42), (1.7, 0.38), (2.3, 0.4)):
            S.append(((X + s * 0.95, 0.0, z), (r, r * 0.9, 0.42)))
        S.append(((X + s * 0.95, -0.05, 0.12), (0.62, 0.62, 0.14)))                          # footing
        S.append(((X + s * 1.55, 0.0, 3.6), (0.5, 0.3, 0.1), 0, s * 18))                   # upturned ends of the top beam
    S += [((X, 0.0, 2.95), (1.85, 0.45, 0.3)), ((X, 0.0, 3.5), (2.15, 0.38, 0.17)),
          ((X, -0.05, 2.35), (0.62, 0.5, 0.62))]                                         # keystone HEAD hangs under the lintel
    for z, r, l in ((1.95, 0.14, 0.26), (1.55, 0.11, 0.3), (1.2, 0.07, 0.3), (0.95, 0.04, 0.2)):
        S.append(((X, -0.5, z), (r, r, l)))                                              # ice beard
    for s in (-1, 1):
        for z, r, l in ((2.5, 0.12, 0.3), (2.0, 0.09, 0.3), (1.55, 0.06, 0.3)):
            S.append(((X + s * 0.5, -0.3, z), (r, r, l)))                                # hanging arms between the pillars
    b = ellipsoids(S, "A2")
    fuse(b, 0.05, 3, 2400, (ICE, ICE_L, ICE_D))
    paint(b, lambda c, n: 1 if c.z > 2.7 else (2 if c.z < 0.5 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.24, 2.4, 0.11, 0.09, 0.4, GLOW, 0.3)
        brow(b, X + s * 0.25, 2.62, 0.22, 0.065, 30, ICE_D)
    open_mouth(b, X, 2.02, 0.2, 0.09, GLOW, teeth=False)
    loc, n = surf(b, X, 2.85)
    ell(loc, (0.12, 0.05, 0.12), GLOW, name="gem")                                       # forehead gem
    ground(X, 2.4)


def a_lantern(X):                                                    # stone lantern (toro): stout pot with a pointed roof
    S = [((X, 0.0, 0.22), (0.85, 0.8, 0.22)), ((X, 0.0, 0.8), (0.36, 0.36, 0.5)),
         ((X, 0.0, 1.55), (0.92, 0.8, 0.62)), ((X, 0.0, 2.3), (1.3, 1.15, 0.28)),
         ((X, 0.0, 2.65), (0.9, 0.8, 0.3)), ((X, 0.0, 3.05), (0.45, 0.42, 0.36)), ((X, 0.0, 3.5), (0.12, 0.12, 0.3))]
    for s in (-1, 1):
        S.append(((X + s * 1.0, -0.1, 1.5), (0.3, 0.3, 0.3)))
        S.append(((X + s * 1.2, -0.45, 1.1), (0.34, 0.34, 0.3)))
        S.append(((X + s * 1.1, 0.0, 2.35), (0.2, 0.2, 0.14), 0, s * 20))
    b = ellipsoids(S, "A3")
    fuse(b, 0.045, 3, 2300, (ICE, ICE_L, ICE_D))
    paint(b, lambda c, n: 1 if c.z > 2.3 else (2 if c.z < 0.75 else 0))
    for s in (-1, 1):                                                                   # the lantern windows ARE the eyes
        loc, n = surf(b, X + s * 0.38, 1.6)
        ell(loc + n * 0.01, (0.2, 0.05, 0.26), GLOW, rot=(0, s * -12, 0), name="window")
        ell(loc + n * 0.025 + Vector((s * 0.03, 0, 0)), (0.07, 0.04, 0.16), INK, name="pupil")
        brow(b, X + s * 0.4, 1.95, 0.28, 0.07, -26, ICE_D)
    open_mouth(b, X, 1.12, 0.3, 0.1, GLOW, teeth=True)
    ground(X, 1.9)


def a_elder(X):                                                      # hunched bearded elder, long low silhouette
    S = [((X, 0.45, 1.0), (1.05, 0.9, 0.95)), ((X, 0.2, 1.7), (0.7, 0.6, 0.55)),
         ((X, -0.6, 1.55), (0.58, 0.52, 0.55)),
         ((X, -0.35, 0.3), (1.1, 0.9, 0.3))]
    for z, y, r in ((1.15, -0.9, 0.55), (0.75, -1.25, 0.6), (0.4, -1.65, 0.62), (0.2, -2.1, 0.5)):
        S.append(((X, y, z), (r * 0.9 + 0.1, 0.34, 0.34 if z > 0.3 else 0.2)))             # beard cascading into a long ice sheet
    for s in (-1, 1):
        S.append(((X + s * 0.95, -0.1, 1.3), (0.36, 0.36, 0.36)))
        S.append(((X + s * 1.15, -0.65, 0.95), (0.24, 0.3, 0.46), 0, 12))
        S.append(((X + s * 1.15, -1.15, 0.5), (0.4, 0.4, 0.36)))                            # big knuckly hands on the ground
    b = ellipsoids(S, "A4")
    fuse(b, 0.05, 3, 2400, (ICE, ICE_L, BEARD, ICE_D))
    paint(b, lambda c, n: 2 if (c.y < -0.85 and abs(c.x - X) < 1.0) or (c.y < -0.55 and c.z < 1.2 and abs(c.x - X) < 0.6) else (1 if c.z > 1.9 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.2, 1.75, 0.09, 0.07, 0.25, GLOW, 0.65)                         # eyes nearly shut
        loc, n = surf(b, X + s * 0.22, 1.95)
        ell(loc + n * 0.03, (0.26, 0.09, 0.13), BEARD, rot=(0, -s * 16, 0), name="browBush")  # big bushy brows
    loc, n = surf(b, X, 1.55)
    ell(loc + n * 0.03, (0.12, 0.09, 0.12), ICE_D, name="nose")
    ground(X, 2.4)


def a_spiral(X):                                                     # twisted ice column + scarf, serene dancer
    S = []
    for i in range(14):
        t = i / 13
        ang = t * math.pi * 3.2
        r = 0.42 * (1 - 0.45 * t)
        S.append(((X + math.cos(ang) * r * 0.9, math.sin(ang) * r * 0.9, 0.25 + t * 2.6), (0.34 - 0.1 * t, 0.3 - 0.08 * t, 0.26)))
    S.append(((X, 0.0, 3.2), (0.42, 0.4, 0.42)))
    S.append(((X, 0.0, 3.62), (0.1, 0.1, 0.3)))
    for s in (-1, 1):                                                                    # two long ribbons spiralling out
        for i in range(8):
            t = i / 7
            S.append(((X + s * (0.5 + 0.6 * t), 0.15 * math.sin(t * 4), 2.6 - 1.4 * t + 0.2 * math.sin(t * 5)), (0.2 - 0.09 * t, 0.07, 0.15)))
    b = ellipsoids(S, "A5")
    fuse(b, 0.04, 3, 2200, (ICE, ICE_L, ICE_D))
    paint(b, lambda c, n: 1 if c.z > 2.9 else (2 if c.z < 0.8 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.15, 3.25, 0.1, 0.06, 0.0, None, 0.0)                           # serene smiling eyes (arcs)
        loc, n = surf(b, X + s * 0.15, 3.3)
        ell(loc + n * 0.025, (0.11, 0.03, 0.04), ICE_D, rot=(0, -s * 10, 0), name="lash")
    smile(b, X, 3.05, 0.14, 0.05, INK, thick=0.022)
    loc, n = surf(b, X, 2.5)
    ell(loc, (0.1, 0.05, 0.18), GLOW, name="heart")
    ground(X, 1.8)


def a_titan(X):                                                      # huge block body, tiny sunk head, glowing chest crevasse
    S = [((X, 0.0, 2.25), (1.55, 1.0, 1.3)), ((X, 0.0, 3.3), (1.2, 0.8, 0.45)), ((X, -0.1, 3.75), (0.46, 0.42, 0.44))]
    for s in (-1, 1):
        S.append(((X + s * 0.75, 0.0, 0.8), (0.55, 0.55, 0.8)))
        S.append(((X + s * 0.75, -0.1, 0.12), (0.7, 0.75, 0.14)))
        S.append(((X + s * 1.75, -0.1, 3.0), (0.5, 0.5, 0.5)))
        S.append(((X + s * 2.1, -0.25, 2.0), (0.4, 0.4, 0.8)))
        S.append(((X + s * 2.2, -0.45, 1.0), (0.7, 0.62, 0.5)))                         # giant fists near the ground
        S.append(((X + s * 0.8, -0.2, 3.9), (0.22, 0.22, 0.55), 0, s * 10))             # shoulder spires
    b = ellipsoids(S, "A6")
    fuse(b, 0.06, 3, 2600, (ICE, ICE_L, ICE_D))
    paint(b, lambda c, n: 1 if c.z > 3.0 else (2 if c.z < 0.5 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.17, 3.8, 0.09, 0.07, 0.3, GLOW, 0.5)
        brow(b, X + s * 0.19, 3.97, 0.17, 0.055, 24, ICE_D)
    loc, n = surf(b, X, 2.3)
    ell(loc + n * 0.0, (0.1, 0.06, 0.95), GLOW, name="crevasse")                         # glowing split down the chest
    for k in range(4):
        loc, n = surf(b, X + (0.24 if k % 2 else -0.24), 2.8 - 0.35 * k)
        ell(loc, (0.03, 0.03, 0.2), GLOW_S, rot=(0, 28 if k % 2 else -28, 0), name="branch")
    ground(X, 3.0)


# ======================================================================================================
# SET B - DUMPLINGS
# ======================================================================================================
def b_dumpling(X):
    S = [((X, 0.0, 1.05), (1.0, 0.92, 0.9)), ((X, -0.1, 1.45), (0.78, 0.7, 0.55)), ((X, 0.05, 0.55), (0.82, 0.8, 0.45))]
    for s in (-1, 1):
        S += [((X + s * 0.45, -0.05, 0.22), (0.3, 0.34, 0.22)), ((X + s * 1.0, -0.05, 0.95), (0.3, 0.26, 0.26)),
              ((X + s * 1.32, -0.28, 0.72), (0.52, 0.5, 0.48)), ((X + s * 1.58, -0.38, 0.9), (0.2, 0.2, 0.2)),
              ((X + s * 1.5, -0.62, 0.7), (0.2, 0.2, 0.2)), ((X + s * 0.55, 0.15, 1.78), (0.18, 0.18, 0.16))]
    S += [((X, 0.0, 1.98), (0.1, 0.1, 0.3)), ((X + 0.08, 0.0, 2.2), (0.06, 0.06, 0.2), 0, 25)]
    b = ellipsoids(S, "B1")
    fuse(b, 0.045, 3, 1900, (SNOW, SNOW_S, ICE))
    paint(b, lambda c, n: 2 if abs(c.x - X) > 0.85 and c.z < 1.3 and c.y < 0.2 else (1 if c.z < 0.62 or n.z < -0.3 else 0))
    for s in (-1, 1):
        eye(b, X + s * 0.38, 1.38, 0.14, 0.2)
        brow(b, X + s * 0.38, 1.7, 0.24, 0.07, -22, INK)
        loc, n = surf(b, X + s * 0.66, 1.08)
        ell(loc + n * 0.01, (0.14, 0.04, 0.09), CHEEK, name="cheek")
    open_mouth(b, X, 1.02, 0.4, 0.17, STEW)
    ground(X, 2.2)


def b_pom(X):                                                        # ball with a knit hat and a pompom; throws glowing snowballs
    S = [((X, 0.0, 0.85), (0.78, 0.72, 0.72)), ((X, 0.05, 0.3), (0.6, 0.55, 0.3))]
    for s in (-1, 1):
        S.append(((X + s * 0.32, 0.0, 0.2), (0.24, 0.3, 0.2)))
    S.append(((X - 0.85, -0.1, 0.9), (0.2, 0.2, 0.2)))
    S.append(((X - 0.95, -0.35, 0.7), (0.22, 0.22, 0.22)))
    S.append(((X + 0.85, -0.1, 1.15), (0.2, 0.2, 0.2)))                                  # throwing arm
    S.append(((X + 1.05, -0.2, 1.7), (0.18, 0.18, 0.35), 0, -20))
    b = ellipsoids(S, "B2")
    fuse(b, 0.04, 3, 1700, (SNOW, SNOW_S))
    paint(b, lambda c, n: 1 if c.z < 0.55 or n.z < -0.3 else 0)
    # knit hat (separate colour objects fused later as parts of the same character look)
    hat = ellipsoids([((X, 0.0, 1.5), (0.82, 0.76, 0.5)), ((X, 0.0, 1.95), (0.5, 0.46, 0.4)), ((X + 0.1, 0.0, 2.3), (0.22, 0.22, 0.25))], "B2hat")
    fuse(hat, 0.04, 2, 900, (HAT_R,))
    ell((X, 0.0, 1.22), (0.88, 0.82, 0.14), HAT_Y, name="hatBand")
    ell((X + 0.18, 0.0, 2.65), (0.3, 0.3, 0.3), HAT_Y, name="pompom")
    ell((X + 1.2, -0.3, 2.15), (0.42, 0.42, 0.42), SNOW, name="snowball")
    ell((X + 1.2, -0.52, 2.15), (0.2, 0.12, 0.2), STEW, name="ballGlow")
    mitt((X + 1.1, -0.2, 1.95), (0.25, 0.22, 0.22), ICE)
    for s in (-1, 1):
        eye(b, X + s * 0.28, 0.98, 0.12, 0.14)
        brow(b, X + s * 0.28, 1.2, 0.2, 0.06, -34, INK)                                  # determined squint
    open_mouth(b, X, 0.7, 0.18, 0.08, STEW, teeth=False)
    ground(X, 1.7)


def b_gnome(X):                                                      # tiny body, a giant pointed hat that curls over
    S = [((X, 0.0, 0.55), (0.55, 0.5, 0.5)), ((X, 0.05, 0.18), (0.45, 0.4, 0.18))]
    for s in (-1, 1):
        S.append(((X + s * 0.6, -0.1, 0.55), (0.18, 0.18, 0.18)))
        S.append(((X + s * 0.75, -0.3, 0.4), (0.22, 0.22, 0.22)))
    S.append(((X, -0.3, 0.2), (0.3, 0.25, 0.2)))
    b = ellipsoids(S, "B3")
    fuse(b, 0.035, 3, 1200, (SNOW, SNOW_S))
    paint(b, lambda c, n: 1 if c.z < 0.2 else 0)
    hat_pts = [((X, 0.0, 1.0), (0.72, 0.68, 0.32)), ((X, 0.0, 1.55), (0.58, 0.54, 0.4)), ((X, 0.05, 2.15), (0.44, 0.42, 0.42)),
               ((X + 0.08, 0.1, 2.75), (0.32, 0.3, 0.4)), ((X + 0.32, 0.12, 3.2), (0.22, 0.22, 0.34), 0, -25),
               ((X + 0.7, 0.12, 3.35), (0.15, 0.15, 0.3), 0, -65), ((X + 1.0, 0.12, 3.15), (0.1, 0.1, 0.22), 0, -105)]
    hat = ellipsoids(hat_pts, "B3hat")
    fuse(hat, 0.04, 2, 1400, (HAT_T,))
    ell((X, 0.0, 0.98), (0.98, 0.9, 0.12), HAT_Y, name="brim")
    ell((X + 1.1, 0.12, 3.0), (0.14, 0.14, 0.14), STEW, name="tipGlow")
    for s in (-1, 1):
        eye(b, X + s * 0.2, 0.62, 0.11, 0.16)                                           # big round peeking eyes under the brim
    loc, n = surf(b, X, 0.4)
    ell(loc + n * 0.02, (0.1, 0.07, 0.08), CHEEK, name="nose")
    beard = ellipsoids([((X, -0.4, 0.18), (0.36, 0.2, 0.3))], "B3beard")
    fuse(beard, 0.04, 2, 400, (BEARD,))
    ground(X, 1.6)


def b_pot(X):                                                        # stew-pot brute with a ladle
    S = [((X, 0.0, 0.85), (1.05, 0.98, 0.8)), ((X, 0.0, 0.25), (0.95, 0.9, 0.25))]
    for s in (-1, 1):
        S.append(((X + s * 0.55, -0.1, 0.15), (0.32, 0.38, 0.22)))
        S.append(((X + s * 1.1, -0.1, 0.9), (0.28, 0.28, 0.3)))
        S.append(((X + s * 1.2, -0.45, 0.75), (0.34, 0.34, 0.32)))
    S.append(((X + 1.25, -0.45, 1.5), (0.1, 0.1, 0.7)))
    S.append(((X + 1.3, -0.45, 2.3), (0.1, 0.1, 0.55), 0, 8))
    S.append(((X + 1.55, -0.45, 2.85), (0.38, 0.38, 0.22)))                              # ladle bowl
    b = ellipsoids(S, "B4")
    fuse(b, 0.045, 3, 1900, (IRON, ICE_D, ICE))
    paint(b, lambda c, n: 1 if c.z < 0.5 else (2 if c.x - X > 1.0 else 0))
    ell((X, 0.0, 1.6), (1.15, 1.08, 0.15), ICE_L, name="rim")
    ell((X, 0.0, 1.66), (0.95, 0.88, 0.06), STEW, name="stew")                           # glowing stew surface
    for k, (dx, dy, r) in enumerate(((-0.3, 0.0, 0.3), (0.25, 0.1, 0.36), (0.0, -0.2, 0.26))):
        ell((X + dx, dy, 1.95 + 0.3 * k), (r, r, r), SNOW, name="steam")
    ell((X + 1.55, -0.45, 2.92), (0.3, 0.3, 0.06), STEW, name="ladleGlow")
    for s in (-1, 1):
        eye(b, X + s * 0.38, 1.1, 0.13, 0.14, 0.0, GLOW, 0.25)
        brow(b, X + s * 0.4, 1.34, 0.26, 0.08, 28, ICE)                                  # heavy grumpy brows
    loc, n = surf(b, X, 0.75)
    ell(loc + n * 0.02, (0.34, 0.1, 0.1), ICE, name="lip")                               # big pouting lower lip
    open_mouth(b, X, 0.9, 0.3, 0.07, GLOW, teeth=False)
    ground(X, 2.2)


def b_cloud(X):                                                      # floating cloud heckler
    S = [((X, 0.0, 1.7), (1.0, 0.85, 0.7)), ((X - 0.75, 0.1, 1.45), (0.6, 0.55, 0.5)), ((X + 0.8, 0.1, 1.5), (0.65, 0.58, 0.5)),
         ((X - 0.35, 0.1, 2.2), (0.62, 0.55, 0.5)), ((X + 0.4, 0.05, 2.25), (0.58, 0.5, 0.45)),
         ((X, 0.2, 2.55), (0.45, 0.4, 0.38))]
    for k in range(4):                                                                   # wisp tail down to the ground
        S.append(((X + 0.15 * k, 0.3, 1.2 - 0.3 * k), (0.4 - 0.08 * k, 0.35 - 0.07 * k, 0.28 - 0.05 * k)))
    for s in (-1, 1):
        S.append(((X + s * 1.1, -0.3, 1.0), (0.2, 0.2, 0.2)))
        S.append(((X + s * 1.35, -0.5, 1.3), (0.26, 0.26, 0.26)))                        # little waving fists
    b = ellipsoids(S, "B5")
    fuse(b, 0.045, 3, 1800, (SNOW, SNOW_S, ICE))
    paint(b, lambda c, n: 1 if c.z < 1.2 or n.z < -0.35 else 0)
    for s in (-1, 1):
        eye(b, X + s * 0.4, 1.95, 0.13, 0.16, 0.0)
        brow(b, X + s * 0.4, 2.2, 0.22, 0.06, 20, INK)                                   # mocking raised brows
    open_mouth(b, X, 1.45, 0.38, 0.22, STEW)
    for k, (dx, z) in enumerate(((-1.6, 2.4), (1.7, 2.0), (-1.4, 0.8), (1.5, 0.6))):     # snowflakes
        ell((X + dx, -0.3, z), (0.1, 0.03, 0.1), GLOW_S, rot=(0, 20 * k, 45), name="flake")
    ground(X, 2.0)


def b_pudding(X):                                                    # three-tier mochi king with a crown
    S = [((X, 0.0, 0.8), (1.25, 1.15, 0.8)), ((X, 0.0, 1.95), (0.95, 0.88, 0.6)), ((X, -0.05, 2.95), (0.75, 0.7, 0.66))]
    for s in (-1, 1):
        S.append(((X + s * 0.55, -0.05, 0.1), (0.4, 0.45, 0.12)))
        S.append(((X + s * 1.1, -0.1, 1.95), (0.3, 0.3, 0.3)))
        S.append(((X + s * 1.4, -0.4, 1.45), (0.46, 0.44, 0.42)))
    b = ellipsoids(S, "B6")
    fuse(b, 0.05, 3, 2000, (SNOW, SNOW_S, ICE))
    paint(b, lambda c, n: 2 if abs(c.x - X) > 1.2 and c.z < 1.9 else (1 if c.z < 0.35 or n.z < -0.3 else 0))
    crown = ellipsoids([((X, 0.0, 3.65), (0.62, 0.58, 0.12))] + [((X + math.cos(a) * 0.5, math.sin(a) * 0.48, 3.95), (0.1, 0.1, 0.34)) for a in (0.0, 1.26, 2.51, 3.77, 5.03)], "B6crown")
    fuse(crown, 0.035, 1, 700, (HAT_Y,))
    ell((X, -0.5, 3.95), (0.1, 0.1, 0.1), STEW, name="crownGem")
    for s in (-1, 1):
        eye(b, X + s * 0.3, 3.0, 0.12, 0.17)
        brow(b, X + s * 0.3, 3.3, 0.2, 0.06, -26, INK)
        loc, n = surf(b, X + s * 0.52, 2.78)
        ell(loc + n * 0.01, (0.11, 0.04, 0.07), CHEEK, name="cheek")
    open_mouth(b, X, 2.72, 0.3, 0.13, STEW)
    loc, n = surf(b, X, 1.95)
    ell(loc + n * 0.01, (0.22, 0.05, 0.22), HAT_Y, name="buttonL")                       # royal button on the belly
    ground(X, 2.4)


# ======================================================================================================
# stage / render
# ======================================================================================================
SETS = {
    "A": [(a_tsurara, "A1 TSURARA", "icicle judge - ranged"), (a_gate, "A2 KORI GATE", "ice torii guardian - melee"),
          (a_lantern, "A3 TORO", "stone-lantern brute - melee"), (a_elder, "A4 ELDER", "avalanche elder - melee tank"),
          (a_spiral, "A5 RASEN", "spiral dancer - ranged"), (a_titan, "A6 TITAN", "crevasse titan - melee")],
    "B": [(b_dumpling, "B1 DUMPLING", "snowball bully - melee"), (b_pom, "B2 POM", "knit-hat sniper - ranged"),
          (b_gnome, "B3 GNOME", "peaked-hat pixie - ranged"), (b_pot, "B4 STEW POT", "stew-pot brute - melee"),
          (b_cloud, "B5 HECKLER", "cloud heckler - ranged"), (b_pudding, "B6 PUDDING", "mochi king - melee")],
}
XS = [-12.5, -7.5, -2.5, 2.5, 7.5, 12.5]
XS = [-13.0, -7.8, -2.6, 2.6, 7.8, 13.0]


def clear_scene():
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def lights_world():
    w = bpy.data.worlds.get("F4V4_World") or bpy.data.worlds.new("F4V4_World")
    w.use_nodes = True
    bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bgn.inputs["Color"].default_value = (*lin((0.62, 0.72, 0.9)), 1)
    bgn.inputs["Strength"].default_value = 1.1
    sc.world = w
    for nm, loc, e, col in (("key", (-5, -6, 8), 2.6, (1.0, 0.97, 0.92)), ("fill", (6, -5, 4), 1.1, (0.8, 0.88, 1.0)), ("rim", (0, 7, 6), 2.0, (0.75, 0.9, 1.0))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy, ld.color = e, col
        lo = link(bpy.data.objects.new(nm, ld))
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return bgn


def label(text, x, size=0.3, y=-2.7, z=0.0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x = text, size, "CENTER"
    ob = link(bpy.data.objects.new("lbl", cu))
    ob.location = (x, y, z)
    ob.rotation_euler = (math.radians(70), 0, 0)
    ob.data.materials.append(M("lbl", (0.1, 0.15, 0.3), 0.8))


cam = None


def shoot(file, w, h, frm, to, lens=45):
    global cam
    if cam is None or cam.name not in bpy.data.objects:
        cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
    cam.data.lens = lens
    sc.camera = cam
    cam.location = frm
    cam.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            r.engine = eng
            break
        except TypeError:
            continue
    r.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True)


for key, roster in SETS.items():
    clear_scene()
    bgn = lights_world()
    cam = None
    for (fn, nm, sub), x in zip(roster, XS):
        fn(x)
        label(nm, x, 0.32, -2.9)
        label(sub, x, 0.18, -3.4)
    shoot("set%s_1.png" % key, 2000, 1050, (-7.8, -20, 4.6), (-7.8, 0, 1.7), 42)
    shoot("set%s_2.png" % key, 2000, 1050, (7.8, -20, 4.6), (7.8, 0, 1.7), 42)
    # silhouette sheet
    meshes = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("pad")]
    saved = {o: [s.material for s in o.material_slots] for o in meshes}
    sil = M("sil", (0, 0, 0), 1.0)
    for o in meshes:
        for s in o.material_slots:
            s.material = sil
    for o in sc.objects:
        if o.name.startswith("pad") or o.type == "FONT":
            o.hide_render = True
    old = tuple(bgn.inputs["Color"].default_value)
    bgn.inputs["Color"].default_value = (1, 1, 1, 1)
    shoot("silhouettes_%s.png" % key, 3000, 800, (0, -42, 2.0), (0, 0, 1.9), 50)
    for o, ms in saved.items():
        for s, m in zip(o.material_slots, ms):
            s.material = m
    for o in sc.objects:
        o.hide_render = False
    bgn.inputs["Color"].default_value = old
print("F4V4 built ->", OUT)
