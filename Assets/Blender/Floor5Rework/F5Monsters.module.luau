-- Floor 5 monsters v3 (2026-12-10: Ashmole, Cinderspine, Basalt Ram, Lavafin, Slag Titan, Crucible Wisp): Blender preview poses (Assets/Blender/scripts/f5_rework_anim_v3.py + f5_rework_moves_v3.py, ported by tools/f5v3_to_luau.py),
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
RIG.F5Ashmole = {
	Body = { { 0, 0.4, 0.9 } },
	Head = { { 0, -0.4, 0.95 }, "Body" },
	Jaw = { { 0, -0.7, 0.6 }, "Head" },
	Tail = { { 0, 1.05, 0.72 }, "Body" },
	ArmL = { { -0.65, -0.1, 1.15 }, "Body" },
	ArmR = { { 0.65, -0.1, 1.15 }, "Body" },
	LegL = { { -0.45, 0.85, 0.85 }, "Body" },
	LegR = { { 0.45, 0.85, 0.85 }, "Body" },
}
RIG.F5Cinderspine = {
	Body = { { 0, 0.1, 1.2 } },
	Head = { { 0, -0.3, 1.8 }, "Body" },
	Tail = { { 0, 0.6, 1.0 }, "Body" },
	ArmL = { { -0.3, -0.1, 1.7 }, "Body" },
	ArmR = { { 0.3, -0.1, 1.7 }, "Body" },
	LegL = { { -0.22, 0.45, 1.05 }, "Body" },
	LegR = { { 0.22, 0.45, 1.05 }, "Body" },
}
RIG.F5Basaltram = {
	Body = { { 0, 0.3, 1.3 } },
	Head = { { 0, -0.55, 1.35 }, "Body" },
	Tail = { { 0, 1.0, 1.2 }, "Body" },
	Leg0L = { { -0.55, 0.75, 1.15 }, "Body" },
	Leg0R = { { 0.55, 0.75, 1.15 }, "Body" },
	Leg1L = { { -0.55, -0.35, 1.15 }, "Body" },
	Leg1R = { { 0.55, -0.35, 1.15 }, "Body" },
}
RIG.F5Lavafin = {
	Body = { { 0, 0.8, 0.62 } },
	Head = { { 0, -0.75, 0.62 }, "Body" },
	Tail = { { 0, 2.45, 0.95 }, "Body" },
	Leg0L = { { -0.38, -0.25, 0.6 }, "Body" },
	Leg0R = { { 0.38, -0.25, 0.6 }, "Body" },
	Leg1L = { { -0.38, 1.2, 0.6 }, "Body" },
	Leg1R = { { 0.38, 1.2, 0.6 }, "Body" },
}
RIG.F5Slagtitan = {
	Body = { { 0, 0, 1.75 } },
	Head = { { 0, -0.1, 3.3 }, "Body" },
	ArmR = { { 0.95, 0, 3.05 }, "Body" },
	ArmL = { { -0.95, 0, 3.05 }, "Body" },
	LegL = { { -0.42, 0, 1.55 } },
	LegR = { { 0.42, 0, 1.55 } },
}
RIG.F5Crucible = {
	Body = { { 0, 0, 2.7 } },
	Head = { { 0, 0, 3.0 }, "Body" },
	Arm = { { 0, 0, 2.3 }, "Body" },
	Tail = { { 0, 0, 2.3 }, "Body" },
}
local POSE = {}
function POSE.F5Ashmole(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2.5 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (7 * sin(((w * 4) + 0.6))), 0, (22 * sin((w + 0.4))) })
		r.Jaw = T(nil, { (3 + (3 * sin(((w * 4) + 1)))), 0, 0 })
		r.ArmL = T(nil, { k(t, { 0, 0, 0.25, (-16), 0.5, 0, 1, 0 }), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { k(t, { 0, 0, 0.55, 0, 0.8, (-16), 1, 0 }), 0, ((-3) * sin(w)) })
		r.LegL = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 1.4))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (5 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (10 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (26 * sin(w)), 0, (-3) })
		r.LegL = T(nil, { (22 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-22) * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (20 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.45) * d) })
		r.Body = T(nil, { (18 * d), (8 * d), (6 * d) })
		r.Head = T(nil, { (38 * d), 0, (20 * d) })
		r.Jaw = T(nil, { (22 * d), 0, 0 })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-36) * d) })
		r.ArmR = T(nil, { ((-24) * d), 0, (36 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (26 * d), 0, ((-8) * d) })
		r.Tail = T(nil, { 0, 0, (36 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.55, (-0.7), 0.78, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.55, 16, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-20), 0.55, 28, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.3, 5, 0.5, 34, 0.7, 8, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 50, 0.4, 58, 0.55, (-52), 0.78, (-14), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 50, 0.44, 58, 0.58, (-52), 0.8, (-14), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.55, 8, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.55, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 18, 0.55, (-20), 1, 0 }) })
	return r
end
function POSE.F5Cinderspine(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (3 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.025 * sin((w * 2)))))
		r.Head = T(nil, { (6 * sin(((w * 3) + 0.5))), 0, (24 * sin((w + 0.2))) })
		r.ArmL = T(nil, { (8 * sin(((w * 3) + 1))), 0, (6 * sin((w * 2))) })
		r.ArmR = T(nil, { (8 * sin(((w * 3) + 3))), 0, ((-6) * sin((w * 2))) })
		r.LegL = T(nil, { (3 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-3) * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { (6 * sin((w * 2))), 0, (22 * sin((w + 0.8))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-4), 0, (10 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-20) * sin(w)), 0, 4 })
		r.ArmR = T(nil, { (20 * sin(w)), 0, (-4) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (22 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.9) * d) })
		r.Body = T(nil, { ((-70) * d), 0, (8 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.LegL = T(nil, { (40 * d), 0, (10 * d) })
		r.LegR = T(nil, { (30 * d), 0, ((-10) * d) })
		r.Tail = T(nil, { ((-20) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.5, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 16, 0.45, 18, 0.5, (-14), 0.78, (-4), 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.08, 0.5, (-0.05), 1, 0 })))
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 14, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, (-4), 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, (-4), 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 26, 0.5, (-18), 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Basaltram(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.03 * sin((w * 2)))))
		r.Head = T(nil, { k(t, { 0, 0, 0.3, 12, 0.55, 12, 0.8, (-4), 1, 0 }), 0, (8 * sin(w)) })
		r.Leg0L = T(nil, { k(t, { 0, 0, 0.6, 0, 0.7, (-26), 0.85, 12, 1, 0 }), 0, 0 })
		r.Leg0R = T(nil, { 0, 0, 0 })
		r.Leg1L = T(nil, { 0, 0, 0 })
		r.Leg1R = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (20 * sin(((w * 2) + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (5 * sin(((w * 2) + 1))), 0, (8 * sin(w)) })
		r.Leg0L = T(nil, { (24 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (24 * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (16 * sin((w + 1))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Body = T(nil, { (6 * d), (70 * d), (6 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Leg0L = T(nil, { 0, 0, (30 * d) })
		r.Leg0R = T(nil, { 0, 0, ((-30) * d) })
		r.Leg1L = T(nil, { 0, 0, (36 * d) })
		r.Leg1R = T(nil, { 0, 0, ((-36) * d) })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.5, 0.52, (-1.1), 0.78, (-0.5), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 14, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.52, 38, 0.78, 10, 1, 0 }), 0, 0 })
	r.Leg0L = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-16), 1, 0 }), 0, 0 })
	r.Leg0R = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-16), 1, 0 }), 0, 0 })
	r.Leg1L = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 10, 1, 0 }), 0, 0 })
	r.Leg1R = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 10, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 16, 0.52, (-16), 1, 0 }) })
	return r
end
function POSE.F5Lavafin(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (7 * sin(w)) })
		r.Head = T(nil, { (5 * sin(((w * 2) + 0.7))), 0, (16 * sin((w + 0.9))) })
		r.Leg0L = T(nil, { (6 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-6) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-6) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (6 * sin(w)), 0, 0 })
		r.Tail = T(nil, { (10 * sin((w * 2))), 0, (14 * sin((w + 1.6))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (12 * sin(w)) })
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (14 * sin((w + 1.5))) })
		r.Leg0L = T(nil, { (24 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (24 * sin(w)), 0, 0 })
		r.Tail = T(nil, { (8 * sin((w * 2))), 0, (20 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { (10 * d), (90 * d), (12 * d) })
		r.Head = T(nil, { (30 * d), 0, (30 * d) })
		r.Leg0L = T(nil, { 0, 0, (30 * d) })
		r.Leg0R = T(nil, { 0, 0, ((-30) * d) })
		r.Leg1L = T(nil, { 0, 0, (30 * d) })
		r.Leg1R = T(nil, { 0, 0, ((-30) * d) })
		r.Tail = T(nil, { ((-40) * d), 0, (24 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.1), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 14, 0.5, (-10), 0.78, (-2), 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.5, 22, 0.78, 6, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 20, 1, 0 }), 0, 0 })
	r.Leg0L = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.5, 6, 1, 0 }), 0, 0 })
	r.Leg0R = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.5, 6, 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Slagtitan(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (18 * sin((w + 0.5))) })
		r.ArmR = T(nil, { k(t, { 0, 0, 0.35, (-22), 0.55, (-22), 0.75, 4, 1, 0 }), 0, (2 * sin(w)) })
		r.ArmL = T(nil, { (6 * sin(((w * 3) + 1))), 0, (5 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.07 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 2, 0, (5 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (6 * sin((w + 1))) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-2) })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 3 })
		r.LegL = T(nil, { (20 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-20) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (22 * d) })
		r.ArmR = T(nil, { ((-50) * d), 0, (34 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.LegL = T(nil, { (24 * d), 0, (8 * d) })
		r.LegR = T(nil, { (20 * d), 0, ((-8) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.56, (-0.9), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-20), 0.56, 22, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.56, (-8), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.56, 16, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-120), 0.44, (-135), 0.56, 40, 0.8, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 30, 0.56, (-24), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.56, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 8, 0.56, (-10), 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Crucible(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.22 * sin(w)) })
		r.Body = T(nil, { (3 * sin((w + 0.6))), (3 * sin((w + 1.5))), (6 * sin(w)) }, sq((0.03 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (18 * sin((w + 0.3))) })
		r.Arm = T(nil, { (14 * sin((w * 2))), (8 * sin(((w * 2) + 1))), (10 * sin((w + 1))) })
		r.Tail = T(nil, { (14 * sin(((w * 2) + 3.1))), (8 * sin(((w * 2) + 4))), (10 * sin((w + 4))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.2 * sin((w * 2))) })
		r.Body = T(nil, { 6, (4 * sin(w)), (6 * sin(w)) })
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (14 * sin((w + 1))) })
		r.Arm = T(nil, { (20 * sin((w * 2))), (8 * sin(((w * 2) + 1))), (10 * sin(w)) })
		r.Tail = T(nil, { (20 * sin(((w * 2) + 3.1))), (8 * sin(((w * 2) + 4))), (10 * sin((w + 3))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.7) * d) })
		r.Body = T(nil, { (24 * d), (18 * d), (12 * d) }, sq(((-0.25) * d)))
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Arm = T(nil, { (50 * d), (20 * d), (30 * d) })
		r.Tail = T(nil, { ((-50) * d), (20 * d), ((-30) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.5, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.5, 0.0, 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 16, 0.78, 4, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.1, 0.5, (-0.06), 1, 0 })))
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 20, 1, 0 }), 0, 0 })
	r.Arm = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.5, 40, 0.78, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 28, 0.5, (-40), 0.78, (-8), 1, 0 }), 0, 0 })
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
local HIT_T = { F5Ashmole = 0.55, F5Cinderspine = 0.50, F5Basaltram = 0.52, F5Lavafin = 0.50, F5Slagtitan = 0.56, F5Crucible = 0.50 }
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

local FIRE, EMB, ASHC = Color3.fromRGB(255, 120, 30), Color3.fromRGB(255, 205, 90), Color3.fromRGB(90, 84, 88)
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
