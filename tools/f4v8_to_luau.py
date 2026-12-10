"""Port the Floor 4 v8 Blender poses (Assets/Blender/scripts/f4_rework_moves_v8.py + RIGS of f4_rework_anim_v8.py) to Luau -> Assets/Blender/Floor4Rework/poses_v8.luau (RIG + POSE)."""
import ast, os
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(REPO, "Assets", "Blender", "scripts")
anim = open(os.path.join(SC, "f4_rework_anim_v8.py"), encoding="utf-8").read()
moves = open(os.path.join(SC, "f4_rework_moves_v8.py"), encoding="utf-8").read()
FN = {"S": "sin", "abs": "abs", "max": "max", "min": "min", "step": "step", "sq": "sq", "arc": "arc", "dcurve": "dcurve", "k": "k"}


def ex(n):
    if isinstance(n, ast.Constant):
        return repr(n.value) if not isinstance(n.value, str) else '"%s"' % n.value
    if isinstance(n, ast.Name):
        return {"S": "sin"}.get(n.id, n.id)
    if isinstance(n, ast.UnaryOp):
        return "(-%s)" % ex(n.operand)
    if isinstance(n, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}[type(n.op)]
        return "(%s %s %s)" % (ex(n.left), op, ex(n.right))
    if isinstance(n, ast.Tuple):
        return "{ " + ", ".join(ex(e) for e in n.elts) + " }"
    if isinstance(n, ast.Call):
        f = n.func.id
        if f == "T":
            kw = {kk.arg: ex(kk.value) for kk in n.keywords}
            a = [kw.get("l", "nil"), kw.get("r", "nil"), kw.get("s", "nil")]
            while a and a[-1] == "nil":
                a.pop()
            return "T(" + ", ".join(a) + ")"
        if f == "k":
            keys = []
            for e in n.args[1:]:
                keys += [ex(x) for x in e.elts]
            return "k(%s, { %s })" % (ex(n.args[0]), ", ".join(keys))
        return "%s(%s)" % (FN[f], ", ".join(ex(a) for a in n.args))
    if isinstance(n, ast.Compare):
        return "(%s == %s)" % (ex(n.left), ex(n.comparators[0]))
    raise Exception("unsupported " + ast.dump(n))


def block(stmts, ind):
    out, pad = [], "\t" * ind
    for s in stmts:
        if isinstance(s, ast.Assign):
            tgt = s.targets[0].id
            out.append("%slocal %s = %s" % (pad, tgt, ex(s.value)))
        elif isinstance(s, ast.Return):
            out.append(pad + "local r = {}")
            for kk, vv in zip(s.value.keys, s.value.values):
                out.append("%sr.%s = %s" % (pad, kk.value, ex(vv)))
            out.append(pad + "return r")
        elif isinstance(s, ast.If):
            out.append("%sif %s then" % (pad, ex(s.test)))
            out += block(s.body, ind + 1)
            out.append("%send" % pad)
        elif isinstance(s, ast.Expr):
            pass
        else:
            raise Exception("stmt " + ast.dump(s))
    return out


def funcs(src):
    return {n.name: n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}


fm = funcs(moves)
PAIRS = [("Hoarstalker", "A"), ("Rimeback", "B"), ("Tuskmaw", "C"), ("Rimecrane", "D"), ("Driftwyrm", "E"), ("Gloomwing", "F")]
ns = {}
pair_src = anim[anim.index("def pair("):anim.index("RIGS = {")]
rig_src = anim[anim.index("RIGS = {"):anim.index("def build_rig")]
exec("T=None\n" + pair_src + rig_src, ns)
out = ["local RIG = {}"]
for name, rg in ns["RIGS"].items():
    kind = name.split("_")[1]
    out.append("RIG.F4%s = {" % kind)
    for part, (piv, par) in rg.items():
        out.append("\t%s = { { %s }%s }," % (part, ", ".join(repr(v) for v in piv), ', "%s"' % par if par else ""))
    out.append("}")
out.append("local POSE = {}")
for name, c in PAIRS:
    out.append("function POSE.F4%s(clip, t)" % name)
    out.append("\tlocal w = t * TAU")
    out.append('\tif clip == "idle" then')
    body = [b for b in fm["idle_" + c].body if not (isinstance(b, ast.Assign) and b.targets[0].id == "w")]
    out += block(body, 2)
    out.append("\tend")
    body = [b for b in fm["mv_" + c].body if not (isinstance(b, ast.Assign) and b.targets[0].id == "w")]
    out += block(body, 1)
    out.append("end")
open(os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "poses_v8.luau"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ok", len(out))
