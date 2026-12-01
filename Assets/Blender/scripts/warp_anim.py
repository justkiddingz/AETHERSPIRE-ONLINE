"""Warp (waystone teleport) animations: WarpOut (2.0 s channel) + WarpIn (0.9 s arrival).  User 2026-12-01.

Design brief (anim-vfx-standard):
  Verb     : dissolve into light and shoot to the sky (out) / fall as light and re-form (in)
  Shape    : ground rune circle + a white light SPIRE that the body turns into
  Colour   : aether teal + white light + gold runes (matches the warp pedestals)
  Timeline : OUT  0-0.3 hands meet at the chest (ring opens) -> 0.3-1.2 hands rise before the face (light gathers)
                  -> 1.2-1.75 arms spread up into a V, on the toes, looking up -> hold -> 2.0 becomes light, launches
             IN   lands as light -> body re-forms crouched, one hand on the ground -> stands up by 0.9 s
No weapon in the hands (the server sheathes it). Free-body keys: hands placed by IK ("rh"/"lh" points), feet by IK.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/warp_anim.py", encoding="utf-8").read())
Outputs: scene "WarpAnim" (WarpOut then WarpIn), Assets/Blender/WarpFX/warp_moves.lua (for SwordMoves).
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "spear_anim_common.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "WarpFX")
REST = {j: I4.copy() for j in ("Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder",
                               "LeftElbow", "LeftWrist", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee",
                               "LeftAnkle")}


def solve_free(k, label):
    if "fk" in k:
        return dict(k["fk"])
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    tr["Neck"] = A(*k.get("neck", (0, 0, 0)))
    W = fk(tr)
    for side, sx, key in (("Right", 1, "rf"), ("Left", -1, "lf")):
        fx, fz, yaw, lift = k[key]
        foot = T(fx, GROUND_Y + FOOT_HALF + lift, fz) @ Ry(yaw) @ Rx(k.get("toe", 0))
        target = (foot @ T(0, 0.092, 0)).translation
        pole = Ry(yaw).to_3x3() @ Vector((0, 0, -1))
        S, K, ok, d = solve_chain(W["LowerTorso"], (sx * 0.35, -0.18, 0), (0, 0.379, 0), (0, -0.361, 0),
                                  (0, 0.341, 0), (0, -0.492, 0), target, pole, -1)
        if not ok:
            warnings.append(f"{label}: {side} foot out of reach ({d:.2f})")
        tr[side + "Hip"], tr[side + "Knee"] = S, K
        W = fk(tr)
        tr[side + "Ankle"] = rot_only((W[side + "LowerLeg"] @ T(0, -0.492, 0)).inverted() @ foot @ T(0, 0.092, 0))
    for side, sx, key, pole_key, dpole in (("Right", 1, "rh", "rpole", (1, -0.3, 0.3)), ("Left", -1, "lh", "lpole", (-1, -0.3, 0.3))):
        target = Vector(k[key])
        S, E, ok, d = solve_chain(W["UpperTorso"], (sx * 0.7, 0.507, 0), (-sx * 0.35, 0.355, 0), (0, -0.301, 0),
                                  (0, 0.233, 0), (0, -0.451 - 0.113, 0), target, k.get(pole_key, dpole), 1)
        if not ok:
            warnings.append(f"{label}: {side} hand out of reach ({d:.2f})")
        tr[side + "Shoulder"], tr[side + "Elbow"] = S, E
        tr[side + "Wrist"] = A(*k.get(side[0].lower() + "wrist", (0, 0, 0)))
        W = fk(tr)
    return tr


def build_free(spec):
    keys = []
    for i, k in enumerate(spec.keys):
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": 0, "pose": solve_free(k, f"{spec.name}[{i}]")})
    return {"Strike": spec.strikes[0] if spec.strikes else 0, "Keys": keys}


RF0, LF0 = (0.35, 0.0, 0, 0), (-0.35, 0.0, 0, 0)
ST = {"t": 0.0, "fk": REST}

WARP_OUT = MoveSpec(
    name="WarpOut", scene="WarpAnim", end=2.15, strikes=(2.0,), title="warp_anim.py - WarpOut: channel, rise, become light",
    keys=[
        ST,
        # hands meet before the chest, head bows, slight sink
        {"t": 0.3, "ease": "out", "root": ((0, -0.12, 0), (0, 0, 0)), "waist": (-4, 0, 0), "neck": (-14, 0, 0),
         "rf": RF0, "lf": LF0, "rh": (0.1, 0.2, -0.72), "lh": (-0.1, 0.2, -0.72), "rwrist": (0, 0, 0), "lwrist": (0, 0, 0)},
        # hands rise before the face, cupping the gathering light, head comes up
        {"t": 1.2, "ease": "inout", "root": ((0, -0.04, 0), (0, 0, 0)), "waist": (5, 0, 0), "neck": (10, 0, 0),
         "rf": RF0, "lf": LF0, "rh": (0.32, 1.15, -0.72), "lh": (-0.32, 1.15, -0.72)},
        # arms spread up into a V, rising onto the toes, looking at the sky
        {"t": 1.75, "ease": "out", "root": ((0, 0.1, 0), (0, 0, 0)), "waist": (10, 0, 0), "neck": (28, 0, 0),
         "rf": (0.33, 0.0, 0, 0.1), "lf": (-0.33, 0.0, 0, 0.1), "toe": 20,
         "rh": (1.55, 1.7, -0.05), "lh": (-1.55, 1.7, -0.05), "rpole": (1, 0, 0.5), "lpole": (-1, 0, 0.5)},
        {"t": 2.15, "ease": "linear", "root": ((0, 0.13, 0), (0, 0, 0)), "waist": (12, 0, 0), "neck": (30, 0, 0),
         "rf": (0.33, 0.0, 0, 0.13), "lf": (-0.33, 0.0, 0, 0.13), "toe": 24,
         "rh": (1.6, 1.78, -0.03), "lh": (-1.6, 1.78, -0.03), "rpole": (1, 0, 0.5), "lpole": (-1, 0, 0.5)},
    ])

WARP_IN = MoveSpec(
    name="WarpIn", scene="WarpAnim", end=0.9, strikes=(0.0,), title="warp_anim.py - WarpIn: re-form crouched, stand up",
    keys=[
        # landed from the light: deep crouch, right hand on the ground, head down
        {"t": 0.0, "root": ((0, -1.2, 0.05), (-28, 0, 0)), "waist": (-10, 8, 0), "neck": (-10, 0, 0),
         "rf": (0.42, -0.35, -10, 0), "lf": (-0.4, 0.35, 10, 0),
         "rh": (0.6, -1.85, -0.9), "lh": (-0.35, -1.0, -0.6), "rpole": (1, 0, 0.3)},
        {"t": 0.3, "ease": "out", "root": ((0, -1.05, 0.04), (-22, 0, 0)), "waist": (-8, 6, 0), "neck": (0, 0, 0),
         "rf": (0.42, -0.35, -10, 0), "lf": (-0.4, 0.35, 10, 0),
         "rh": (0.6, -1.7, -0.85), "lh": (-0.4, -0.95, -0.55), "rpole": (1, 0, 0.3)},
        # rise and settle
        {"t": 0.65, "ease": "inout", "root": ((0, -0.12, 0), (-3, 0, 0)), "waist": (-2, 0, 0), "neck": (4, 0, 0),
         "rf": RF0, "lf": LF0, "rh": (0.55, -0.85, -0.15), "lh": (-0.55, -0.85, -0.15)},
        {"t": 0.9, "ease": "inout", "fk": REST},
    ])

warnings.clear()
seq, t0, moves = [], 0.0, {}
for spec in (WARP_OUT, WARP_IN):
    mv = build_free(spec)
    moves[spec.name] = mv
    seq.append((spec, mv, t0))
    t0 += spec.end + 0.4
print("[WARP] warnings:", warnings or "none")

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "warp_moves.lua"), "w", encoding="utf-8") as fh:
    for spec in (WARP_OUT, WARP_IN):
        fh.write(export_spear_move(spec, moves[spec.name]).replace("pose = SPEAR_STANCE_LEGS", "pose = REST_POSE"))

build_spear_preview("WarpAnim", seq, camera=((7.5, -1.0, 3.2), (0.0, 0.0, 2.6), 32), target_dist=40)
for ob in list(bpy.context.scene.objects):  # no spear / dummy / tip trails in the warp preview
    if ob.name.startswith(("SPC_Spear", "SPC_TipTrail", "SPC_TargetDummy")):
        bpy.data.objects.remove(ob, do_unlink=True)
