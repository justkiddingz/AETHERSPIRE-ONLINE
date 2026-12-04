"""Pack gwthorn_clips.lua (export_monster.py output) for Studio: positions 2 decimals, rotations 3, run-length 'key*N', with a decoder in the module.
Usage: py pack_clips_rle.py <in.lua> <out.lua>"""
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
def q(tok):
    v = [float(x) for x in tok.split(",")]
    return ",".join(f"{x:g}" for x in [round(x, 2) + 0 for x in v[:3]] + [round(x, 3) + 0 for x in v[3:]])
out = []
for line in src.split("\n"):
    m = re.match(r'(\t\t\["(\w+)"\] = ")([^"]*)(",)$', line)
    if m and "|" in m.group(3):
        runs = []
        for k in (q(t) for t in m.group(3).split("|")):
            if runs and runs[-1][0] == k: runs[-1][1] += 1
            else: runs.append([k, 1])
        out.append(m.group(1) + "|".join(k if n == 1 else f"{k}*{n}" for k, n in runs) + m.group(4))
    else:
        out.append(line)
body = "\n".join(out).rstrip()
body = body[body.index("return {") + len("return "):]
dec = '''local T = %s
for g, s in pairs(T.Groups) do
	local list, n = {}, 0
	for tok in string.gmatch(s, "[^|]+") do
		local k, r = string.match(tok, "^(.-)%%*(%%d+)$")
		if k then for _ = 1, tonumber(r) do n += 1; list[n] = k end else n += 1; list[n] = tok end
	end
	T.Groups[g] = table.concat(list, "|")
end
return T
''' % body
open(sys.argv[2], "w", encoding="utf-8").write(dec)
print(len(dec), "chars")
