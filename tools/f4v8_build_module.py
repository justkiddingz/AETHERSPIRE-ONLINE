"""Builds Assets/Blender/Floor4Rework/F4Monsters.module.luau (v8 roster) = old F4 module head / sampling / helpers + poses_v8.luau + new hit effects.
Run tools/f4v8_to_luau.py first. The previous (v2) module is kept as F4Monsters_v2old.module.luau."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
old = open(os.path.join(R, "Assets/Blender/Floor4Rework/F4Monsters_v2old.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor4Rework/poses_v8.luau"), encoding="utf-8").read()
head = old[:old.index("-- ===================================================================== rigs")]
head = head.replace("-- Floor 4 monsters (2026-12-09)", "-- Floor 4 monsters v8 (2026-12-09: Hoarstalker, Rimeback, Tuskmaw, Rimecrane, Drift Wyrm, Gloomwing)")
samp = old[old.index("-- ===================================================================== sampling"):old.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", "local HIT_T = { F4Hoarstalker = 0.50, F4Rimeback = 0.52, F4Tuskmaw = 0.55, F4Rimecrane = 0.50, F4Driftwyrm = 0.52, F4Gloomwing = 0.50 }\n", samp, flags=re.S, count=1)
fx = old[old.index("-- ===================================================================== small hit effects"):old.index("local ICE, ICE2, SNOW")]
eff = '''local ICE, ICE2, SNOW = Color3.fromRGB(150, 215, 255), Color3.fromRGB(205, 232, 255), Color3.fromRGB(242, 248, 255)
local BONE, SLATE = Color3.fromRGB(226, 232, 226), Color3.fromRGB(70, 86, 120)
local AURORA = Color3.fromRGB(150, 255, 230)

-- cf = monster ground CFrame, hit = AttackCenter (or a point in front), heavy = the red-warning moves, model = server model
function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, up = cf.LookVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, ICE, r2, 0.5)
		ring(fx, hit + up * 0.3, SNOW, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, ICE, 14, Vector3.new(0.8, 0.7, 0.7), r2, 2.4, Enum.PartType.Block, 0.55)
		burst(fx, hit + up * 0.4, SNOW, 10, Vector3.one * 0.7, r2, 1.5, Enum.PartType.Ball, 0.6)
		if kind == "F4Driftwyrm" then
			for i = 1, 10 do
				local a = i / 10 * TAU
				slash(fx, hit + up * 0.6, hit + up * 0.6 + Vector3.new(cos(a), 0.4, sin(a)) * (r2 + 1), BONE, 0.3, 0.3)
			end
		end
		return
	end
	if kind == "F4Rimeback" then -- the glacier claw slams: shell shards + a snow ring
		burst(fx, hit + up * 0.5, ICE, 10, Vector3.new(0.7, 0.6, 0.6), radius * 0.9, 2.0, Enum.PartType.Block, 0.45)
		burst(fx, hit + up * 0.4, SNOW, 8, Vector3.one * 0.5, radius, 1.2, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, ICE2, radius, 0.4)
	elseif kind == "F4Tuskmaw" then -- the whale-rib club smashes down: pale streak, heavy chunks, wide ring
		slash(fx, mid - look * 2.2 + up * 1.5, hit + up * 0.6, BONE, 0.6, 0.22)
		burst(fx, hit + up * 0.5, ICE, 12, Vector3.new(0.9, 0.7, 0.7), radius * 1.1, 2.4, Enum.PartType.Block, 0.5)
		burst(fx, hit + up * 0.4, SNOW, 10, Vector3.one * 0.6, radius, 1.3, Enum.PartType.Ball, 0.55)
		ring(fx, hit + up * 0.15, ICE2, radius + 0.8, 0.4)
	elseif kind == "F4Driftwyrm" then -- the maw snaps: tooth flashes + a snow spray from below
		for i = 1, 6 do
			local a = i / 6 * TAU
			slash(fx, hit + up * 1.2, hit + up * 0.6 + Vector3.new(cos(a), 0.2, sin(a)) * 1.4, BONE, 0.2, 0.2)
		end
		burst(fx, hit + up * 0.3, SNOW, 10, Vector3.one * 0.55, radius, 1.6, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, ICE2, radius * 0.9, 0.35)
	end
end

-- ranged shots: Hoarstalker = an antler icicle, Rimecrane = a long ice spear, Gloomwing = a glowing aurora orb
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F4Hoarstalker" then
		p.Size = Vector3.new(0.4, 0.4, 2.4)
		p.Color = ICE2
	elseif kind == "F4Rimecrane" then
		p.Size = Vector3.new(0.3, 0.3, 3.0)
		p.Color = SNOW
	elseif kind == "F4Gloomwing" then
		p.Shape = Enum.PartType.Ball
		p.Material = Enum.Material.Neon
		p.Size = Vector3.one * 1.6
		p.Color = AURORA
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F4Hoarstalker" or kind == "F4Rimecrane" then
		for i = 1, 6 do
			local a = i / 6 * TAU
			local d = Vector3.new(cos(a), 0.3 + math.random() * 0.4, sin(a)).Unit
			slash(fx, at, at + d * 1.6, ICE2, 0.12, 0.22)
		end
	elseif kind == "F4Gloomwing" then
		burst(fx, at, AURORA, 10, Vector3.one * 0.5, 2.4, 1.2, Enum.PartType.Ball, 0.5)
		ring(fx, at + Vector3.new(0, 0.3, 0), AURORA, 2.8, 0.35)
	end
end

return M
'''
out = head + "-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)\n" + poses + "\n" + samp + fx + eff
open(os.path.join(R, "Assets/Blender/Floor4Rework/F4Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
