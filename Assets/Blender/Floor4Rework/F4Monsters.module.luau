-- Floor 4 monsters v8 (2026-12-09: Hoarstalker, Rimeback, Tuskmaw, Rimecrane, Drift Wyrm, Gloomwing): the Blender preview poses (Assets/Blender/scripts/f4_rework_anim.py + f4_rework_moves.py, ported by tools/f4_to_luau.py) played in code,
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
RIG.F4Hoarstalker = {
	Body = { { 0, 0.5, 1.6 } },
	Head = { { 0, -0.25, 2.2 }, "Body" },
	Jaw = { { 0, -1.05, 2.5 }, "Head" },
	Tail = { { 0, 0.55, 1.3 }, "Body" },
	ArmL = { { -0.6, -0.12, 2.18 }, "Body" },
	ArmR = { { 0.6, -0.12, 2.18 }, "Body" },
	LegL = { { -0.28, 0.48, 1.4 }, "Body" },
	LegR = { { 0.28, 0.48, 1.4 }, "Body" },
}
RIG.F4Rimeback = {
	Body = { { 0, 0, 0.8 } },
	ClawL = { { -0.95, -0.65, 0.85 }, "Body" },
	ClawR = { { 0.95, -0.55, 0.85 }, "Body" },
	Leg0L = { { -0.95, -0.27999999999999997, 0.68 }, "Body" },
	Leg0R = { { 0.95, -0.27999999999999997, 0.68 }, "Body" },
	Leg1L = { { -0.95, 0.12000000000000002, 0.68 }, "Body" },
	Leg1R = { { 0.95, 0.12000000000000002, 0.68 }, "Body" },
	Leg2L = { { -0.95, 0.52, 0.68 }, "Body" },
	Leg2R = { { 0.95, 0.52, 0.68 }, "Body" },
}
RIG.F4Tuskmaw = {
	Body = { { 0, 0.1, 1.0 } },
	Head = { { 0, -0.3, 2.5 }, "Body" },
	Jaw = { { 0, -0.5, 2.45 }, "Head" },
	ArmL = { { -1.0, 0.0, 2.3 }, "Body" },
	ArmR = { { 1.0, 0.0, 2.3 }, "Body" },
	LegL = { { -0.46, 0.05, 1.1 } },
	LegR = { { 0.46, 0.05, 1.1 } },
}
RIG.F4Rimecrane = {
	Body = { { 0, 0.1, 1.6 } },
	Head = { { 0, -0.4, 1.95 }, "Body" },
	Tail = { { 0, 0.78, 1.55 }, "Body" },
	WingL = { { -0.45, -0.05, 2.0 }, "Body" },
	WingR = { { 0.45, -0.05, 2.0 }, "Body" },
	LegL = { { -0.25, 0.25, 1.5 } },
	LegR = { { 0.25, 0.25, 1.5 } },
}
RIG.F4Driftwyrm = {
	Body = { { 0, 1.3, 0.6 } },
	Head = { { 0, -0.6, 1.3 }, "Body" },
	Tail = { { 0, 3.0, 0.1 }, "Body" },
	ArmL = { { -0.5, -0.45, 1.25 }, "Body" },
	ArmR = { { 0.5, -0.45, 1.25 }, "Body" },
}
RIG.F4Gloomwing = {
	Body = { { 0, 0, 1.5 } },
	Head = { { 0, -0.2, 2.6 }, "Body" },
	WingL = { { -0.22, 0.05, 2.3 }, "Body" },
	WingR = { { 0.22, 0.05, 2.3 }, "Body" },
	LegL = { { -0.1, -0.1, 1.95 }, "Body" },
	LegR = { { 0.1, -0.1, 1.95 }, "Body" },
}
local POSE = {}
function POSE.F4Hoarstalker(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin(((w * 2) + 0.8))), 0, (16 * sin(w)) })
		r.Jaw = T(nil, { (3 + (3 * sin(((w * 2) + 1)))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (12 * sin((w + 1.2))) })
		r.ArmL = T(nil, { (5 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin((w * 2))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { (1.5 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 2))) })
		r.ArmL = T(nil, { ((-22) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (22 * sin(w)), 0, (-2) })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.75) * d) })
		r.Body = T(nil, { (20 * d), (6 * d), (8 * d) })
		r.Head = T(nil, { (40 * d), 0, (25 * d) })
		r.Jaw = T(nil, { (20 * d), 0, 0 })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		r.LegL = T(nil, { (45 * d), 0, (10 * d) })
		r.LegR = T(nil, { (40 * d), 0, ((-10) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.5, (-0.45), 0.76, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 0.76, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.5, 34, 0.76, 8, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.3, 4, 0.46, 34, 0.62, 10, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Rimeback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { sin((w * 2)), (1.2 * sin(w)), (1.5 * sin(w)) })
		r.ClawL = T({ 0, ((-0.03) * sin((w * 2))), 0 }, { (3 * sin(((w * 2) + 1))), 0, (4 * sin(w)) })
		r.ClawR = T(nil, { (5 * sin(((w * 4) + 0.5))), 0, (8 * sin((w * 2))) })
		r.Leg0L = T(nil, { 0, (4 * sin(((w * 3) + 0))), (3 * sin((w * 3))) })
		r.Leg0R = T(nil, { 0, (4 * sin(((w * 3) + 2.4))), (3 * sin(((w * 3) + 2.4))) })
		r.Leg1L = T(nil, { 0, (4 * sin(((w * 3) + 1.7))), (3 * sin(((w * 3) + 1.7))) })
		r.Leg1R = T(nil, { 0, (4 * sin(((w * 3) + 4.1))), (3 * sin(((w * 3) + 4.1))) })
		r.Leg2L = T(nil, { 0, (4 * sin(((w * 3) + 3.4))), (3 * sin(((w * 3) + 3.4))) })
		r.Leg2R = T(nil, { 0, (4 * sin(((w * 3) + 5.8))), (3 * sin(((w * 3) + 5.8))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 3)))) })
		r.Body = T(nil, { sin((w * 3)), (2 * sin((w * 3))), (2 * sin(w)) })
		r.ClawL = T(nil, { ((-4) * sin((w * 3))), 0, (4 * sin(w)) })
		r.ClawR = T(nil, { (4 * sin(((w * 3) + 1))), 0, ((-4) * sin(w)) })
		r.Leg0L = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg0R = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		r.Leg1L = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		r.Leg1R = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg2L = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg2R = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, (0.5 * d) })
		r.Body = T(nil, { (6 * d), (170 * d), (10 * d) })
		r.ClawL = T(nil, { ((-30) * d), 0, (25 * d) })
		r.ClawR = T(nil, { ((-20) * d), 0, ((-25) * d) })
		r.Leg0L = T(nil, { 0, (40 * d), (30 * d) })
		r.Leg0R = T(nil, { 0, ((-40) * d), ((-30) * d) })
		r.Leg1L = T(nil, { 0, (44 * d), (30 * d) })
		r.Leg1R = T(nil, { 0, ((-44) * d), ((-30) * d) })
		r.Leg2L = T(nil, { 0, (40 * d), (30 * d) })
		r.Leg2R = T(nil, { 0, ((-40) * d), ((-30) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.52, (-0.7), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.52, 10, 1, 0 }), 0, 0 })
	r.ClawL = T(nil, { k(t, { 0, 0, 0.3, (-45), 0.42, (-52), 0.52, 38, 0.78, 12, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.52, (-10), 1, 0 }) })
	r.ClawR = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 14, 1, 0 }), 0, k(t, { 0, 0, 0.3, 25, 0.52, (-22), 0.78, 0, 1, 0 }) })
	r.Leg0L = T(nil, { 0, k(t, { 0, 0, 0.3, 8, 0.52, (-6), 1, 0 }), 0 })
	r.Leg0R = T(nil, { 0, k(t, { 0, 0, 0.3, (-8), 0.52, 6, 1, 0 }), 0 })
	return r
end
function POSE.F4Tuskmaw(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (1.5 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (8 * sin(w)) })
		r.Jaw = T(nil, { (2 + (2 * sin((w * 2)))), 0, 0 })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, sin(w) })
		r.ArmR = T(nil, { ((-3) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { sin(w), 0, 0 })
		r.LegR = T(nil, { (-sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.07 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + (1.5 * sin((w * 2)))), 0, (4 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (6 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.ArmL = T(nil, { ((-20) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (8 * sin(w)), 0, (-2) })
		r.LegL = T(nil, { (18 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-18) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.6) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (25 * d), 0, (20 * d) })
		r.Jaw = T(nil, { (25 * d), 0, 0 })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-25) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (35 * d) })
		r.LegL = T(nil, { (30 * d), 0, (6 * d) })
		r.LegR = T(nil, { (24 * d), 0, ((-6) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.55, (-0.5), 0.78, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-14), 0.42, (-16), 0.55, 20, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, 8, 0.55, (-8), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-12), 0.55, 18, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.32, 8, 0.55, 30, 0.8, 6, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-60), 0.42, (-72), 0.55, 70, 0.78, 28, 1, 0 }), 0, k(t, { 0, 0, 0.32, 6, 0.55, (-10), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, 20, 0.55, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-8), 0.55, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 6, 0.55, (-8), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Rimecrane(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Head = T(nil, { (6 * sin(((w * 2) + 0.6))), 0, (22 * sin((w + 0.3))) })
		r.WingL = T(nil, { 0, 0, ((3 * sin((w * 2))) + 2) })
		r.WingR = T(nil, { 0, 0, (((-3) * sin(((w * 2) + 0.3))) - 2) })
		r.Tail = T(nil, { (4 * sin((w * 2))), 0, (5 * sin(w)) })
		r.LegL = T(nil, { (2 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (10 * sin(((w * 2) + 1.2))), 0, (8 * sin((w + 1))) })
		r.WingL = T(nil, { 0, 0, ((4 * sin((w * 2))) + 3) })
		r.WingR = T(nil, { 0, 0, (((-4) * sin(((w * 2) + 0.4))) - 3) })
		r.Tail = T(nil, { (6 * sin((w * 2))), 0, (6 * sin(w)) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.85) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (40 * d), 0, (30 * d) })
		r.WingL = T(nil, { 0, (25 * d), (70 * d) })
		r.WingR = T(nil, { 0, ((-25) * d), ((-70) * d) })
		r.Tail = T(nil, { ((-20) * d), 0, (15 * d) })
		r.LegL = T(nil, { (50 * d), 0, (8 * d) })
		r.LegR = T(nil, { (44 * d), 0, ((-8) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.3), 0.76, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.5, 10, 0.76, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.5, 38, 0.76, 10, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, 18, 0.5, 6, 1, 0 }), k(t, { 0, 0, 0.3, 55, 0.5, 40, 0.8, 8, 1, 0 }) })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, (-18), 0.5, (-6), 1, 0 }), k(t, { 0, 0, 0.3, (-55), 0.5, (-40), 0.8, (-8), 1, 0 }) })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 12, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 6, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 6, 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Driftwyrm(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.04 * sin(w)) }, { (2.5 * sin(w)), 0, (2 * sin((w * 2))) })
		r.Head = T(nil, { (7 * sin((w + 0.5))), 0, (10 * sin((w * 2))) })
		r.Tail = T(nil, { (3 * sin((w * 2))), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 * sin((w * 2))), 0, (8 * sin(w)) })
		r.Head = T(nil, { (6 * sin(((w * 2) + 1))), 0, (10 * sin((w + 1.5))) })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 2))) })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (26 * sin(w)), 0, (-2) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.1) * d) })
		r.Body = T(nil, { (14 * d), (22 * d), (6 * d) })
		r.Head = T(nil, { (50 * d), 0, (20 * d) })
		r.Tail = T(nil, { 0, 0, (50 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.52, (-0.8), 0.78, (-0.45), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.42, (-26), 0.52, 14, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-20), 0.52, 34, 0.78, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-10), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 28, 0.52, (-38), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 28, 0.52, (-38), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Gloomwing(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.12 * sin(((w * 3) + 0.5))) }, { (3 * sin((w * 3))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 3) + 1))), 0, (8 * sin(w)) })
		r.WingL = T(nil, { 0, (22 * sin((w * 3))), (3 * sin((w * 3))) })
		r.WingR = T(nil, { 0, ((-22) * sin((w * 3))), ((-3) * sin((w * 3))) })
		r.LegL = T(nil, { (6 * sin(((w * 3) + 1))), (4 * sin(w)), 0 })
		r.LegR = T(nil, { (6 * sin(((w * 3) + 1.4))), ((-4) * sin(w)), 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Body = T({ 0, 0, (0.14 * sin((w * 3))) }, { 5, 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 3) + 1))), 0, (8 * sin(w)) })
		r.WingL = T(nil, { 0, (28 * sin((w * 3))), (3 * sin((w * 3))) })
		r.WingR = T(nil, { 0, ((-28) * sin((w * 3))), ((-3) * sin((w * 3))) })
		r.LegL = T(nil, { (14 * sin(((w * 3) + 1))), (4 * sin(w)), 0 })
		r.LegR = T(nil, { (14 * sin(((w * 3) + 1.4))), ((-4) * sin(w)), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (30 * d), (50 * d), (10 * d) })
		r.Head = T(nil, { (40 * d), 0, (20 * d) })
		r.WingL = T(nil, { 0, (75 * d), (15 * d) })
		r.WingR = T(nil, { 0, ((-45) * d), ((-25) * d) })
		r.LegL = T(nil, { (30 * d), (10 * d), 0 })
		r.LegR = T(nil, { (24 * d), ((-10) * d), 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.5, (-0.35), 0.76, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 16, 0.76, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 22, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.18, (-34), 0.3, (-40), 0.46, 52, 0.6, 20, 0.8, 36, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.18, 34, 0.3, 40, 0.46, (-52), 0.6, (-20), 0.8, (-36), 1, 0 }), 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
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
local HIT_T = { F4Hoarstalker = 0.50, F4Rimeback = 0.52, F4Tuskmaw = 0.55, F4Rimecrane = 0.50, F4Driftwyrm = 0.52, F4Gloomwing = 0.50 }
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

local ICE, ICE2, SNOW = Color3.fromRGB(150, 215, 255), Color3.fromRGB(205, 232, 255), Color3.fromRGB(242, 248, 255)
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
