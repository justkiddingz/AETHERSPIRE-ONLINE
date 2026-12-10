-- Floor 6 monsters v5 (2026-12-10: Cogfang, Rain Wraith, Belfry Crab, Skyray, Tempest Stag, Orrery Eye): Blender preview poses (Assets/Blender/scripts/f6_rework_anim_v5.py + f6_rework_moves_v5.py, ported by tools/f6_to_luau.py),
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
RIG.F6Cogfang = {
	Body = { { 0, 0, 0.62 } },
	Head = { { 0, -0.45, 0.8 }, "Body" },
	LegL = { { -0.14, 0.0, 0.52 }, "Body" },
	LegR = { { 0.14, 0.0, 0.52 }, "Body" },
	Tail = { { 0, 0.34, 0.62 }, "Body" },
}
RIG.F6Wraith = {
	Body = { { 0, 0, 0.3 } },
	Head = { { 0, 0, 1.4 }, "Body" },
	ArmL = { { -0.2, 0.0, 1.22 }, "Body" },
	ArmR = { { 0.2, 0.0, 1.22 }, "Body" },
}
RIG.F6Crab = {
	Body = { { 0, -0.1, 0.3 } },
	ArmL = { { -0.42, -0.26, 0.38 }, "Body" },
	ArmR = { { 0.42, -0.26, 0.38 }, "Body" },
	LegL = { { -0.38, 0.0, 0.32 }, "Body" },
	LegR = { { 0.38, 0.0, 0.32 }, "Body" },
	Shell = { { 0, 0.3, 0.62 }, "Body" },
}
RIG.F6Skyray = {
	Body = { { 0, 0, 1.25 } },
	WingL = { { -0.3, -0.18, 1.27 }, "Body" },
	WingR = { { 0.3, -0.18, 1.27 }, "Body" },
	Tail = { { 0, 0.46, 1.23 }, "Body" },
}
RIG.F6Stag = {
	Body = { { 0, 0, 0.95 } },
	Head = { { 0, -0.62, 1.55 }, "Body" },
	LegL = { { -0.17, 0.0, 0.86 }, "Body" },
	LegR = { { 0.17, 0.0, 0.86 }, "Body" },
	Tail = { { 0, 0.5, 1.0 }, "Body" },
}
RIG.F6Orrery = {
	Body = { { 0, 0, 0.3 } },
	Eye = { { 0, 0, 1.3 } },
	Ring = { { 0, 0, 1.3 }, "Eye" },
	RingR = { { 0, 0, 1.3 }, "Eye" },
	RingL = { { 0, 0, 1.3 }, "Eye" },
	Tent = { { 0, 0, 1.0 }, "Eye" },
}
local POSE = {}
function POSE.F6Cogfang(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.012 * sin((w * 2))) }, { (1.2 * sin(w)), 0, (1.0 * sin((w + 1))) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin((w + 0.6))), 0, (6 * sin(w)) })
		r.Tail = T(nil, { (2 * sin((w * 2))), 0, (9 * sin(((w * 2) + 1))) })
		r.LegL = T(nil, { (1.5 * sin((w + 1))), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin((w + 1))), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.Tail = T(nil, { 0, 0, (18 * sin((w * 2))) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.38) * d) })
		r.Body = T(nil, { (8 * d), (75 * d), 0 })
		r.Head = T(nil, { (24 * d), 0, (18 * d) })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		r.LegL = T(nil, { (30 * d), 0, (14 * d) })
		r.LegR = T(nil, { ((-24) * d), 0, ((-14) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.28, 0.2, 0.5, (-0.75), 0.8, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 16, 0.8, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.28, (-22), 0.5, 24, 0.7, 12, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.28, 20, 0.5, (-26), 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.28, (-12), 0.5, 20, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.28, 12, 0.5, (-18), 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Wraith(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.07 * sin(w)) }, { (2 * sin(w)), 0, (3 * sin((w + 1))) })
		r.Head = T(nil, { (3 * sin((w + 1.2))), 0, (6 * sin((w + 2))) })
		r.ArmL = T(nil, { (5 * sin(w)), 0, ((-4) * sin((w + 1))) })
		r.ArmR = T(nil, { (3 * sin((w + 0.5))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * sin((w * 2))) })
		r.Body = T(nil, { 5, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-12) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (14 * sin(w)), 0, 3 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.45) * d) })
		r.Body = T(nil, { ((-70) * d), 0, (6 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (16 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-50) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (55 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.22), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-50), 0.5, (-20), 1, 0 }), 0, k(t, { 0, 0, 0.3, 20, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-130), 0.45, (-140), 0.55, 25, 0.8, 8, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Crab(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.014 * sin((w * 2))) }, { 0, 0, (1.5 * sin(w)) })
		r.ArmL = T(nil, { 0, 0, ((-9) * sin((w + 1.5))) })
		r.ArmR = T(nil, { 0, 0, (6 * sin(w)) })
		r.LegL = T(nil, { (4 * sin((w * 2))), 0, (2 * sin(w)) })
		r.LegR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.Shell = T(nil, { (2 * sin(w)), 0, (2.5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.025 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 0, 0, (3 * sin(w)) })
		r.ArmL = T(nil, { 0, 0, ((-7) * sin(w)) })
		r.ArmR = T(nil, { 0, 0, (5 * sin(w)) })
		r.LegL = T(nil, { (18 * sin((w * 2))), 0, (6 * sin(w)) })
		r.LegR = T(nil, { ((-18) * sin((w * 2))), 0, ((-6) * sin(w)) })
		r.Shell = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.2) * d) })
		r.Body = T(nil, { (10 * d), (30 * d), 0 })
		r.ArmL = T(nil, { 0, 0, (40 * d) })
		r.ArmR = T(nil, { ((-20) * d), 0, ((-50) * d) })
		r.LegL = T(nil, { 0, 0, (55 * d) })
		r.LegR = T(nil, { 0, 0, ((-55) * d) })
		r.Shell = T(nil, { (25 * d), 0, (40 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.54, (-0.5), 0.8, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-55), 0.42, (-62), 0.54, 38, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.3, 18, 0.54, (-22), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.54, 18, 1, 0 }), 0, k(t, { 0, 0, 0.54, 14, 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 8, 0.54, (-10), 1, 0 }), 0, 0 })
	r.Shell = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.54, 10, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Skyray(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.08 * sin(w)) }, { (3 * sin((w + 1.2))), 0, (2 * sin(w)) })
		r.WingL = T(nil, { 0, ((-14) * sin(w)), (3 * sin((w + 1))) })
		r.WingR = T(nil, { 0, (14 * sin(w)), ((-3) * sin((w + 1))) })
		r.Tail = T(nil, { (5 * sin((w + 1))), 0, (8 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Body = T(nil, { (5 * sin(((w * 2) + 1))), 0, (3 * sin(w)) })
		r.WingL = T(nil, { 0, ((-22) * sin((w * 2))), (4 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (22 * sin((w * 2))), ((-4) * sin(((w * 2) + 1))) })
		r.Tail = T(nil, { (6 * sin(((w * 2) + 1))), 0, (14 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (30 * d), (40 * d), (10 * d) })
		r.WingL = T(nil, { 0, (62 * d), 0 })
		r.WingR = T(nil, { 0, ((-62) * d), 0 })
		r.Tail = T(nil, { (40 * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.25), 1, 0 }), k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.1), 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, (-46), 0.5, 20, 0.8, (-6), 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, 46, 0.5, (-20), 0.8, 6, 1, 0 }), 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-24), 0.5, 20, 1, 0 }), 0, k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }) })
	return r
end
function POSE.F6Stag(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ (0.01 * sin(w)), 0, (0.01 * sin((w * 2))) }, { (0.8 * sin((w * 2))), 0, 0 }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin((w + 0.4))), 0, (9 * sin((w - 0.5))) })
		r.Tail = T(nil, { 0, 0, (10 * sin((w * 2))) })
		r.LegL = T(nil, { (1 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-1) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Head = T(nil, { ((-2) + (3 * sin((w * 2)))), 0, (5 * sin((w + 1))) })
		r.Tail = T(nil, { 0, 0, (14 * sin((w * 2))) })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.55) * d) })
		r.Body = T(nil, { (6 * d), (78 * d), 0 })
		r.Head = T(nil, { (28 * d), 0, (22 * d) })
		r.Tail = T(nil, { 0, 0, (34 * d) })
		r.LegL = T(nil, { (30 * d), 0, (16 * d) })
		r.LegR = T(nil, { ((-26) * d), 0, ((-16) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.55, (-0.55), 0.8, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.55, 14, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-24), 0.55, 28, 0.8, 8, 1, 0 }), 0, k(t, { 0, 0, 0.55, 10, 1, 0 }) })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 18, 0.55, (-24), 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.55, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.55, 14, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Orrery(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Eye = T({ 0, 0, (0.05 * sin(w)) }, { (4 * sin(w)), 0, (8 * sin((w + 1.5))) })
		r.Ring = T(nil, { 0, (360 * t), 0 })
		r.RingR = T(nil, { (10 * sin(w)), 0, 0 })
		r.RingL = T(nil, { 0, 0, (12 * sin((w + 1))) })
		r.Tent = T(nil, { (5 * sin(w)), 0, (5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, 0.0 })
		r.Eye = T({ 0, 0, (0.06 * sin((w * 2))) }, { (3 * sin((w * 2))), 0, (8 * sin(w)) })
		r.Ring = T(nil, { 0, ((360 * t) * 2), 0 })
		r.RingR = T(nil, { (14 * sin(w)), 0, 0 })
		r.RingL = T(nil, { 0, 0, (16 * sin((w + 1))) })
		r.Tent = T(nil, { (9 * sin((w * 2))), 0, (9 * sin(((w * 2) + 1))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.8) * d) })
		r.Eye = T(nil, { (30 * d), 0, (40 * d) }, (1 - (0.2 * d)))
		r.Ring = T(nil, { 0, (200 * d), 0 }, (1 - (0.95 * d)))
		r.RingR = T(nil, { (40 * d), 0, 0 }, (1 - (0.95 * d)))
		r.RingL = T(nil, { 0, 0, (50 * d) }, (1 - (0.95 * d)))
		r.Tent = T(nil, { (40 * d), 0, 0 }, (1 - (0.7 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.14, 0.55, (-0.2), 1, 0 }), 0 })
	r.Eye = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.55, 8, 1, 0 }), 0, 0 }, (1 + (0.12 * k(t, { 0, 0, 0.3, 1, 0.55, 0, 1, 0 }))))
	r.Ring = T(nil, { 0, k(t, { 0, 0, 0.55, 540, 1, 720 }), 0 })
	r.RingR = T(nil, { k(t, { 0, 0, 0.55, 50, 1, 0 }), 0, 0 })
	r.RingL = T(nil, { 0, 0, k(t, { 0, 0, 0.55, (-60), 1, 0 }) })
	r.Tent = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.55, 18, 1, 0 }), 0, 0 })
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
local HIT_T = { F6Cogfang = 0.50, F6Wraith = 0.55, F6Crab = 0.56, F6Skyray = 0.50, F6Stag = 0.55, F6Orrery = 0.55 }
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

local BOLT, VIOLET, BRASS, STONE, IVORY = Color3.fromRGB(120, 235, 255), Color3.fromRGB(175, 115, 255), Color3.fromRGB(232, 165, 62), Color3.fromRGB(120, 125, 160), Color3.fromRGB(235, 232, 250)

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
