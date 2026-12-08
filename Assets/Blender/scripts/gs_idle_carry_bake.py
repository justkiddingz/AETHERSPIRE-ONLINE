"""Bakes the new greatsword idle (sword carried on the right shoulder) into the ClassIdles row format.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_idle_carry_bake.py", encoding="utf-8").read())
Writes Assets/Blender/GreatswordSkills/greatsword_idle_carry.txt (73 rows, last = first, loop 3.6 s).
"""
import os, re, io, contextlib

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_s = open(os.path.join(REPO, "Assets", "Blender", "scripts", "gs_all_onehand.py"), encoding="utf-8").read()
_s = _s[:_s.index('    exec(open(os.path.join(SCR, "gs_moves_v3.py")')]  # setup + carried idle only
NS = {"__name__": "gsidlebake"}
exec(_s, NS)
G, IDLE = NS["G"], NS["IDLE"]
ARMS = [j for j in IDLE if j.startswith(("Right", "Left")) and j.endswith(("Shoulder", "Elbow", "Wrist"))]
N = 72
keys = []
with contextlib.redirect_stdout(io.StringIO()):
    for i in range(N + 1):
        G["_idle_spec"].ref_torso = None
        pose = G["solve_idle_key"](NS["carry_pose"]((i % N) / N), G["_idle_spec"], "carry")
        for j in ARMS:  # the arms hold still on the chest: the sword breathes with the body, no wrist jitter
            pose[j] = IDLE[j].copy()
        keys.append({"t": round(i * 3.6 / N, 4), "ease": "linear", "twoHand": 0, "pose": pose})
    G["ORDER"] = ["IdleBake"]
    G["BODY"] = {}
    text = G["export_gs"]({"IdleBake": {"Strike": 0, "Strikes": None, "Keys": keys}})

ORDER = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist",
         "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def fmt(v):
    v = float(v)
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


rows = []
for line in text.splitlines():
    if "pose = {" not in line:
        continue
    vals = []
    for j in ORDER:
        if j == "Root":
            m = re.search(r"Root = CFrame\.new\(([^)]*)\) \* A\(([^)]*)\)", line)
            vals.append(",".join(fmt(x) for x in (m.group(1) + "," + m.group(2)).split(",")))
        else:
            m = re.search(r"\b" + j + r" = A\(([^)]*)\)", line)
            vals.append(",".join(fmt(x) for x in m.group(1).split(",")))
    rows.append("|".join(vals))
out = os.path.join(REPO, "Assets", "Blender", "GreatswordSkills", "greatsword_idle_carry.txt")
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(rows) + "\n")
print("rows", len(rows))
print(rows[0])
print(rows[18])
