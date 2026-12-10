-- Floor 5 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f5_rework_anim.py + f5_rework_moves.py, ported by tools/f5_to_luau.py) played in code,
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
RIG.F5Kilnback = {
	Legs = { { 0, 0, 0.85 } },
	Body = { { 0, 0, 0.9 } },
	Chimney = { { 0.1, 0.15, 2.3 }, "Body" },
	ArmL = { { -0.55, 0, 1.8 }, "Body" },
	ArmR = { { 0.55, 0, 1.8 }, "Body" },
}
RIG.F5Sparkwright = {
	Legs = { { 0, 0, 0.95 } },
	Body = { { 0, 0, 0.9 } },
	Pack = { { 0, 0.36, 1.05 }, "Body" },
	Head = { { 0, -0.03, 1.75 }, "Body" },
	ArmL = { { -0.27, 0, 1.5 }, "Body" },
	ArmR = { { 0.27, 0, 1.5 }, "Body" },
	Gun = { { 0, -0.47, 1.35 }, "Body" },
}
RIG.F5LadleKnight = {
	Legs = { { 0, 0, 1.15 } },
	Body = { { 0, 0, 1.15 } },
	Head = { { 0, -0.02, 2.05 }, "Body" },
	ArmL = { { -0.5, 0, 2.0 }, "Body" },
	ArmR = { { 0.5, 0, 2.0 }, "Body" },
}
RIG.F5FurnaceLantern = {
	Frame = { { 0, 0, 1.6 } },
	Ring = { { 0, 0, 2.9 }, "Frame" },
	Core = { { 0, 0, 1.6 }, "Frame" },
	ArmL = { { -0.35, 0, 0.9 }, "Frame" },
	ArmR = { { 0.35, 0, 0.9 }, "Frame" },
}
RIG.F5Tongwalker = {
	Legs = { { 0, 0.05, 2.0 } },
	Body = { { 0, 0, 2.6 } },
	Head = { { 0, 0, 3.3 }, "Body" },
	ArmL = { { -0.5, 0, 2.9 }, "Body" },
	ArmR = { { 0.5, 0, 2.9 }, "Body" },
}
RIG.F5SmelterSaint = {
	Robe = { { 0, 0, 0.7 } },
	Head = { { 0, 0, 2.3 }, "Robe" },
	ArmL = { { -0.4, 0, 2.1 }, "Robe" },
	ArmR = { { 0.4, 0, 2.1 }, "Robe" },
	Halo = { { 0, 0.35, 2.5 }, "Robe" },
}
local POSE = {}
function POSE.F5Kilnback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.015 * sin((w * 2)))))
		r.Chimney = T(nil, { (3 * sin(((w * 2) + 1))), (2 * sin(w)), 0 })
		r.ArmL = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1.5 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + (1.5 * sin((w * 2)))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Chimney = T(nil, { (4 * sin(((w * 2) + 1))), (2 * sin(w)), 0 })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (14 * sin(w)), 0, (-3) })
		r.Legs = T(nil, { 0, 0, (4 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.2) * d) })
		r.Body = T(nil, { (60 * d), 0, (12 * d) }, sq(((-0.1) * d)))
		r.Chimney = T(nil, { (40 * d), (20 * d), 0 })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (6 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.55), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.42, (-14), 0.56, 20, 0.78, 6, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.06, 0.56, (-0.05), 1, 0 })))
	r.Chimney = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 165, 0.56, (-50), 0.78, (-20), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 30, 0.56, (-40), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5Sparkwright(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.02 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 2) + 1))), 0, (14 * sin((w + 0.4))) })
		r.Pack = T(nil, { (2 * sin((w * 2))), 0, 0 }, sq((0.05 * sin((w * 2)))))
		r.ArmL = T(nil, { ((-4) * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-3) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.Gun = T(nil, { (3 * sin(((w * 2) + 1))), 0, (4 * sin(w)) })
		r.Legs = T(nil, { 0, 0, (2 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (10 * sin((w + 1))) })
		r.Pack = T(nil, { (2 * sin((w * 2))), 0, 0 }, sq((0.06 * sin((w * 2)))))
		r.ArmL = T(nil, { ((-16) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Gun = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Body = T(nil, { (75 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Pack = T(nil, { (20 * d), 0, 0 }, sq(((-0.3) * d)))
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Gun = T(nil, { (30 * d), 0, (20 * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local pump = sin((w * 5))
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, 0.2, 0.6, 0.05, 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, (-4), 0.6, 10, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.52, 6, 1, 0 }), 0, 0 })
	r.Pack = T(nil, { k(t, { 0, 0, 0.5, 4, 0.6, (-6), 1, 0 }), 0, 0 }, sq(((0.12 * pump) * arc(t, 0.1, 0.5))))
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.52, (-75), 0.8, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.52, (-75), 0.8, (-30), 1, 0 }), 0, 0 })
	r.Gun = T({ 0, k(t, { 0, 0, 0.5, 0, 0.54, 0.22, 0.8, 0.03, 1, 0 }), 0 }, { k(t, { 0, 0, 0.3, (-10), 0.5, (-4), 0.54, 18, 0.8, 4, 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5LadleKnight(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (8 * sin((w + 0.8))) })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, (1.5 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-8) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (12 * sin(w)), 0, (-2) })
		r.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { (70 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (25 * d) })
		r.ArmL = T(nil, { ((-60) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.5), 0.78, (-0.35), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.42, (-16), 0.56, 22, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.56, (-12), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-40), 0.56, (-70), 0.8, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 165, 0.56, (-55), 0.78, (-25), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5FurnaceLantern(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.12 * sin(w)) })
		r.Frame = T(nil, { (3 * sin((w * 2))), (4 * sin(w)), (5 * sin((w + 1))) })
		r.Ring = T(nil, { 0, (6 * sin(w)), 0 })
		r.Core = T(nil, nil, (1 + (0.08 * sin((w * 4)))))
		r.ArmL = T(nil, { (8 * sin((w * 2))), 0, (6 * sin(((w * 2) + 1))) })
		r.ArmR = T(nil, { (8 * sin(((w * 2) + 1.5))), 0, ((-6) * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.1 * sin((w * 2))) })
		r.Frame = T(nil, { 6, (4 * sin(w)), (5 * sin((w + 1))) })
		r.Ring = T(nil, { 0, (6 * sin(w)), 0 })
		r.Core = T(nil, nil, (1 + (0.06 * sin((w * 4)))))
		r.ArmL = T(nil, { (14 * sin((w * 2))), 0, (6 * sin(((w * 2) + 1))) })
		r.ArmR = T(nil, { (14 * sin(((w * 2) + 1.5))), 0, ((-6) * sin((w * 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.4) * d) })
		r.Frame = T(nil, { (50 * d), 0, (70 * d) })
		r.Ring = T(nil, { 0, (30 * d), 0 })
		r.Core = T(nil, nil, (1 - (0.8 * d)))
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.52, (-0.5), 0.78, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.1, 0.52, 0, 1, 0 }) })
	r.Frame = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.42, (-25), 0.54, 28, 0.8, 6, 1, 0 }), 0, 0 })
	r.Ring = T(nil, { k(t, { 0, 0, 0.3, 12, 0.54, (-14), 1, 0 }), 0, 0 })
	r.Core = T(nil, nil, k(t, { 0, 1, 0.3, 1.3, 0.5, 1.45, 0.54, 0.7, 0.8, 1, 1, 1 }))
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-60), 1, 0 }), 0, 10 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-60), 1, 0 }), 0, (-10) })
	return r
end
function POSE.F5Tongwalker(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1 * sin((w * 2))), 0, (1.5 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-6) * sin(((w * 2) + 1))), 0, ((-4) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 3, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Legs = T(nil, { 0, 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.4) * d) })
		r.Body = T(nil, { (70 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (25 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (10 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.56, (-0.6), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.44, (-16), 0.58, 24, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 8, 0.58, (-10), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.58, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 150, 0.44, 168, 0.58, (-55), 0.8, (-20), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 30, 0.58, (-40), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 4, 0.58, (-5), 1, 0 }) })
	return r
end
function POSE.F5SmelterSaint(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin(w)) })
		r.Robe = T(nil, { (2 * sin((w * 2))), (3 * sin(w)), (3 * sin((w + 1))) })
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (6 * sin((w + 0.5))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Halo = T(nil, { 0, (360 * t), 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Robe = T(nil, { 5, (3 * sin(w)), (3 * sin((w + 1))) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 0.5))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Halo = T(nil, { 0, (360 * t), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Robe = T(nil, { (60 * d), 0, (20 * d) })
		r.Head = T(nil, { (30 * d), 0, (30 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.Halo = T(nil, { 0, (200 * d), 0 }, (1 - (0.8 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.5, (-0.25), 1, 0 }), k(t, { 0, 0, 0.3, 0.15, 0.5, 0.05, 1, 0 }) })
	r.Robe = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.76, 0, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 10, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-30), 1, 0 }), 0, (-10) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 160, 0.52, (-60), 0.78, (-20), 1, 0 }), 0, 0 })
	r.Halo = T(nil, { 0, ((360 * t) * 3), 0 }, (1 + (0.15 * arc(t, 0.25, 0.6))))
	return r
end

local FXRIG = {}
local FXD = {}
FXD.F5Kilnback = {
	{ name = "Fx0", v = { 0.15, 0.1, 0.9 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { -0.1, 0.12, 0.8 }, ph = 0.35, g = false },

	{ name = "Fx2", v = { 0.05, -0.1, 1.0 }, ph = 0.7, g = false },

	{ name = "Fx3", v = { 0.0, -0.25, 0.35 }, ph = 0.2, g = false },

	{ name = "Fx4", v = { 0.1, -0.2, 0.4 }, ph = 0.65, g = false },

}
do local r = RIG.F5Kilnback
	r.Fx0 = { { 0.1, 0.15, 3.05 } }
	r.Fx1 = { { 0.1, 0.15, 3.05 } }
	r.Fx2 = { { 0.1, 0.15, 3.05 } }
	r.Fx3 = { { 0.0, -0.55, 1.15 } }
	r.Fx4 = { { 0.0, -0.55, 1.2 } }
end
FXD.F5Sparkwright = {
	{ name = "Fx0", v = { 0.0, -0.5, 0.15 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { 0.12, -0.45, 0.25 }, ph = 0.33, g = false },

	{ name = "Fx2", v = { -0.12, -0.5, 0.1 }, ph = 0.66, g = false },

}
do local r = RIG.F5Sparkwright
	r.Fx0 = { { 0.0, -1.42, 1.38 } }
	r.Fx1 = { { 0.0, -1.42, 1.38 } }
	r.Fx2 = { { 0.0, -1.42, 1.38 } }
end
FXD.F5LadleKnight = {
	{ name = "Fx0", v = { 0.0, 0.0, -1.9 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { 0.0, 0.0, -1.7 }, ph = 0.5, g = false },

	{ name = "Fx2", v = { 0.05, 0.05, 0.6 }, ph = 0.25, g = true },

}
do local r = RIG.F5LadleKnight
	r.Fx0 = { { 0.85, -0.68, 2.72 } }
	r.Fx1 = { { 0.9, -0.68, 2.72 } }
	r.Fx2 = { { 0.85, -0.68, 2.8 } }
end
FXD.F5FurnaceLantern = {
	{ name = "Fx0", v = { 0.2, 0.05, 0.9 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { -0.2, 0.1, 0.8 }, ph = 0.3, g = false },

	{ name = "Fx2", v = { 0.0, -0.15, 1.0 }, ph = 0.6, g = false },

	{ name = "Fx3", v = { 0.0, 0.0, -0.5 }, ph = 0.45, g = false },

}
do local r = RIG.F5FurnaceLantern
	r.Fx0 = { { 0.0, 0.0, 2.45 } }
	r.Fx1 = { { 0.0, 0.0, 2.45 } }
	r.Fx2 = { { 0.0, 0.0, 2.45 } }
	r.Fx3 = { { 0.0, 0.0, 0.8 } }
end
FXD.F5Tongwalker = {
	{ name = "Fx0", v = { 0.05, -0.2, 0.7 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { -0.05, -0.2, 0.6 }, ph = 0.4, g = false },

	{ name = "Fx2", v = { 0.1, -0.15, 0.7 }, ph = 0.75, g = false },

}
do local r = RIG.F5Tongwalker
	r.Fx0 = { { 0.0, -0.36, 2.6 } }
	r.Fx1 = { { -0.15, -0.36, 2.55 } }
	r.Fx2 = { { 0.15, -0.36, 2.65 } }
end
FXD.F5SmelterSaint = {
	{ name = "Fx0", v = { 0.1, 0.0, 0.8 }, ph = 0.0, g = false },

	{ name = "Fx1", v = { -0.12, 0.05, 0.7 }, ph = 0.5, g = false },

	{ name = "Fx2", v = { 0.0, 0.0, 0.7 }, ph = 0.25, g = false },

	{ name = "Fx3", v = { 0.0, -0.05, -1.3 }, ph = 0.7, g = false },

}
do local r = RIG.F5SmelterSaint
	r.Fx0 = { { 0.0, -0.02, 2.7 } }
	r.Fx1 = { { 0.0, -0.02, 2.7 } }
	r.Fx2 = { { 0.62, -0.5, 2.05 } }
	r.Fx3 = { { 0.1, -0.33, 2.3 } }
end
for kind, list in FXD do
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
local HIT_T = { F5Kilnback = 0.55, F5Sparkwright = 0.50, F5LadleKnight = 0.55, F5FurnaceLantern = 0.52, F5Tongwalker = 0.56, F5SmelterSaint = 0.50 }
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

local EMBER, SLAG, ASH = Color3.fromRGB(255, 140, 50), Color3.fromRGB(255, 205, 90), Color3.fromRGB(205, 198, 192)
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
