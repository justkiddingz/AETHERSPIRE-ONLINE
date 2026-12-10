"""Builds Assets/Blender/Floor6Rework/F6Monsters.module.luau = F5 v3 module head / sampling / helpers + poses_v5.luau + aether-themed hit effects.
Run tools/f6_to_luau.py first."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f5 = open(os.path.join(R, "Assets/Blender/Floor5Rework/F5Monsters.module.luau"), encoding="utf-8").read()
poses = open(os.path.join(R, "Assets/Blender/Floor6Rework/poses_v5.luau"), encoding="utf-8").read()
head = f5[:f5.index("-- ===================================================================== rigs")]
head = re.sub(r"^-- Floor 5 monsters v3.*?\n", "-- Floor 7 monsters v7 (2026-12-10: Dawnblade, Skyarcher, Bulwark Seraph, Choirmage, Fourfold Duelist, Veil Warden): Blender preview poses (Assets/Blender/scripts/f7_rework_anim_v7.py + f7_rework_moves_v7.py, ported by tools/f6_to_luau.py),\n", head, count=1)
samp = f5[f5.index("-- ===================================================================== sampling"):f5.index("-- ===================================================================== small hit effects")]
samp = re.sub(r"local HIT_T = \{.*?\}\n", "local HIT_T = { F6Cogfang = 0.50, F6Wraith = 0.55, F6Crab = 0.56, F6Skyray = 0.50, F6Stag = 0.55, F6Orrery = 0.55 }\n", samp, flags=re.S, count=1)
fx = f5[f5.index("-- ===================================================================== small hit effects"):f5.index("local FIRE, EMB, ASHC")]
eff = '''local BOLT, VIOLET, BRASS, STONE, IVORY = Color3.fromRGB(120, 235, 255), Color3.fromRGB(175, 115, 255), Color3.fromRGB(232, 165, 62), Color3.fromRGB(120, 125, 160), Color3.fromRGB(235, 232, 250)

function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, up = cf.LookVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if heavy then -- the red-warning moves: the same blow, bigger, with a second ring and a ring of lightning cuts
		local r2 = radius + 3
		ring(fx, hit + up * 0.2, BOLT, r2, 0.5)
		ring(fx, hit + up * 0.3, VIOLET, r2 * 0.6, 0.4)
		burst(fx, hit + up * 0.5, STONE, 12, Vector3.new(0.7, 0.5, 0.7), r2, 2.2, Enum.PartType.Block, 0.55)
		burst(fx, hit + up * 0.4, BOLT, 12, Vector3.one * 0.4, r2, 1.8, Enum.PartType.Ball, 0.6)
		for i = 1, 8 do
			local a = i / 8 * TAU
			slash(fx, hit + up * 0.5, hit + up * 0.5 + Vector3.new(cos(a), 0.3, sin(a)) * (r2 + 1), BOLT, 0.25, 0.3)
		end
		return
	end
	if kind == "F6Cogfang" then -- brass bite: a bright cut and gear sparks
		slash(fx, mid - look * 1.6 + up * 0.8, hit + up * 0.5 + look * 0.6, BRASS, 0.55, 0.2)
		burst(fx, hit + up * 0.6, BOLT, 8, Vector3.one * 0.3, 2.4, 1.2, Enum.PartType.Ball, 0.4)
	elseif kind == "F6Crab" then -- claw smash: ring + stone chips + a lightning crackle
		ring(fx, hit + up * 0.2, BRASS, radius, 0.35)
		burst(fx, hit + up * 0.5, STONE, 9, Vector3.new(0.5, 0.4, 0.5), radius, 1.6, Enum.PartType.Block, 0.45)
		burst(fx, hit + up * 0.6, BOLT, 6, Vector3.one * 0.3, radius, 1.2, Enum.PartType.Ball, 0.4)
	elseif kind == "F6Stag" then -- antler gore: two crossing bolts and a violet ring
		slash(fx, mid + Vector3.new(0, 1.8, 0) - look * 1.5, hit + up * 0.4 + look * 0.8, BOLT, 0.6, 0.22)
		slash(fx, mid + Vector3.new(1.4, 0.4, 0) - look * 1.2, hit + up * 0.4 + look * 0.6, VIOLET, 0.4, 0.18)
		ring(fx, hit + up * 0.15, VIOLET, radius, 0.3)
	end
end

-- ranged shots: Rain Wraith = a lantern bolt, Skyray = a lightning dart, Orrery Eye = a violet beam orb
function M.Projectile(kind)
	local p = Instance.new("Part")
	p.Material = Enum.Material.Neon
	p.CastShadow = false
	if kind == "F6Wraith" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * 1.5
		p.Color = BOLT
	elseif kind == "F6Skyray" then
		p.Size = Vector3.new(0.35, 0.35, 3.0)
		p.Color = IVORY
	elseif kind == "F6Orrery" then
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * 2.0
		p.Color = VIOLET
	else
		p:Destroy()
		return nil
	end
	return p
end

function M.Impact(kind, fx, at)
	local c = (kind == "F6Orrery") and VIOLET or BOLT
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
open(os.path.join(R, "Assets/Blender/Floor6Rework/F6Monsters.module.luau"), "w", encoding="utf-8").write(out)
print(len(out.splitlines()), "lines")
