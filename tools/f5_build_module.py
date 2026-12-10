"""Builds Assets/Blender/Floor5Rework/F5Monsters.module.luau = F3 helpers + poses.luau (from tools/f5_to_luau.py) + sampling + F4 hit effects."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f3 = open(os.path.join(R, "Assets/Blender/Floor3Rework/F3Monsters.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor5Rework/poses.luau"), encoding="utf-8").read()

fxsrc = open(os.path.join(R, "Assets/Blender/scripts/f5_rework_anim.py"), encoding="utf-8").read()
fxsrc = fxsrc[fxsrc.index("FXDEF = {"):fxsrc.index("FXPARTS = {}")]
ns = {}
exec("SLAG='SLAG'\nBRASS='BRASS'\nSTEAM='STEAM'\n" + fxsrc, ns)
L = ["local FXRIG = {}", "local FXD = {}"]
for n, lst in ns["FXDEF"].items():
    L.append("FXD.F5%s = {" % n)
    for i, (p, v, r, m, ph, g) in enumerate(lst):
        L.append("\t{ name = \"Fx%d\", v = { %s }, ph = %s, g = %s }," % (i, ", ".join(repr(x) for x in v), ph, "true" if g else "false"))
        L.append("")
    L.append("}")
    L.append("do local r = RIG.F5%s" % n)
    for i, (p, v, r, m, ph, g) in enumerate(lst):
        L.append("\tr.Fx%d = { { %s } }" % (i, ", ".join(repr(x) for x in p)))
    L.append("end")
L.append("""for kind, list in FXD do
	local base = POSE[kind]
	POSE[kind] = function(clip, t)
		local p = base(clip, t)
		if clip ~= "death" then
			for _, e in list do
				local u = (t + e.ph) % 1
				local kk = sin(PI * u)
				local sc = e.g and math.max(0.01, (0.4 + 1.4 * u) * kk) or math.max(0.01, kk)
				p[e.name] = T({ e.v[1] * u, e.v[2] * u, e.v[3] * u }, nil, sc)
			end
		end
		return p
	end
end""")
poses = poses + "\n" + "\n".join(L) + "\n"

head = f3[:f3.index("-- ===================================================================== rigs")]
head = head.replace("-- Floor 3 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f3_rework_anim.py + f3_rework_moves.py)",
                    "-- Floor 5 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f5_rework_anim.py + f5_rework_moves.py, ported by tools/f5_to_luau.py)")
head = head.replace("local SIDES", "local function step(x, n)\n\treturn math.floor(x * n + 0.5) / n\nend\nlocal SIDES")
samp = f3[f3.index("-- ===================================================================== sampling"):f3.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", lambda m: "local HIT_T = { F5Kilnback = 0.55, F5Sparkwright = 0.50, F5LadleKnight = 0.55, F5FurnaceLantern = 0.52, F5Tongwalker = 0.56, F5SmelterSaint = 0.50 }\n", samp, flags=re.S, count=1)
samp = re.sub(r"local HEAVY = \{.*?\}\n", "local HEAVY = {}\n", samp, flags=re.S, count=1)
fx = f3[f3.index("-- ===================================================================== small hit effects"):f3.index("local SAND, SAND2")]
eff = '''local EMBER, SLAG, ASH = Color3.fromRGB(255, 140, 50), Color3.fromRGB(255, 205, 90), Color3.fromRGB(205, 198, 192)
local IRON = Color3.fromRGB(150, 150, 168)

function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, up = cf.LookVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring of embers
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, EMBER, r2, 0.5)
		ring(fx, hit + up * 0.3, SLAG, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, EMBER, 14, Vector3.new(0.6, 0.6, 0.6), r2, 2.4, Enum.PartType.Ball, 0.55)
		burst(fx, hit + up * 0.4, ASH, 10, Vector3.one * 0.7, r2, 1.5, Enum.PartType.Ball, 0.6)
		return
	end
	if kind == "F5Kilnback" then -- the coal shovel smacks down: ash puff + a few embers
		burst(fx, hit + up * 0.5, ASH, 8, Vector3.one * 0.55, radius, 1.2, Enum.PartType.Ball, 0.5)
		burst(fx, hit + up * 0.5, EMBER, 8, Vector3.new(0.35, 0.35, 0.35), radius * 0.9, 2.0, Enum.PartType.Ball, 0.45)
		ring(fx, hit + up * 0.15, IRON, radius, 0.35)
	elseif kind == "F5LadleKnight" then -- the ladle smash: slag splatter
		slash(fx, mid - look * 2.2 + up * 1.4, hit + up * 0.6, SLAG, 0.5, 0.2)
		burst(fx, hit + up * 0.5, SLAG, 10, Vector3.new(0.4, 0.4, 0.4), radius, 1.8, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, EMBER, radius, 0.35)
	elseif kind == "F5Tongwalker" then -- the hammer: sparks + ring
		burst(fx, hit + up * 0.5, SLAG, 12, Vector3.new(0.25, 0.25, 0.25), radius + 1, 2.6, Enum.PartType.Ball, 0.4)
		burst(fx, hit + up * 0.4, ASH, 6, Vector3.one * 0.6, radius, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, EMBER, radius + 0.5, 0.4)
	end
end

-- ranged shots (glowing so they read at night): Sparkwright = a spark, Furnace Lantern = a molten orb, Smelter Saint = a slag glob
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.Neon
	p.CastShadow = false
	if kind == "F5Sparkwright" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * 0.9
		p.Color = SLAG
	elseif kind == "F5FurnaceLantern" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * 1.8
		p.Color = EMBER
	elseif kind == "F5SmelterSaint" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.new(1.5, 1.2, 1.5)
		p.Color = Color3.fromRGB(255, 120, 40)
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F5Sparkwright" then
		for i = 1, 6 do
			local a = i / 6 * TAU
			local d = Vector3.new(cos(a), 0.3 + math.random() * 0.4, sin(a)).Unit
			slash(fx, at, at + d * 1.4, SLAG, 0.1, 0.2)
		end
	elseif kind == "F5FurnaceLantern" then
		burst(fx, at, EMBER, 10, Vector3.new(0.4, 0.4, 0.4), 2.4, 1.6, Enum.PartType.Ball, 0.45)
		ring(fx, at + Vector3.new(0, 0.3, 0), EMBER, 3.0, 0.35)
	elseif kind == "F5SmelterSaint" then
		burst(fx, at, SLAG, 10, Vector3.new(0.4, 0.4, 0.4), 2.2, 1.4, Enum.PartType.Ball, 0.5)
		ring(fx, at, EMBER, 3.0, 0.35)
	end
end

return M
'''
out = head + "-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)\n" + poses + "\n" + samp + fx + eff
open(os.path.join(R, "Assets/Blender/Floor5Rework/F5Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
