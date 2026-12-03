"""
Aetherspire Online - TOWN NPC 3: VAULT KEEPER (storage NPC), user 2026-12-03: "sculpt 1 NPC that communicates the meaning
(a storage vault), like the other NPCs; show me before it goes in the game".

Same pipeline as town_npcs.py (real R15 character, player's round head, NPC standard): this file re-uses every helper of
town_npcs.py (everything above its "build" section) and only adds the Vault Keeper + his props.

  Vault Keeper  Bastian Lockwood - indigo greatcoat with silver trim + high collar, brown leather vest-belt, SIGNATURE = the big
                                    iron key ring on his hip + a long silver key held up in his right hand + gold pince-nez
                                    spectacles; silver-grey side-swept hair.
           props: iron-bound vault chest (padlocked), stacked chests, steel strongbox safe with dial, lantern post,
                  hanging signboard with a key emblem.

Scene "TownNPC" (same as the other two). Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/town_npc_vault.py", encoding="utf-8").read())
Globals before exec:  VAULT_OFF = (x, y, z)  (default (22, 0, 0) = next to the merchant)   PREVIEW = True renders the picture.
"""
import os
from mathutils import Matrix

REPO =os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "town_npcs.py"), encoding="utf-8").read()
_cut = _src.index("# ================================================================ build")
exec(_src[:_cut], globals())          # helpers, body(), hair(), put_npc(), npc_flush() ... (no NPC is built by this)

VAULT_OFF = globals().get("VAULT_OFF") or (22.0, 0.0, 0.0)


def key_shape(g, c, scale, key, tilt=0.0):
    """a big ornate key standing at c (ring at the top, shaft, two teeth at the bottom), facing the front (-Z);
    tilt = degrees the top leans FORWARD (-Z) about c, so a held key sticks out of the fist instead of hiding inside the arm"""
    c = V(*c)
    s = scale
    R = Matrix.Rotation(-math.radians(tilt), 3, "X")

    def add(vf, k):
        v, f = vf
        g.add(([c + R @ (Vector(p) - c) for p in v], f), k)

    add(ring_band(c + V(0, 0.52 * s, 0), 0.2 * s, 0.05 * s, 12, "z"), key)           # bow (ring)
    add(gem(c + V(0, 0.52 * s, -0.01), 0.07 * s, 0.03 * s, (0, 0, -1), 6), key)        # centre stud
    add(tube([c + V(0, 0.28 * s, 0), c + V(0, -0.62 * s, 0)], 0.045 * s, 6), key)      # shaft
    add(rbox((0.2 * s, 0.1 * s, 0.07 * s), c + V(0.11 * s, -0.54 * s, 0), 0.015), key)  # teeth
    add(rbox((0.15 * s, 0.1 * s, 0.07 * s), c + V(0.09 * s, -0.38 * s, 0), 0.015), key)
    add(ring_band(c + V(0, 0.18 * s, 0), 0.07 * s, 0.025 * s, 8, "z"), key)           # collar


# ================================================================ NPC 3: vault keeper
def vault_keeper(off):
    C = {"m": mat("VKm", (0.1, 0.13, 0.34), rough=0.65),             # indigo greatcoat
         "k": mat("VKk", (0.05, 0.065, 0.18), rough=0.7),            # dark indigo (lining, collar back)
         "t": mat("VKt", (0.8, 0.82, 0.9), metal=0.85, rough=0.28),  # silver trim, buttons, key
         "b": mat("VKb", (0.9, 0.66, 0.25), metal=0.8, rough=0.3),   # brass / gold (spectacle frames, key ring ties)
         "d": mat("VKd", (0.3, 0.19, 0.12), rough=0.75),             # brown leather (belt, vest, gloves, boots)
         "i": mat("VKi", (0.2, 0.21, 0.25), metal=0.8, rough=0.4),   # iron (key ring, keys)
         "g": mat("VKg", (0.85, 0.92, 1.0), rough=0.05, glow=0.15),  # spectacle glass
         "c": mat("VKc", (0.86, 0.83, 0.76), rough=0.85)}            # cravat / cuffs
    body("Vault", off, (0.93, 0.74, 0.6), True, (0.84, 0.82, 0.76), (0.62, 0.6, 0.55), (0.1, 0.11, 0.17),
         (0.06, 0.07, 0.11), face="Calm")
    g = NG().at("UpperTorso")
    # --- greatcoat: front panels left open over a cream shirt + brown vest, silver edge line + buttons, back, sides
    for sx in (-1, 1):
        g.add(rbox((0.46, 1.24, 0.1), V(sx * 0.5, 0.16, -0.53), 0.03), "m")
        g.add(rbox((0.1, 1.24, 1.02), V(sx * 0.8, 0.16, 0), 0.03), "m")
        g.add(tube([V(sx * 0.27, 0.78, -0.6), V(sx * 0.26, -0.5, -0.6)], 0.03, 6), "t")      # silver edge line
        for y in (0.5, 0.2, -0.1, -0.4):
            g.add(gem(V(sx * 0.4, y, -0.6), 0.05, 0.03, (0, 0, -1), 6), "t")                   # buttons
        g.add(prism([V(sx * 0.27, 0.8, -0.6), V(sx * 0.66, 0.8, -0.6), V(sx * 0.36, 0.3, -0.6)], (0, 0, -1), 0.05), "k")   # lapel
    g.add(rbox((1.6, 1.24, 0.1), V(0, 0.16, 0.53), 0.03), "m")
    g.add(rbox((1.64, 0.22, 0.12), V(0, 0.84, 0.52), 0.04), "k")                                # high back collar
    # brown vest showing between the coat fronts
    g.add(rbox((0.48, 1.0, 0.07), V(0, 0.2, -0.5), 0.03), "d")
    for y in (0.5, 0.2, -0.1):
        g.add(gem(V(0, y, -0.55), 0.04, 0.03, (0, 0, -1), 6), "b")
    # cravat
    g.add(prism([V(-0.2, 0.9, -0.56), V(0.2, 0.9, -0.56), V(0.0, 0.5, -0.57)], (0, 0, -1), 0.05), "c")
    g.at("LowerTorso")
    # --- coat skirts: front panels, sides, back (to mid-calf), silver hem
    front = panel(V(-0.8, -0.58, -0.58), V(-0.12, -0.58, -0.58), V(-0.9, -2.0, -0.66), V(-0.16, -2.0, -0.68), 0.05, 4, 3)
    g.add(front, "m")
    g.add(mirror_x(front), "m")
    for sx in (-1, 1):
        g.add(tube([V(sx * 0.14, -0.6, -0.64), V(sx * 0.16, -2.0, -0.7), V(sx * 0.9, -2.0, -0.68)], 0.03, 6), "t")
    side = panel(V(0.84, -0.58, -0.5), V(0.84, -0.58, 0.5), V(0.96, -2.0, -0.58), V(0.96, -2.0, 0.58), 0.05, 4, 3)
    g.add(side, "m")
    g.add(mirror_x(side), "m")
    g.add(panel(V(0.82, -0.58, 0.58), V(-0.82, -0.58, 0.58), V(0.94, -2.1, 0.68), V(-0.94, -2.1, 0.68), 0.05, 4, 4, wave=0.03), "m")
    g.add(tube([V(0.94, -2.1, 0.72), V(-0.94, -2.1, 0.72)], 0.03, 6), "t")
    # --- belt + silver buckle + the big iron KEY RING on the left hip with hanging keys
    g.add(rbox((1.66, 0.18, 1.22), V(0, -0.56, 0), 0.04), "d")
    g.add(rbox((0.26, 0.2, 0.06), V(0, -0.56, -0.64), 0.03), "t")
    rc = V(-0.5, -1.0, -0.78)
    g.add(ring_band(rc, 0.26, 0.05, 14, "z"), "i")
    g.add(rbox((0.16, 0.3, 0.1), V(-0.5, -0.7, -0.68), 0.04), "d")                              # leather strap holding the ring
    for k, (dx, dy, h) in enumerate(((-0.22, -0.2, 0.62), (-0.04, -0.28, 0.78), (0.14, -0.22, 0.66), (0.26, -0.1, 0.5))):
        kp = rc + V(dx, dy, -0.02 - 0.02 * k)
        g.add(tube([kp + V(0, 0.02, 0), kp + V(0, -h * 0.8, 0)], 0.032, 5), "i" if k % 2 else "t")
        g.add(ring_band(kp + V(0, 0.06, 0), 0.07, 0.02, 8, "z"), "i" if k % 2 else "t")
        g.add(rbox((0.13, 0.07, 0.05), kp + V(0.07, -h * 0.8 + 0.04, 0), 0.01), "i" if k % 2 else "t")
    g.at(None)
    # --- cuffs (cream + silver) and leather gloves
    for sx in (-1, 1):
        g.add(rbox((0.88, 0.2, 1.02), V(sx * 1.05, -0.42, 0), 0.04), "m")
        g.add(rbox((0.92, 0.05, 1.06), V(sx * 1.05, -0.54, 0), 0.02), "t")
        g.add(rbox((0.82, 0.3, 0.96), V(sx * 1.05, -0.78, 0), 0.07), "d")
    # --- boots
    for sx in (-1, 1):
        g.add(rbox((0.84, 0.46, 1.0), V(sx * 0.35, -2.2, 0), 0.06), "d")
        g.add(rbox((0.88, 0.07, 1.04), V(sx * 0.35, -1.98, 0), 0.03), "t")
    # --- SIGNATURE: pince-nez spectacles on the face (gold rims, glass), chain to the coat lapel
    g.at("Head")
    gy, gz = HEAD.y + 0.02, -0.7
    for sx in (-1, 1):
        g.add(ring_band(V(sx * 0.27, gy, gz), 0.17, 0.028, 12, "z"), "b")
        g.add(disc_z(V(sx * 0.27, gy, gz), 0.16, 0.02), "g")
    g.add(tube([V(-0.1, gy + 0.05, gz), V(0, gy + 0.09, gz - 0.02), V(0.1, gy + 0.05, gz)], 0.025, 5), "b")  # bridge
    for sx in (-1, 1):                                                                                      # temple arms
        g.add(tube([V(sx * 0.44, gy + 0.02, gz), V(sx * 0.62, gy, gz + 0.15), V(sx * 0.66, gy, gz + 0.7)], 0.02, 5), "b")
    # --- SIGNATURE: a long silver key held up in the right hand (shaft through the palm)
    g.at("RightHand")
    hc = V(*REST["RightHand"])
    key_shape(g, hc + V(0, 0.12, -0.56), 1.4, "t", tilt=14)
    g.at("UpperTorso")
    # --- ledger-book strap: small brown book tucked at the chest pocket
    g.add(rbox((0.34, 0.4, 0.07), V(-0.55, 0.12, -0.6), 0.02), "d")
    g.add(rbox((0.3, 0.06, 0.08), V(-0.55, 0.12, -0.62), 0.01), "b")
    put_npc("Vault", g, C)
    hair("Vault", "SideSwept", (196, 198, 212), off)


def disc_z(c, r, h, n=14):
    """thin round plate standing in the XY plane (facing the front), e.g. spectacle glass"""
    c = Vector(c)
    return tube([c + V(0, 0, h / 2), c - V(0, 0, h / 2)], r, n)


def vault_props(off):
    P = {"m": mat("VPwood", (0.5, 0.32, 0.19), rough=0.8), "d": mat("VPwoodDark", (0.3, 0.19, 0.11), rough=0.85),
         "i": mat("VPiron", (0.2, 0.21, 0.25), metal=0.85, rough=0.4), "t": mat("VPsilver", (0.78, 0.8, 0.88), metal=0.9, rough=0.25),
         "b": mat("VPbrass", (0.9, 0.66, 0.25), metal=0.8, rough=0.3), "s": mat("VPsteel", (0.36, 0.4, 0.5), metal=0.8, rough=0.35),
         "S": mat("VPsteelDark", (0.2, 0.23, 0.3), metal=0.8, rough=0.4), "l": mat("VPlamp", (1.0, 0.82, 0.4), glow=3.0),
         "p": mat("VPpaper", (0.94, 0.9, 0.8), rough=0.8), "n": mat("VPindigo", (0.1, 0.13, 0.34), rough=0.65)}
    g = G()

    def chest(cx, cz, w, h, d, y0=0.0, rot=0.0, padlock=True):
        b = V(cx, GY + y0, cz)
        g.add(rbox((w, h * 0.62, d), b + V(0, h * 0.31, 0), 0.05), "m")                           # body
        g.add(rbox((w * 1.02, h * 0.38, d * 1.02), b + V(0, h * 0.62 + h * 0.15, 0), 0.16, 3, taper=(0.9, 0.82)), "m")  # domed lid
        for dx in (-w * 0.34, w * 0.34):                                                           # iron straps
            g.add(rbox((0.14, h * 1.02, d * 1.06), b + V(dx, h * 0.5, 0), 0.03), "i")
        g.add(rbox((w * 1.04, 0.1, d * 1.06), b + V(0, h * 0.62, 0), 0.02), "i")                   # lid seam band
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.add(gem(b + V(sx * (w / 2 - 0.1), 0.08, sz * (d / 2 + 0.01)), 0.07, 0.04, (0, 0, sz), 6), "b")   # corner studs
        if padlock:
            lc = b + V(0, h * 0.62 - 0.05, -d / 2 - 0.1)
            g.add(rbox((0.36, 0.34, 0.14), lc + V(0, -0.2, 0), 0.04), "b")                         # lock body
            g.add(ring_band(lc + V(0, 0.0, 0), 0.12, 0.03, 10, "z"), "t")                          # shackle
            g.add(gem(lc + V(0, -0.2, -0.08), 0.05, 0.03, (0, 0, -1), 6), "i")                     # keyhole
            g.add(rbox((0.22, 0.2, 0.06), b + V(0, h * 0.62, -d / 2 - 0.03), 0.02), "i")           # hasp

    # --- big vault chest (character's left, in front)
    chest(-3.4, -1.0, 2.4, 1.5, 1.5)
    # --- two stacked chests (character's right, behind)
    chest(3.2, 1.6, 2.0, 1.2, 1.3, padlock=False)
    chest(3.1, 1.6, 1.5, 1.0, 1.1, y0=1.2)
    # --- steel strongbox safe with a round door + dial (behind the keeper, left)
    sx0, sz0 = -2.6, 2.4
    g.add(rbox((2.2, 2.6, 1.7), V(sx0, GY + 1.3, sz0), 0.1), "s")
    g.add(rbox((2.3, 0.14, 1.8), V(sx0, GY + 2.64, sz0), 0.04), "S")
    g.add(rbox((2.3, 0.14, 1.8), V(sx0, GY + 0.07, sz0), 0.04), "S")
    for sx in (-1, 1):
        g.add(rbox((0.2, 0.34, 0.18), V(sx0 + sx * 1.0, GY + 1.9, sz0 - 0.9), 0.03), "S")          # hinges
        g.add(rbox((0.2, 0.34, 0.18), V(sx0 + sx * 1.0, GY + 0.7, sz0 - 0.9), 0.03), "S")
    door = V(sx0, GY + 1.3, sz0 - 0.9)
    g.add(disc_z(door, 0.82, 0.08), "S")
    g.add(ring_band(door + V(0, 0, -0.05), 0.8, 0.07, 18, "z"), "t")
    g.add(ring_band(door + V(0, 0, -0.07), 0.5, 0.05, 14, "z"), "S")
    g.add(disc_z(door + V(0, 0, -0.1), 0.26, 0.1), "b")                                          # dial
    for k in range(10):
        a = k * math.tau / 10
        g.add(gem(door + V(math.cos(a) * 0.36, math.sin(a) * 0.36, -0.12), 0.025, 0.02, (0, 0, -1), 4), "t")
    for a in (0.0, 2.094, 4.19):                                                                 # handle spokes
        g.add(tube([door + V(0, 0, -0.14), door + V(math.cos(a + 0.5) * 0.3, math.sin(a + 0.5) * 0.3, -0.18)], 0.035, 5), "t")
    # --- lantern post (character's right, front) with a warm glowing lantern
    lx, lz = 4.4, -0.7
    g.add(tube([V(lx, GY, lz), V(lx, GY + 3.2, lz)], 0.1, 6), "i")
    g.add(tube([V(lx, GY + 3.2, lz), V(lx - 0.5, GY + 3.5, lz), V(lx - 0.8, GY + 3.2, lz)], 0.07, 6), "i")
    g.add(rbox((0.46, 0.5, 0.46), V(lx - 0.8, GY + 2.85, lz), 0.05), "l")
    g.add(rbox((0.56, 0.08, 0.56), V(lx - 0.8, GY + 3.14, lz), 0.02), "i")
    g.add(rbox((0.56, 0.08, 0.56), V(lx - 0.8, GY + 2.56, lz), 0.02), "i")
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.add(tube([V(lx - 0.8 + sx * 0.23, GY + 2.58, lz + sz * 0.23), V(lx - 0.8 + sx * 0.23, GY + 3.12, lz + sz * 0.23)], 0.025, 4), "i")
    g.add(gem(V(lx - 0.8, GY + 3.28, lz), 0.2, 0.18, (0, 1, 0), 6), "i")
    g.add(rbox((0.7, 0.14, 0.7), V(lx, GY + 0.07, lz), 0.03), "S")                               # base plate
    # --- hanging signboard with a KEY emblem (character's left, back) so the meaning is clear from afar
    px, pz = -5.2, 0.4
    g.add(tube([V(px, GY, pz), V(px, GY + 4.4, pz)], 0.11, 6), "d")
    g.add(tube([V(px, GY + 4.3, pz), V(px + 1.9, GY + 4.3, pz)], 0.09, 6), "d")
    for dx in (0.3, 1.6):
        g.add(tube([V(px + dx, GY + 4.25, pz), V(px + dx, GY + 3.7, pz)], 0.02, 4), "i")
    g.add(rbox((1.9, 1.35, 0.14), V(px + 0.95, GY + 3.1, pz), 0.05), "n")
    g.add(rbox((1.98, 0.1, 0.18), V(px + 0.95, GY + 3.78, pz), 0.02), "t")
    g.add(rbox((1.98, 0.1, 0.18), V(px + 0.95, GY + 2.42, pz), 0.02), "t")
    key_shape(g, (px + 0.95, GY + 3.1, pz - 0.1), 1.0, "t")
    put("VaultProps", g, P, off)


# ================================================================ build (own scene objects, next to the other NPCs)
vault_keeper(VAULT_OFF)
vault_props(VAULT_OFF)
flush()
npc_flush("Vault", VAULT_OFF)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=5.8, depth=0.1, location=(VAULT_OFF[0], 0.2, -0.05))
_pad = bpy.context.active_object
_pad.name = "pad_Vault"
_pad.data.materials.append(mat("pad_Vault", (0.38, 0.4, 0.48), rough=0.95))
for _c in list(_pad.users_collection):
    if _c != COLL:
        _c.objects.unlink(_pad)
if _pad.name not in COLL.objects:
    COLL.objects.link(_pad)
label("Vault Keeper - Bastian Lockwood", (VAULT_OFF[0], 0, 6.9), 0.4, mat("lblV", (0.6, 0.7, 1.0), glow=1.0))
K["setup_world"]()
print("[TownNPC] vault keeper built at", VAULT_OFF)
