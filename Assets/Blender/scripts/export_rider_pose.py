"""
Riding pose for the REAL game character (R15 Motor6D Transforms) - same pose as horse_mount.py but with the arms solved from the
character's REAL shoulder positions (no 0.42 pull-in: a Motor6D can only rotate, never move a shoulder).
Output Assets/Blender/Horse/horse_rider_pose.json:
  joints : Motor6D name -> [qx, qy, qz, qw] rotation in ROBLOX axes (rotation about the joint, parent-relative; C0/C1 have no rotation in R15)
  hrp    : HumanoidRootPart position relative to the horse's Root bone, ROBLOX axes (studs): where the seated character's root sits
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/export_rider_pose.py", encoding="utf-8").read())
"""
import os, math, json
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "game_mannequin.py"), encoding="utf-8").read())

SIZE_ = 2.85
S_M = Vector((0.0, 0.10, 1.49))
S_ST = S_M * SIZE_
MROOT = Vector((0, 0, -2.0 + 0.15))
Pc = lambda part: rbx_to_bl(RIG[part][1]) + Vector((0, 0, ROOT_Z))
HZ = lambda part: RIG[part][0][1] / 2
RX = lambda d: Matrix.Rotation(math.radians(d), 3, "X")
RY = lambda d: Matrix.Rotation(math.radians(d), 3, "Y")
C3 = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
LEG_ABD, THIGH, SHIN = 32, -48, -8


def limb(parts, J0, Jn, rots):
    out = {}
    for (part, jb), R in zip(parts, rots):
        out[part] = (Jn + R @ (Pc(part) - J0), R)
        Jn, J0 = Jn + R @ (jb - J0), jb
    return out, Jn


def q_rbx(R):
    q = (C3 @ R @ C3.transposed()).to_quaternion()
    if q.w < 0:
        q = -q
    return [round(q.x, 5), round(q.y, 5), round(q.z, 5), round(q.w, 5)]


joints = {}
for side in ("Left", "Right"):
    # legs
    abd = LEG_ABD if Pc(side + "UpperLeg").x < 0 else -LEG_ABD
    Rt, Rs = RY(abd) @ RX(THIGH), RY(abd * 0.6) @ RX(SHIN)
    joints[side + "Hip"] = q_rbx(Rt)
    joints[side + "Knee"] = q_rbx(Rt.inverted() @ Rs)
    joints[side + "Ankle"] = q_rbx(Rs.inverted() @ Rs)
    # arms: reach the pommel bar from the real shoulder
    sx_ = 1 if Pc(side + "UpperArm").x > 0 else -1
    tgt = (Vector((sx_ * 0.30, -0.22, 1.64)) - S_M) * SIZE_ - MROOT
    sh = Pc(side + "UpperArm") + Vector((0, 0, HZ(side + "UpperArm")))
    el = (Pc(side + "UpperArm") - Vector((0, 0, HZ(side + "UpperArm"))) + Pc(side + "LowerArm") + Vector((0, 0, HZ(side + "LowerArm")))) * 0.5
    wr = Pc(side + "LowerArm") - Vector((0, 0, HZ(side + "LowerArm")))
    best = None
    for a1 in range(-70, 31, 5):
        for a2 in range(-130, -9, 5):
            for ain in range(0, 61, 5):
                R1, R2 = RY(sx_ * ain * 0.5) @ RX(a1), RY(sx_ * ain) @ RX(a2)
                o, Jn = limb([(side + "UpperArm", el), (side + "LowerArm", wr)], sh, sh, [R1, R2])
                hc = Jn + R2 @ (Pc(side + "Hand") - wr)
                err = (hc - tgt).length + 0.004 * abs(a1 + 25)
                if best is None or err < best[0]:
                    best = (err, R1, R2)
    print("[rider pose] hand error", side, round(best[0], 3))
    joints[side + "Shoulder"] = q_rbx(best[1])
    joints[side + "Elbow"] = q_rbx(best[1].inverted() @ best[2])
    joints[side + "Wrist"] = q_rbx(Matrix.Identity(3))
hrp_bl = S_ST + MROOT + Vector((0, 0, ROOT_Z))
hrp_rbx = C3 @ hrp_bl
out = {"joints": joints, "hrp": [round(hrp_rbx.x, 4), round(hrp_rbx.y, 4), round(hrp_rbx.z, 4)]}
os.makedirs(os.path.join(REPO, "Assets", "Blender", "Horse"), exist_ok=True)
json.dump(out, open(os.path.join(REPO, "Assets", "Blender", "Horse", "horse_rider_pose.json"), "w"), indent=1)
print("[rider pose]", out)
