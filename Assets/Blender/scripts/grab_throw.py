"""Grab & Throw (Ember Greatsword single-target control, name not decided yet).

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/grab_throw.py").read())

User 2026-12-01: grab the target and slam it into the ground, then it is stunned.
  1) lunge in and seize the target with the LEFT hand (greatsword held low in the right hand)
  2) lift it up over the head, leaning back
  3) SLAM it face-down into the ground in front -> stun (small splash around the impact)
The preview also animates the VICTIM ("Thrown" reaction): carried by the hand, slammed flat, lies stunned,
then gets back up. Bosses / big monsters can't be thrown (game rule): they only get the stun + damage.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

STRIKE = 0.58  # target hits the ground: damage + stun
END = 1.15
STUN = 1.2
TARGET_START = T(-0.3, GROUND_Y + 2.5, -3.6)  # standing in front, a little to the left (grabbing hand side)
LAND = T(-0.2, GROUND_Y + 1.0, -5.8) @ Rz(90)  # lying across the front after the slam
# greatsword hanging in the right hand at the hip, tip forward-down (right arm in FK)
SWORD_LOW = {"grip": (0.95, -0.9, 0.2), "tip": (0.25, -0.35, -0.9), "edge": (1.0, 0.0, 0.0), "twoHand": 0,
             "right": {"RightShoulder": A(-5, 0, 12), "RightElbow": A(25, 0, 0), "RightWrist": A(-30, 0, 0)}}
HAND_TO_TARGET = T(0, -0.9, -0.6)  # target centre relative to the grabbing hand (held by the collar)

KEYS = [
    {"t": 0.0, "fk": STANCE_KEY},
    # 1) lunge and reach: left shoulder forward, left hand seizes the target
    {"t": 0.12, "ease": "out", "root": ((0, -0.4, -0.3), (-15, 25, 0)), "waist": (-10, 20, 0),
     "rf": (0.45, 0.4, -20, 0), "lf": (-0.45, -0.7, 10, 0),
     "left": {"LeftShoulder": A(90, 0, 20), "LeftElbow": A(5, 0, 0)}, **SWORD_LOW},
    {"t": 0.18, "ease": "linear", "root": ((0, -0.42, -0.3), (-14, 25, 0)), "waist": (-10, 20, 0),
     "rf": (0.45, 0.4, -20, 0), "lf": (-0.45, -0.7, 10, 0),
     "left": {"LeftShoulder": A(88, 0, 20), "LeftElbow": A(15, 0, 0)}, **SWORD_LOW},
    # 2) lift it over the head, lean back
    {"t": 0.42, "ease": "inout", "root": ((0, -0.2, 0.1), (10, 0, 0)), "waist": (12, 0, 0),
     "rf": (0.45, 0.2, -10, 0), "lf": (-0.45, -0.3, 10, 0),
     "left": {"LeftShoulder": A(170, 0, 10), "LeftElbow": A(15, 0, 0)}, **SWORD_LOW},
    # 3) SLAM it down in front, whole body follows
    {"t": STRIKE, "ease": "in", "root": ((0, -0.7, -0.2), (-18, 5, 0)), "waist": (-14, 5, 0),
     "rf": (0.5, 0.5, -20, 0), "lf": (-0.5, -0.8, 10, 0),
     "left": {"LeftShoulder": A(45, 0, 15), "LeftElbow": A(10, 0, 0)}, **SWORD_LOW},
    {"t": 0.80, "ease": "linear", "root": ((0, -0.68, -0.2), (-17, 5, 0)), "waist": (-13, 5, 0),
     "rf": (0.5, 0.5, -20, 0), "lf": (-0.5, -0.8, 10, 0),
     "left": {"LeftShoulder": A(45, 0, 15), "LeftElbow": A(10, 0, 0)}, **SWORD_LOW},
    {"t": END, "ease": "inout", "fk": STANCE_KEY},
]
TRAVEL = [(0.0, 0.0), (0.12, 1.5), (END, 1.5)]


def held(W, body):
    return body @ W["LeftHand"] @ HAND_TO_TARGET


def victim(t, W, body):
    # needs the hand pose at arbitrary times -> recompute through the module-level MOVE
    def hand_at(tt):
        return held(world_at(MOVE, min(tt, END)), body_at(SPEC, min(tt, END)))

    if t < 0.12:
        return TARGET_START
    if t < 0.18:  # grabbed: blend from standing into the hand
        return lerp_cf(TARGET_START, hand_at(0.18), (t - 0.12) / 0.06)
    if t < 0.42:  # carried up, tipping backwards over the head
        return hand_at(t) @ Rx(-100 * (t - 0.18) / 0.24)
    if t < STRIKE:  # slammed down to the ground in front
        top = hand_at(0.42) @ Rx(-100)
        a = (t - 0.42) / (STRIKE - 0.42)
        return lerp_cf(top, LAND, a * a)
    a = t - STRIKE
    if a < 0.15:  # small bounce
        return T(0, 0.35 * math.sin(math.pi * a / 0.15), 0) @ LAND
    if a < STUN:  # lies stunned, twitching
        return LAND @ Rz(4 * math.sin(a * 20))
    if a < STUN + 0.4:  # gets back up
        up = T(-0.2, GROUND_Y + 2.5, -5.8)
        return lerp_cf(LAND, up, (a - STUN) / 0.4)
    return T(-0.2, GROUND_Y + 2.5, -5.8)


def stun_stars(coll):
    star = make_box("GRA_StunStars", (0.9, 0.25, 0.9), make_mat("SU_Star", (1, 0.9, 0.1)), coll)

    def fn(t):
        if STRIKE + 0.15 <= t <= STRIKE + STUN:
            return T(-0.2, GROUND_Y + 2.4, -5.8) @ Ry(t * 400)
        return T(0, -20, 0)
    return [(star, fn)]


SPEC = MoveSpec("GrabThrow", "GrabThrow", KEYS, END, strikes=(STRIKE,), title="grab_throw.py: grab, lift, slam",
                travel=TRAVEL, victim=victim, preview_end=STRIKE + STUN + 0.7, props=stun_stars,
                extra_lua=(f"Throw = {{ Stun = {STUN}, Land = 4.8 }}, -- victim slammed ~5 studs in front",),
                markers=(("GRAB", 0.12), ("LIFTED", 0.42)),
                camera=((10.0, 1.0, 6.0), (0.0, -3.0, 2.5), 28))
MOVE = build_move(SPEC)
run_move(SPEC)
