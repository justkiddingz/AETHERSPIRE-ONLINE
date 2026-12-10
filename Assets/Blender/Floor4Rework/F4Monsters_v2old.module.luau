-- Floor 4 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f4_rework_anim.py + f4_rework_moves.py, ported by tools/f4_to_luau.py) played in code,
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
RIG.F4Yetling = {
	Legs = { { 0, 0, 0.9 } },
	Body = { { 0, 0.05, 0.9 } },
	Head = { { 0, -0.02, 1.52 }, "Body" },
	ArmL = { { -0.26, 0, 1.45 }, "Body" },
	ArmR = { { 0.26, 0, 1.45 }, "Body" },
	Chain = { { 0.5, -0.3, 0.7 }, "Body" },
}
RIG.F4Frostquill = {
	Bar = { { 0, 0, 3.0 } },
	Strings = { { 0, 0, 3.0 } },
	Body = { { 0, 0, 1.5 } },
	Head = { { 0, 0, 1.9 }, "Body" },
	ArmL = { { -0.28, 0, 1.72 }, "Body" },
	ArmR = { { 0.28, 0, 1.72 }, "Body" },
	LegL = { { -0.12, 0, 1.1 }, "Body" },
	LegR = { { 0.12, 0, 1.1 }, "Body" },
	Needles = { { 0, -0.2, 1.4 } },
}
RIG.F4RimeElk = {
	Wheels = { { 0, 0, 0.55 } },
	Cart = { { 0, 0.05, 0.7 } },
	Ram = { { 0, 0.3, 1.25 }, "Cart" },
	Rider = { { 0, 0.9, 1.5 }, "Cart" },
	Banner = { { 0, 1.25, 1.3 }, "Cart" },
}
RIG.F4RimeWraith = {
	Legs = { { 0, 0, 0.62 } },
	Frame = { { 0, 0, 0.62 } },
	Glass = { { 0, 0, 1.55 }, "Frame" },
	Hands = { { 0, -0.05, 1.3 }, "Frame" },
	Snowball = { { 0, -0.95, 1.45 }, "Frame" },
}
RIG.F4Shardback = {
	Wheel = { { 0, 0, 0.0 } },
	Body = { { 0, 0, 1.6 }, "Wheel" },
	Chains = { { 0, 0, 1.1 }, "Wheel" },
}
RIG.F4GlacierBrute = {
	Legs = { { 0, 0.1, 1.7 } },
	Body = { { 0, 0.25, 1.8 } },
	Creel = { { 0, 0.82, 2.3 }, "Body" },
	Head = { { 0, -0.1, 3.3 }, "Body" },
	ArmL = { { -0.5, 0.1, 2.9 }, "Body" },
	ArmR = { { 0.5, 0.1, 2.9 }, "Body" },
	Sling = { { 0.9, -0.2, 3.7 }, "ArmR" },
}
local POSE = {}
function POSE.F4Yetling(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (7 * sin((w + 0.6))), 0, (9 * sin(w)) })
		r.ArmL = T(nil, { (6 * sin((w + 1))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin((w + 2))), 0, ((-3) * sin(w)) })
		r.Chain = T(nil, { (3 * sin((w + 2))), (2 * sin(w)), 0 })
		r.Legs = T(nil, { 0, 0, (1.5 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local p = {}
		p.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		p.Body = T(nil, { (4 + (2 * sin((w * 2)))), 0, (4 * sin(w)) })
		p.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		p.ArmL = T(nil, { ((-22) * sin(w)), 0, 4 })
		p.ArmR = T(nil, { (22 * sin(w)), 0, (-4) })
		p.Chain = T(nil, { (8 * sin((w * 2))), (5 * sin(w)), 0 })
		p.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return p
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (30 * d) })
		r.Chain = T(nil, { (30 * d), 0, 0 })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local up = k(t, { 0, 0, 0.3, 1, 0.42, 1, 0.52, 0, 0.7, 0.1, 1, 0 })
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.52, (-0.5), 0.7, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.42, (-16), 0.54, 26, 0.74, 8, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.54, 18, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 160, 0.54, (-70), 0.74, (-30), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-50), 1, 0 }), 0, 0 })
	r.Chain = T(nil, { k(t, { 0, 0, 0.3, 90, 0.44, 100, 0.54, (-62), 0.62, (-40), 0.8, 0, 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F4Frostquill(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (6 * sin((step(t, 8) * TAU))) })
		r.Head = T(nil, { (10 * sin((((step((t * 3), 6) * TAU) / 3) + 1))), 0, (22 * sin((step(t, 12) * TAU))) })
		r.ArmL = T(nil, { (8 * sin(((w * 2) + 1))), 0, ((-10) * sin((w * 2))) })
		r.ArmR = T(nil, { (8 * sin((w * 2))), 0, (10 * sin(((w * 2) + 1))) })
		r.Needles = T(nil, { 0, 0, (360 * t) })
		r.LegL = T(nil, { (10 * sin((w * 2))), 0, (3 * sin(w)) })
		r.LegR = T(nil, { (10 * sin(((w * 2) + 1.4))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.06 * abs(sin((w * 2)))) })
		r.Bar = T(nil, { 0, 0, (6 * sin(w)) })
		r.Body = T(nil, { 5, 0, (5 * sin((w * 2))) })
		r.Head = T(nil, { 0, 0, (14 * sin(((w * 2) + 1))) })
		r.ArmL = T(nil, { ((-30) * sin(w)), 0, (-10) })
		r.ArmR = T(nil, { (30 * sin(w)), 0, 10 })
		r.LegL = T(nil, { ((-32) * sin(w)), 0, 0 })
		r.LegR = T(nil, { (32 * sin(w)), 0, 0 })
		r.Needles = T(nil, { 0, 0, (360 * t) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.7) * d) })
		r.Bar = T({ 0, 0, (0.3 * d) }, { (30 * d), 0, (40 * d) })
		r.Body = T(nil, { (60 * d), 0, (20 * d) })
		r.Head = T(nil, { (40 * d), 0, (40 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-60) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (60 * d) })
		r.LegL = T(nil, { (20 * d), 0, ((-10) * d) })
		r.LegR = T(nil, { ((-30) * d), 0, (20 * d) })
		r.Needles = T(nil, { 0, 0, (200 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.2, 0.5, 0, 1, 0 }) })
	r.Bar = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-22), 0.75, 4, 1, 0 }), 0, 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-22), 0.76, 0, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-120), 0.75, (-60), 1, 0 }), 0, (-12) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-120), 0.75, (-60), 1, 0 }), 0, 12 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-10), 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-10), 1, 0 }), 0, 0 })
	r.Needles = T(nil, { 0, 0, ((360 * t) * 3) }, (1 + (0.3 * arc(t, 0.3, 0.6))))
	return r
end
function POSE.F4RimeElk(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Cart = T({ 0, 0, (0.012 * sin((w * 4))) }, { (0.8 * sin((w * 2))), (0.8 * sin(w)), 0 })
		r.Ram = T(nil, { (2.5 * sin(((w * 2) + 1))), 0, (1.2 * sin(w)) })
		r.Rider = T(nil, { (2 * sin((w * 2))), 0, (6 * sin((w + 0.5))) }, sq((0.01 * sin((w * 2)))))
		r.Banner = T(nil, { (6 * sin(((w * 2) + 1))), (5 * sin((w * 3))), (8 * sin((w + 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Cart = T({ 0, 0, (0.03 * abs(sin((w * 4)))) }, { (1.5 * sin((w * 4))), (1.5 * sin((w * 2))), 0 })
		r.Ram = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Rider = T(nil, { (3 * sin(((w * 4) + 1))), 0, (5 * sin(w)) })
		r.Banner = T(nil, { (8 * sin(((w * 2) + 1))), (6 * sin((w * 3))), (10 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Cart = T(nil, { ((-10) * d), (55 * d), 0 })
		r.Ram = T(nil, { (25 * d), 0, (20 * d) })
		r.Rider = T({ 0, 0, (0.2 * d) }, { (60 * d), 0, (40 * d) })
		r.Banner = T(nil, { (70 * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.6, 0.5, 0.7, 0.58, (-1.2), 0.78, (-1.0), 1, 0 }), 0 })
	r.Cart = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, 8, 0.58, (-6), 0.8, 0, 1, 0 }), 0, 0 })
	r.Ram = T(nil, { k(t, { 0, 0, 0.3, 10, 0.5, 12, 0.58, (-14), 0.8, 0, 1, 0 }), 0, 0 })
	r.Rider = T(nil, { k(t, { 0, 0, 0.3, 12, 0.5, 14, 0.58, (-22), 0.8, 0, 1, 0 }), 0, 0 })
	r.Banner = T(nil, { k(t, { 0, 0, 0.5, 10, 0.62, (-40), 1, 0 }), 0, (10 * sin((w * 3))) })
	return r
end
function POSE.F4RimeWraith(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Frame = T({ 0, 0, (0.01 * sin((w * 4))) }, { (1.5 * sin((w * 2))), (3 * sin(w)), 0 })
		r.Glass = T(nil, nil, { 1, (1 + (0.01 * sin((w * 3)))), (1 + (0.015 * sin((w * 2)))) })
		r.Hands = T({ 0, ((-0.04) * sin((w * 2))), (0.04 * sin(((w * 2) + 1))) }, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Snowball = T({ 0, 0, (0.06 * sin(((w * 2) + 1))) }, nil, (1 + (0.05 * sin((w * 4)))))
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * sin((w * 2))) })
		r.Frame = T(nil, { 4, (3 * sin(w)), (4 * sin(w)) })
		r.Glass = T(nil, nil, { 1, (1 + (0.01 * sin((w * 3)))), 1 })
		r.Legs = T(nil, { 0, 0, (8 * sin((w * 2))) })
		r.Hands = T(nil, { (10 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Snowball = T({ 0, 0, (0.04 * sin((w * 4))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Frame = T(nil, { (70 * d), 0, (15 * d) })
		r.Glass = T(nil, nil, { 1, 1, (1 - (0.7 * d)) })
		r.Legs = T(nil, { 0, 0, (20 * d) })
		r.Hands = T(nil, { ((-50) * d), 0, (30 * d) })
		r.Snowball = T(nil, nil, (1 - (0.9 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.25), 1, 0 }), 0 })
	r.Frame = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.76, 0, 1, 0 }), 0, 0 })
	r.Glass = T(nil, nil, { 1, 1, 1 })
	r.Hands = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.5, (-0.5), 0.76, (-0.1), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.5, 0.15, 1, 0 }) }, { k(t, { 0, 0, 0.3, 30, 0.5, (-50), 1, 0 }), 0, 0 })
	r.Snowball = T({ 0, k(t, { 0, 0, 0.3, 0.45, 0.5, (-0.7), 0.52, (-0.7), 1, 0 }), 0 }, nil, k(t, { 0, 1, 0.3, 1.15, 0.5, 1.2, 0.52, 0.05, 0.8, 0.05, 1, 1 }))
	return r
end
function POSE.F4Shardback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Wheel = T(nil, { (1.5 * sin((w * 2))), 0, (2.5 * sin(w)) })
		r.Body = T(nil, { (5 * sin((w + 0.5))), 0, (4 * sin((w * 2))) })
		r.Chains = T(nil, { (3 * sin(((w * 2) + 1))), 0, (5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Wheel = T(nil, { (3 * sin((w * 2))), (6 * sin(w)), (8 * sin(w)) })
		r.Body = T(nil, { 6, 0, (6 * sin((w * 2))) })
		r.Chains = T(nil, { (10 * sin((w * 2))), 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Wheel = T(nil, { (70 * d), (15 * d), 0 })
		r.Body = T(nil, { (30 * d), 0, (20 * d) })
		r.Chains = T(nil, { ((-40) * d), 0, (30 * d) })
		return r
	end
	local spin = k(t, { 0, 0, 0.3, (-40), 0.55, 540, 0.8, 720, 1, 720 })
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.55, (-1.1), 0.8, (-0.8), 1, 0 }), 0 })
	r.Wheel = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.55, 12, 1, 0 }), 0, spin })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 16, 0.55, (-10), 1, 0 }), 0, 0 })
	r.Chains = T(nil, { k(t, { 0, 0, 0.3, 20, 0.55, (-30), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4GlacierBrute(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Legs = T(nil, { 0, 0, (0.8 * sin(w)) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Creel = T(nil, { (2 * sin(((w * 2) + 1))), 0, (2 * sin(w)) })
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (14 * sin((w + 0.3))) })
		r.ArmL = T(nil, { (1.0 * sin((w * 2))), 0, (0.8 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin((w * 2))), 0, ((-3) * sin(w)) })
		r.Sling = T(nil, { (6 * sin(((w * 2) + 1))), (4 * sin((w * 2))), (8 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Legs = T(nil, { 0, 0, (4 * sin(w)) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Creel = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-18) * sin(w)), 0, 4 })
		r.ArmR = T(nil, { (12 * sin(w)), 0, (-4) })
		r.Sling = T(nil, { (8 * sin((w * 2))), 0, (10 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		r.Body = T(nil, { (75 * d), 0, (10 * d) })
		r.Creel = T(nil, { (20 * d), 0, (30 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Sling = T(nil, { (40 * d), 0, 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.52, (-0.35), 0.76, (-0.2), 1, 0 }), 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-18), 0.54, 22, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 14, 0.54, (-12), 1, 0 }) })
	r.Creel = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 10, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 30, 0.54, (-60), 1, 0 }), 0, 8 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 140, 0.42, 160, 0.54, (-40), 0.76, (-20), 1, 0 }), 0, 0 })
	r.Sling = T(nil, { k(t, { 0, 0, 0.3, 70, 0.42, 90, 0.54, (-80), 0.7, (-30), 1, 0 }), 0, 0 }, k(t, { 0, 1, 0.54, 1, 0.56, 0.2, 0.85, 0.2, 1, 1 }))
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
local HIT_T = { F4Yetling = 0.52, F4Frostquill = 0.50, F4RimeElk = 0.55, F4RimeWraith = 0.50, F4Shardback = 0.55, F4GlacierBrute = 0.52 }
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
