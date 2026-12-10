"""Builds Assets/Blender/Floor4Rework/F4Monsters.module.luau = F3 helpers + poses.luau (from tools/f4_to_luau.py) + sampling + F4 hit effects."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f3 = open(os.path.join(R, "Assets/Blender/Floor3Rework/F3Monsters.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor4Rework/poses.luau"), encoding="utf-8").read()
head = f3[:f3.index("-- ===================================================================== rigs")]
head = head.replace("-- Floor 3 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f3_rework_anim.py + f3_rework_moves.py)",
                    "-- Floor 4 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f4_rework_anim.py + f4_rework_moves.py, ported by tools/f4_to_luau.py)")
head = head.replace("local SIDES", "local function step(x, n)\n\treturn math.floor(x * n + 0.5) / n\nend\nlocal SIDES")
samp = f3[f3.index("-- ===================================================================== sampling"):f3.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", 'local HIT_T = { F4Yetling = 0.52, F4Frostquill = 0.50, F4RimeElk = 0.55, F4RimeWraith = 0.50, F4Shardback = 0.55, F4GlacierBrute = 0.52 }\n', samp, flags=re.S, count=1)
samp = re.sub(r"local HEAVY = \{.*?\}\n", "local HEAVY = {}\n", samp, flags=re.S, count=1)
fx = f3[f3.index("-- ===================================================================== small hit effects"):f3.index("local SAND, SAND2")]
eff = '''local ICE, ICE2, SNOW = Color3.fromRGB(150, 215, 255), Color3.fromRGB(205, 232, 255), Color3.fromRGB(242, 248, 255)
local WOOD, STEEL = Color3.fromRGB(122, 86, 54), Color3.fromRGB(150, 165, 190)

-- cf = monster ground CFrame, hit = AttackCenter (or a point in front), heavy = unused here, model = server model
function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, right, up = cf.LookVector, cf.RightVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, ICE, r2, 0.5)
		ring(fx, hit + up * 0.3, SNOW, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, ICE, 14, Vector3.new(0.8, 0.7, 0.7), r2, 2.4, Enum.PartType.Block, 0.55)
		burst(fx, hit + up * 0.4, SNOW, 10, Vector3.one * 0.7, r2, 1.5, Enum.PartType.Ball, 0.6)
		if kind == "F4Shardback" then
			for i = 1, 12 do
				local a = i / 12 * TAU
				slash(fx, hit + up * 1.2, hit + up * 1.2 + Vector3.new(cos(a), 0.12, sin(a)) * (r2 + 1.5), ICE2, 0.3, 0.3)
			end
		end
		return
	end
	if kind == "F4Yetling" then -- the iron ball slams down: ice chunks + a snow ring
		burst(fx, hit + up * 0.5, ICE, 10, Vector3.new(0.7, 0.6, 0.6), radius * 0.9, 2.0, Enum.PartType.Block, 0.45)
		burst(fx, hit + up * 0.4, SNOW, 8, Vector3.one * 0.5, radius, 1.2, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, ICE2, radius, 0.4)
	elseif kind == "F4RimeElk" then -- the ram strikes: pale streak, splinters and a snow puff
		slash(fx, mid - look * 2.2 - up * 0.4, hit + up * 1.0 + look * 0.6, SNOW, 0.5, 0.2)
		burst(fx, hit + up * 0.6, WOOD, 7, Vector3.new(0.5, 0.2, 0.2), 2.2, 1.2, Enum.PartType.Block, 0.4)
		burst(fx, hit + up * 0.4, SNOW, 8, Vector3.one * 0.55, 2.4, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, ICE2, 3.2, 0.3)
	elseif kind == "F4Shardback" then -- the spinning wheel flings shards all round
		for i = 1, 8 do
			local a = i / 8 * TAU
			local d = Vector3.new(cos(a), 0.15, sin(a))
			slash(fx, hit + up * 1.4, hit + up * 1.4 + d * (radius + 1), ICE, 0.22, 0.25)
		end
		burst(fx, hit + up * 0.5, ICE2, 8, Vector3.new(0.4, 0.15, 0.25), radius, 1.0, Enum.PartType.Block, 0.4)
		ring(fx, hit + up * 0.15, ICE, radius, 0.35)
	end
end

-- ranged shots: Frostquill = a thin ice needle, Rime Wraith = a snowball, Glacier Brute = a jagged ice lump
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F4Frostquill" then
		p.Size = Vector3.new(0.3, 0.3, 2.2)
		p.Color = ICE2
	elseif kind == "F4RimeWraith" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * 1.8
		p.Color = SNOW
	elseif kind == "F4GlacierBrute" then
		p.Size = Vector3.new(2.0, 2.4, 2.0)
		p.Color = ICE
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F4Frostquill" then
		for i = 1, 6 do
			local a = i / 6 * TAU
			local d = Vector3.new(cos(a), 0.3 + math.random() * 0.4, sin(a)).Unit
			slash(fx, at, at + d * 1.6, ICE2, 0.12, 0.22)
		end
	elseif kind == "F4RimeWraith" then
		burst(fx, at, SNOW, 10, Vector3.one * 0.6, 2.2, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, at, ICE2, 2.4, 0.32)
	elseif kind == "F4GlacierBrute" then
		burst(fx, at, ICE, 10, Vector3.new(0.7, 0.6, 0.5), 2.6, 1.6, Enum.PartType.Block, 0.45)
		burst(fx, at, SNOW, 6, Vector3.one * 0.6, 2.2, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, at + Vector3.new(0, 0.3, 0), ICE, 3.0, 0.35)
	end
end

return M
'''
out = head + "-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)\n" + poses + "\n" + samp + fx + eff
open(os.path.join(R, "Assets/Blender/Floor4Rework/F4Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
