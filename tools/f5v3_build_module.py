"""Builds Assets/Blender/Floor5Rework/F5Monsters.module.luau (v3 roster) = F4 v8 module head / sampling / helpers + poses_v3.luau + fire-themed hit effects.
Run tools/f5v3_to_luau.py first. Previous F5 module kept as F5Monsters_old.module.luau."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f4 = open(os.path.join(R, "Assets/Blender/Floor4Rework/F4Monsters.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor5Rework/poses_v3.luau"), encoding="utf-8").read()
head = f4[:f4.index("-- ===================================================================== rigs")]
head = re.sub(r"^-- Floor 4 monsters v8.*?\n", "-- Floor 5 monsters v3 (2026-12-10: Ashmole, Cinderspine, Basalt Ram, Lavafin, Slag Titan, Crucible Wisp): Blender preview poses (Assets/Blender/scripts/f5_rework_anim_v3.py + f5_rework_moves_v3.py, ported by tools/f5v3_to_luau.py),\n", head, count=1)
samp = f4[f4.index("-- ===================================================================== sampling"):f4.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", "local HIT_T = { F5Ashmole = 0.55, F5Cinderspine = 0.50, F5Basaltram = 0.52, F5Lavafin = 0.50, F5Slagtitan = 0.56, F5Crucible = 0.50 }\n", samp, flags=re.S, count=1)
fx = f4[f4.index("-- ===================================================================== small hit effects"):f4.index("local ICE, ICE2, SNOW")]
eff = '''local FIRE, EMB, ASHC = Color3.fromRGB(255, 120, 30), Color3.fromRGB(255, 205, 90), Color3.fromRGB(90, 84, 88)
local ROCK, SLAGC = Color3.fromRGB(70, 74, 92), Color3.fromRGB(70, 36, 28)

function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, up = cf.LookVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, FIRE, r2, 0.5)
		ring(fx, hit + up * 0.3, EMB, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, ROCK, 14, Vector3.new(0.8, 0.7, 0.7), r2, 2.4, Enum.PartType.Block, 0.55)
		burst(fx, hit + up * 0.4, EMB, 12, Vector3.one * 0.45, r2, 1.8, Enum.PartType.Ball, 0.6)
		if kind == "F5Slagtitan" then
			for i = 1, 10 do
				local a = i / 10 * TAU
				slash(fx, hit + up * 0.5, hit + up * 0.5 + Vector3.new(cos(a), 0.3, sin(a)) * (r2 + 1), FIRE, 0.3, 0.3)
			end
		end
		return
	end
	if kind == "F5Ashmole" then -- slab claws rake the ground: rock chunks + an ash puff
		burst(fx, hit + up * 0.5, ROCK, 9, Vector3.new(0.6, 0.5, 0.5), radius * 0.9, 2.0, Enum.PartType.Block, 0.45)
		burst(fx, hit + up * 0.4, ASHC, 8, Vector3.one * 0.55, radius, 1.2, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, FIRE, radius, 0.35)
	elseif kind == "F5Basaltram" then -- the horn ram: streak, basalt splinters, ember spray
		slash(fx, mid - look * 2.2 - up * 0.4, hit + up * 1.0 + look * 0.6, EMB, 0.5, 0.2)
		burst(fx, hit + up * 0.6, ROCK, 8, Vector3.new(0.5, 0.2, 0.2), 2.4, 1.3, Enum.PartType.Block, 0.4)
		burst(fx, hit + up * 0.4, EMB, 8, Vector3.one * 0.4, 2.6, 1.2, Enum.PartType.Ball, 0.5)
		ring(fx, hit + up * 0.15, FIRE, 3.4, 0.3)
	elseif kind == "F5Slagtitan" then -- the hammer fist smashes: big chunks, molten splash, wide ring
		slash(fx, mid - look * 2.4 + up * 1.8, hit + up * 0.6, FIRE, 0.7, 0.22)
		burst(fx, hit + up * 0.5, ROCK, 12, Vector3.new(0.9, 0.7, 0.7), radius * 1.1, 2.4, Enum.PartType.Block, 0.5)
		burst(fx, hit + up * 0.4, SLAGC, 8, Vector3.one * 0.6, radius, 1.4, Enum.PartType.Ball, 0.55)
		burst(fx, hit + up * 0.5, EMB, 10, Vector3.one * 0.4, radius, 2.0, Enum.PartType.Ball, 0.6)
		ring(fx, hit + up * 0.15, FIRE, radius + 0.8, 0.4)
	end
end

-- ranged shots: Cinderspine = an obsidian quill, Lavafin = a fire blob, Crucible Wisp = a molten orb
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F5Cinderspine" then
		p.Size = Vector3.new(0.35, 0.35, 2.4)
		p.Color = Color3.fromRGB(30, 28, 40)
	elseif kind == "F5Lavafin" then
		p.Shape = Enum.PartType.Ball
		p.Material = Enum.Material.Neon
		p.Size = Vector3.one * 1.5
		p.Color = FIRE
	elseif kind == "F5Crucible" then
		p.Shape = Enum.PartType.Ball
		p.Material = Enum.Material.Neon
		p.Size = Vector3.one * 1.8
		p.Color = EMB
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F5Cinderspine" then
		for i = 1, 6 do
			local a = i / 6 * TAU
			local d = Vector3.new(cos(a), 0.3 + math.random() * 0.4, sin(a)).Unit
			slash(fx, at, at + d * 1.6, EMB, 0.12, 0.22)
		end
	else
		burst(fx, at, FIRE, 10, Vector3.one * 0.5, 2.6, 1.4, Enum.PartType.Ball, 0.5)
		burst(fx, at, ASHC, 6, Vector3.one * 0.5, 2.0, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, at + Vector3.new(0, 0.3, 0), FIRE, 3.0, 0.35)
	end
end

return M
'''
out = head + "-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)\n" + poses + "\n" + samp + fx + eff
open(os.path.join(R, "Assets/Blender/Floor5Rework/F5Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
