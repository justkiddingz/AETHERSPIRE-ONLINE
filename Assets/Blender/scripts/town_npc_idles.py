"""
Aetherspire Online - TOWN NPC IDLES (user 2026-12-03: "add an idle so they move in a lively way").
Same method as class_idles.py (pose = function of the loop phase -> IK on the measured R15 rig -> Lua keys), but each
NPC loop is a little SCENE with gestures, not just breathing. Both loops are 6 s and start/end on the same pose.

Design briefs (readable from the iso camera ~30 studs away, so gestures are big and slow, body does the work):
  Smith    Doran   : proud craftsman. Breathes, weight on the right leg, the hammer swings lazily at his side
                     (0-1.9 s) -> lifts the hammer and TAPS it twice into his open left palm while looking at it,
                     each tap = small head nod + body dip (2.4-3.6 s) -> lowers it, turns his head to check the forge,
                     rolls the shoulders (4.1-6 s).
  Merchant Lisette : cheerful shopkeeper. Sways and looks around at passers-by (0-1.0 s) -> raises the right hand and
                     WAVES ("come in!") with a head tilt and a little bounce (1.0-3.0 s) -> brings the ledger up in
                     front of the chest and reads it, head down, small nod as she checks a line (3.6-5.7 s) -> back.
  Vault    Bastian : meticulous vault keeper. Breathes and glances around at the vault (0-1.4 s) -> lifts the big silver key
                     in his right hand in front of his chest and inspects it, turning it a little (1.4-3.9 s) -> the left
                     hand pushes the spectacles up the nose with a small head tilt (3.8-5.3 s) -> relaxes, looks around.
Held items are part of the hand (hammer = RightHand, ledger = LeftHand), so hands are posed as free hands
(position + axes) and the item follows.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/town_npc_idles.py", encoding="utf-8").read())
Output: scene "TownNPC" animated (loops), Assets/Blender/NPCIdles/idle_npc_smith.lua / idle_npc_merchant.lua
"""
import os, math

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read())
from mathutils import Vector, Quaternion, Matrix

OUT = os.path.join(REPO, "Assets", "Blender", "NPCIdles")
L = 6.0
S, C, TAU = math.sin, math.cos, 2 * math.pi


def sm(t, a, b):
    """smoothstep 0 -> 1 between a and b"""
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)


def win(t, a, b, c, d):
    return sm(t, a, b) * (1 - sm(t, c, d))


def frame(H, R):
    """hand centre H + rotation matrix R (3x3, hand axes) -> free_hand args (wrist, finger, up)"""
    x, y = R.col[0].copy(), R.col[1].copy()
    z = x.cross(y)
    return (tuple(Vector(H) + y * 0.113), tuple(-y), tuple(z))


def blend(H0, R0, H1, R1, w):
    H = Vector(H0).lerp(Vector(H1), w)
    q = R0.to_quaternion().slerp(R1.to_quaternion(), w)
    return H, q.to_matrix()


def R3(m4):
    return m4.to_3x3()


def axes(x, y):
    x, y = Vector(x).normalized(), Vector(y).normalized()
    y = (y - x * y.dot(x)).normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()


I3 = Matrix.Identity(3)
HAMMER_D = Vector((0, -0.45, -1)).normalized() * 1.2   # hand centre -> hammer head centre (hand space, town_npcs)
HEAD_AX = Vector((0, 1, 0))                             # hammer head long axis (hand space)

# ------------------------------------------------------------------ Smith
PALM_C = Vector((-0.45, -0.42, -0.82))                   # left hand centre while it is the "anvil" for the taps
PALM_R = axes((0, 1, 0), (-0.3, 0, 0.95))              # palm (+X of the left hand) faces up, forearm back-left
TAP_YAW = 70


def tap_R(lift):
    return R3(Ry(TAP_YAW) @ Rx(24.2 + lift))


def tap_H():
    """right hand centre so the hammer's lower face rests on the palm at contact (lift 0)"""
    R = tap_R(0)
    top = PALM_C + Vector((0, 0.35, 0))
    return top - R @ HAMMER_D + (R @ HEAD_AX) * 0.4


TAP_H = tap_H()


def smith_pose(ph):
    t = ph * L
    b = S(ph * TAU * 2)                       # 2 breaths per loop
    w = win(t, 1.9, 2.4, 3.6, 4.1)            # tap section
    look = win(t, 4.2, 4.6, 5.5, 5.95)        # glance at the forge
    roll = win(t, 4.3, 4.8, 5.2, 5.8)         # shoulder roll
    # taps: contact at 2.8 and 3.2 (lift 0), hammer raised 22 deg between
    lift = 22.0
    if 2.6 <= t <= 3.4:   # contacts land exactly on keys (0.1 s grid)
        lift = 22.0 * (1 - abs(C(math.pi * (t - 2.8) / 0.4))) ** 0.7
    hit = max(0.0, 1 - min(abs(t - 2.8), abs(t - 3.2)) / 0.12) if w > 0.5 else 0.0   # impact pulse
    sway = S(ph * TAU)
    # right hand: lazy hammer swing at the side <-> tap pose
    swing = 7 * S(ph * TAU * 1.5) * (1 - w)
    H0, R0 = Vector((1.04, -0.74 + 0.01 * b, -0.02)), R3(Rx(swing))
    H1, R1 = TAP_H, tap_R(lift)
    H, R = blend(H0, R0, H1, R1, w)
    # left hand: hangs relaxed <-> palm up as the "anvil" (dips a little on each hit)
    LH, LR = blend(Vector((-1.04, -0.74 + 0.01 * b, -0.02)), I3, PALM_C + Vector((0, -0.03 * hit, 0)), PALM_R, w)
    return {
        "root": ((0.05 + 0.02 * sway, -0.08 + 0.02 * b - 0.03 * w - 0.02 * hit, 0.0),
                 (2 * b - 4 * w, -6 + 3 * sway - 8 * look, -1.5)),
        "waist": (-1.5 * b - 6 * w - 2 * hit, 4 * w - 6 * look + 3 * roll * S(t * 6), 0),
        "neck": (-2 - 11 * w - 5 * hit + 4 * roll, -30 * look + 6 * w, 4 * S(ph * TAU) * (1 - w)),
        "rf": (0.42, 0.02, -14, 0), "lf": (-0.44, -0.12, 10, 0),
        "Rfree": frame(H, R), "Lfree": frame(LH, LR),
        "rpole": (1, -0.6 + 0.4 * w, 0.4), "lpole": (-1, -0.8, 0.1),
    }


# ------------------------------------------------------------------ Merchant
READ_C = Vector((-0.37, -0.02, -0.78))
READ_R = axes((0, 0.7, 0.7), (-1, 0, 0.15))             # book face tilted up toward her face, forearm from the left


def merchant_pose(ph):
    t = ph * L
    b = S(ph * TAU * 2)
    sway = S(ph * TAU)
    wv = win(t, 0.9, 1.35, 2.6, 3.05)          # wave
    rd = win(t, 3.4, 3.9, 5.3, 5.8)            # read the ledger
    around = (1 - wv) * (1 - rd)
    bounce = max(0.0, S((t - 1.0) / 0.5 * math.pi)) if 1.0 <= t <= 1.5 else 0.0
    osc = S((t - 1.2) * TAU * 2.0) * sm(t, 1.2, 1.5) * (1 - sm(t, 2.4, 2.7))   # waving back and forth
    # right hand: relaxed <-> raised wave (palm forward, fingers up, rocks round the forward axis)
    WR = R3(Rz(-30 * osc)) @ axes((0, 0, 1), (0.0, -1, 0.08))
    H, R = blend(Vector((1.04, -0.74 + 0.01 * b, -0.02)), I3, Vector((1.4 + 0.14 * osc, 1.68 - 0.04 * abs(osc), -0.12)), WR, wv)
    # left hand: ledger at the side <-> held up in front of the chest
    nod = S((t - 4.2) * TAU * 1.2) * rd
    LH, LR = blend(Vector((-1.04, -0.74 + 0.01 * b, -0.02)), I3, READ_C + Vector((0, 0.02 * nod, 0)), READ_R, rd)
    return {
        "root": ((0.04 * sway, -0.1 + 0.015 * b + 0.045 * bounce, 0.0),
                 (1.5 * b + 2 * rd, 4 * sway * around + 6 * wv, 2 * sway * around - 3 * wv)),
        "waist": (-1 * b - 3 * rd, 8 * S(ph * TAU * 1.5) * around + 4 * wv + 6 * rd, -3 * wv),
        "neck": (2 - 20 * rd - 5 * nod + 4 * wv, 22 * S(ph * TAU * 1.5 + 0.4) * around + 8 * wv + 4 * rd, -10 * wv),
        "rf": (0.36, 0.0, -3, 0), "lf": (-0.37, -0.05, 4, 0.0),
        "Rfree": frame(H, R), "Lfree": frame(LH, LR),
        "rpole": (1, -1 + 0.5 * wv, 0.3 - 0.25 * wv), "lpole": (-1, -0.9, 0.0),
    }


# ------------------------------------------------------------------ Vault keeper (Bastian Lockwood)
GLASS_C = Vector((-0.36, 1.26, -0.86))                     # left hand centre while it pushes the spectacles up
GLASS_R = axes((0, 0, 1), (0.1, -1, 0.25))                # palm toward the face, fingers UP (y = toward the wrist = down)
KEY_H = Vector((0.82, -0.05, -0.72))                      # right hand while the key is lifted in front of the hip / chest


def vault_pose(ph):
    t = ph * L
    b = S(ph * TAU * 2)
    sway = S(ph * TAU)
    ins = win(t, 1.3, 1.9, 3.3, 3.9)           # lift + inspect the key
    adj = win(t, 3.8, 4.2, 4.9, 5.3)           # push the spectacles up
    around = (1 - ins) * (1 - adj)
    turn = S((t - 1.9) * TAU * 0.45) * ins     # slow turning of the key
    nod = max(0.0, S((t - 2.6) * TAU * 1.1)) * ins
    # right hand: relaxed at the side <-> key lifted in front of the chest (tilted back so the key stays upright)
    R1 = R3(Ry(25 * turn)) @ R3(Rx(22))
    H, R = blend(Vector((1.04, -0.74 + 0.01 * b, -0.02)), I3, KEY_H + Vector((0, 0.03 * nod, 0)), R1, ins)
    # left hand: relaxed <-> fingers at the spectacles (a tiny push each time)
    push = max(0.0, S((t - 4.4) * TAU * 1.6)) * adj
    LH, LR = blend(Vector((-1.04, -0.74 + 0.01 * b, -0.02)), I3, GLASS_C + Vector((0, 0.05 * push, 0.03 * push)), GLASS_R, adj)
    return {
        "root": ((0.03 * sway, -0.08 + 0.02 * b - 0.01 * ins, 0.0),
                 (1.5 * b + 1.5 * ins, 3 * sway * around + 4 * ins, 1.5 * sway * around)),
        "waist": (-1.2 * b - 3 * ins - 1 * adj, 4 * S(ph * TAU * 1.5) * around - 6 * ins, 0),
        "neck": (2 - 12 * ins - 5 * nod + 6 * adj, 20 * S(ph * TAU * 1.5 + 0.4) * around - 10 * ins + 6 * adj,
                 3 * S(ph * TAU) * around + 4 * ins - 5 * adj),
        "rf": (0.38, 0.0, -6, 0), "lf": (-0.4, -0.08, 5, 0.0),
        "Rfree": frame(H, R), "Lfree": frame(LH, LR),
        "rpole": (1, -0.7 + 0.2 * ins, 0.1 + 0.3 * ins), "lpole": (-1, -0.8 + 0.3 * adj, 0.1 - 0.1 * adj),
    }


# ------------------------------------------------------------------ build, export, preview
SPECS = {
    "Smith": IdleSpec("NpcSmith", "town NPC blacksmith idle", L, 60, smith_pose),
    "Merchant": IdleSpec("NpcMerchant", "town NPC merchant idle", L, 60, merchant_pose),
    "Vault": IdleSpec("NpcVault", "town NPC vault keeper idle", L, 60, vault_pose),
}
MOVES = {}
os.makedirs(OUT, exist_ok=True)
for tag, spec in SPECS.items():
    mv = build_idle(spec)
    print(f"[NPC IDLE {tag}] warnings:", warnings[:6] or "none", len(warnings))
    MOVES[tag] = (mv, spec.length)
    with open(os.path.join(OUT, f"idle_npc_{tag.lower()}.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_idle(spec, mv).replace("class_idles.py", "town_npc_idles.py"))



# ------------------------------------------------------------------ game module: ReplicatedStorage.Shared.NpcIdles
def num(v, d):
    """compact number: 12.0 -> 12, -0.0 -> 0, 0.050 -> 0.05"""
    s = f"{v:.{d}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def write_module():
    out = ["-- NpcIdles: town NPC idle loops + R15 forward kinematics (generated by Assets/Blender/scripts/town_npc_idles.py).",
           "-- Keys are evenly spaced, last = first. A key = 15 joints separated by \"|\": Root = px,py,pz,rx,ry,rz, every other",
           "-- joint = rx,ry,rz (degrees, CFrame.Angles XYZ). Same R15 rig as ClassIdles / SwordMoves.",
           "-- FK(pose) -> { [partName] = CFrame relative to the HumanoidRootPart }  (child = parent * C0 * T * C1:Inverse()).",
           "local NpcIdles = {}", "local rad = math.rad",
           "local function A(x: number, y: number, z: number): CFrame", "\treturn CFrame.Angles(rad(x), rad(y), rad(z))", "end",
           "local JOINT_ORDER = { " + ", ".join(f'"{j}"' for j in IDLE_JOINTS) + " }",
           "-- name, parent part, child part, C0 position, C1 position", "NpcIdles.Joints = {"]
    for name, p, c, a0, a1 in JOINTS:
        out.append(f'\t{{ "{name}", "{p}", "{c}", Vector3.new({a0[0]}, {a0[1]}, {a0[2]}), Vector3.new({a1[0]}, {a1[1]}, {a1[2]}) }},')
    out += ["}", "local RAW = {"]
    for tag, spec in SPECS.items():
        mv, length = MOVES[tag]
        out.append(f"\t{spec.name} = {{\n\t\tlength = {length},\n\t\tkeys = [[")
        for k in mv["Keys"]:
            parts = []
            for j in IDLE_JOINTS:
                m = k["pose"].get(j, I4)
                ang = to_angles(m)
                s = ",".join(num(v, 1) for v in ang)
                if j == "Root":
                    t = m.translation
                    s = ",".join(num(v, 3) for v in (t.x, t.y, t.z)) + "," + s
                parts.append(s)
            out.append("|".join(parts))
        out.append("]],\n\t},")
    out.append("}")
    out.append(open(os.path.join(SCR, "npc_idles_tail.lua"), encoding="utf-8").read())
    path = os.path.join(OUT, "NpcIdles.lua")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print("module", path, os.path.getsize(path), "bytes")


write_module()
if not globals().get("NPC_NO_PREVIEW"):
    exec(open(os.path.join(SCR, "town_npcs.py"), encoding="utf-8").read(), {"NPC_MOVES": MOVES, "AN": globals()})
