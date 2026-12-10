-- Floor 3 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f3_rework_anim.py + f3_rework_moves.py) played in code,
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
local SIDES = { { -1, "L" }, { 1, "R" } }
-- death curve: sags, overshoots a little, settles at 1
local function dcurve(t)
	return k(t, { 0, 0, 0.2, -0.2, 0.62, 1, 0.76, 0.93, 0.86, 1, 1, 1 })
end

-- ===================================================================== rigs: part -> { pivot, parent }
local function pair(t, name, x, y, z, parent)
	t[name .. "L"] = { { -x, y, z }, parent }
	t[name .. "R"] = { { x, y, z }, parent }
end
local RIG = {}
do
	local r = { Body = { { 0, 0.1, 0.60 } }, Head = { { 0, -0.52, 1.10 }, "Body" } }
	pair(r, "Claw", 0.30, -0.45, 0.78, "Body")
	pair(r, "Legs", 0.46, 0.22, 0.58)
	RIG.F3DuneScuttler = r
	r = { Body = { { 0, 0, 0.60 } }, Head = { { 0, -0.04, 1.10 }, "Body" }, ArmL = { { -0.2, 0, 0.92 }, "Body" },
		ArmR = { { 0.2, 0, 0.92 }, "Body" }, Shards = { { 0, 0, 0.9 } } }
	pair(r, "Leg", 0.12, 0, 0.55)
	RIG.F3SandJerboa = r
	r = { Body = { { 0, 0, 0.5 } }, Poncho = { { 0, 0, 1.34 }, "Body" }, Head = { { 0, 0, 1.50 }, "Body" },
		Staff = { { 0.74, -0.46, 1.0 } }, Needles = { { 0, 0, 1.3 } } }
	pair(r, "Arm", 0.36, 0, 1.18, "Body")
	pair(r, "Legs", 0.18, 0, 0.55)
	RIG.F3Pricklet = r
	r = { Body = { { 0, 0.1, 1.0 } }, Tail = { { 0, 0.18, 1.0 }, "Body" }, Head = { { 0, -0.05, 2.0 }, "Body" },
		Staff = { { -0.72, -0.4, 1.5 } }, Orb = { { 0.62, -0.46, 1.5 }, "Body" } }
	pair(r, "Leg", 0.22, 0, 1.0)
	pair(r, "Arm", 0.46, 0, 1.78, "Body")
	RIG.F3SunscaleLizard = r
	r = { Body = { { 0, 0.05, 1.0 } }, Head = { { 0, -0.02, 1.9 }, "Body" }, ArmR = { { 0.36, 0, 1.7 }, "Body" },
		ArmL = { { -0.36, 0, 1.7 }, "Body" }, Tail = { { 0, 0.2, 1.0 }, "Body" } }
	pair(r, "Leg", 0.2, 0, 1.0)
	RIG.F3DustJackal = r
	r = { Body = { { 0, 0.05, 0.4 } }, Brazier = { { 0, 0.1, 0.7 }, "Body" }, Head = { { 0, -0.72, 0.46 }, "Body" },
		Tail = { { 0, 0.55, 0.48 }, "Body" } }
	pair(r, "Claw", 0.36, -0.66, 0.42, "Body")
	pair(r, "Legs", 0.42, 0.1, 0.38, "Body")
	RIG.F3ScorchScorpion = r
	r = { Body = { { 0, 0, 1.15 } }, Torso = { { 0, 0, 1.5 }, "Body" }, Head = { { 0, 0, 2.4 }, "Torso" },
		Float = { { 0, 0, 1.8 } }, Halo = { { 0, 0.42, 2.8 }, "Head" } }
	pair(r, "Leg", 0.36, 0, 1.1)
	pair(r, "Shoulder", 0.78, 0, 2.3, "Torso")
	pair(r, "Arm", 0.94, 0, 2.0, "Torso")
	RIG.F3SandstoneSentinel = r
	r = { Body = { { 0, 0, 0.9 } }, Smoke = { { 0, 0, 0.65 }, "Body" }, Torso = { { 0, 0, 1.5 }, "Body" },
		Head = { { 0, 0, 2.2 }, "Torso" }, Ground = { { 0, 0, 0.03 } } }
	pair(r, "Arm", 0.82, -0.18, 1.7, "Torso")
	RIG.F3MirageDjinn = r
end

-- ===================================================================== poses (clip = idle / walk / attack / attack2 / death)
local POSE = {}

-- ---------------------------------------------------------------- Dune Scuttler: hermit crab, one pinch
function POSE.F3DuneScuttler(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, nil, sq(0.02 * sin(w * 2)))
		p.Head = T(nil, { 2 * sin(w * 2), 0, 14 * sin(w) })
		p.ClawL = T(nil, { 4 * sin(w * 2), 0, 10 * sin(w * 2) })
		p.ClawR = T(nil, { 4 * sin(w * 2 + 2), 0, -10 * sin(w * 2 + 1) })
		p.LegsL = T({ 0, 0, 0.012 * sin(w * 4) }, { 0, 0, 5 * sin(w * 2) })
		p.LegsR = T({ 0, 0, 0.012 * sin(w * 4 + 1.6) }, { 0, 0, 5 * sin(w * 2 + 1.6) })
	elseif clip == "walk" then
		p.Move = T({ 0, 0, 0.03 * abs(sin(w * 2)) })
		p.Body = T(nil, { 2 * sin(w * 2), 0, 3 * sin(w) })
		p.Head = T(nil, { 3 * sin(w * 4), 0, 10 * sin(w * 2 + 1) })
		p.ClawL = T(nil, { 6 * sin(w * 2), 0, 8 * sin(w * 2 + 1) })
		p.ClawR = T(nil, { 6 * sin(w * 2 + 1), 0, -8 * sin(w * 2) })
		p.LegsL = T({ 0, 0, 0.025 * max(0, sin(w * 4)) }, { 0, 0, 11 * sin(w * 4) })
		p.LegsR = T({ 0, 0, 0.025 * max(0, sin(w * 4 + 1.6)) }, { 0, 0, 11 * sin(w * 4 + 1.6) })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0, -0.18 * d })
		p.Body = T(nil, { 8 * d, 78 * d, 0 })
		p.Head = T(nil, { 28 * d, 0, 18 * d })
		p.ClawL = T(nil, { 10 * d, 0, -40 * d })
		p.ClawR = T(nil, { 10 * d, 0, 40 * d })
		p.LegsL = T(nil, { 0, -30 * d, 10 * d })
		p.LegsR = T(nil, { 0, 30 * d, -10 * d })
	else
		local a = k(t, { 0, 0, 0.34, -36, 0.46, -38, 0.52, 18, 0.68, 10, 1, 0 })
		local scr = arc(t, 0.30, 0.70) * sin(t * TAU * 8)
		local cl = k(t, { 0, 0, 0.34, -14, 0.52, 8, 1, 0 })
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.12, 0.50, -0.40, 0.66, -0.30, 1, 0 }), 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, -7, 0.50, 10, 0.70, 3, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.34, -0.06, 0.5, 0.05, 1, 0 })))
		p.Head = T(nil, { k(t, { 0, 0, 0.34, -9, 0.50, 12, 1, 0 }), 0, 0 })
		p.ClawL = T(nil, { cl, 0, a })
		p.ClawR = T(nil, { cl, 0, -a })
		p.LegsL = T(nil, { 0, 0, 9 * scr })
		p.LegsR = T(nil, { 0, 0, -9 * scr })
	end
	return p
end

-- ---------------------------------------------------------------- Sand Jerboa: masked imp, jump kick
function POSE.F3SandJerboa(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local bob = abs(sin(w * 2))
		p.Move = T({ 0, 0, 0.05 * bob })
		p.Body = T(nil, { 3 * sin(w * 2), 0, 3 * sin(w) }, sq(-0.03 * bob))
		p.Head = T(nil, { 4 * sin(w * 2 + 1), 0, 16 * sin(w) })
		p.ArmL = T(nil, { 8 * sin(w * 2), 0, 0 })
		p.ArmR = T(nil, { 14 * sin(w * 2 + 1.2), 0, 8 * sin(w) })
		p.Shards = T(nil, { 0, 0, 360 * t })
		p.LegL = T(nil, { 6 * sin(w * 2), 0, 0 })
		p.LegR = T(nil, { 6 * sin(w * 2 + 0.5), 0, 0 })
	elseif clip == "walk" then
		local bob = abs(sin(w * 2))
		p.Move = T({ 0, 0, 0.10 * bob })
		p.Body = T(nil, { 9 + 3 * sin(w * 2), 0, 4 * sin(w) }, sq(-0.04 * bob))
		p.Head = T(nil, { -6, 0, 5 * sin(w) })
		p.ArmL = T(nil, { -26 * sin(w), 0, 4 })
		p.ArmR = T(nil, { 26 * sin(w), 0, -4 })
		p.Shards = T(nil, { 0, 0, 360 * t })
		p.LegL = T(nil, { -38 * sin(w), 0, 0 })
		p.LegR = T(nil, { 38 * sin(w), 0, 0 })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0.1 * d, -0.28 * d })
		p.Body = T(nil, { -70 * d, 0, 0 })
		p.Head = T(nil, { -24 * d, 0, 14 * d })
		p.ArmL = T(nil, { -40 * d, 0, -40 * d })
		p.ArmR = T(nil, { -70 * d, 0, 40 * d })
		p.LegL = T(nil, { -30 * d, 0, 0 })
		p.LegR = T(nil, { 10 * d, 0, 0 })
		p.Shards = T(nil, { 0, 0, 90 * d }, 1 - 0.7 * d)
	else
		local lift = k(t, { 0, 0, 0.30, 0, 0.42, 0.55, 0.50, 0.5, 0.70, 0, 1, 0 })
		p.Move = T({ 0, k(t, { 0, 0, 0.3, 0.1, 0.5, -0.9, 0.72, -0.9, 1, 0 }), lift })
		p.Body = T(nil, { k(t, { 0, 0, 0.30, 14, 0.44, -18, 0.58, -10, 0.8, 0, 1, 0 }), 0, 0 },
			sq(k(t, { 0, 0, 0.30, -0.22, 0.44, 0.10, 0.6, 0, 0.78, -0.12, 1, 0 })))
		p.Head = T(nil, { k(t, { 0, 0, 0.3, 10, 0.46, -12, 1, 0 }), 0, 0 })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.30, 30, 0.5, -50, 1, 0 }), 0, 8 })
		p.ArmR = T(nil, { k(t, { 0, 0, 0.30, 55, 0.44, -135, 0.56, -40, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.46, -20, 0.58, 25, 1, 0 }) })
		p.Shards = T(nil, { 0, 0, 720 * t })
		p.LegR = T(nil, { k(t, { 0, 0, 0.30, 30, 0.46, -92, 0.60, -80, 0.8, 10, 1, 0 }), 0, 0 })
		p.LegL = T(nil, { k(t, { 0, 0, 0.30, 26, 0.48, 36, 0.62, 20, 1, 0 }), 0, 0 })
	end
	return p
end

-- ---------------------------------------------------------------- Pricklet: cactus shaman, needle ring (ranged)
function POSE.F3Pricklet(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, { 1.5 * sin(w * 2), 2 * sin(w), 0 }, sq(0.015 * sin(w * 2)))
		p.Poncho = T(nil, { 5 * sin(w * 2 + 1), 3 * sin(w), 0 })
		p.Head = T(nil, { 2 * sin(w * 2), 0, 8 * sin(w + 1) })
		p.ArmL = T(nil, { 4 * sin(w * 2), 0, 3 * sin(w) })
		p.ArmR = T(nil, { -5 * sin(w * 2 + 1), 0, -3 * sin(w) })
		p.Staff = T({ 0, 0, 0.02 * sin(w * 2) }, { 2 * sin(w), 3 * sin(w * 2), 0 })
		p.Needles = T({ 0, 0, 0.05 * sin(w * 2) }, { 0, 0, 360 * t })
	elseif clip == "walk" then
		local bob = abs(sin(w * 2))
		p.Move = T({ 0, 0, 0.05 * bob })
		p.Body = T(nil, { 5, 0, 4 * sin(w) }, sq(-0.02 * bob))
		p.Poncho = T(nil, { 6 * sin(w * 2 + 1), 3 * sin(w), 0 })
		p.Head = T(nil, { -3, 0, 6 * sin(w) })
		p.ArmL = T(nil, { -20 * sin(w), 0, 3 })
		p.ArmR = T(nil, { 14 * sin(w), 0, -3 })
		p.Staff = T({ 0, 0, 0.03 * bob }, { 6 * sin(w), 0, 0 })
		p.Needles = T(nil, { 0, 0, 360 * t })
		p.LegsL = T(nil, { -30 * sin(w), 0, 0 })
		p.LegsR = T(nil, { 30 * sin(w), 0, 0 })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0.1 * d, -0.1 * d })
		p.Body = T(nil, { -80 * d, 6 * d, 0 })
		p.Poncho = T(nil, { -20 * d, 0, 0 })
		p.Head = T(nil, { -30 * d, 0, 20 * d })
		p.ArmL = T(nil, { -60 * d, 0, -50 * d })
		p.ArmR = T(nil, { -40 * d, 0, 50 * d })
		p.Staff = T({ 0.4 * d, 0, -0.5 * d }, { 0, 70 * d, 0 })
		p.Needles = T({ 0, 0, -0.9 * d }, { 0, 0, 90 * d }, 1 - 0.6 * d)
		p.LegsL = T(nil, { -26 * d, 0, 0 })
		p.LegsR = T(nil, { 14 * d, 0, 0 })
	else
		local ch = k(t, { 0, 0, 0.42, 1, 0.50, 0.8, 1, 0 })
		local rel = k(t, { 0.46, 0, 0.54, 1, 0.8, 0.6, 1, 0 })
		local arms = k(t, { 0, 0, 0.42, -118, 0.54, -62, 0.8, -50, 1, 0 })
		p.Move = T({ 0, -0.18 * rel, 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.42, -9, 0.54, 12, 0.8, 4, 1, 0 }), 0, 0 }, sq(0.05 * ch))
		p.Poncho = T(nil, { k(t, { 0, 0, 0.42, -10, 0.56, 14, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.42, -14, 0.54, 10, 1, 0 }), 0, 0 })
		p.ArmL = T(nil, { arms, 0, -22 * ch })
		p.ArmR = T(nil, { arms, 0, 22 * ch })
		p.Staff = T({ 0, 0, 0.18 * ch }, { k(t, { 0, 0, 0.42, -12, 0.54, 22, 1, 0 }), 0, 0 })
		p.Needles = T({ 0, 0, 0.25 * ch }, { 0, 0, 360 * t * (2 + 4 * ch) }, k(t, { 0, 1, 0.42, 1.5, 0.54, 0.55, 0.8, 0.9, 1, 1 }))
	end
	return p
end

-- ---------------------------------------------------------------- Sunscale Lizard: attack = claw rake, attack2 = fire breath
function POSE.F3SunscaleLizard(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, { 1.5 * sin(w * 2), 0, 2 * sin(w) }, sq(0.012 * sin(w * 2)))
		p.Head = T(nil, { 4 * sin(w * 2 + 1), 0, 10 * sin(w) })
		p.Tail = T(nil, { 0, 0, 14 * sin(w + 0.6) })
		p.ArmL = T(nil, { 3 * sin(w * 2), 0, 2 * sin(w) })
		p.ArmR = T(nil, { -5 * sin(w * 2 + 1), 0, -4 * sin(w) })
		p.Staff = T(nil, { 2 * sin(w), 0, 2 * sin(w * 2) })
		p.Orb = T({ 0, 0, 0.07 * sin(w * 2) }, nil, 1 + 0.12 * sin(w * 4))
		p.LegL = T(nil, { 2 * sin(w * 2), 0, 0 })
		p.LegR = T(nil, { -2 * sin(w * 2), 0, 0 })
	elseif clip == "walk" then
		local bob = abs(sin(w * 2))
		p.Move = T({ 0, 0, 0.05 * bob })
		p.Body = T(nil, { 7 + 2 * sin(w * 2), 0, 5 * sin(w) })
		p.Tail = T(nil, { 0, 0, 22 * sin(w + 0.6) })
		p.Head = T(nil, { -5, 0, 6 * sin(w + 1) })
		p.ArmL = T(nil, { -22 * sin(w), 0, 3 })
		p.ArmR = T(nil, { 22 * sin(w), 0, -3 })
		p.Staff = T(nil, { 5 * sin(w), 0, 0 })
		p.Orb = T({ 0, 0, 0.05 * sin(w * 4) }, nil, 1 + 0.1 * sin(w * 4))
		p.LegL = T(nil, { -34 * sin(w), 0, 0 })
		p.LegR = T(nil, { 34 * sin(w), 0, 0 })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0.2 * d, -0.55 * d })
		p.Body = T(nil, { -84 * d, 0, 8 * d })
		p.Head = T(nil, { -30 * d, 0, 26 * d })
		p.Tail = T(nil, { 20 * d, 0, 30 * d })
		p.ArmL = T(nil, { -50 * d, 0, -40 * d })
		p.ArmR = T(nil, { -30 * d, 0, 50 * d })
		p.Staff = T({ -0.3 * d, 0, -0.9 * d }, { 0, 80 * d, 0 })
		p.Orb = T({ 0, 0, -0.5 * d }, nil, 1 - 0.7 * d)
		p.LegL = T(nil, { -40 * d, 0, 0 })
		p.LegR = T(nil, { 20 * d, 0, 0 })
	elseif clip == "attack2" then
		local ch = k(t, { 0, 0, 0.36, 1, 0.50, 1, 0.60, 0, 1, 0 })
		local br = k(t, { 0.48, 0, 0.58, 1, 0.82, 1, 1, 0 })
		local sp = k(t, { 0, 0, 0.4, 12, 0.6, 30, 1, 0 })
		local arm = k(t, { 0, 0, 0.40, -26, 0.58, -12, 1, 0 })
		p.Move = T({ 0, -0.12 * br, 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.40, -14, 0.56, 16, 0.84, 12, 1, 0 }), 0, 0 }, sq(0.07 * ch))
		p.Head = T(nil, { k(t, { 0, 0, 0.40, -34, 0.56, 22, 0.84, 16, 1, 0 }), 0, 3 * sin(t * TAU * 10) * br })
		p.Tail = T(nil, { k(t, { 0, 0, 0.4, 14, 0.6, -8, 1, 0 }), 0, 14 * sin(w) })
		p.ArmL = T(nil, { arm, 0, -sp })
		p.ArmR = T(nil, { arm, 0, sp })
		p.Staff = T(nil, { k(t, { 0, 0, 0.4, 6, 0.6, -8, 1, 0 }), 0, 0 })
		p.Orb = T({ 0, 0, 0.12 * ch }, nil, 1 + 0.35 * ch + 0.15 * br * sin(t * TAU * 12))
		p.LegL = T(nil, { 8 * ch, 0, 0 })
		p.LegR = T(nil, { -8 * ch, 0, 0 })
	else
		local rake = k(t, { 0, 0, 0.34, 1, 0.50, 0, 1, 0 })
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.1, 0.5, -0.35, 0.7, -0.2, 1, 0 }), 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, -10, 0.50, 14, 0.74, 4, 1, 0 }), 0, k(t, { 0, 0, 0.34, 14, 0.5, -16, 1, 0 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.34, -6, 0.5, 14, 1, 0 }), 0, k(t, { 0, 0, 0.34, 8, 0.5, -10, 1, 0 }) })
		p.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.34, -12, 0.5, 16, 1, 0 }) })
		p.ArmR = T(nil, { k(t, { 0, 0, 0.34, -150, 0.50, -34, 0.7, -22, 1, 0 }), 0, k(t, { 0, 0, 0.34, 22, 0.5, -28, 1, 0 }) })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.34, -20, 0.5, -48, 1, 0 }), 0, -8 })
		p.Staff = T(nil, { k(t, { 0, 0, 0.34, 8, 0.5, -6, 1, 0 }), 0, 0 })
		p.Orb = T(nil, nil, 1 + 0.1 * rake)
		p.LegL = T(nil, { k(t, { 0, 0, 0.34, 10, 0.5, -14, 1, 0 }), 0, 0 })
		p.LegR = T(nil, { k(t, { 0, 0, 0.34, -10, 0.5, 14, 1, 0 }), 0, 0 })
	end
	return p
end

-- ---------------------------------------------------------------- Dust Jackal: scimitar + round shield, one slash
function POSE.F3DustJackal(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, { 2 * sin(w * 2), 0, 3 * sin(w) }, sq(0.015 * sin(w * 2)))
		p.Head = T(nil, { 3 * sin(w * 2 + 1), 0, 12 * sin(w + 0.4) })
		p.ArmR = T(nil, { 10 * sin(w * 2), 0, 6 * sin(w) })
		p.ArmL = T(nil, { 3 * sin(w * 2 + 2), 0, 0 })
		p.Tail = T(nil, { 0, 0, 18 * sin(w * 2) })
		p.LegL = T(nil, { 3 * sin(w * 2), 0, 0 })
		p.LegR = T(nil, { -3 * sin(w * 2), 0, 0 })
	elseif clip == "walk" then
		local bob = abs(sin(w * 2))
		p.Move = T({ 0, 0, 0.06 * bob })
		p.Body = T(nil, { 10 + 2 * sin(w * 2), 0, 5 * sin(w) })
		p.Head = T(nil, { -7, 0, 5 * sin(w + 1) })
		p.ArmR = T(nil, { 24 * sin(w), 0, -4 })
		p.ArmL = T(nil, { -14 * sin(w), 0, 4 })
		p.Tail = T(nil, { 0, 0, 20 * sin(w * 2) })
		p.LegL = T(nil, { -40 * sin(w), 0, 0 })
		p.LegR = T(nil, { 40 * sin(w), 0, 0 })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0.15 * d, -0.5 * d })
		p.Body = T(nil, { -10 * d, 82 * d, 10 * d })
		p.Head = T(nil, { 20 * d, 0, 30 * d })
		p.ArmR = T(nil, { -50 * d, 0, 50 * d })
		p.ArmL = T(nil, { -30 * d, 0, -40 * d })
		p.Tail = T(nil, { 0, 0, 35 * d })
		p.LegL = T(nil, { -50 * d, 0, 0 })
		p.LegR = T(nil, { 20 * d, 0, 0 })
	else
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.12, 0.50, -0.55, 0.70, -0.3, 1, 0 }), 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, -8, 0.50, 18, 0.74, 6, 1, 0 }), 0, k(t, { 0, 0, 0.34, 26, 0.5, -26, 0.72, -8, 1, 0 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.34, -6, 0.5, 14, 1, 0 }), 0, k(t, { 0, 0, 0.34, 10, 0.5, -12, 1, 0 }) })
		p.ArmR = T(nil, { k(t, { 0, 0, 0.34, -160, 0.50, -22, 0.72, -12, 1, 0 }), 0, k(t, { 0, 0, 0.34, 26, 0.5, -32, 1, 0 }) })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.34, -30, 0.5, -62, 0.8, -30, 1, 0 }), 0, 10 })
		p.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.34, -14, 0.5, 20, 1, 0 }) })
		p.LegL = T(nil, { k(t, { 0, 0, 0.34, 14, 0.5, -26, 1, 0 }), 0, 0 })
		p.LegR = T(nil, { k(t, { 0, 0, 0.34, -10, 0.5, 28, 1, 0 }), 0, 0 })
	end
	return p
end

-- ---------------------------------------------------------------- Scorch Scorpion: attack = pinch, attack2 = fire-tail stab
function POSE.F3ScorchScorpion(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, { 1 * sin(w * 2), 0, 2 * sin(w) }, sq(0.012 * sin(w * 2)))
		p.Brazier = T(nil, { 0, 0, 3 * sin(w) }, 1 + 0.03 * sin(w * 4))
		p.Head = T(nil, { 2 * sin(w * 2), 0, 6 * sin(w) })
		p.ClawL = T(nil, { 3 * sin(w * 2), 0, 8 * sin(w * 2 + 1) })
		p.ClawR = T(nil, { 3 * sin(w * 2 + 1), 0, -8 * sin(w * 2) })
		p.Tail = T(nil, { 7 * sin(w + 0.4), 0, 5 * sin(w * 2) })
		p.LegsL = T(nil, { 0, 0, 4 * sin(w * 4) })
		p.LegsR = T(nil, { 0, 0, 4 * sin(w * 4 + 2.4) })
	elseif clip == "walk" then
		p.Move = T({ 0, 0, 0.02 * abs(sin(w * 2)) })
		p.Body = T(nil, { 1, 0, 4 * sin(w) })
		p.Brazier = T(nil, { 0, 0, 3 * sin(w) }, 1 + 0.03 * sin(w * 4))
		p.Head = T(nil, { 0, 0, 5 * sin(w * 2) })
		p.Tail = T(nil, { 6 * sin(w * 2), 0, 8 * sin(w) })
		p.ClawL = T(nil, { 4 * sin(w * 2), 0, 8 * sin(w * 2 + 1) })
		p.ClawR = T(nil, { 4 * sin(w * 2 + 1), 0, -8 * sin(w * 2) })
		p.LegsL = T({ 0, 0, 0.02 * max(0, sin(w * 2)) }, { 0, 0, 12 * sin(w * 2) })
		p.LegsR = T({ 0, 0, 0.02 * max(0, sin(w * 2 + 3.1)) }, { 0, 0, 12 * sin(w * 2 + 3.1) })
	elseif clip == "death" then
		local d = dcurve(t)
		p.Move = T({ 0, 0, -0.08 * d })
		p.Body = T(nil, { 4 * d, 150 * d, 0 }, 1)
		p.Brazier = T({ 0, 0, 0.1 * d }, { 0, 20 * d, 0 }, 1 - 0.5 * d)
		p.Head = T(nil, { 20 * d, 0, 20 * d })
		p.Tail = T(nil, { 40 * d, 0, 25 * d })
		p.ClawL = T(nil, { 0, 0, -50 * d })
		p.ClawR = T(nil, { 0, 0, 50 * d })
		p.LegsL = T(nil, { 0, -50 * d, 12 * d })
		p.LegsR = T(nil, { 0, 50 * d, -12 * d })
	elseif clip == "attack2" then
		local draw = k(t, { 0, 0, 0.30, 1, 0.40, 1, 0.52, 0, 1, 0 })
		local stab = k(t, { 0.40, 0, 0.52, 1, 0.74, 0.8, 1, 0 })
		p.Move = T({ 0, 0.1 * draw - 0.45 * stab, 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.30, -9, 0.52, 8, 0.8, 3, 1, 0 }), 0, 0 }, sq(0.03 * stab))
		p.Brazier = T(nil, nil, 1 + 0.15 * draw)
		p.Head = T(nil, { k(t, { 0, 0, 0.3, -6, 0.52, 10, 1, 0 }), 0, 0 })
		p.Tail = T(nil, { k(t, { 0, 0, 0.30, -34, 0.40, -38, 0.52, 38, 0.78, 30, 1, 0 }), 0, 3 * sin(t * TAU * 12) * draw })
		p.ClawL = T(nil, { 0, 0, -10 * draw + 6 * stab })
		p.ClawR = T(nil, { 0, 0, 10 * draw - 6 * stab })
		p.LegsL = T(nil, { 0, 0, 4 * stab })
		p.LegsR = T(nil, { 0, 0, -4 * stab })
	else
		local a = k(t, { 0, 0, 0.34, -40, 0.44, -42, 0.50, 20, 0.68, 12, 1, 0 })
		local cl = k(t, { 0, 0, 0.34, -14, 0.5, 8, 1, 0 })
		local scr = arc(t, 0.3, 0.7) * sin(t * TAU * 8)
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.1, 0.5, -0.36, 0.66, -0.26, 1, 0 }), 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, -6, 0.5, 8, 0.7, 2, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.34, -7, 0.5, 9, 1, 0 }), 0, 0 })
		p.Tail = T(nil, { k(t, { 0, 0, 0.34, 10, 0.5, -6, 1, 0 }), 0, 0 })
		p.ClawL = T(nil, { cl, 0, a })
		p.ClawR = T(nil, { cl, 0, -a })
		p.LegsL = T(nil, { 0, 0, 8 * scr })
		p.LegsR = T(nil, { 0, 0, -8 * scr })
	end
	return p
end

-- ---------------------------------------------------------------- Sandstone Sentinel: fists overhead, then the ground slam
function POSE.F3SandstoneSentinel(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, nil, sq(0.012 * sin(w * 2)))
		p.Torso = T(nil, { 1.5 * sin(w * 2), 0, 2.5 * sin(w) })
		p.Head = T(nil, { 2 * sin(w * 2 + 1), 0, 9 * sin(w + 0.8) })
		p.ArmL = T({ 0, 0, 0.04 * sin(w * 2) }, { 2 * sin(w * 2), 0, 1.5 * sin(w) })
		p.ArmR = T({ 0, 0, 0.04 * sin(w * 2 + 1.5) }, { -2 * sin(w * 2), 0, -1.5 * sin(w) })
		p.Float = T({ 0, 0, 0.05 * sin(w * 2) }, { 0, 0, 360 * t })
		p.Halo = T(nil, { 0, 6 * sin(w), 5 * sin(w * 2) }, 1 + 0.02 * sin(w * 2))
	elseif clip == "walk" then
		local bob = abs(sin(w))
		p.Move = T({ 0, 0, 0.04 * bob })
		p.Body = T(nil, { 2, 0, 3 * sin(w) })
		p.Torso = T(nil, { 1.5 * sin(w * 2), 0, 5 * sin(w) })
		p.Head = T(nil, { -2, 0, 6 * sin(w + 1) })
		p.ArmL = T({ 0, 0, 0.03 * sin(w * 2) }, { -14 * sin(w), 0, 2 })
		p.ArmR = T({ 0, 0, 0.03 * sin(w * 2 + 1.5) }, { 14 * sin(w), 0, -2 })
		p.LegL = T(nil, { -26 * sin(w), 0, 0 })
		p.LegR = T(nil, { 26 * sin(w), 0, 0 })
		p.Float = T({ 0, 0, 0.05 * sin(w * 2) }, { 0, 0, 360 * t })
		p.Halo = T(nil, { 0, 6 * sin(w), 5 * sin(w * 2) })
	elseif clip == "death" then
		local d = dcurve(t)
		local crumble = k(t, { 0, 0, 0.5, 0, 1, 1 })
		p.Move = T({ 0, -0.1 * d, -0.5 * d })
		p.Body = T(nil, { 20 * d, 0, 6 * d }, sq(-0.15 * d))
		p.Torso = T(nil, { 34 * d, 0, 10 * d })
		p.Head = T({ 0, 0, -0.1 * d }, { 40 * d, 0, 24 * d })
		p.ArmL = T({ -0.1 * d, 0, -0.3 * d }, { -20 * d, 0, -30 * d })
		p.ArmR = T({ 0.1 * d, 0, -0.5 * d }, { -50 * d, 0, 40 * d })
		p.LegL = T(nil, { -26 * d, 0, 0 })
		p.LegR = T(nil, { 28 * d, 0, 0 })
		p.Float = T({ 0, 0, -1.3 * crumble }, { 0, 0, 90 * d }, 1 - 0.4 * crumble)
		p.Halo = T({ 0, 0, -0.5 * d }, { 40 * d, 0, 30 * d })
	else
		local up = k(t, { 0, 0, 0.44, 1, 0.52, 1, 0.60, 0, 1, 0 })
		local dn = k(t, { 0.46, 0, 0.58, 1, 0.74, 0.8, 1, 0 })
		local arm = k(t, { 0, 0, 0.44, -160, 0.58, -22, 0.8, -12, 1, 0 })
		p.Move = T({ 0, -0.25 * dn, -0.12 * dn })
		p.Body = T(nil, nil, sq(-0.04 * dn))
		p.Torso = T(nil, { k(t, { 0, 0, 0.44, -16, 0.58, 24, 0.8, 14, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.44, -10, 0.58, 16, 1, 0 }), 0, 0 })
		p.ArmL = T(nil, { arm, 0, -10 * up })
		p.ArmR = T(nil, { arm, 0, 10 * up })
		p.LegL = T(nil, { k(t, { 0, 0, 0.44, 8, 0.6, -14, 1, 0 }), 0, 0 })
		p.LegR = T(nil, { k(t, { 0, 0, 0.44, -6, 0.6, 12, 1, 0 }), 0, 0 })
		p.Float = T({ 0, 0, 0.3 * up - 0.1 * dn }, { 0, 0, 360 * t * (1.5 + 2 * up) }, 1 + 0.2 * up)
		p.Halo = T(nil, { 0, 10 * sin(t * TAU * 8) * dn, 6 * sin(t * TAU * 3) }, 1 + 0.08 * up)
	end
	return p
end

-- ---------------------------------------------------------------- Mirage Djinn: twirls both hands, flings a whirlwind (ranged)
function POSE.F3MirageDjinn(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Smoke = T(nil, { 0, 0, 360 * t })
		p.Torso = T({ 0, 0, 0.06 * sin(w) }, { 3 * sin(w * 2), 0, 5 * sin(w) })
		p.Head = T(nil, { 3 * sin(w * 2 + 1), 0, 8 * sin(w + 1) })
		p.ArmL = T({ 0, 0.02 * sin(w * 2), 0.07 * sin(w * 2) }, { 5 * sin(w * 2), 0, 4 * sin(w) })
		p.ArmR = T({ 0, 0.02 * sin(w * 2 + 1.5), 0.07 * sin(w * 2 + 1.5) }, { -5 * sin(w * 2), 0, -4 * sin(w) })
		p.Ground = T(nil, { 0, 0, -360 * t })
	elseif clip == "walk" then
		p.Move = T({ 0, 0, 0.08 * sin(w * 2) })
		p.Body = T(nil, { 6, 0, 0 })
		p.Smoke = T(nil, { 0, 0, 720 * t })
		p.Torso = T(nil, { 4 + 2 * sin(w * 2), 0, 6 * sin(w) })
		p.Head = T(nil, { -3, 0, 6 * sin(w + 1) })
		p.ArmL = T({ 0, 0, 0.05 * sin(w * 2) }, { -18 * sin(w * 2), 0, 8 })
		p.ArmR = T({ 0, 0, 0.05 * sin(w * 2 + 1.5) }, { -18 * sin(w * 2 + 1.5), 0, -8 })
		p.Ground = T(nil, { 0, 0, -360 * t })
	elseif clip == "death" then
		local d = dcurve(t)
		local gone = k(t, { 0, 0, 0.55, 0, 1, 1 })
		p.Move = T({ 0, 0, -0.8 * d })
		p.Body = T(nil, nil, { 1 - 0.1 * d, 1 - 0.1 * d, 1 - 0.55 * d })
		p.Smoke = T(nil, { 0, 0, 720 * t }, 1 - 0.3 * gone)
		p.Torso = T(nil, { 30 * d, 0, 20 * d })
		p.Head = T(nil, { 30 * d, 0, 30 * d })
		p.ArmL = T({ 0, 0, -0.4 * d }, { -20 * d, 0, -60 * d })
		p.ArmR = T({ 0, 0, -0.4 * d }, { -20 * d, 0, 60 * d })
		p.Ground = T(nil, { 0, 0, -540 * t })
	else
		local sp = k(t, { 0, 0, 0.44, 1, 0.52, 0.7, 1, 0 })
		local rel = k(t, { 0.46, 0, 0.54, 1, 0.8, 0.5, 1, 0 })
		local arm = k(t, { 0, 0, 0.44, -110, 0.54, -78, 0.8, -50, 1, 0 })
		p.Move = T({ 0, -0.2 * rel, 0.15 * sp })
		p.Smoke = T(nil, { 0, 0, 360 * t * (2 + 5 * sp) }, 1 + 0.12 * sp)
		p.Torso = T(nil, { k(t, { 0, 0, 0.44, -8, 0.54, 16, 0.8, 6, 1, 0 }), 0, 40 * sin(t * TAU * 2) * sp })
		p.Head = T(nil, { k(t, { 0, 0, 0.44, -10, 0.54, 10, 1, 0 }), 0, 0 })
		p.ArmL = T(nil, { arm, 0, -24 - 40 * sin(t * TAU * 3) * sp })
		p.ArmR = T(nil, { arm, 0, 24 + 40 * sin(t * TAU * 3 + 3.1) * sp })
		p.Ground = T(nil, { 0, 0, -360 * t * (1 + 3 * sp) })
	end
	return p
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
local HIT_T = { F3DuneScuttler = 0.52, F3SandJerboa = 0.50, F3Pricklet = 0.50, F3SunscaleLizard = 0.50, F3DustJackal = 0.50,
	F3ScorchScorpion = 0.50, F3SandstoneSentinel = 0.56, F3MirageDjinn = 0.50 }
-- heavy move: { pose clip, pose time of the blow }
local HEAVY = { F3SunscaleLizard = { "attack2", 0.55 }, F3ScorchScorpion = { "attack2", 0.52 }, F3SandstoneSentinel = { "attack", 0.56 } }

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

local SAND, SAND2 = Color3.fromRGB(214, 178, 112), Color3.fromRGB(176, 138, 82)
local GOLD, STONE = Color3.fromRGB(240, 196, 70), Color3.fromRGB(180, 150, 105)
local EMBER, FLAME, FLAME2 = Color3.fromRGB(255, 120, 30), Color3.fromRGB(255, 176, 50), Color3.fromRGB(190, 60, 20)
local TURQ = Color3.fromRGB(110, 235, 225)

-- cf = monster ground CFrame, hit = AttackCenter (or a point in front), heavy = the red-warning move, model = server model
function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, right, up = cf.LookVector, cf.RightVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if kind == "F3DuneScuttler" then -- two gold crescents snap shut on the target
		slash(fx, mid - right * 2.0 + look * 0.4, mid + right * 0.3, GOLD, 0.36, 0.2)
		slash(fx, mid + right * 2.0 + look * 0.4, mid - right * 0.3, GOLD, 0.36, 0.2)
		burst(fx, hit + up * 0.4, SAND, 7, Vector3.one * 0.45, 2.2, 1.3, Enum.PartType.Ball)
		ring(fx, hit + up * 0.15, SAND2, 3, 0.25)
	elseif kind == "F3SandJerboa" then -- a quick kick: white-turquoise streak + sand
		slash(fx, mid - look * 1.4 - up * 0.8, hit + up * 1.2 + look * 0.4, Color3.fromRGB(235, 245, 245), 0.4, 0.18)
		burst(fx, hit + up * 0.5, SAND, 7, Vector3.one * 0.4, 2.0, 1.1, Enum.PartType.Ball)
		burst(fx, hit + up * 1.2, TURQ, 4, Vector3.new(0.4, 0.08, 0.2), 1.4, 0.6)
	elseif kind == "F3SunscaleLizard" then
		if heavy then -- fire breath along the warned line
			local len = (model and model:GetAttribute("AttackLength")) or 14
			local from = cf.Position + up * 4.6 + look * 1.6
			for i = 1, 22 do
				task.delay((i - 1) * 0.018, function()
					local u = i / 22
					local dist = 2 + (len - 2) * u
					local target = cf.Position + up * (3.6 - 2.4 * u) + look * dist + right * (math.random() - 0.5) * 1.8 * u
					local col = i % 3 == 0 and FLAME2 or (i % 2 == 0 and EMBER or FLAME)
					local sz = Vector3.one * (0.9 + 1.5 * u)
					local b = bit(fx, sz, col, CFrame.new(from), Enum.PartType.Ball)
					b.Transparency = 0.15
					go(b, 0.42, { CFrame = CFrame.new(target), Size = sz * 1.5, Transparency = 0.95 })
				end)
			end
			burst(fx, cf.Position + up * 0.4 + look * len, EMBER, 6, Vector3.one * 0.3, 1.8, 1.6, Enum.PartType.Ball, 0.5)
		else -- three orange claw rakes
			for i = -1, 1 do
				local o = right * i * 0.7
				slash(fx, mid + o + up * 1.6 - look * 0.6, hit + o + up * 0.4 + look * 0.5, Color3.fromRGB(255, 190, 90), 0.2, 0.2)
			end
			burst(fx, hit + up * 1.2, EMBER, 4, Vector3.one * 0.25, 1.4, 0.8, Enum.PartType.Ball)
		end
	elseif kind == "F3DustJackal" then -- a pale scimitar arc + flicked sand
		slash(fx, mid + up * 2.2 + right * 1.8 - look * 0.6, hit + up * 0.2 - right * 1.6 + look * 0.6, Color3.fromRGB(225, 232, 240), 0.36, 0.2)
		burst(fx, hit + up * 0.5, SAND, 6, Vector3.one * 0.4, 2.0, 1.0, Enum.PartType.Ball)
	elseif kind == "F3ScorchScorpion" then
		if heavy then -- the fire-tail stinger stabs out along the line and drops embers
			local len = (model and model:GetAttribute("AttackLength")) or 9
			local from = cf.Position + up * 3.2 + look * 1.2
			local tip = cf.Position + up * 1.0 + look * len
			local spike = bit(fx, Vector3.new(0.5, 0.5, 1.6), Color3.fromRGB(250, 150, 40), CFrame.lookAt(from, tip))
			local d = tip - from
			TweenService:Create(spike, TweenInfo.new(0.07), { Size = Vector3.new(0.5, 0.5, d.Magnitude), CFrame = CFrame.lookAt(from + d / 2, tip) }):Play()
			task.delay(0.1, function()
				go(spike, 0.18, { Size = Vector3.new(0.12, 0.12, 0.4), CFrame = CFrame.lookAt(from, tip), Transparency = 0.9 })
			end)
			burst(fx, tip + up * 0.3, EMBER, 8, Vector3.one * 0.32, 2.2, 1.5, Enum.PartType.Ball, 0.45)
			ring(fx, tip + up * 0.1, FLAME2, 2.4, 0.3)
		else -- pinch
			slash(fx, mid - right * 1.8 + look * 0.4, mid + right * 0.3, Color3.fromRGB(230, 140, 70), 0.32, 0.2)
			slash(fx, mid + right * 1.8 + look * 0.4, mid - right * 0.3, Color3.fromRGB(230, 140, 70), 0.32, 0.2)
			burst(fx, hit + up * 0.4, SAND, 6, Vector3.one * 0.4, 2.0, 1.2, Enum.PartType.Ball)
		end
	elseif kind == "F3SandstoneSentinel" then -- ground slam: rising dust ring, stone chunks, a thin gold ring
		burst(fx, hit + up * 0.5, STONE, 14, Vector3.new(0.9, 0.7, 0.8), radius * 0.85, 2.0, Enum.PartType.Block, 0.5)
		burst(fx, hit + up * 0.4, SAND, 10, Vector3.one * 0.7, radius * 0.9, 1.4, Enum.PartType.Ball, 0.55)
		ring(fx, hit + up * 0.15, SAND2, radius, 0.45)
		ring(fx, hit + up * 0.2, GOLD, radius * 0.6, 0.3)
	end
end

-- ranged shots: Pricklet = a turquoise needle ball, Djinn = a pale gold whirl
function M.Projectile(kind)
	if kind ~= "F3Pricklet" and kind ~= "F3MirageDjinn" then
		return nil
	end
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F3Pricklet" then
		p.Size = Vector3.one * 1.0
		p.Color = TURQ
	else
		p.Size = Vector3.one * 1.5
		p.Color = Color3.fromRGB(240, 220, 160)
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F3Pricklet" then
		for i = 1, 7 do
			local a = i / 7 * TAU
			local d = Vector3.new(cos(a), 0.2 + math.random() * 0.5, sin(a)).Unit
			slash(fx, at, at + d * 1.7, TURQ, 0.14, 0.25)
		end
		burst(fx, at, Color3.fromRGB(80, 160, 90), 4, Vector3.one * 0.25, 1.2, 0.6, Enum.PartType.Ball, 0.35)
	elseif kind == "F3MirageDjinn" then
		burst(fx, at, SAND, 10, Vector3.one * 0.6, 2.2, 1.0, Enum.PartType.Ball, 0.5)
		ring(fx, at, Color3.fromRGB(240, 220, 160), 2.2, 0.32)
		ring(fx, at + Vector3.new(0, 0.5, 0), TURQ, 1.4, 0.25)
	end
end

return M
