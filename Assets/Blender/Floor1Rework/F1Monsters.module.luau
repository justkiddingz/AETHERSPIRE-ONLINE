-- Floor 1 monsters v2 (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f1_rework_anim.py) played in code,
-- plus death / charge poses and a small hit effect per monster. Used by MonsterVisualClient (newBaked / updateBaked).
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
local function wings(p, angle, sweep)
	sweep = sweep or 0
	p.WingL = T(nil, { 0, angle, sweep })
	p.WingR = T(nil, { 0, -angle, -sweep })
end
local function gait(p, w, swing, lift)
	for _, g in { { "LegFL", 0 }, { "LegBR", 0 }, { "LegFR", PI }, { "LegBL", PI } } do
		p[g[1]] = T({ 0, 0, lift * max(0, cos(w + g[2])) }, { -swing * sin(w + g[2]), 0, 0 })
	end
end

-- ===================================================================== rigs: part -> { pivot, parent }
local function pair(t, name, x, y, z, parent)
	t[name .. "L"] = { { -x, y, z }, parent }
	t[name .. "R"] = { { x, y, z }, parent }
end
local RIG = {}
do
	local r = { Body = { { 0, 0, 0 } }, Crown = { { 0, 0, 1.07 } } }
	pair(r, "Wing", 0.44, 0.2, 0.52, "Body")
	RIG.F1Slime = r
	r = { Body = { { 0, 0.2, 0.45 } }, Head = { { 0, -0.25, 0.68 }, "Body" }, Tail = { { 0, 0.52, 0.5 }, "Body" } }
	pair(r, "Ear", 0.12, -0.32, 0.95, "Head")
	pair(r, "LegF", 0.17, -0.20, 0.46, "Body")
	pair(r, "LegB", 0.25, 0.34, 0.38)
	RIG.F1Hornhare = r
	r = { Body = { { 0, 0, 0.35 } }, Hair = { { 0, 0, 0.92 }, "Body" } }
	pair(r, "Wing", 0.16, 0.25, 0.63, "Body")
	pair(r, "Arm", 0.27, -0.03, 0.64, "Body")
	pair(r, "Leg", 0.12, 0, 0.30)
	RIG.F1Sproutling = r
	r = { Body = { { 0, 0.55, 0.95 } }, Head = { { 0, -0.68, 1.16 }, "Body" }, Jaw = { { 0, -1.0, 0.98 }, "Head" } }
	pair(r, "LegF", 0.45, -0.36, 1.10, "Body")
	pair(r, "LegB", 0.40, 0.58, 0.96)
	RIG.F1Bear = r
	r = { Body = { { 0, 0, 0.15 } }, Head = { { 0, 0, 0.9 }, "Body" }, Cap = { { 0, 0, 1.15 }, "Head" } }
	pair(r, "Arm", 0.30, -0.02, 0.78, "Body")
	pair(r, "Foot", 0.17, -0.05, 0.10)
	RIG.F1Capshroom = r
	r = { Body = { { 0, 0.2, 0.75 } }, Head = { { 0, -0.55, 0.85 }, "Body" }, Tail = { { 0, 0.8, 0.8 }, "Body" } }
	pair(r, "LegF", 0.36, -0.35, 0.65, "Body")
	pair(r, "LegB", 0.36, 0.5, 0.65)
	RIG.F1Rotboar = r
	r = { Base = { { 0, 0, 0.5 } }, Body = { { 0, 0, 1.45 } }, Head = { { 0, -0.05, 2.2 }, "Body" },
		Ring = { { 0, 0.2, 1.95 }, "Body" }, Rock = { { 0, -0.35, 3.05 } } }
	pair(r, "Shoulder", 0.85, 0.02, 2.0, "Body")
	pair(r, "Fist", 1.05, -0.1, 1.36)
	RIG.F1Mossguard = r
	r = { Body = { { 0, 0.4, 0.95 } }, Head = { { 0, -0.55, 1.18 }, "Body" }, Jaw = { { 0, -0.95, 1.27 }, "Head" } }
	pair(r, "LegF", 0.25, -0.40, 0.98, "Body")
	pair(r, "LegB", 0.22, 0.46, 0.95)
	pair(r, "Tail", 0.05, 0.70, 1.0, "Body")
	RIG.F1Thornwolf = r
end

-- ===================================================================== poses (clip = idle / walk / attack / death / charge)
local HIT_T = { F1Slime = 0.57, F1Hornhare = 0.52, F1Sproutling = 0.50, F1Bear = 0.60, F1Capshroom = 0.55,
	F1Rotboar = 0.62, F1Mossguard = 0.56, F1Thornwolf = 0.56 }

-- four-legged death: flinch, roll onto the side, legs relax
local function topple(t, lift, jaw)
	local p = {}
	local roll = k(t, { 0, 0, 0.18, -8, 0.5, 92, 0.62, 80, 0.75, 86, 1, 86 })
	p.Move = T({ 0, 0, lift * k(t, { 0, 0, 0.2, 0.5, 0.5, 1, 1, 1 }) }, { 0, roll, 0 })
	p.Head = T(nil, { k(t, { 0, 0, 0.18, -24, 0.55, 20, 1, 14 }), 0, 0 })
	for _, n in { "L", "R" } do
		p["LegF" .. n] = T(nil, { k(t, { 0, 0, 0.3, -35, 0.7, -14, 1, -10 }), 0, 0 })
		p["LegB" .. n] = T(nil, { k(t, { 0, 0, 0.3, 30, 0.7, 12, 1, 10 }), 0, 0 })
		p["Ear" .. n] = T(nil, { k(t, { 0, 0, 0.5, 40, 1, 30 }), 0, 0 })
		p["Tail" .. n] = T(nil, { k(t, { 0, 0, 0.5, -30, 1, -30 }), 0, 0 })
	end
	if jaw then
		p.Jaw = T(nil, { k(t, { 0, 0, 0.2, 34, 1, 22 }), 0, 0 })
	end
	return p
end

local POSE = {}

function POSE.F1Slime(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Move = T({ 0, 0, 0.06 + 0.05 * sin(w) })
		p.Body = T(nil, nil, sq(0.05 * sin(w * 2)))
		wings(p, 10 + 18 * sin(w * 2))
		p.Crown = T({ 0, 0, 0.04 * sin(w + 1.2) }, { 0, 0, 360 * t })
	elseif clip == "walk" then
		local up = arc(t, 0.22, 0.78)
		p.Move = T({ 0, 0, up * 0.42 })
		p.Body = T(nil, { k(t, { 0, 0, 0.18, -6, 0.35, 12, 0.65, -4, 0.85, 0 }), 0, 0 },
			sq(k(t, { 0, 0, 0.18, -0.24, 0.30, 0.22, 0.55, 0.04, 0.74, 0.12, 0.82, -0.26, 1, 0 })))
		wings(p, k(t, { 0, -5, 0.2, 42, 0.42, -34, 0.62, 38, 0.8, -22, 1, -5 }))
		p.Crown = T({ 0, 0.05, -0.05 * up }, { 0, 0, 360 * t })
	elseif clip == "attack" then
		local z = k(t, { 0, 0, 0.12, 0, 0.35, 0.85, 0.45, 0.8, 0.55, 0, 0.78, 0, 0.88, 0.3, 1, 0 })
		p.Move = T({ 0, k(t, { 0, 0, 0.35, 0.25, 0.55, -1.15, 0.72, -1.15, 1, 0 }), z })
		p.Body = T(nil, { k(t, { 0, 0, 0.35, -22, 0.52, 38, 0.60, 0, 1, 0 }), 0, 0 },
			sq(k(t, { 0, 0, 0.12, -0.28, 0.25, 0.2, 0.42, 0.06, 0.52, 0.28, 0.58, -0.42, 0.72, 0.08, 1, 0 })))
		wings(p, k(t, { 0, 0, 0.12, -20, 0.35, 62, 0.45, 55, 0.57, -38, 0.75, 10, 1, 0 }),
			k(t, { 0, 0, 0.35, -20, 0.57, 35, 1, 0 }))
		p.Crown = T({ 0, 0, k(t, { 0, 0, 0.35, 0.18, 0.58, -0.28, 0.7, 0.12, 1, 0 }) }, { 0, 0, 720 * t })
	else -- death: pop up, then melt flat
		p.Move = T({ 0, 0, 0.35 * arc(t, 0, 0.3) })
		p.Body = T(nil, nil, { k(t, { 0, 1, 0.3, 0.85, 0.55, 1.35, 1, 1.55 }), k(t, { 0, 1, 0.3, 0.85, 0.55, 1.35, 1, 1.55 }),
			k(t, { 0, 1, 0.3, 1.3, 0.55, 0.42, 1, 0.2 }) })
		wings(p, k(t, { 0, 0, 0.3, 50, 0.6, -50, 1, -60 }))
		p.Crown = T({ k(t, { 0, 0, 1, 0.45 }), 0, k(t, { 0, 0, 0.3, 0.2, 0.7, -0.95, 1, -0.95 }) }, { 0, k(t, { 0, 0, 0.7, 25, 1, 25 }), 0 })
	end
	return p
end

function POSE.F1Hornhare(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, nil, { 1, 1, 1 + 0.025 * sin(w * 2) })
		p.Head = T({ 0, 0, 0.01 * sin(w * 2) }, { 5 * sin(w), 0, 10 * sin(w) })
		local tw = arc(t, 0.30, 0.40) + arc(t, 0.42, 0.52)
		p.EarL = T(nil, { -6 * sin(w) - 28 * tw, -4 * sin(w), 0 })
		p.EarR = T(nil, { -6 * sin(w + 1.1), 4 * sin(w), 0 })
		p.Tail = T(nil, { 0, 14 * sin(w * 3), 0 })
	elseif clip == "walk" then
		local up = arc(t, 0.25, 0.85)
		p.Move = T({ 0, 0, 0.36 * up })
		p.Body = T(nil, { k(t, { 0, 0, 0.2, -8, 0.38, -20, 0.6, 4, 0.82, 20, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.38, 12, 0.82, -14, 1, 0 }), 0, 0 })
		for _, n in { "L", "R" } do
			p["LegB" .. n] = T(nil, { k(t, { 0, 0, 0.18, -18, 0.40, 55, 0.65, 20, 0.9, -22, 1, 0 }), 0, 0 })
			p["LegF" .. n] = T(nil, { k(t, { 0, 0, 0.22, 20, 0.45, -55, 0.7, -30, 0.86, 18, 1, 0 }), 0, 0 })
			p["Ear" .. n] = T(nil, { k(t, { 0, 0, 0.35, -34, 0.7, 6, 0.9, 18, 1, 0 }), 0, 0 })
		end
		p.Tail = T(nil, { 20 * up, 0, 0 })
	elseif clip == "attack" then
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.28, 0.52, -1.5, 0.70, -1.55, 0.85, -0.5, 1, 0 }),
			0.22 * arc(t, 0.38, 0.56) + 0.24 * arc(t, 0.72, 0.95) })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, 14, 0.46, 20, 0.60, 10, 0.72, -8, 1, 0 }), 0, 0 },
			{ 1, k(t, { 0, 1, 0.34, 0.9, 0.50, 1.18, 0.7, 1, 1, 1 }), k(t, { 0, 1, 0.34, 0.82, 0.50, 0.94, 0.7, 1, 1, 1 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.30, 18, 0.50, 28, 0.62, 20, 0.72, -34, 0.9, 0 }), 0, 0 })
		for _, n in { "L", "R" } do
			p["LegB" .. n] = T(nil, { k(t, { 0, 0, 0.34, -26, 0.50, 62, 0.66, 10, 0.8, -20, 1, 0 }), 0, 0 })
			p["LegF" .. n] = T(nil, { k(t, { 0, 0, 0.34, 16, 0.50, -62, 0.64, 8, 0.82, -30, 1, 0 }), 0, 0 })
			p["Ear" .. n] = T(nil, { k(t, { 0, 0, 0.34, 22, 0.50, -48, 0.7, -20, 1, 0 }), 0, 0 })
		end
	else
		return topple(t, 0.3)
	end
	return p
end

function POSE.F1Sproutling(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Move = T({ 0, 0, 0.02 + 0.02 * sin(w * 2) })
		p.Body = T(nil, { 0, 4 * sin(w), 5 * sin(w) })
		p.LegL = T({ 0, 0, -0.02 - 0.02 * sin(w * 2) })
		p.LegR = p.LegL
		p.Hair = T(nil, { 4 * sin(w * 2), -5 * sin(w), 0 })
		wings(p, 12 * sin(w * 4), 5 * sin(w * 4))
		p.ArmL = T(nil, { 8 * sin(w), 0, 0 })
		p.ArmR = T(nil, { -4 * sin(w), 0, 0 })
	elseif clip == "walk" then
		local s = sin(w)
		p.Move = T({ 0, 0, 0.07 * abs(cos(w)) })
		p.Body = T(nil, { 9, 9 * s, -7 * s })
		p.LegL = T({ 0, 0, 0.09 * max(0, cos(w)) }, { -34 * sin(w), 0, 0 })
		p.LegR = T({ 0, 0, 0.09 * max(0, cos(w + PI)) }, { -34 * sin(w + PI), 0, 0 })
		p.ArmL = T(nil, { 32 * s, 0, 0 })
		p.ArmR = T(nil, { -14 * s, 0, 0 })
		p.Hair = T(nil, { -8 + 7 * sin(w * 2), 0, 0 })
		wings(p, 20 * sin(w * 4))
	elseif clip == "attack" then
		p.Move = T({ 0, k(t, { 0, 0, 0.36, 0.22, 0.50, -0.55, 0.70, -0.5, 1, 0 }), 0.18 * arc(t, 0.38, 0.55) })
		p.Body = T(nil, { k(t, { 0, 0, 0.36, -10, 0.50, 22, 0.70, 18, 1, 0 }), 0, k(t, { 0, 0, 0.36, -34, 0.50, 22, 0.70, 18, 1, 0 }) })
		p.ArmR = T({ 0, k(t, { 0, 0, 0.36, 0.25, 0.50, -0.42, 0.70, -0.36, 1, 0 }), k(t, { 0, 0, 0.36, 0.12, 0.50, 0, 1, 0 }) },
			{ k(t, { 0, 0, 0.36, 55, 0.50, 82, 0.70, 80, 1, 0 }), 0, k(t, { 0, 0, 0.36, 22, 0.50, -14, 0.70, -10, 1, 0 }) })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.36, -45, 0.52, 40, 1, 0 }), 0, 0 })
		p.Hair = T(nil, { k(t, { 0, 0, 0.36, 14, 0.52, -26, 0.75, 8, 1, 0 }), 0, 0 })
		wings(p, k(t, { 0, 0, 0.36, 35, 0.52, -30, 1, 0 }))
		p.LegL = T(nil, { k(t, { 0, 0, 0.50, -28, 0.72, -28, 1, 0 }), 0, 0 })
		p.LegR = T(nil, { k(t, { 0, 0, 0.50, 30, 0.72, 30, 1, 0 }), 0, 0 })
	else -- death: falls on its back, wings and hair wilt
		p.Move = T({ 0, 0, 0.25 * k(t, { 0, 0, 0.55, 1, 1, 1 }) }, { k(t, { 0, 0, 0.2, 8, 0.55, -88, 0.68, -78, 0.8, -86, 1, -86 }), 0, 0 })
		p.Hair = T(nil, { k(t, { 0, 0, 0.5, 30, 1, 30 }), 0, 0 })
		wings(p, k(t, { 0, 0, 0.6, -40, 1, -45 }))
		p.ArmL = T(nil, { 0, k(t, { 0, 0, 0.6, 55, 1, 55 }), 0 })
		p.ArmR = T(nil, { 0, k(t, { 0, 0, 0.6, -55, 1, -55 }), 0 })
	end
	return p
end

function POSE.F1Bear(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local b = sin(w * 2)
		p.Body = T(nil, nil, { 1 + 0.018 * b, 1, 1 + 0.022 * b })
		p.Head = T(nil, { 7 * sin(w) + 2 * b, 0, 16 * sin(w) })
		p.Jaw = T(nil, { 4 + 16 * arc(t, 0.55, 0.85), 0, 0 })
	elseif clip == "walk" then
		gait(p, w, 26, 0.17)
		p.Body = T({ 0, 0, 0.05 * abs(cos(w)) }, { 2 * sin(w * 2), 3 * sin(w), 3 * sin(w) })
		p.Head = T(nil, { 6 + 5 * sin(w * 2), 0, -8 * sin(w) })
		p.Jaw = T(nil, { 5, 0, 0 })
	elseif clip == "attack" then
		p.Move = T({ 0, k(t, { 0, 0, 0.45, 0.1, 0.60, -0.55, 0.82, -0.5, 1, 0 }), 0 })
		p.Body = T(nil, { k(t, { 0, 0, 0.12, 4, 0.40, -34, 0.50, -36, 0.60, 7, 0.78, 4, 1, 0 }), 0, 0 },
			{ 1, 1, k(t, { 0, 1, 0.58, 1, 0.64, 0.9, 0.8, 1, 1, 1 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.40, 6, 0.50, -14, 0.60, 22, 0.8, 8, 1, 0 }), 0, 0 })
		p.Jaw = T(nil, { k(t, { 0, 0, 0.30, 12, 0.48, 46, 0.58, 40, 0.66, 4, 1, 0 }), 0, 0 })
		for side, n in { [-1] = "L", [1] = "R" } do
			p["LegF" .. n] = T(nil, { k(t, { 0, 0, 0.40, -52, 0.50, -78, 0.60, -2, 0.78, 0, 1, 0 }),
				side * k(t, { 0, 0, 0.48, -20, 0.60, 0 }), 0 })
			p["LegB" .. n] = T(nil, { k(t, { 0, 0, 0.40, 6, 0.60, -8, 1, 0 }), 0, 0 })
		end
	else
		return topple(t, 0.62, true)
	end
	return p
end

function POSE.F1Rotboar(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local b = sin(w * 2)
		p.Body = T(nil, nil, { 1 + 0.02 * b, 1, 1 + 0.025 * b })
		p.Head = T(nil, { 6 * sin(w * 2) + 8 * arc(t, 0.55, 0.9), 0, 8 * sin(w) })
		p.Tail = T(nil, { 0, 20 * sin(w * 3), 18 * sin(w * 3) })
	elseif clip == "walk" then
		gait(p, w, 30, 0.13)
		p.Body = T({ 0, 0, 0.045 * abs(cos(w)) }, { 3 * sin(w * 2), 4 * sin(w), 0 })
		p.Head = T(nil, { 8 + 6 * sin(w * 2), 0, -6 * sin(w) })
		p.Tail = T(nil, { 0, 25 * sin(w * 2), 0 })
	elseif clip == "attack" then -- Gore: head low, short step, tusks rip upwards
		p.Move = T({ 0, k(t, { 0, 0, 0.36, 0.25, 0.60, -0.8, 0.74, -0.8, 1, 0 }), 0.1 * arc(t, 0.5, 0.7) })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, 9, 0.52, 12, 0.62, -15, 0.78, -4, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.34, 30, 0.52, 34, 0.63, -44, 0.78, -22, 1, 0 }), 0, 0 })
		p.Tail = T(nil, { 30 * arc(t, 0.1, 0.8), 25 * sin(t * TAU * 5), 0 })
	elseif clip == "windup" then -- Charge wind-up: paw the ground twice
		local paw = arc(t, 0.1, 0.45) + arc(t, 0.5, 0.85)
		p.Body = T(nil, { 10 * min(1, t * 3), 0, 0 })
		p.Head = T(nil, { 32 * min(1, t * 2), 0, 0 })
		p.LegFL = T({ 0, 0, 0.14 * paw }, { -38 * paw, 0, 0 })
		p.Tail = T(nil, { 30 * t, 25 * sin(t * TAU * 4), 0 })
	elseif clip == "dash" then
		gait(p, w, 46, 0.2)
		p.Body = T({ 0, 0, 0.1 * abs(cos(w)) }, { 12, 0, 0 })
		p.Head = T(nil, { 34, 0, 0 })
		p.Tail = T(nil, { 35, 25 * sin(w * 2), 0 })
	elseif clip == "recover" then
		p.Body = T(nil, { k(t, { 0, 12, 0.3, -14, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 34, 0.3, -40, 1, 0 }), 0, 0 })
	else
		return topple(t, 0.5)
	end
	return p
end

function POSE.F1Thornwolf(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local b = sin(w * 2)
		p.Body = T(nil, { 2 * sin(w), 0, 0 }, { 1 + 0.015 * b, 1, 1 + 0.02 * b })
		p.Head = T(nil, { 6 + 4 * sin(w), 0, 18 * sin(w) })
		p.Jaw = T(nil, { 8 + 5 * b, 0, 0 })
		p.TailL = T(nil, { 10 * sin(w), 0, 16 * sin(w) })
		p.TailR = T(nil, { 10 * sin(w + 1.4), 0, 16 * sin(w + 1.4) })
	elseif clip == "walk" then
		gait(p, w, 34, 0.17)
		p.Body = T({ 0, 0, 0.05 * abs(cos(w)) }, { 4 + 3 * sin(w * 2), 3 * sin(w), 4 * sin(w) })
		p.Head = T(nil, { 12 + 4 * sin(w * 2), 0, -5 * sin(w) })
		p.Jaw = T(nil, { 9, 0, 0 })
		p.TailL = T(nil, { 6 * sin(w * 2), 0, 22 * sin(w) })
		p.TailR = T(nil, { 6 * sin(w * 2 + 1), 0, 22 * sin(w + 1.2) })
	elseif clip == "attack" then
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.25, 0.56, -1.45, 0.76, -1.45, 1, 0 }), 0.7 * arc(t, 0.36, 0.60) + 0.2 * arc(t, 0.78, 0.96) })
		p.Body = T(nil, { k(t, { 0, 0, 0.30, 12, 0.42, -22, 0.55, 18, 0.72, 8, 1, 0 }), 0, 0 },
			{ 1, 1, k(t, { 0, 1, 0.30, 0.86, 0.45, 1.04, 0.62, 0.9, 0.8, 1, 1, 1 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.30, 16, 0.45, -26, 0.58, 20, 0.66, -8, 0.72, 18, 1, 0 }), 0,
			k(t, { 0, 0, 0.62, 0, 0.70, -18, 0.78, 14, 0.9, 0 }) })
		p.Jaw = T(nil, { k(t, { 0, 8, 0.46, 50, 0.56, 2, 0.65, 40, 0.72, 2, 1, 8 }), 0, 0 })
		for _, n in { "L", "R" } do
			p["LegF" .. n] = T(nil, { k(t, { 0, 0, 0.30, 14, 0.45, -66, 0.58, -6, 0.76, 0, 1, 0 }), 0, 0 })
			p["LegB" .. n] = T(nil, { k(t, { 0, 0, 0.30, -22, 0.45, 55, 0.60, -14, 0.76, 0, 1, 0 }), 0, 0 })
		end
		local lash = k(t, { 0, 0, 0.30, 35, 0.55, -30, 0.75, 20, 1, 0 })
		p.TailL = T(nil, { lash, 0, -lash * 0.6 })
		p.TailR = T(nil, { lash, 0, lash * 0.6 })
	else
		return topple(t, 0.36, true)
	end
	return p
end

function POSE.F1Capshroom(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, { 0, 3 * sin(w), 0 }, sq(0.03 * sin(w * 2)))
		p.Head = T(nil, { 4 * sin(w), 0, 12 * sin(w) })
		p.Cap = T({ 0, 0, 0.025 * sin(w * 2 + 0.6) }, { 0, -4 * sin(w + 0.8), 0 })
		p.ArmL = T(nil, { -10 - 8 * sin(w * 2), 0, 0 })
		p.ArmR = T(nil, { 4 * sin(w), 0, 0 })
	elseif clip == "walk" then
		local s = sin(w)
		p.Move = T({ 0, 0, 0.07 * abs(cos(w)) })
		p.Body = T(nil, { 7, 11 * s, 6 * s }, sq(0.05 * cos(2 * w)))
		p.Head = T(nil, { 0, -7 * s, -4 * s })
		p.Cap = T({ 0, 0, 0.05 * sin(w * 2 - 1.1) }, { 7 * sin(w * 2 - 0.9), 0, 0 })
		p.FootL = T({ 0, -0.17 * sin(w), 0.12 * max(0, cos(w)) })
		p.FootR = T({ 0, -0.17 * sin(w + PI), 0.12 * max(0, cos(w + PI)) })
		p.ArmL = T(nil, { 28 * s, 0, 0 })
		p.ArmR = T(nil, { -12 * s, 0, 0 })
	elseif clip == "attack" then
		p.Body = T(nil, { k(t, { 0, 0, 0.40, -16, 0.55, 24, 0.75, 16, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.40, 0.1, 0.55, -0.14, 0.75, 0, 1, 0 })))
		p.Head = T(nil, { k(t, { 0, 0, 0.40, -12, 0.55, 18, 1, 0 }), 0, 0 })
		p.Cap = T(nil, { k(t, { 0, 0, 0.42, 10, 0.58, -18, 0.72, 10, 1, 0 }), 0, 0 }, 1 + 0.18 * arc(t, 0.45, 0.68))
		p.ArmR = T({ 0, 0, k(t, { 0, 0, 0.40, 0.22, 0.55, 0, 1, 0 }) }, { k(t, { 0, 0, 0.40, -62, 0.55, 55, 0.75, 40, 1, 0 }), 0, 0 })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.40, -120, 0.55, -55, 0.75, -50, 1, 0 }), 0, 0 })
	else -- death: sags and tips over, the cap rolls off
		p.Body = T(nil, { k(t, { 0, 0, 0.5, 28, 1, 30 }), 0, 0 }, { 1, 1, k(t, { 0, 1, 0.5, 0.62, 1, 0.55 }) })
		p.Head = T(nil, { k(t, { 0, 0, 0.3, -20, 0.6, 30, 1, 30 }), 0, 0 })
		p.Cap = T({ k(t, { 0, 0, 0.4, 0.1, 0.8, 0.55, 1, 0.55 }), 0, k(t, { 0, 0, 0.3, 0.25, 0.7, -0.45, 1, -0.45 }) },
			{ 0, k(t, { 0, 0, 0.7, 55, 1, 55 }), 0 })
	end
	return p
end

function POSE.F1Mossguard(clip, t)
	local p, w = {}, t * TAU
	p.Rock = T(nil, nil, 0.001)
	if clip == "idle" then
		local h = sin(w)
		p.Body = T({ 0, 0, 0.09 * h })
		p.Head = T({ 0, 0, 0.03 * sin(w + 0.9) }, { 3 * h, 0, 13 * sin(w) })
		p.FistL = T({ 0, 0, 0.14 * sin(w - 1.0) }, { 0, 0, 8 * h })
		p.FistR = T({ 0, 0, 0.14 * sin(w - 1.8) }, { 0, 0, -8 * h })
		p.Ring = T(nil, { 0, 45 * t, 0 })
		p.Base = T({ 0, 0, 0.04 * sin(w + 2) }, { 0, 0, 14 * sin(w) })
	elseif clip == "walk" then
		local s = sin(w)
		p.Move = T({ 0, 0, 0.08 + 0.09 * abs(cos(w)) })
		p.Body = T(nil, { 12, 5 * s, 6 * s })
		p.Head = T(nil, { -7, 0, -4 * s })
		p.FistL = T({ 0, 0.48 * s, 0.12 * cos(w) }, { -22 * s, 0, 0 })
		p.FistR = T({ 0, -0.48 * s, -0.12 * cos(w) }, { 22 * s, 0, 0 })
		p.Ring = T(nil, { 0, 45 * t, 0 })
		p.Base = T({ 0, 0.18, 0.06 * sin(w * 2) }, { 0, 0, 60 * s })
	elseif clip == "attack" then
		p.Body = T({ 0, 0, k(t, { 0, 0, 0.42, 0.2, 0.58, -0.18, 1, 0 }) }, { k(t, { 0, 0, 0.42, -18, 0.56, 26, 0.76, 18, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.42, -14, 0.56, 8, 1, 0 }), 0, 0 })
		for side, n in { [-1] = "L", [1] = "R" } do
			p["Fist" .. n] = T({ -side * k(t, { 0, 0, 0.36, 0.52, 0.48, 0.52, 0.58, 0.2, 1, 0 }),
				k(t, { 0, 0, 0.36, 0, 0.48, 0.25, 0.58, -0.95, 0.76, -0.8, 1, 0 }),
				k(t, { 0, 0, 0.36, 1.45, 0.48, 1.65, 0.58, 0.55, 0.76, 0.2, 1, 0 }) },
				{ k(t, { 0, 0, 0.36, -140, 0.48, -165, 0.60, -50, 1, 0 }), 0, 0 })
			p["Shoulder" .. n] = T(nil, { 0, -side * k(t, { 0, 0, 0.45, 28, 0.58, -8, 1, 0 }), 0 })
		end
		p.Ring = T(nil, { 0, k(t, { 0, 0, 0.52, 540, 1, 720 }), 0 }, 1 + 0.2 * arc(t, 0.2, 0.6))
		p.Base = T(nil, { 0, 0, 360 * t })
		if t < 0.56 then -- the boulder leaves as the real projectile at the release
			p.Rock = T({ 0, k(t, { 0, 0, 0.48, 0.2, 0.56, -0.8 }), k(t, { 0, -0.3, 0.46, 0.35, 0.56, 0.2 }) }, nil,
				k(t, { 0, 0.001, 0.15, 0.001, 0.46, 1 }))
		end
	else -- death: crumbles into a heap
		local d = k(t, { 0, 0, 0.15, -0.1, 0.55, 1, 0.68, 0.94, 0.8, 1, 1, 1 })
		p.Body = T({ 0, 0, -1.0 * d }, { 32 * d, 8 * d, 0 })
		p.Head = T({ 0, -0.5 * d, -0.55 * d }, { 55 * d, 0, 20 * d })
		p.FistL = T({ -0.2 * d, -0.2 * d, -1.05 * d }, { 0, 0, 30 * d })
		p.FistR = T({ 0.2 * d, -0.3 * d, -1.05 * d }, { 0, 0, -25 * d })
		p.ShoulderL = T(nil, { 0, -45 * d, 0 })
		p.ShoulderR = T(nil, { 0, 45 * d, 0 })
		p.Ring = T(nil, nil, max(0.001, 1 - d))
		p.Base = T({ 0, 0, -0.25 * d })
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

-- parents before children, once per rig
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

M.Markers = { Attack = 100, Attack_hit = 118, Charge = 210, Charge_go = 228, Charge_dash = 230, Charge_dash_end = 242,
	Charge_end = 262 }

local function clipAt(kind, f)
	if f >= 210 then
		if f < 229 then
			return "windup", math.clamp((f - 210) / 18, 0, 1)
		elseif f < 242.5 then
			return "dash", ((f - 230) % 12) / 12
		end
		return "recover", math.clamp((f - 242) / 20, 0, 1)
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

-- every group at frame f: { pos, rot, s, pivot }  (a template point c moves to pos + rot * (s * (c - pivot)))
function M.Sample(kind, f)
	local clip, t = clipAt(kind, f)
	local p = POSE[kind](clip, t)
	local rig = RIG[kind]
	local mv = p.Move or T()
	local lunge = toR({ mv[1][1], mv[1][2] * 0.55, mv[1][3] }) -- the visual stays near its hitbox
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
local function ring(fx, at, color, r)
	local p = bit(fx, Vector3.new(0.08, 0.6, 0.6), color, CFrame.new(at) * CFrame.Angles(0, 0, math.rad(90)), Enum.PartType.Cylinder)
	p.Transparency = 0.35
	go(p, 0.3, { Size = Vector3.new(0.05, r * 2, r * 2), Transparency = 1 })
end
-- a thin blade-like streak that stretches from a to b and thins out
local function slash(fx, a, b, color, width, dur)
	local d = b - a
	local p = bit(fx, Vector3.new(width, width * 0.35, 0.2), color, CFrame.lookAt(a, b))
	go(p, dur or 0.22, { Size = Vector3.new(width * 0.15, width * 0.1, d.Magnitude), CFrame = CFrame.lookAt(a + d * 0.5, b),
		Transparency = 0.7 })
end

-- cf = monster ground CFrame (look = forward), hit = point on the ground where the blow lands
function M.Strike(kind, fx, cf, hit, color)
	local look, right = cf.LookVector, cf.RightVector
	local up = Vector3.yAxis
	local mid = hit + up * 2
	if kind == "F1Slime" then
		burst(fx, hit + up * 0.5, color, 7, Vector3.one * 0.5, 2.2, 1.6, Enum.PartType.Ball)
		ring(fx, hit + up * 0.15, color, 2.4)
	elseif kind == "F1Hornhare" then
		for i = -1, 1 do
			local side = right * i * 0.7 + up * (abs(i) * -0.35)
			slash(fx, mid - look * 2 + side, mid + look * 0.8 + side * 0.2, Color3.fromRGB(235, 246, 255), 0.28)
		end
	elseif kind == "F1Sproutling" then
		slash(fx, mid - look * 1.8, mid + look * 0.8, Color3.fromRGB(205, 255, 150), 0.3)
		burst(fx, mid, Color3.fromRGB(110, 190, 70), 6, Vector3.new(0.55, 0.08, 0.28), 1.7, 0.8)
	elseif kind == "F1Bear" then
		for i = -1, 1 do
			local s = right * i * 0.75
			slash(fx, mid + up * 1.6 + s - right * 0.5, hit + up * 0.6 + s + right * 0.5, Color3.fromRGB(250, 240, 215), 0.38)
		end
		burst(fx, hit + up * 0.3, Color3.fromRGB(120, 95, 70), 6, Vector3.one * 0.45, 2.4, 1.2)
		ring(fx, hit + up * 0.15, Color3.fromRGB(160, 135, 100), 3)
	elseif kind == "F1Rotboar" then
		for _, i in { -1, 1 } do
			slash(fx, hit + right * i * 0.9 + up * 0.5, mid + up * 1.4 + right * i * 0.3, Color3.fromRGB(245, 235, 200), 0.34)
		end
		burst(fx, hit + up * 0.4, Color3.fromRGB(125, 185, 70), 6, Vector3.one * 0.38, 1.9, 1.1, Enum.PartType.Ball)
	elseif kind == "F1Thornwolf" then
		for _, row in { 1, -1 } do
			for i = -1, 1 do
				local from = mid + right * i * 0.55 + up * row * 1.3
				local p = bit(fx, Vector3.new(0.2, 0.75, 0.2), Color3.fromRGB(245, 235, 225), CFrame.lookAt(from, from + look))
				go(p, 0.16, { CFrame = CFrame.lookAt(from - up * row * 1.05, from - up * row * 1.05 + look), Transparency = 0.3 },
					Enum.EasingStyle.Quart, Enum.EasingDirection.In)
			end
		end
		task.delay(0.15, function()
			burst(fx, mid, Color3.fromRGB(200, 40, 55), 6, Vector3.new(0.12, 0.12, 0.6), 1.5, 0.5)
		end)
	end
end

-- ranged: what flies (nil = use the template Rock) and what happens where it lands
function M.Projectile(kind)
	if kind ~= "F1Capshroom" then
		return nil
	end
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.one * 1.1
	p.Material = Enum.Material.SmoothPlastic
	p.Color = Color3.fromRGB(180, 110, 235)
	p.CastShadow = false
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F1Capshroom" then
		burst(fx, at, Color3.fromRGB(190, 130, 240), 8, Vector3.one * 0.6, 1.8, 0.9, Enum.PartType.Ball, 0.45)
	elseif kind == "F1Mossguard" then
		burst(fx, at, Color3.fromRGB(120, 126, 135), 7, Vector3.one * 0.55, 2.4, 1.2)
		ring(fx, at - Vector3.yAxis * 1.5, Color3.fromRGB(150, 140, 125), 2.6)
	end
end

return M
