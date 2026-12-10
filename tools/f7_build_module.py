"""Builds Assets/Blender/Floor7Rework/F7Monsters.module.luau = F5 v3 module head / sampling / helpers + poses_v7.luau + aether-themed hit effects.
Run tools/f7_to_luau.py first."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f5 = open(os.path.join(R, "Assets/Blender/Floor5Rework/F5Monsters.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor7Rework/poses_v7.luau"), encoding="utf-8").read()
head = f5[:f5.index("-- ===================================================================== rigs")]
head = re.sub(r"^-- Floor 5 monsters v3.*?\n", "-- Floor 7 monsters v7 (2026-12-10: Dawnblade, Skyarcher, Bulwark Seraph, Choirmage, Fourfold Duelist, Veil Warden): Blender preview poses (Assets/Blender/scripts/f7_rework_anim_v7.py + f7_rework_moves_v7.py, ported by tools/f7_to_luau.py),\n", head, count=1)
samp = f5[f5.index("-- ===================================================================== sampling"):f5.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", "local HIT_T = { F7Dawnblade = 0.56, F7Skyarcher = 0.50, F7Bulwark = 0.56, F7Choirmage = 0.50, F7Duelist = 0.50, F7Veilwarden = 0.55 }\n", samp, flags=re.S, count=1)
fx = f5[f5.index("-- ===================================================================== small hit effects"):f5.index("local FIRE, EMB, ASHC")]
eff = '''local GOLD, AETH, IVORY = Color3.fromRGB(255, 214, 90), Color3.fromRGB(110, 255, 225), Color3.fromRGB(245, 238, 215)
local ROYAL, VIOLET, ROSE = Color3.fromRGB(40, 70, 190), Color3.fromRGB(170, 120, 255), Color3.fromRGB(235, 80, 130)

function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, up = cf.LookVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, GOLD, r2, 0.5)
		ring(fx, hit + up * 0.3, AETH, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, IVORY, 12, Vector3.new(0.7, 0.5, 0.7), r2, 2.2, Enum.PartType.Block, 0.55)
		burst(fx, hit + up * 0.4, AETH, 12, Vector3.one * 0.4, r2, 1.8, Enum.PartType.Ball, 0.6)
		for i = 1, 8 do
			local a = i / 8 * TAU
			slash(fx, hit + up * 0.5, hit + up * 0.5 + Vector3.new(cos(a), 0.3, sin(a)) * (r2 + 1), GOLD, 0.25, 0.3)
		end
		return
	end
	if kind == "F7Dawnblade" then -- one big golden crescent
		slash(fx, mid - look * 2 + up * 1.6, hit + up * 0.4 + look * 0.8, GOLD, 0.7, 0.22)
		burst(fx, hit + up * 0.6, AETH, 8, Vector3.one * 0.35, 2.6, 1.3, Enum.PartType.Ball, 0.45)
		ring(fx, hit + up * 0.15, GOLD, radius, 0.3)
	elseif kind == "F7Bulwark" then -- shield bash: ring + ivory chips
		ring(fx, hit + up * 0.6, AETH, radius + 0.6, 0.35)
		ring(fx, hit + up * 0.2, ROYAL, radius, 0.4)
		burst(fx, hit + up * 0.6, IVORY, 9, Vector3.new(0.5, 0.4, 0.5), radius, 1.6, Enum.PartType.Block, 0.45)
	elseif kind == "F7Duelist" then -- four quick crossing cuts
		for i = 1, 4 do
			local o = (i - 2.5) * 0.7
			slash(fx, mid + Vector3.new(o, 1.2, 0) - look * 1.5, hit + up * 0.4 + Vector3.new(-o, 0, 0) + look * 0.6, i % 2 == 0 and ROSE or GOLD, 0.35, 0.2)
		end
		burst(fx, hit + up * 0.5, ROSE, 6, Vector3.one * 0.3, 2.2, 1.2, Enum.PartType.Ball, 0.4)
	end
end

-- ranged shots: Skyarcher = a light arrow, Choirmage = an aether orb, Veil Warden = a violet blade shard
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F7Skyarcher" then
		p.Size = Vector3.new(0.3, 0.3, 2.6)
		p.Color = IVORY
	elseif kind == "F7Choirmage" then
		p.Shape = Enum.PartType.Ball
		p.Material = Enum.Material.Neon
		p.Size = Vector3.one * 1.7
		p.Color = AETH
	elseif kind == "F7Veilwarden" then
		p.Size = Vector3.new(0.4, 0.4, 2.8)
		p.Color = VIOLET
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	local c = (kind == "F7Veilwarden") and VIOLET or ((kind == "F7Skyarcher") and GOLD or AETH)
	for i = 1, 6 do
		local a = i / 6 * TAU
		local d = Vector3.new(cos(a), 0.3 + math.random() * 0.4, sin(a)).Unit
		slash(fx, at, at + d * 1.6, c, 0.12, 0.22)
	end
	burst(fx, at, c, 8, Vector3.one * 0.4, 2.4, 1.2, Enum.PartType.Ball, 0.45)
	ring(fx, at + Vector3.new(0, 0.3, 0), c, 3.0, 0.35)
end

return M
'''
out = head + "-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)\n" + poses + "\n" + samp + fx + eff
open(os.path.join(R, "Assets/Blender/Floor7Rework/F7Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
