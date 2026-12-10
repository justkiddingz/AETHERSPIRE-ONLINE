"""Port the Floor 4 Blender poses (f4_rework_anim.py idles + f4_rework_moves.py) to Luau: writes Assets/Blender/Floor4Rework/poses.luau (POSE + RIG tables)."""
import ast, os, re, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(REPO, "Assets", "Blender", "scripts")
anim = open(os.path.join(SC, "f4_rework_anim.py"), encoding="utf-8").read()
moves = open(os.path.join(SC, "f4_rework_moves.py"), encoding="utf-8").read()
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
            kw = {k.arg: ex(k.value) for k in n.keywords}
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
            if isinstance(s.value, ast.Dict):
                out.append("%slocal %s = {}" % (pad, tgt))
                for kk, vv in zip(s.value.keys, s.value.values):
                    out.append("%s%s.%s = %s" % (pad, tgt, kk.value, ex(vv)))
            else:
                out.append("%slocal %s = %s" % (pad, tgt, ex(s.value)))
        elif isinstance(s, ast.Return):
            if isinstance(s.value, ast.Dict):
                out.append(pad + "local r = {}")
                for kk, vv in zip(s.value.keys, s.value.values):
                    out.append("%sr.%s = %s" % (pad, kk.value, ex(vv)))
                out.append(pad + "return r")
            else:
                out.append("%sreturn %s" % (pad, ex(s.value)))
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
fa, fm = funcs(anim), funcs(moves)
PAIRS = [("Yetling", "idle_bellringer", "mv_yetling"), ("Frostquill", "idle_marionette", "mv_frostquill"), ("RimeElk", "idle_ram", "mv_ram"),
         ("RimeWraith", "idle_mirror", "mv_mirror"), ("Shardback", "idle_wheel", "mv_wheel"), ("GlacierBrute", "idle_fisher", "mv_fisher")]
out = []
# rigs
ns = {}
rig_src = anim[anim.index("RIGS = {"):anim.index("def build_rig")]
exec("T=None\n" + rig_src, ns)
out.append("local RIG = {}")
for name, rg in ns["RIGS"].items():
    out.append("RIG.F4%s = {" % name)
    for part, (piv, par) in rg.items():
        out.append("\t%s = { { %s }%s }," % (part, ", ".join(repr(v) for v in piv), ', "%s"' % par if par else ""))
    out.append("}")
out.append("local POSE = {}")
for name, idl, mv in PAIRS:
    out.append("function POSE.F4%s(clip, t)" % name)
    out.append("\tlocal w = t * TAU")
    out.append("\tif clip == \"idle\" then")
    body = [b for b in fa[idl].body if not (isinstance(b, ast.Assign) and b.targets[0].id == "w")]
    out += block(body, 2)
    out.append("\tend")
    body = [b for b in fm[mv].body if not (isinstance(b, ast.Assign) and b.targets[0].id == "w")]
    out += block(body, 1)
    out.append("end")
open(os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "poses.luau"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ok", len(out))
