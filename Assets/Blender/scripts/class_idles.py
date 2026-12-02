"""Class weapon IDLE animations (user 2026-12-02: "idle เท่ๆ ของแต่ละอาวุธ").  Author -> preview in Blender -> export Lua keys.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    IDLE_ONLY = None            # or "Axe" / "SwordShield" / "Daggers" / "Staff" / "Grimoire"
    exec(open(r"<repo>/Assets/Blender/scripts/class_idles.py", encoding="utf-8").read())
Output: scene "Idle_<name>" per idle (looping), Assets/Blender/ClassIdles/idle_<name>.lua

Design briefs (idle = a loop of 3-4 s, breathing + weight shift, readable from the iso camera, each weapon its own attitude):
  Axe (Berserker)       : [greatsword since 2026-12-03] wide predator stance, two-hand grip low on the right hip, broad blade leaning up across the front, deep slow breath
  SwordShield (Warrior) : bladed guard, shield forward-left, sword point low-right, small guard "settle" every loop
  Daggers (Shadow)      : low coiled crouch, reverse-grip blades, tiny fast weight shifts, head scans
  Staff (Mage)          : upright, staff planted at the side, free hand cupped with a floating-orb feel, slow sway
  Grimoire (Summoner)   : book floats open above the left palm and bobs, right hand traces a slow circle (sigil)
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idle_common.py"), encoding="utf-8").read())

S = math.sin
C = math.cos
TAU = 2 * math.pi


def breath(ph, k=1.0):
    return S(ph * TAU) * k


# ------------------------------------------------------------------ Berserker: Greatsword (2026-12-03: replaces the greataxe)
def axe_pose(ph):  # internal key stays "Axe" (weapon type Berserker); the model is the Berserker Greatsword
    b = breath(ph)
    sw = S(ph * TAU + 1.0)
    return {
        "root": ((0.04 * sw, -0.40 + 0.05 * b, 0.06), (4 + 1.5 * b, -26 + 2 * sw, 2 * sw)),
        "waist": (-6 - 1.5 * b, -18 + 2 * sw, 0), "neck": (4, 16 - 3 * sw, 0),
        "rf": (0.65, 0.30, -30, 0), "lf": (-0.75, -0.40, 14, 0),
        # two hands low on the right hip, the broad blade leans up and forward-left across the body, cutting edge forward
        "Rhold": ((0.15 + 0.02 * b, -0.42 + 0.03 * b, -0.70), (-0.30, 1.0, -0.72 + 0.03 * b), (0, 0, 1)),
        "Lon": -0.42, "rpole": (1, -0.6, 0.3), "lpole": (-1, -0.6, 0.2),
    }


# ------------------------------------------------------------------ Warrior: Sword + Shield
def sws_pose(ph):
    b = breath(ph)
    sw = S(ph * TAU + 0.6)
    settle = max(0.0, S(ph * TAU * 1.0 + 2.2)) ** 6 * 0.5
    return {
        "root": ((0.03 * sw, -0.2 + 0.03 * b, 0.02), (1 + b, -16 + 2 * sw, 0)),
        "waist": (-3 - b, -14 + 2 * sw, 0), "neck": (2, 14 - 2 * sw, 0),
        "rf": (0.5, 0.45, -35, 0), "lf": (-0.45, -0.55, 0, 0),
        "Rhold": ((0.70, -0.16 + 0.04 * b - 0.05 * settle, -0.72), (0.12, 0.46 + 0.04 * b, -1.0), (0, -1, 0)),  # (2026-12-03) sword held out front-right, blade forward + up: clearly visible, not tucked behind the shield
        "Lhold": ((-0.95, 0.0 - 0.04 * settle, -1.0 - 0.05 * settle), (0.05, 1.0, 0.0), (1, 0, 0.12)),
        "rpole": (1, -0.7, 0.2), "lpole": (-1, -0.5, 0.1),
    }


# ------------------------------------------------------------------ Shadow: Dual Daggers
DAG_DIR = (1.0, -0.9, -0.7)  # blade direction (x scaled per hand, y down, z forward)


def dag_pose(ph):
    b = S(ph * TAU * 2)  # fast, small
    sw = S(ph * TAU + 0.3)
    scan = S(ph * TAU) * 14
    return {
        "root": ((0.1 * sw, -0.62 + 0.04 * b, 0.12), (10 + b, -22 + 3 * sw, 0)),
        "waist": (-10 - b, -12 + 3 * sw, 0), "neck": (6, 26 + scan, 0),
        "rf": (0.55, 0.65, -50, 0), "lf": (-0.55, -0.55, 25, 0),
        "Rhold": ((0.8, -0.05 + 0.03 * b, -0.25), (0.15 * DAG_DIR[0], DAG_DIR[1], DAG_DIR[2]), (1, 0, 0.2)),
        "Lhold": ((-0.8, -0.2 - 0.03 * b, -0.4), (-0.2 * DAG_DIR[0], DAG_DIR[1] - 0.05, DAG_DIR[2]), (1, 0, -0.2)),
        "rpole": (1, -0.7, 0.2), "lpole": (-1, -0.7, 0.2),
    }


# ------------------------------------------------------------------ Mage: Staff
def staff_pose(ph):
    b = breath(ph)
    sw = S(ph * TAU + 0.8)
    sway = S(ph * TAU)  # slow weight shift
    return {
        "root": ((0.05 * sway, -0.06 + 0.03 * b, 0), (1, -14 + 4 * sway, 1.5 * sway)),
        "waist": (-2, -10 + 3 * sway, -2 * sway), "neck": (-3, 14 - 6 * sway, 0),
        "rf": (0.42, 0.05, -12, 0), "lf": (-0.42, -0.1, 8, 0),
        # staff leans forward a little so the crystal floats above the open hand
        "Rhold": ((1.0, -0.15 + 0.015 * b, -0.45), (-0.12, 1.0, -0.22 + 0.02 * sw), (1, 0, 0)),
        # open left hand, palm up, a little in front of the waist (the spell hand)
        "Lfree": ((-0.55, -0.35 + 0.06 * b, -1.0), (0.1, 0.25, -1.0), (0, -1, 0)),
        "rpole": (1, -1, 0.2), "lpole": (-1, -0.6, -0.2),
    }


# ------------------------------------------------------------------ Summoner: Grimoire
def gri_pose(ph):
    b = breath(ph)
    sw = S(ph * TAU + 0.5)
    a = ph * TAU
    return {
        "root": ((0.02 * sw, -0.1 + 0.03 * b, 0), (1, 6 + 2 * sw, 0)),
        "waist": (-2, 5 + 2 * sw, 0), "neck": (5, -2 + 3 * sw, 0),
        "rf": (0.45, 0.0, -10, 0), "lf": (-0.45, -0.1, 8, 0),
        # left hand: open, palm up, in front of the waist - the book hovers above it (not gripped)
        "Lpalm": ((GRI_WRIST[0], GRI_WRIST[1] + 0.03 * b, GRI_WRIST[2]), (0.0, 0.05, -1.0), (0, 1, 0)),
        # right hand: raised beside the book, palm facing forward, draws a slow circle (the summoning sigil)
        "Rpalm": ((0.75 + 0.22 * C(a), 0.3 + 0.22 * S(a), -1.0), (0, 0.35, -1.0), (0, 0.15, -1.0)),
        "rpole": (1, -0.7, 0.4), "lpole": (-1, -0.7, 0.1),
    }


def gri_float_world(ph):
    """character-space offset from the left hand to the book: straight UP (world), a bit beyond the hand (forward + outward),
    away from the face. Book axes in character space: Y up, Z = forward (cover/sigil outward, pages toward the reader),
    X = Y x Z = left-right; tilted back READ_TILT about X like someone reading."""
    bob = 0.14 * S(ph * TAU)
    spin = math.radians(5) * S(ph * TAU + 1.2)
    Rb = Matrix(((-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))  # columns X=(-1,0,0) Y=(0,1,0) Z=(0,0,-1)
    return T(-GRI_SIDE, GRI_UP + bob, -GRI_FWD) @ Matrix.Rotation(math.radians(GRI_YAW), 4, "Y") @ Rb @ Matrix.Rotation(math.radians(READ_TILT), 4, "X") @ Matrix.Rotation(spin, 4, "Y") @ Matrix.Rotation(math.radians(GRI_ROLL), 4, GRI_ROLL_AXIS)


GRI_WRIST = (-0.75, 0.0, -1.0)  # left wrist target (character space), must stay within arm reach (checked: 0 IK warnings)
GRI_UP = 0.15  # book centre height above the hand: chest height
GRI_FWD = 1.2   # studs in front of the hand, away from the body/face
GRI_SIDE = -0.5  # negative = toward the body centre: the book is centred in front of the chest
GRI_YAW = -40   # degrees about the vertical: turns the V opening toward the face
GRI_ROLL = -15   # small roll of the V about its own axis (degrees)
GRI_ROLL_AXIS = "Z"


def gri_float(ph):
    """hand -> book (LEFT hand: palm normal = hand +X). READING pose (user 2026-12-02): the pages face the character, the
    sigil cover faces forward, the book is tilted back like someone reading it, and hovers/bobs above the open palm.
    item axes in hand space: X = -Z, Y = +X (up), Z = -Y (the pages face -Z item = toward the character)."""
    bob = 0.14 * S(ph * TAU)
    spin = math.radians(5) * S(ph * TAU + 1.2)
    R = Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))  # columns X=(0,0,-1) Y=(1,0,0) Z=(0,-1,0)
    return T(1.3 + bob, 0.0, 0.0) @ R @ Matrix.Rotation(math.radians(READ_TILT), 4, "X") @ Matrix.Rotation(spin, 4, "Y")


READ_TILT = 20  # degrees: the book is tilted up so its surface is perpendicular to the reader's line of sight


# ------------------------------------------------------------------ Ranger: Stormcaller Bow
BOW_RH = (-0.1, 0.0, -0.3)  # right wrist target (chest frame): tuned so the fingers touch the bowstring
BOW_SHAFT = (0.6, 0.0)  # upper limb direction (x sideways, z forward) of the bow
BOW_LG = (-0.3, -0.4, -1.2)  # bow grip point (left hand, chest frame)


def bow_pose(ph):
    b = breath(ph)
    sw = S(ph * TAU + 0.4)
    scan = S(ph * TAU) * 22  # the ranger looks left and right (watching for prey)
    return {
        "root": ((0.04 * sw, -0.28 + 0.03 * b, 0.04), (3 + b, -30 + 3 * sw, 0)),
        "waist": (-3, -18 + 3 * sw, 0), "neck": (2, 20 + scan, 0),
        "rf": (0.55, 0.35, -40, 0), "lf": (-0.45, -0.35, 15, 0),
        # bow in the LEFT hand, lowered and angled forward, upper limb leaning ahead (ready, not drawn)
        "Lhold": ((BOW_LG[0], BOW_LG[1] + 0.02 * b, BOW_LG[2]), (BOW_SHAFT[0], 1.0, BOW_SHAFT[1] + 0.02 * sw), (1, 0, 0)),
        # right hand relaxed near the hip (reaching distance of the quiver / string)
        "Rfree": ((BOW_RH[0], BOW_RH[1] - 0.02 * b, BOW_RH[2]), (-0.3, 0.2, -1.0), (0, 1, 0)),
        "rpole": (1, -0.7, 0.4), "lpole": (-1, -0.6, 0.2),
    }


IDLES = {
    "Axe": IdleSpec("Axe", "Berserker greatsword idle", 3.6, 36, axe_pose,
                    holdR=dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(1, 0, 0)), meshesR=("Greatsword",)),
    "SwordShield": IdleSpec("SwordShield", "Warrior sword + shield idle", 3.2, 32, sws_pose,
                            holdR=dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)),
                            holdL=dict(grip=(0, 0, 0), shaft=(1, 0, 0), forearm=(0, 0, 1)),
                            meshesR=("Sword",), meshesL=("Shield",)),
    "Daggers": IdleSpec("Daggers", "Shadow dual dagger idle", 2.4, 36, dag_pose,
                        holdR=dict(grip=(0, -0.25, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)),  # shift toward the pommel: shallower grip (-0.42 hid the fists, 0 sank the guard)
                        holdL=dict(grip=(0, -0.25, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)),
                        meshesR=("DaggerR",), meshesL=("DaggerL",)),
    "Staff": IdleSpec("Staff", "Mage staff idle", 4.0, 40, staff_pose,
                      holdR=dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)), meshesR=("Staff",)),
    "Bow": IdleSpec("Bow", "Ranger bow idle", 3.6, 36, bow_pose,
                    holdL=dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)), meshesL=("Bow",),
                    camera=((-8.5, -11.5, 4.2), (0.0, 0.0, 2.8), 34)),
    "Grimoire": IdleSpec("Grimoire", "Summoner grimoire idle", 4.0, 40, gri_pose,
                         meshesL=("GrimoireBack", "GrimoireFront"), floatLW=gri_float_world),
}

only = globals().get("IDLE_ONLY")
for _n, _spec in IDLES.items():
    if only and _n != only:
        continue
    run_idle(_spec)
