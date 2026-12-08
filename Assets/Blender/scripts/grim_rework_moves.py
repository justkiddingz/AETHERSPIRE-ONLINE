"""Export the approved Grimoire release moves (grim_rework_all.py SKILLS) for the game -> Assets/Blender/GrimRework/grim_rework_moves.lua.
Only the six attacks changed; start = the cast loop's ready pose, strike times are the same as before."""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_all = open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_rework_all.py"), encoding="utf-8").read()
N = {"__name__": "grimexp"}
exec(_all[:_all.index("READY = {")], N)
G, MS, SKILLS = N["G"], N["MS"], N["SKILLS"]
READY = {"atk": N["RA"], "buff": N["RB"], "def": N["RD"]}
NAMES = ["Swap", "Gnaw", "Bind", "Fist", "Mire", "Clap"]
MS.clear()
for name in NAMES:
    style, cast, strike, rel, length = SKILLS[name]
    MS[name] = {"Strike": strike, "Keys": [READY[style](0.0, "linear")] + [dict(k) for k in rel]}
G["warnings"].clear()
G["fit_reach"]()
moves = G["build_moves"]()
lines = []
for name in NAMES:
    mv = moves[name]
    lines += ["\tGrm%s = {" % name, "\t\tStrike = %s," % mv["Strike"], "\t\tKeys = {"]
    for k in mv["Keys"]:
        head = "\t\t\t{ t = %s" % round(k["t"], 4)
        if k["ease"]:
            head += ', ease = "%s"' % k["ease"]
        body = ", ".join("%s = %s" % (j, G["lua_cf"](k["pose"][j])) for j in G["IDLE_JOINTS"] if j in k["pose"])
        lines.append(head + ", twoHand = 0, pose = { " + body + " } },")
    lines += ["\t\t},", "\t},"]
open(os.path.join(REPO, "Assets", "Blender", "GrimRework", "grim_rework_moves.lua"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("[MOVES] warnings:", list(G["warnings"]) or "none", {n: moves[n]["Keys"][-1]["t"] for n in NAMES})
