-- Floor 7 monsters v7 (2026-12-10: Dawnblade, Skyarcher, Bulwark Seraph, Choirmage, Fourfold Duelist, Veil Warden): Blender preview poses (Assets/Blender/scripts/f7_rework_anim_v7.py + f7_rework_moves_v7.py, ported by tools/f7_to_luau.py),
-- plus death poses and small hit effects. Same interface as Shared.F2Monsters, used by MonsterVisualClient.
-- Poses are written in BLENDER axes (front = -Y, up = Z, metres) and converted to template space at the end.
local TweenService = game:GetService("TweenService")

local M = {}
local PI, TAU, sin, cos, abs, min, max = math.pi, math.pi * 2, math.sin, math.cos, math.abs, math.min, math.max

local function k(t, keys)
	if t <= keys[1] then
		return keys[2]
	end
	for i = 3, #keys, 2 do
		if t <= keys[i] then
			local u = (t - keys[i - 2]) / max(keys[i] - keys[i - 2], 1e-6)
			return keys[i - 1] + (keys[i + 1] - keys[i - 1]) * u * u * (3 - 2 * u)
		end
	end
	return keys[#keys]
end
local function arc(t, a, b)
	return (a < t and t < b) and sin(PI * (t - a) / (b - a)) or 0
end
local ZERO = { 0, 0, 0 }
local ONE = { 1, 1, 1 }
local function T(l, r, s)
	if type(s) == "number" then
		s = { s, s, s }
	end
	return { l or ZERO, r or ZERO, s or ONE }
end
local function sq(v)
	local w = 1 / math.sqrt(max(1 + v, 0.2))
	return { w, w, 1 + v }
end
local function step(x, n)
	return math.floor(x * n + 0.5) / n
end
local SIDES = { { -1, "L" }, { 1, "R" } }
-- death curve: sags, overshoots a little, settles at 1
local function dcurve(t)
	return k(t, { 0, 0, 0.2, -0.2, 0.62, 1, 0.76, 0.93, 0.86, 1, 1, 1 })
end

-- ===================================================================== rigs + poses (clip = idle / walk / attack / death)
local RIG = {}
RIG.F7Dawnblade = {
	Body = { { 0, 0, 0.65 } },
	Head = { { 0, 0, 1.5 }, "Body" },
	ArmL = { { -0.5, 0.0, 1.2 }, "Body" },
	ArmR = { { 0.5, 0.0, 1.2 }, "Body" },
	LegL = { { -0.17, 0.0, 0.64 }, "Body" },
	LegR = { { 0.17, 0.0, 0.64 }, "Body" },
	WingL = { { -0.22, 0.28, 1.18 }, "Body" },
	WingR = { { 0.22, 0.28, 1.18 }, "Body" },
	Motes = { { 0, 0, 1.3 } },
}
RIG.F7Skyarcher = {
	Body = { { 0, 0, 0.1 } },
	Head = { { 0, 0, 1.2 }, "Body" },
	ArmL = { { -0.2, 0.0, 1.05 }, "Body" },
	ArmR = { { 0.2, 0.0, 1.05 }, "Body" },
	LegL = { { -0.13, 0.0, 0.1 }, "Body" },
	LegR = { { 0.13, 0.0, 0.1 }, "Body" },
	WingL = { { -0.2, 0.26, 1.0 }, "Body" },
	WingR = { { 0.2, 0.26, 1.0 }, "Body" },
	Motes = { { 0, 0, 1.0 } },
}
RIG.F7Bulwark = {
	Body = { { 0, 0, 0.6 } },
	Head = { { 0, 0, 1.45 }, "Body" },
	ArmL = { { -0.68, 0.0, 1.2 }, "Body" },
	ArmR = { { 0.68, 0.0, 1.2 }, "Body" },
	LegL = { { -0.24, 0.0, 0.62 }, "Body" },
	LegR = { { 0.24, 0.0, 0.62 }, "Body" },
	WingL = { { -0.3, 0.3, 1.1 }, "Body" },
	WingR = { { 0.3, 0.3, 1.1 }, "Body" },
	Ring = { { 0, 0, 0.03 } },
}
RIG.F7Choirmage = {
	Body = { { 0, 0, 0.06 } },
	Head = { { 0, 0, 1.1 }, "Body" },
	ArmL = { { -0.22, 0.0, 0.98 }, "Body" },
	ArmR = { { 0.22, 0.0, 0.98 }, "Body" },
	Orbs = { { 0, 0, 1.2 } },
}
RIG.F7Duelist = {
	Body = { { 0, 0, 0.82 } },
	Head = { { 0, 0, 1.7 }, "Body" },
	ArmL = { { -0.4, 0.0, 1.35 }, "Body" },
	ArmR = { { 0.4, 0.0, 1.35 }, "Body" },
	LegL = { { -0.16, 0.04, 0.82 }, "Body" },
	LegR = { { 0.16, 0.04, 0.82 }, "Body" },
	WingL = { { -0.16, 0.24, 1.3 }, "Body" },
	WingR = { { 0.16, 0.24, 1.3 }, "Body" },
}
RIG.F7Veilwarden = {
	Body = { { 0, 0, 0.5 } },
	Head = { { 0, 0, 1.8 }, "Body" },
	ArmL = { { -0.32, 0.0, 1.6 }, "Body" },
	ArmR = { { 0.32, 0.0, 1.6 }, "Body" },
	LegL = { { -0.15, 0.0, 0.1 }, "Body" },
	LegR = { { 0.15, 0.0, 0.1 }, "Body" },
	Blades = { { 0, 0.46, 2.0 }, "Body" },
}
local POSE = {}
function POSE.F7Dawnblade(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.015 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.6))), 0, (10 * sin((w + 0.4))) })
		r.ArmR = T(nil, { (2 * sin(((w * 2) + 1))), 0, (3 * sin((w * 2))) })
		r.ArmL = T(nil, { ((-2) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { (1.5 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin((w * 2))), 0, 0 })
		r.WingL = T(nil, { 0, ((-8) * sin((w * 2))), (3 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (8 * sin((w * 2))), ((-3) * sin(((w * 2) + 1))) })
		r.Motes = T({ 0, 0, (0.06 * sin((w * 2))) }, { 0, 0, (30 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-22) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, 3 })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-16) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (16 * sin((w * 2))), 0 })
		r.Motes = T(nil, { 0, 0, (60 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.55) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (28 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-34) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (24 * d), 0, ((-8) * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		r.Motes = T(nil, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.56, (-0.95), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-14), 0.56, 22, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, (-10), 0.56, 8, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-16), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-145), 0.44, (-160), 0.56, 40, 0.8, 14, 1, 0 }), 0, k(t, { 0, 0, 0.32, 10, 0.56, (-10), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, (-40), 0.56, 20, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 10, 0.56, (-12), 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.32, (-34), 0.56, 14, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.32, 34, 0.56, (-14), 1, 0 }), 0 })
	return r
end
function POSE.F7Skyarcher(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (14 * sin((w + 0.2))) })
		r.ArmL = T(nil, { (2.5 * sin(((w * 2) + 1))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 3))), 0, ((-2) * sin(w)) })
		r.WingL = T(nil, { 0, ((-9) * sin(((w * 3) + 1))), (3 * sin(((w * 3) + 2))) })
		r.WingR = T(nil, { 0, (9 * sin(((w * 3) + 1))), ((-3) * sin(((w * 3) + 2))) })
		r.Motes = T({ 0, 0, (0.05 * sin((w * 3))) }, { 0, 0, (40 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (18 * sin(w)), 0, 3 })
		r.LegL = T(nil, { (18 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-18) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-20) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (20 * sin((w * 2))), 0 })
		r.Motes = T(nil, { 0, 0, (70 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { ((-65) * d), 0, (8 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (18 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-50) * d), 0, (40 * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		r.Motes = T(nil, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 8, 0.46, 10, 0.5, (-12), 0.78, (-3), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-14), 0.5, 6, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.5, (-4), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.22, (-78), 0.46, (-86), 0.58, (-70), 1, 0 }), 0, k(t, { 0, 0, 0.22, 10, 0.5, 4, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.22, (-60), 0.46, (-92), 0.5, (-40), 0.7, (-10), 1, 0 }), 0, k(t, { 0, 0, 0.46, 40, 0.5, 10, 1, 0 }) })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, (-26), 0.5, 10, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, 26, 0.5, (-10), 1, 0 }), 0 })
	r.Motes = T(nil, { 0, 0, k(t, { 0, 0, 0.5, 160, 1, 0 }) })
	return r
end
function POSE.F7Bulwark(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.025 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (8 * sin(w)) })
		r.ArmL = T(nil, { (2 * sin(((w * 2) + 1))), 0, (2 * sin((w * 2))) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 2))), 0, ((-2) * sin((w * 2))) })
		r.WingL = T(nil, { 0, ((-4) * sin((w * 2))), (2 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (4 * sin((w * 2))), ((-2) * sin(((w * 2) + 1))) })
		r.Ring = T(nil, { 0, 0, (t * 360) }, (1 + (0.04 * sin((w * 2)))))
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 2, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-8) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (16 * sin(w)), 0, 2 })
		r.LegL = T(nil, { (20 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-20) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-8) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (8 * sin((w * 2))), 0 })
		r.Ring = T(nil, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Body = T(nil, { (14 * d), (70 * d), (8 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-20) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (20 * d), 0, ((-8) * d) })
		r.WingL = T(nil, { 0, (30 * d), (8 * d) })
		r.WingR = T(nil, { 0, ((-30) * d), ((-8) * d) })
		r.Ring = T(nil, nil, (1 - (0.9 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.56, (-0.8), 0.8, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-12), 0.56, 20, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, (-8), 0.56, 8, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, 16, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-140), 0.46, (-150), 0.56, 45, 0.8, 16, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, (-62), 0.76, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-8), 0.56, 12, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 8, 0.56, (-10), 1, 0 }), 0, 0 })
	r.Ring = T(nil, { 0, 0, k(t, { 0, 0, 0.56, 180, 1, 360 }) }, (1 + (0.1 * k(t, { 0, 0, 0.56, 1, 1, 0 }))))
	return r
end
function POSE.F7Choirmage(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.07 + (0.05 * sin(w))) }, { (1 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.7))), 0, (12 * sin((w + 0.9))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 2))), 0, ((-3) * sin(w)) })
		r.Orbs = T({ 0, 0, (0.05 * sin(w)) }, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (8 * sin(w)), 0, 2 })
		r.Orbs = T(nil, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.1) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (36 * d) })
		r.Orbs = T({ 0, 0, ((-0.8) * d) }, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.5, (-0.35), 1, 0 }), k(t, { 0, 0, 0.3, 0.2, 0.5, 0, 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.78, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-110), 0.44, (-118), 0.5, (-50), 0.78, (-12), 1, 0 }), 0, k(t, { 0, 0, 0.3, 18, 0.5, (-8), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-90), 0.44, (-98), 0.5, (-40), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-20), 0.5, 12, 1, 0 }) })
	r.Orbs = T({ 0, k(t, { 0, 0, 0.5, 0, 0.58, (-0.6), 1, 0 }), 0 }, { 0, 0, (t * 720) }, (1 + (0.25 * k(t, { 0, 0, 0.44, 1, 0.6, 0.6, 1, 0 }))))
	return r
end
function POSE.F7Duelist(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.04 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (5 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.5))), 0, (12 * sin((w + 0.8))) })
		r.ArmL = T(nil, { (5 * sin((w * 2))), 0, ((-9) * sin(((w * 2) + 0.5))) })
		r.ArmR = T(nil, { (5 * sin(((w * 2) + 1.6))), 0, (9 * sin((((w * 2) + 0.5) + 3.1))) })
		r.LegL = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin((w * 2))), 0, 0 })
		r.WingL = T(nil, { 0, ((-6) * sin(((w * 2) + 2))), (2 * sin((w * 2))) })
		r.WingR = T(nil, { 0, (6 * sin(((w * 2) + 2))), ((-2) * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.06 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (6 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, (-6) })
		r.ArmR = T(nil, { (14 * sin(w)), 0, 6 })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-14) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (14 * sin((w * 2))), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.7) * d) })
		r.Body = T(nil, { ((-56) * d), 0, (12 * d) })
		r.Head = T(nil, { ((-26) * d), 0, (22 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-44) * d), 0, (40 * d) })
		r.LegL = T(nil, { (34 * d), 0, (10 * d) })
		r.LegR = T(nil, { (26 * d), 0, ((-10) * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.28, 0.2, 0.5, (-1.0), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 20, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.28, 26, 0.38, 30, 0.5, (-26), 0.8, (-6), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.28, (-8), 0.5, 12, 1, 0 }), 0, k(t, { 0, 0, 0.28, (-14), 0.5, 12, 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.28, (-150), 0.38, (-160), 0.5, 30, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.28, 20, 0.5, (-40), 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.28, (-150), 0.4, (-160), 0.52, 30, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.28, (-20), 0.52, 40, 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.28, 10, 0.5, (-14), 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.28, (-30), 0.5, 12, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.28, 30, 0.5, (-12), 1, 0 }), 0 })
	return r
end
function POSE.F7Veilwarden(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.025 * sin((w * 2))) }, { (1 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (12 * sin((w + 0.3))) })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { (2 * sin(((w * 2) + 2))), 0, ((-2) * sin(w)) })
		r.Blades = T({ 0, 0, (0.06 * sin(w)) }, { (3 * sin(w)), 0, (4 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 3, 0, (3 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, 2 })
		r.LegL = T(nil, { (14 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-14) * sin(w)), 0, 0 })
		r.Blades = T({ 0, 0, (0.1 * sin((w * 2))) }, { 0, 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Body = T(nil, { ((-60) * d), 0, (10 * d) })
		r.Head = T(nil, { ((-26) * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-38) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (38 * d) })
		r.LegL = T(nil, { (26 * d), 0, (8 * d) })
		r.LegR = T(nil, { (22 * d), 0, ((-8) * d) })
		r.Blades = T({ 0, 0, ((-1.9) * d) }, { (70 * d), 0, 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.4), 0.8, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.55, 12, 0.8, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.55, 10, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.4, (-78), 0.55, (-30), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-24), 0.55, 10, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.4, (-78), 0.55, (-30), 1, 0 }), 0, k(t, { 0, 0, 0.3, 24, 0.55, (-10), 1, 0 }) })
	r.Blades = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.4, 0.5, 0.55, (-2.2), 0.8, (-0.7), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.55, (-0.2), 1, 0 }) }, { k(t, { 0, 0, 0.3, (-22), 0.4, (-26), 0.55, 70, 0.8, 24, 1, 0 }), 0, 0 }, (1 + (0.35 * k(t, { 0, 0, 0.4, 0, 0.55, 1, 0.8, 0.4, 1, 0 }))))
	return r
end

-- ===================================================================== sampling (template space: Roblox axes, metres)
local function toR(v)
	return Vector3.new(-v[1], v[3], v[2])
end
local function rotR(r)
	return CFrame.Angles(0, math.rad(r[3]), 0) * CFrame.Angles(0, 0, math.rad(r[2])) * CFrame.Angles(math.rad(-r[1]), 0, 0)
end

local ORDER = {}
for kind, rig in RIG do
	local list, done = {}, { Move = true }
	local left = true
	while left do
		left = false
		for name, node in rig do
			if not done[name] then
				if done[node[2] or "Move"] then
					done[name] = true
					table.insert(list, name)
				else
					left = true
				end
			end
		end
	end
	ORDER[kind] = list
end

-- Attack = the instant basic blow, Heavy = the move with a red warning on the ground
M.Markers = { Attack = 100, Attack_hit = 118, Heavy = 210, Heavy_go = 228, Heavy_dash = 228, Heavy_dash_end = 228, Heavy_end = 262 }
local HIT_T = { F7Dawnblade = 0.56, F7Skyarcher = 0.50, F7Bulwark = 0.56, F7Choirmage = 0.50, F7Duelist = 0.50, F7Veilwarden = 0.55 }
-- heavy move: { pose clip, pose time of the blow }
local HEAVY = {}

local function clipAt(kind, f)
	if f >= 210 then
		local h = HEAVY[kind] or { "attack", HIT_T[kind] }
		if f <= 228 then
			local u = math.clamp((f - 210) / 18, 0, 1)
			return h[1], h[2] * u
		end
		return h[1], min(1, h[2] + (1 - h[2]) * (f - 228) / 30)
	elseif f >= 150 then
		return "death", math.clamp((f - 150) / 34, 0, 1)
	elseif f >= 100 then
		local th = HIT_T[kind]
		if f < 118 then
			return "attack", th * (f - 100) / 18
		end
		return "attack", min(1, th + (1 - th) * (f - 118) / 18)
	elseif f >= 60 then
		return "walk", ((f - 60) % 24) / 24
	end
	return "idle", math.clamp((f - 1) / 47, 0, 1)
end

function M.Has(kind)
	return RIG[kind] ~= nil
end

function M.Sample(kind, f)
	local clip, t = clipAt(kind, f)
	local p = POSE[kind](clip, t)
	local rig = RIG[kind]
	local mv = p.Move or T()
	local lunge = toR({ mv[1][1], mv[1][2] * 0.55, mv[1][3] })
	local out = { Move = { pos = lunge, rot = rotR(mv[2]), s = Vector3.one, pivot = Vector3.zero } }
	for _, name in ORDER[kind] do
		local node = rig[name]
		local parent = out[node[2] or "Move"]
		local pose = p[name] or T()
		local pivot = toR(node[1])
		local lp = pivot - parent.pivot + toR(pose[1])
		local s = Vector3.new(pose[3][1], pose[3][3], pose[3][2])
		out[name] = {
			pos = parent.pos + parent.rot:VectorToWorldSpace(parent.s * lp),
			rot = parent.rot * rotR(pose[2]),
			s = parent.s * s,
			pivot = pivot,
		}
	end
	return out
end

-- ===================================================================== small hit effects (no neon, no lights)
local function bit(fx, size, color, cf, shape)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.SmoothPlastic
	p.Color = color
	p.Size = size
	p.Shape = shape or Enum.PartType.Block
	p.CFrame = cf
	p.Parent = fx
	return p
end
local function go(p, dur, goal, style, dir)
	TweenService:Create(p, TweenInfo.new(dur, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), goal):Play()
	task.delay(dur + 0.02, function()
		p:Destroy()
	end)
end
local function burst(fx, at, color, n, size, reach, up, shape, dur)
	for i = 1, n do
		local a = (i / n) * TAU + math.random()
		local d = Vector3.new(cos(a), 0, sin(a))
		local p = bit(fx, size, color, CFrame.new(at) * CFrame.Angles(math.random() * 3, math.random() * 3, 0), shape)
		go(p, dur or 0.35, { CFrame = CFrame.new(at + d * reach + Vector3.new(0, up * (0.4 + math.random()), 0))
			* CFrame.Angles(math.random() * 6, math.random() * 6, 0), Size = size * 0.15, Transparency = 0.6 })
	end
end
local function ring(fx, at, color, r, dur)
	local p = bit(fx, Vector3.new(0.08, 0.6, 0.6), color, CFrame.new(at) * CFrame.Angles(0, 0, math.rad(90)), Enum.PartType.Cylinder)
	p.Transparency = 0.35
	go(p, dur or 0.3, { Size = Vector3.new(0.05, r * 2, r * 2), Transparency = 1 })
end
local function slash(fx, a, b, color, width, dur)
	local d = b - a
	local p = bit(fx, Vector3.new(width, width * 0.35, 0.2), color, CFrame.lookAt(a, b))
	go(p, dur or 0.22, { Size = Vector3.new(width * 0.15, width * 0.1, d.Magnitude), CFrame = CFrame.lookAt(a + d * 0.5, b),
		Transparency = 0.7 })
end

local GOLD, AETH, IVORY = Color3.fromRGB(255, 214, 90), Color3.fromRGB(110, 255, 225), Color3.fromRGB(245, 238, 215)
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
