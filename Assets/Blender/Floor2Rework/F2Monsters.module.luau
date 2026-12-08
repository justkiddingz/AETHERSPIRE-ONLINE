-- Floor 2 monsters (2026-12-09): the Blender preview poses (Assets/Blender/scripts/f2_rework_anim.py) played in code,
-- plus death poses and small hit effects. Same interface as Shared.F1Monsters, used by MonsterVisualClient.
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

-- ===================================================================== rigs: part -> { pivot, parent }
local function pair(t, name, x, y, z, parent)
	t[name .. "L"] = { { -x, y, z }, parent }
	t[name .. "R"] = { { x, y, z }, parent }
end
local RIG = {}
do
	local r = { Body = { { 0, 0.1, 0.30 } }, Head = { { 0, -0.15, 0.72 }, "Body" }, Back = { { 0, 0.3, 1.05 }, "Body" },
		Tongue = { { 0.06, -0.72, 0.55 }, "Head" } }
	pair(r, "LegF", 0.46, -0.34, 0.50)
	pair(r, "LegB", 0.62, 0.35, 0.36)
	RIG.F2Bogtoad = r
	RIG.F2MireLeech = { Body = { { -0.22, 0.05, 0.28 } }, Tail = { { -0.35, 0.45, 0.20 }, "Body" }, N1 = { { 0.12, -0.02, 0.50 }, "Body" },
		N2 = { { 0.12, 0.08, 0.84 }, "N1" }, N3 = { { 0.02, -0.12, 1.15 }, "N2" }, Head = { { 0, -0.40, 1.26 }, "N3" } }
	r = { Body = { { 0, 0, 0.90 } }, Head = { { 0, 0, 1.36 }, "Body" }, Lantern = { { 0, -0.52, 1.10 }, "Body" }, Motes = { { 0, 0, 1.0 } } }
	pair(r, "Arm", 0.24, 0, 1.18, "Body")
	RIG.F2Mistwisp = r
	r = { Body = { { 0, 0, 0.40 } }, Head = { { 0, -0.55, 0.50 }, "Body" }, Jaw = { { 0, -0.65, 0.38 }, "Head" },
		Tail = { { 0, 0.74, 0.35 }, "Body" }, Back = { { 0, 0.1, 0.65 }, "Body" } }
	pair(r, "LegF", 0.30, -0.38, 0.42)
	pair(r, "LegB", 0.30, 0.45, 0.42)
	RIG.F2SwampLurker = r
	r = { Body = { { 0, 0, 0.28 } }, Head = { { 0, -0.45, 0.80 }, "Body" }, Cap = { { 0.06, 0.06, 1.25 }, "Body" } }
	pair(r, "Arm", 0.54, -0.20, 0.66, "Body")
	pair(r, "Leg", 0.28, 0, 0.34)
	RIG.F2Bloatcap = r
	r = { Body = { { 0, 0.10, 1.18 } }, Neck = { { 0, -0.14, 1.42 }, "Body" }, Head = { { 0, -0.30, 2.22 }, "Neck" },
		Beak = { { 0, -0.46, 2.24 }, "Head" } }
	pair(r, "Wing", 0.22, -0.06, 1.42, "Body")
	pair(r, "Leg", 0.13, 0.08, 1.12)
	RIG.F2MarshStalker = r
	r = { Body = { { 0, 0.10, 1.00 } }, Head = { { 0, -0.30, 1.90 }, "Body" }, Heart = { { 0, -0.40, 1.50 }, "Body" },
		Back = { { 0, 0.40, 1.90 }, "Body" } }
	pair(r, "Arm", 0.72, 0.06, 1.84, "Body")
	pair(r, "Leg", 0.28, 0.08, 0.98)
	RIG.F2BogGolem = r
	r = { Body = { { -0.55, 0.0, 0.24 } }, Tail = { { -0.40, 0.55, 0.18 }, "Body" }, N1 = { { 0.32, 0.0, 0.62 }, "Body" },
		N2 = { { 0.20, 0.30, 1.02 }, "N1" }, N3 = { { -0.04, 0.16, 1.42 }, "N2" }, Head = { { 0, -0.38, 1.60 }, "N3" },
		Jaw = { { 0, -0.56, 1.50 }, "Head" } }
	pair(r, "Gill", 0.15, -0.44, 1.60, "Head")
	RIG.F2VoltgillEel = r
end

-- ===================================================================== poses (clip = idle / walk / attack / attack2 / death)
local POSE = {}

function POSE.F2Bogtoad(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local throat = sin(w * 4) * arc(t, 0, 0.5)
		p.Body = T(nil, nil, { 1 + 0.025 * sin(w * 2), 1, 1 + 0.03 * sin(w * 2) })
		p.Head = T({ 0, 0, 0.015 * throat }, { 3 * sin(w), 0, 6 * sin(w) })
		p.Back = T(nil, { 2 * sin(w * 2 - 1), 3 * sin(w), 0 })
		p.Tongue = T(nil, { 10 * sin(w * 2), 0, 8 * sin(w * 3) }, { 1, 1 - 0.7 * arc(t, 0.62, 0.9), 1 })
	elseif clip == "walk" then
		local up = arc(t, 0.30, 0.80)
		p.Move = T({ 0, 0, 0.52 * up })
		p.Body = T(nil, { k(t, { 0, 0, 0.28, 6, 0.45, -16, 0.70, 10, 0.82, 4, 1, 0 }), 0, 0 },
			sq(k(t, { 0, 0, 0.24, -0.16, 0.40, 0.14, 0.70, 0.03, 0.84, -0.18, 1, 0 })))
		for _, s in SIDES do
			p["LegB" .. s[2]] = T(nil, { k(t, { 0, 0, 0.24, -10, 0.45, 52, 0.68, 12, 0.82, -8, 1, 0 }), 0, 0 })
			p["LegF" .. s[2]] = T(nil, { k(t, { 0, 0, 0.30, 10, 0.50, -34, 0.72, -22, 0.86, 12, 1, 0 }), 0, 0 })
		end
		p.Back = T(nil, { k(t, { 0, 0, 0.45, 10, 0.82, -14, 0.92, 6, 1, 0 }), 0, 0 })
		p.Tongue = T(nil, { 30 * up, 0, 0 })
	elseif clip == "attack" then -- leap and belly slam
		p.Move = T({ 0, k(t, { 0, 0, 0.26, 0.18, 0.55, -1.25, 0.78, -1.25, 1, 0 }),
			k(t, { 0, 0, 0.26, 0, 0.43, 1.35, 0.49, 1.3, 0.57, 0, 0.82, 0, 0.90, 0.3, 1, 0 }) })
		p.Body = T(nil, { k(t, { 0, 0, 0.26, 8, 0.38, -26, 0.52, 18, 0.58, 0, 1, 0 }), 0, 0 },
			sq(k(t, { 0, 0, 0.25, -0.26, 0.34, 0.22, 0.50, 0.04, 0.60, -0.38, 0.74, 0.06, 1, 0 })))
		for _, s in SIDES do
			p["LegB" .. s[2]] = T(nil, { k(t, { 0, 0, 0.25, -14, 0.38, 60, 0.55, -6, 1, 0 }), 0, 0 })
			p["LegF" .. s[2]] = T(nil, { k(t, { 0, 0, 0.38, -55, 0.55, -10, 1, 0 }), s[1] * 14 * arc(t, 0.5, 0.75), 0 })
		end
		p.Back = T(nil, { k(t, { 0, 0, 0.45, 12, 0.60, -22, 0.72, 10, 1, 0 }), 0, 0 })
	elseif clip == "attack2" then -- tongue pull (the long tongue itself is an effect)
		p.Body = T(nil, { k(t, { 0, 0, 0.30, -10, 0.42, 10, 0.68, -8, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.30, 0.12, 0.45, -0.08, 1, 0 })))
		p.Head = T({ 0, k(t, { 0, 0, 0.30, 0.12, 0.42, -0.14, 0.7, 0.06, 1, 0 }), 0 }, { k(t, { 0, 0, 0.30, -16, 0.42, 6, 0.68, -10, 1, 0 }), 0, 0 })
		p.Tongue = T(nil, nil, k(t, { 0, 1, 0.28, 0.001, 0.70, 0.001, 0.82, 1, 1, 1 }))
		for _, s in SIDES do
			p["LegF" .. s[2]] = T(nil, { k(t, { 0, 0, 0.30, 8, 0.44, -12, 1, 0 }), 0, 0 })
		end
	else -- death: flips onto its back
		local d = k(t, { 0, 0, 0.15, -0.05, 0.55, 1, 0.68, 0.92, 0.8, 1, 1, 1 })
		p.Move = T({ 0, 0, 1.25 * d + 0.4 * arc(t, 0.1, 0.55) }, { 0, 178 * d, 0 })
		for _, s in SIDES do
			p["LegB" .. s[2]] = T(nil, { 40 * d, s[1] * 30 * d, 0 })
			p["LegF" .. s[2]] = T(nil, { -45 * d, s[1] * 25 * d, 0 })
		end
		p.Head = T(nil, { -20 * d, 0, 0 })
	end
	return p
end

function POSE.F2MireLeech(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, nil, { 1 + 0.02 * sin(w * 2), 1, 1 + 0.03 * sin(w * 2) })
		for i, n in { "N1", "N2", "N3" } do
			p[n] = T(nil, { 4 * sin(w * 2 - (i - 1) * 0.9), 8 * sin(w - (i - 1) * 0.8), 0 })
		end
		p.Head = T(nil, { -4 * sin(w * 2 - 2.4), 0, 14 * sin(w - 2.2) }, 1 + 0.05 * sin(w * 4))
		p.Tail = T(nil, { 0, 0, 16 * sin(w) })
	elseif clip == "walk" then -- inches along
		local g = sin(w)
		p.Move = T({ 0, -0.10 * g, 0 })
		p.Body = T(nil, nil, { 1 - 0.06 * g, 1 + 0.16 * g, 1 - 0.07 * g })
		p.N1 = T(nil, { 14 + 14 * g, 6 * sin(w), 0 })
		p.N2 = T(nil, { 8 + 12 * sin(w - 0.8), 0, 0 })
		p.N3 = T(nil, { -6 + 10 * sin(w - 1.6), 0, 0 })
		p.Head = T(nil, { -18 - 22 * sin(w - 1.2), 0, 8 * sin(w) })
		p.Tail = T(nil, { 12 * max(0, -g), 0, 20 * sin(w - 1.5) })
	elseif clip == "death" then
		local d = k(t, { 0, 0, 0.2, -0.3, 0.6, 1, 0.72, 0.92, 0.84, 1, 1, 1 })
		p.Body = T(nil, nil, { 1 + 0.2 * d, 1 + 0.15 * d, 1 - 0.35 * d })
		p.N1 = T(nil, { 34 * d, 20 * d, 0 })
		p.N2 = T(nil, { 36 * d, 12 * d, 0 })
		p.N3 = T(nil, { 20 * d, 0, 0 })
		p.Head = T(nil, { -10 * d, 30 * d, 0 }, 1 - 0.2 * d)
		p.Tail = T(nil, { 0, 0, 35 * d })
	else -- strike with the maw and drink
		p.Move = T({ 0, k(t, { 0, 0, 0.30, 0.10, 0.42, -0.85, 0.76, -0.85, 1, 0 }), 0 })
		p.N1 = T(nil, { k(t, { 0, 0, 0.30, -22, 0.42, 16, 0.76, 14, 1, 0 }), 0, 0 })
		p.N2 = T(nil, { k(t, { 0, 0, 0.30, -20, 0.42, 13, 0.76, 11, 1, 0 }), 0, 0 })
		p.N3 = T(nil, { k(t, { 0, 0, 0.30, -14, 0.42, 9, 0.76, 6, 1, 0 }), 0, 0 })
		local gulp = (t > 0.44 and t < 0.76) and abs(sin(t * TAU * 7)) or 0
		p.Head = T(nil, { k(t, { 0, 0, 0.30, 24, 0.42, -22, 0.76, -18, 1, 0 }), 0, 0 },
			k(t, { 0, 1, 0.30, 1.28, 0.42, 1.12, 0.76, 1.0, 1, 1 }) + 0.16 * gulp)
		p.Body = T(nil, nil, { 1 + 0.08 * gulp, 1 + k(t, { 0, 0, 0.30, -0.12, 0.42, 0.18, 1, 0 }), 1 + 0.08 * gulp })
		p.Tail = T(nil, { k(t, { 0, 0, 0.30, 22, 0.5, -6, 1, 0 }), 0, 24 * sin(t * TAU * 3) * arc(t, 0.42, 0.8) })
	end
	return p
end

function POSE.F2Mistwisp(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Move = T({ 0, 0, 0.09 * sin(w) })
		p.Body = T(nil, { 2 * sin(w), 3 * sin(w + 1), 7 * sin(w) })
		p.Head = T(nil, { 5 * sin(w * 2), 0, -12 * sin(w) })
		p.ArmL = T({ 0, 0, 0.05 * sin(w * 2) }, { 6 * sin(w * 2), 0, 0 })
		p.ArmR = T({ 0, 0, 0.05 * sin(w * 2 + 2) }, { 6 * sin(w * 2 + 2), 0, 0 })
		p.Lantern = T({ 0, 0, 0.03 * sin(w * 2 - 1) }, { 0, 10 * sin(w * 2), 0 })
		p.Motes = T(nil, { 0, 0, 360 * t })
	elseif clip == "walk" then
		p.Move = T({ 0, 0, 0.08 + 0.07 * sin(w) })
		p.Body = T(nil, { 18 + 3 * sin(w), 5 * sin(w), 0 })
		p.Head = T(nil, { -12, 0, 0 })
		p.ArmL = T(nil, { 30 + 8 * sin(w), 0, 0 })
		p.ArmR = T(nil, { 30 - 8 * sin(w), 0, 0 })
		p.Lantern = T(nil, { 16 * sin(w), 0, 0 })
		p.Motes = T({ 0, 0.22, -0.05 }, { 0, 0, 360 * t })
	elseif clip == "death" then -- sinks and comes apart
		local d = k(t, { 0, 0, 0.2, -0.15, 0.8, 1, 1, 1 })
		p.Move = T({ 0, 0, -0.55 * d }, { 0, 0, 220 * d })
		p.Body = T(nil, nil, { 1 - 0.55 * d, 1 - 0.55 * d, 1 - 0.3 * d })
		p.Head = T({ 0, -0.1 * d, -0.25 * d }, { 40 * d, 0, 0 })
		p.Lantern = T({ 0, -0.2 * d, -0.45 * d }, { 40 * d, 30 * d, 0 })
		p.Motes = T({ 0, 0, 0.3 * d }, { 0, 0, 500 * d }, 1 + 1.1 * d)
	else -- lift the lantern and throw
		p.Move = T({ 0, k(t, { 0, 0, 0.42, 0.16, 0.55, -0.12, 1, 0 }), k(t, { 0, 0, 0.42, 0.3, 0.60, 0.05, 1, 0 }) })
		p.Body = T(nil, { k(t, { 0, 0, 0.42, -14, 0.55, 20, 0.75, 8, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.42, -10, 0.55, 12, 1, 0 }), 0, 0 })
		local lift = k(t, { 0, 0, 0.42, 0.55, 0.55, 0.08, 0.75, 0.05, 1, 0 })
		p.Lantern = T({ 0, k(t, { 0, 0, 0.42, 0.05, 0.55, -0.22, 1, 0 }), lift }, nil, 1 + 0.3 * arc(t, 0.2, 0.55))
		for _, s in SIDES do
			p["Arm" .. s[2]] = T({ 0, 0, lift * 0.6 }, { k(t, { 0, 0, 0.42, -70, 0.55, -30, 1, 0 }), 0, s[1] * -k(t, { 0, 0, 0.42, 14, 1, 0 }) })
		end
		p.Motes = T({ 0, 0, 0.25 * arc(t, 0.1, 0.6) }, { 0, 0, k(t, { 0, 0, 0.55, 900, 1, 1080 }) }, k(t, { 0, 1, 0.42, 0.55, 0.58, 1.35, 1, 1 }))
	end
	return p
end

local function gait(p, w, swing, lift)
	for _, g in { { "LegFL", 0 }, { "LegBR", 0 }, { "LegFR", PI }, { "LegBL", PI } } do
		p[g[1]] = T({ 0, 0, lift * max(0, cos(w + g[2])) }, { -swing * sin(w + g[2]), 0, 0 })
	end
end

function POSE.F2SwampLurker(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		p.Body = T(nil, nil, { 1 + 0.018 * sin(w * 2), 1, 1 + 0.025 * sin(w * 2) })
		p.Head = T(nil, { -3 * sin(w), 0, 8 * sin(w) })
		p.Jaw = T(nil, { 4 + 20 * arc(t, 0.45, 0.85), 0, 0 })
		p.Tail = T(nil, { 0, 0, 12 * sin(w) })
	elseif clip == "walk" then
		gait(p, w, 24, 0.11)
		p.Body = T({ 0, 0, 0.025 * abs(cos(w)) }, { 0, 3 * sin(w), 7 * sin(w) })
		p.Head = T(nil, { 2 * sin(w * 2), 0, -10 * sin(w) })
		p.Jaw = T(nil, { 6, 0, 0 })
		p.Tail = T(nil, { 0, 0, -24 * sin(w - 0.6) })
	elseif clip == "attack" then -- gape and snap
		p.Move = T({ 0, k(t, { 0, 0, 0.34, 0.2, 0.48, -0.72, 0.72, -0.68, 1, 0 }), 0.14 * arc(t, 0.36, 0.52) })
		p.Body = T(nil, { k(t, { 0, 0, 0.34, -7, 0.48, 4, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.34, -30, 0.46, -22, 0.52, 8, 0.72, 2, 1, 0 }), 0, 9 * sin(t * TAU * 8) * arc(t, 0.54, 0.74) })
		p.Jaw = T(nil, { k(t, { 0, 4, 0.34, 52, 0.45, 56, 0.51, 0, 0.80, 0, 1, 4 }), 0, 0 })
		for _, s in SIDES do
			p["LegF" .. s[2]] = T(nil, { k(t, { 0, 0, 0.34, 14, 0.48, -22, 0.72, -8, 1, 0 }), 0, 0 })
			p["LegB" .. s[2]] = T(nil, { k(t, { 0, 0, 0.34, -12, 0.48, 28, 1, 0 }), 0, 0 })
		end
		p.Tail = T(nil, { k(t, { 0, 0, 0.34, 14, 0.5, -4, 1, 0 }), 0, 0 })
	elseif clip == "attack2" then -- whole-body spin, tail lashes the circle
		local spin = k(t, { 0, 0, 0.28, -38, 0.62, 360, 0.74, 372, 1, 360 })
		p.Move = T({ 0, 0, 0.18 * arc(t, 0.30, 0.64) }, { 0, 0, spin })
		p.Body = T(nil, { 0, k(t, { 0, 0, 0.45, -9, 0.7, 0, 1, 0 }), 0 }, { 1, 1, k(t, { 0, 1, 0.28, 0.84, 0.45, 1.05, 0.68, 0.92, 1, 1 }) })
		p.Tail = T(nil, { k(t, { 0, 0, 0.30, 6, 0.46, 20, 0.70, 0, 1, 0 }), 0, k(t, { 0, 0, 0.28, 42, 0.46, -52, 0.64, -22, 0.80, 14, 1, 0 }) })
		p.Head = T(nil, { 0, 0, k(t, { 0, 0, 0.28, 22, 0.48, -26, 0.72, 0, 1, 0 }) })
		p.Jaw = T(nil, { k(t, { 0, 4, 0.30, 24, 0.70, 20, 1, 4 }), 0, 0 })
		for _, s in SIDES do
			local splay = T(nil, { 0, s[1] * -14 * arc(t, 0.3, 0.7), 0 })
			p["LegF" .. s[2]] = splay
			p["LegB" .. s[2]] = splay
		end
	else -- death: rolls onto its side
		local d = k(t, { 0, 0, 0.18, -0.1, 0.5, 1, 0.62, 0.87, 0.75, 0.94, 1, 0.94 })
		p.Move = T({ 0, 0, 0.42 * d }, { 0, 92 * d, 0 })
		p.Jaw = T(nil, { 34 * d, 0, 0 })
		p.Head = T(nil, { -16 * d, 0, 0 })
		p.Tail = T(nil, { -10 * d, 0, 26 * d })
		for _, s in SIDES do
			p["LegF" .. s[2]] = T(nil, { -30 * d, 0, 0 })
			p["LegB" .. s[2]] = T(nil, { 28 * d, 0, 0 })
		end
	end
	return p
end

function POSE.F2Bloatcap(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local b = 1 + 0.045 * sin(w * 2)
		p.Body = T(nil, nil, { b, b, 1 + 0.025 * sin(w * 2 + 1) })
		p.Cap = T({ 0, 0, 0.035 * max(0, sin(w * 2)) }, { 5 * sin(w * 2 - 1), 6 * sin(w), 0 })
		p.Head = T(nil, { 0, 0, 4 * sin(w) })
		p.ArmL = T(nil, { 8 * sin(w), 0, 0 })
		p.ArmR = T(nil, { -8 * sin(w), 0, 0 })
	elseif clip == "walk" then
		local s = sin(w)
		p.Move = T({ 0, 0, 0.07 * abs(cos(w)) })
		p.Body = T(nil, { 5, 13 * s, 6 * s }, sq(0.06 * cos(2 * w)))
		p.Cap = T({ 0, 0, 0.05 * max(0, sin(w * 2 - 1.2)) }, { 8 * sin(w * 2 - 0.9), -8 * sin(w - 0.7), 0 })
		p.LegL = T({ 0, -0.17 * sin(w), 0.13 * max(0, cos(w)) })
		p.LegR = T({ 0, -0.17 * sin(w + PI), 0.13 * max(0, cos(w + PI)) })
		p.ArmL = T(nil, { 30 * s, 0, 0 })
		p.ArmR = T(nil, { -30 * s, 0, 0 })
	elseif clip == "death" then -- deflates, the cap slides off
		local d = k(t, { 0, 0, 0.18, -0.2, 0.6, 1, 0.72, 0.9, 0.84, 1, 1, 1 })
		p.Body = T(nil, nil, { 1 + 0.25 * d, 1 + 0.25 * d, 1 - 0.55 * d })
		p.Cap = T({ 0.7 * d, 0, -0.35 * d + 0.5 * arc(t, 0.1, 0.6) }, { 0, 65 * d, 0 })
		p.Head = T({ 0, 0, -0.25 * d })
		p.ArmL = T(nil, { 0, 60 * d, 0 })
		p.ArmR = T(nil, { 0, -60 * d, 0 })
	else -- swell, tremble, burst, sag, refill
		local swell = k(t, { 0, 0, 0.18, 0.10, 0.46, 0.42, 0.52, 0.46, 0.57, -0.22, 0.74, -0.16, 1, 0 })
		local shake = sin(t * TAU * 22) * k(t, { 0, 0, 0.2, 0.2, 0.5, 1, 0.55, 0, 1, 0 })
		p.Move = T({ 0.035 * shake, 0, 0.18 * arc(t, 0.53, 0.66) })
		p.Body = T(nil, { 0, 3 * shake, 0 }, { 1 + swell, 1 + swell, 1 + swell * 0.75 })
		p.Cap = T({ 0, 0, k(t, { 0, 0, 0.50, 0.06, 0.60, 0.65, 0.74, 0, 0.82, 0.08, 0.9, 0 }) },
			{ 0, k(t, { 0, 0, 0.62, 28, 0.80, 0, 1, 0 }) + 6 * shake, 0 })
		for _, s in SIDES do
			p["Arm" .. s[2]] = T(nil, { 0, s[1] * -k(t, { 0, 0, 0.46, 45, 0.57, 70, 1, 0 }), 0 })
		end
	end
	return p
end

function POSE.F2MarshStalker(clip, t)
	local p, w = {}, t * TAU
	local function wings(y, z)
		p.WingL = T(nil, { 0, y, z })
		p.WingR = T(nil, { 0, -y, -z })
	end
	if clip == "idle" then
		local look = k(t, { 0, 0, 0.18, 24, 0.45, 24, 0.62, -22, 0.85, -22, 1, 0 })
		p.Body = T({ 0, 0, 0.012 * sin(w * 2) }, { 2 * sin(w), 0, 0 })
		p.Neck = T(nil, { 4 * sin(w * 2), 0, look * 0.4 })
		p.Head = T(nil, { -4 * sin(w * 2) + 6 * arc(t, 0.46, 0.56), 0, look * 0.6 })
		wings(22 * arc(t, 0.70, 0.92), 0)
	elseif clip == "walk" then
		p.LegL = T({ 0, 0, 0.20 * max(0, cos(w)) }, { -26 * sin(w), 0, 0 })
		p.LegR = T({ 0, 0, 0.20 * max(0, cos(w + PI)) }, { -26 * sin(w + PI), 0, 0 })
		p.Body = T({ 0, 0, 0.05 * abs(cos(w)) }, { 4, 4 * sin(w), 0 })
		p.Neck = T(nil, { 12 * sin(w * 2), 0, 0 })
		p.Head = T(nil, { -12 * sin(w * 2), 0, 0 })
		wings(4 + 5 * sin(w * 2), 0)
	elseif clip == "death" then -- folds its legs and falls sideways
		local d = k(t, { 0, 0, 0.2, -0.12, 0.6, 1, 0.72, 0.9, 0.84, 1, 1, 1 })
		p.Move = T({ 0, 0, 0.35 * d }, { 0, 88 * d, 0 })
		p.Neck = T(nil, { 40 * d, 0, 20 * d })
		p.Head = T(nil, { 30 * d, 0, 0 })
		wings(45 * arc(t, 0, 0.7) + 12 * d, 0)
		p.LegL = T(nil, { -35 * d, 0, 0 })
		p.LegR = T(nil, { 40 * d, 0, 0 })
	else -- draw back into an S, then stab
		p.Move = T({ 0, k(t, { 0, 0, 0.36, 0.14, 0.48, -0.72, 0.66, -0.68, 1, 0 }), 0 })
		p.Body = T({ 0, 0, k(t, { 0, 0, 0.36, 0.05, 0.48, -0.18, 0.7, -0.14, 1, 0 }) }, { k(t, { 0, 0, 0.36, -14, 0.48, 34, 0.66, 28, 1, 0 }), 0, 0 })
		p.Neck = T(nil, { k(t, { 0, 0, 0.36, -46, 0.48, 62, 0.66, 56, 1, 0 }), 0, 0 })
		p.Head = T({ 0, k(t, { 0, 0, 0.36, 0.08, 0.48, -0.16, 0.66, -0.1, 1, 0 }), 0 }, { k(t, { 0, 0, 0.36, 56, 0.48, -46, 0.66, -40, 1, 0 }), 0, 0 })
		wings(k(t, { 0, 0, 0.36, 58, 0.50, 20, 0.66, 30, 1, 0 }), k(t, { 0, 0, 0.36, 24, 0.50, -8, 1, 0 }))
		p.LegL = T(nil, { k(t, { 0, 0, 0.48, -26, 0.66, -24, 1, 0 }), 0, 0 })
		p.LegR = T(nil, { k(t, { 0, 0, 0.48, 18, 0.66, 16, 1, 0 }), 0, 0 })
	end
	return p
end

function POSE.F2BogGolem(clip, t)
	local p, w = {}, t * TAU
	if clip == "idle" then
		local b = sin(w)
		p.Body = T(nil, { 2 * b, 0, 4 * sin(w) }, { 1 + 0.012 * sin(w * 2), 1, 1 + 0.018 * sin(w * 2) })
		p.Head = T(nil, { 3 * sin(w * 2), 0, 14 * sin(w - 0.5) })
		p.ArmL = T(nil, { 5 * sin(w - 0.8), -3 * b, 0 })
		p.ArmR = T(nil, { 5 * sin(w + 0.8), 3 * b, 0 })
		p.Heart = T(nil, nil, 1 + 0.06 * max(0, sin(w * 4)))
	elseif clip == "walk" then
		local s = sin(w)
		p.LegL = T({ 0, 0, 0.16 * max(0, cos(w)) }, { -22 * sin(w), 0, 0 })
		p.LegR = T({ 0, 0, 0.16 * max(0, cos(w + PI)) }, { -22 * sin(w + PI), 0, 0 })
		p.Body = T({ 0, 0, 0.07 * abs(cos(w)) }, { 10 + 3 * sin(w * 2), 6 * s, 8 * s })
		p.Head = T(nil, { -6, 0, -6 * s })
		p.ArmL = T(nil, { 24 * s, -4, 0 })
		p.ArmR = T(nil, { -24 * s, 4, 0 })
		p.Back = T(nil, { 3 * sin(w * 2 - 1), 0, 0 })
	elseif clip == "attack" then -- both fists up, crash down
		p.Move = T({ 0, k(t, { 0, 0, 0.45, 0.06, 0.56, -0.45, 0.80, -0.45, 1, 0 }), 0 })
		p.Body = T({ 0, 0, k(t, { 0, 0, 0.42, 0.14, 0.56, -0.26, 0.78, -0.2, 1, 0 }) }, { k(t, { 0, 0, 0.42, -20, 0.48, -22, 0.56, 32, 0.78, 28, 1, 0 }), 0, 0 })
		p.Head = T(nil, { k(t, { 0, 0, 0.42, -10, 0.56, -18, 1, 0 }), 0, 0 })
		for _, s in SIDES do
			p["Arm" .. s[2]] = T(nil, { k(t, { 0, 0, 0.42, -158, 0.48, -166, 0.56, -52, 0.78, -48, 1, 0 }), s[1] * k(t, { 0, 0, 0.42, -18, 0.56, 8, 1, 0 }), 0 })
			p["Leg" .. s[2]] = T(nil, { k(t, { 0, 0, 0.56, -10, 0.8, -10, 1, 0 }), 0, 0 })
		end
		p.Heart = T(nil, nil, 1 + 0.25 * arc(t, 0.2, 0.6))
	elseif clip == "attack2" then -- scoop mud, wind back, hurl
		p.Body = T({ 0, 0, k(t, { 0, 0, 0.22, -0.22, 0.44, 0.04, 1, 0 }) },
			{ k(t, { 0, 0, 0.22, 28, 0.44, -14, 0.58, 22, 0.80, 12, 1, 0 }), 0, k(t, { 0, 0, 0.22, -14, 0.44, 34, 0.58, -26, 0.80, -14, 1, 0 }) })
		p.Head = T(nil, { 0, 0, k(t, { 0, 0, 0.22, 10, 0.44, -26, 0.58, 18, 1, 0 }) })
		p.ArmR = T(nil, { k(t, { 0, 0, 0.22, -38, 0.44, 62, 0.54, -105, 0.66, -122, 1, 0 }), k(t, { 0, 0, 0.44, 22, 0.58, -6, 1, 0 }), 0 })
		p.ArmL = T(nil, { k(t, { 0, 0, 0.44, -48, 0.58, 26, 1, 0 }), 0, 0 })
	else -- death: crumbles into a heap
		local d = k(t, { 0, 0, 0.15, -0.1, 0.55, 1, 0.68, 0.94, 0.8, 1, 1, 1 })
		p.Body = T({ 0, 0, -0.72 * d }, { 30 * d, 8 * d, 0 })
		p.Head = T({ 0, -0.4 * d, -0.45 * d }, { 55 * d, 0, 22 * d })
		p.ArmL = T({ -0.15 * d, 0, -0.35 * d }, { -50 * d, 35 * d, 0 })
		p.ArmR = T({ 0.15 * d, 0, -0.35 * d }, { -38 * d, -40 * d, 0 })
		p.LegL = T(nil, { 0, 40 * d, 0 })
		p.LegR = T(nil, { 0, -40 * d, 0 })
		p.Back = T({ 0, 0.3 * d, -0.35 * d }, { -30 * d, 0, 0 })
	end
	return p
end

function POSE.F2VoltgillEel(clip, t)
	local p, w = {}, t * TAU
	local function gills(spread, sweep)
		p.GillL = T(nil, { 0, spread, sweep })
		p.GillR = T(nil, { 0, -spread, -sweep })
	end
	if clip == "idle" then
		p.N1 = T(nil, { 3 * sin(w * 2), 7 * sin(w), 0 })
		p.N2 = T(nil, { 3 * sin(w * 2 - 1), 7 * sin(w - 0.9), 0 })
		p.N3 = T(nil, { -4 * sin(w * 2 - 2), -8 * sin(w - 1.8), 0 })
		p.Head = T(nil, { -2 * sin(w * 2 - 2.6), 6 * sin(w - 2.4), 10 * sin(w) })
		p.Jaw = T(nil, { 6 + 6 * sin(w * 2), 0, 0 })
		p.Tail = T(nil, { 0, 0, 14 * sin(w + 1) })
		gills(5 + 10 * sin(w * 3), 6 * sin(w * 3 - 1))
	elseif clip == "walk" then
		p.Move = T({ 0.10 * sin(w), 0, 0 })
		p.Body = T(nil, { 0, 0, 11 * sin(w) })
		p.Tail = T(nil, { 0, 0, 30 * sin(w + 1.4) })
		p.N1 = T(nil, { 6, 0, -16 * sin(w - 0.8) })
		p.N2 = T(nil, { 6, 7 * sin(w - 1.6), -8 * sin(w - 1.6) })
		p.N3 = T(nil, { 4, 0, 10 * sin(w - 2.4) })
		p.Head = T(nil, { -10, 0, 3 * sin(w - 3.0) })
		p.Jaw = T(nil, { 6, 0, 0 })
		gills(-6 + 7 * sin(w * 2), -18)
	elseif clip == "death" then
		local d = k(t, { 0, 0, 0.2, -0.25, 0.65, 1, 0.76, 0.93, 0.86, 1, 1, 1 })
		p.Body = T(nil, { 0, 14 * d, 0 })
		p.N1 = T(nil, { 38 * d, 24 * d, 0 })
		p.N2 = T(nil, { 48 * d, 10 * d, 0 })
		p.N3 = T(nil, { 28 * d, 0, 0 })
		p.Head = T(nil, { 6 * d, 40 * d, 0 })
		p.Jaw = T(nil, { 40 * d, 0, 0 })
		gills(-30 * d, -25 * d)
	else -- rear up, gills quivering, then loose the bolt
		local shake = sin(t * TAU * 20) * k(t, { 0, 0, 0.2, 0.3, 0.44, 1, 0.5, 0, 1, 0 })
		p.N1 = T(nil, { k(t, { 0, 0, 0.42, -12, 0.52, 10, 0.76, 8, 1, 0 }), 0, 0 })
		p.N2 = T(nil, { k(t, { 0, 0, 0.42, -14, 0.52, 14, 0.76, 12, 1, 0 }), 0, 0 })
		p.N3 = T(nil, { k(t, { 0, 0, 0.42, -8, 0.52, 16, 0.76, 12, 1, 0 }), 0, 0 })
		p.Head = T({ 0.012 * shake, 0, 0 }, { k(t, { 0, 0, 0.42, 18, 0.52, -28, 0.76, -24, 1, 0 }) + 3 * shake, 0, 4 * shake })
		p.Jaw = T(nil, { k(t, { 0, 6, 0.42, 14, 0.50, 52, 0.76, 48, 1, 6 }), 0, 0 })
		gills(k(t, { 0, 0, 0.40, 26, 0.52, -14, 0.76, -10, 1, 0 }) + 7 * shake, k(t, { 0, 0, 0.40, 28, 0.52, -14, 1, 0 }))
		p.Tail = T(nil, { k(t, { 0, 0, 0.42, 16, 0.55, -4, 1, 0 }), 0, 8 * shake })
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
local HIT_T = { F2Bogtoad = 0.57, F2MireLeech = 0.43, F2Mistwisp = 0.55, F2SwampLurker = 0.51, F2Bloatcap = 0.55,
	F2MarshStalker = 0.48, F2BogGolem = 0.56, F2VoltgillEel = 0.52 }
-- heavy move: { pose clip, pose time of the blow }
local HEAVY = { F2Bogtoad = { "attack2", 0.44 }, F2SwampLurker = { "attack2", 0.50 }, F2Bloatcap = { "attack", 0.55 },
	F2BogGolem = { "attack2", 0.84 }, F2VoltgillEel = { "attack", 0.53 } }
local THROW_AT = (1.5 - 0.55) / 1.5 -- Bog Golem: share of the wind-up at which the clod leaves (Config Windup / Flight)

local function clipAt(kind, f)
	if f >= 210 then
		local h = HEAVY[kind] or { "attack", HIT_T[kind] }
		if f <= 228 then
			local u = math.clamp((f - 210) / 18, 0, 1)
			if kind == "F2BogGolem" then
				if u < THROW_AT then
					return h[1], 0.54 * u / THROW_AT
				end
				return h[1], 0.54 + (h[2] - 0.54) * (u - THROW_AT) / (1 - THROW_AT)
			end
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

local MUD, MUD2 = Color3.fromRGB(105, 78, 48), Color3.fromRGB(80, 100, 55)

-- cf = monster ground CFrame, hit = AttackCenter (or a point in front), heavy = the red-warning move, model = server model
function M.Strike(kind, fx, cf, hit, color, heavy, model)
	local look, right, up = cf.LookVector, cf.RightVector, Vector3.yAxis
	local mid = hit + up * 2
	local radius = (model and model:GetAttribute("AttackRadius")) or 4
	if kind == "F2Bogtoad" then
		if heavy then -- the tongue shoots out along the line and snaps back
			local len = (model and model:GetAttribute("AttackLength")) or 18
			local mouth = cf.Position + up * 1.6 + look * 1.6
			local tip = cf.Position + up * 2.2 + look * len
			local pink = Color3.fromRGB(230, 92, 122)
			local cord = bit(fx, Vector3.new(0.5, 0.3, 0.5), pink, CFrame.lookAt(mouth, tip))
			local ball = bit(fx, Vector3.one * 1.1, pink, CFrame.new(mouth), Enum.PartType.Ball)
			local d = tip - mouth
			TweenService:Create(cord, TweenInfo.new(0.08), { Size = Vector3.new(0.45, 0.28, d.Magnitude), CFrame = CFrame.lookAt(mouth + d / 2, tip) }):Play()
			TweenService:Create(ball, TweenInfo.new(0.08), { CFrame = CFrame.new(tip) }):Play()
			task.delay(0.12, function()
				go(cord, 0.2, { Size = Vector3.new(0.45, 0.28, 0.2), CFrame = CFrame.lookAt(mouth, tip) })
				go(ball, 0.2, { CFrame = CFrame.new(mouth) })
			end)
		else
			burst(fx, hit + up * 0.5, MUD, 8, Vector3.one * 0.55, 2.8, 1.6, Enum.PartType.Ball)
			burst(fx, hit + up * 0.4, MUD2, 5, Vector3.new(0.6, 0.1, 0.35), 2.2, 1.2)
			ring(fx, hit + up * 0.15, MUD, 3.6)
		end
	elseif kind == "F2MireLeech" then
		ring(fx, hit + up * 1.8, Color3.fromRGB(190, 50, 70), 1.3, 0.22)
		burst(fx, mid, Color3.fromRGB(200, 40, 60), 6, Vector3.one * 0.3, 1.2, 0.5, Enum.PartType.Ball)
	elseif kind == "F2SwampLurker" then
		if heavy then
			ring(fx, hit + up * 0.2, Color3.fromRGB(190, 175, 130), radius, 0.35)
			burst(fx, hit + up * 0.6, MUD, 12, Vector3.one * 0.6, radius * 0.9, 1.4, Enum.PartType.Ball, 0.4)
			burst(fx, hit + up * 0.4, MUD2, 8, Vector3.new(0.7, 0.1, 0.4), radius * 0.7, 1.0)
		else
			for _, row in { 1, -1 } do
				for i = -1, 1 do
					local from = mid + right * i * 0.8 + up * (row * 1.2 - 0.6)
					local p = bit(fx, Vector3.new(0.22, 0.85, 0.22), Color3.fromRGB(245, 235, 205), CFrame.lookAt(from, from + look))
					go(p, 0.16, { CFrame = CFrame.lookAt(from - up * row, from - up * row + look), Transparency = 0.3 },
						Enum.EasingStyle.Quart, Enum.EasingDirection.In)
				end
			end
		end
	elseif kind == "F2Bloatcap" then
		local spore = Color3.fromRGB(190, 225, 70)
		ring(fx, hit + up * 0.2, spore, radius, 0.45)
		for i = 1, 22 do
			local a = i / 22 * TAU
			local d = Vector3.new(cos(a), 0, sin(a))
			local p = bit(fx, Vector3.one * (0.7 + (i % 3) * 0.25), i % 4 == 0 and Color3.fromRGB(150, 70, 130) or spore,
				CFrame.new(hit + up * 2), Enum.PartType.Ball)
			p.Transparency = 0.2
			go(p, 0.55, { CFrame = CFrame.new(hit + d * radius * (0.55 + 0.45 * math.random()) + up * (0.6 + math.random() * 3)),
				Size = Vector3.one * 0.15, Transparency = 0.9 })
		end
	elseif kind == "F2MarshStalker" then
		slash(fx, mid + up * 1.8 - look * 1.6, hit + up * 1.2 + look * 0.4, Color3.fromRGB(235, 240, 245), 0.34)
		burst(fx, hit + up * 1.2, Color3.fromRGB(120, 140, 185), 6, Vector3.new(0.5, 0.08, 0.22), 1.6, 0.9)
	elseif kind == "F2BogGolem" then
		if heavy then
			burst(fx, hit + up * 0.6, MUD, 12, Vector3.one * 0.75, radius * 0.8, 1.8, Enum.PartType.Ball, 0.45)
			ring(fx, hit + up * 0.15, MUD, radius, 0.4)
		else
			burst(fx, hit + up * 0.4, MUD, 8, Vector3.one * 0.6, 3, 1.6)
			burst(fx, hit + up * 0.4, Color3.fromRGB(130, 138, 135), 5, Vector3.one * 0.45, 2.6, 1.4)
			ring(fx, hit + up * 0.15, Color3.fromRGB(150, 125, 90), 4)
		end
	elseif kind == "F2VoltgillEel" then -- one zig-zag bolt along the warned line
		local len = (model and model:GetAttribute("AttackLength")) or 28
		local yellow = Color3.fromRGB(255, 236, 90)
		local prev = cf.Position + up * 3 + look * 1.6
		local n = 11
		for i = 1, n do
			local u = i / n
			local nxt = cf.Position + look * (1.6 + (len - 1.6) * u) + up * (3 - 1.2 * u) + right * ((i % 2 == 0 and -1 or 1) * (i < n and 0.7 or 0))
			local d = nxt - prev
			local p = bit(fx, Vector3.new(0.24, 0.24, d.Magnitude + 0.1), yellow, CFrame.lookAt(prev + d / 2, nxt))
			go(p, 0.24, { Size = Vector3.new(0.04, 0.04, d.Magnitude), Transparency = 0.8 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			if i % 3 == 0 then
				slash(fx, nxt, nxt + right * (i % 2 == 0 and 1.4 or -1.4) + up * 0.8, yellow, 0.16, 0.18)
			end
			prev = nxt
		end
		burst(fx, prev, yellow, 6, Vector3.new(0.12, 0.12, 0.7), 1.6, 0.8)
	end
end

-- the leech drinks: red drops fly from the victim back to its mouth
function M.Heal(kind, fx, cf, from)
	if kind ~= "F2MireLeech" then
		return
	end
	local mouth = cf.Position + Vector3.new(0, 2.4, 0) + cf.LookVector * 1.6
	for i = 1, 6 do
		task.delay((i - 1) * 0.07, function()
			local off = Vector3.new(math.random() - 0.5, math.random() - 0.3, math.random() - 0.5) * 1.6
			local p = bit(fx, Vector3.one * 0.36, Color3.fromRGB(220, 45, 70), CFrame.new(from + off), Enum.PartType.Ball)
			go(p, 0.3, { CFrame = CFrame.new(mouth), Size = Vector3.one * 0.14 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		end)
	end
end

function M.Projectile(kind)
	if kind ~= "F2Mistwisp" and kind ~= "F2BogGolem" then
		return nil
	end
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = false
	if kind == "F2Mistwisp" then
		p.Size = Vector3.one * 1.3
		p.Color = Color3.fromRGB(195, 232, 248)
	else
		p.Size = Vector3.one * 2.1
		p.Color = MUD
	end
	return p
end

function M.Impact(kind, fx, at)
	if kind == "F2Mistwisp" then
		burst(fx, at, Color3.fromRGB(200, 235, 250), 9, Vector3.one * 0.7, 2, 0.8, Enum.PartType.Ball, 0.45)
		ring(fx, at, Color3.fromRGB(180, 220, 245), 1.8, 0.28)
	end
end

return M
