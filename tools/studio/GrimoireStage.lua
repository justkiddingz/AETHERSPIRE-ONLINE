-- Soul GRIMOIRE stage (rework 2026-12-09, approved preview Assets/Blender/scripts/grim_rework_all.py, ported 1:1).
-- ModuleScript under GrimoireSkillClient. Meshes: ReplicatedStorage.Assets.FX.GrimKit2 + child module Kit (sizes / pivots).
-- Coordinates below are the preview's: caster frame F (origin = caster's feet, -Z = toward the target), tgt(x, h, z) = around the target.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = require(script:WaitForChild("Kit"))
local MESH = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("GrimKit2")
local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))
local localPlayer = Players.LocalPlayer
local V, A = Vector3.new, CFrame.Angles
local UP, FW, TAU, rad = Vector3.yAxis, Vector3.new(0, 0, -1), math.pi * 2, math.rad

local VOID, DEEP, VIOLET = Color3.fromRGB(24, 10, 48), Color3.fromRGB(62, 28, 118), Color3.fromRGB(122, 58, 225)
local PURPLE, PALE = Color3.fromRGB(176, 96, 255), Color3.fromRGB(232, 210, 255)
local LOOK = {
	[VOID] = { Enum.Material.SmoothPlastic, 0.1 }, [DEEP] = { Enum.Material.SmoothPlastic, 0.12 },
	[VIOLET] = { Enum.Material.Neon, 0.25 }, [PURPLE] = { Enum.Material.Neon, 0.15 }, [PALE] = { Enum.Material.Neon, 0.05 },
}

local folder, shake -- given by the client
local rng = Random.new(23)

-- ===== maths (same names as the preview) =================================================================================
local function sm(k)
	k = math.clamp(k, 0, 1)
	return k * k * (3 - 2 * k)
end
local function ramp(t, a, b)
	return sm((t - a) / (b - a))
end
local function window(t, a, b, fi, fo)
	return ramp(t, a, a + (fi or 0.08)) * (1 - ramp(t, b - (fo or 0.2), b))
end
local function bell(t, c, w)
	return math.exp(-((t - c) / w) ^ 2)
end
local function lerpk(t, list) -- { {time, number | Vector3}, ... }
	if t <= list[1][1] then
		return list[1][2]
	end
	for i = 1, #list - 1 do
		local a, b = list[i], list[i + 1]
		if t <= b[1] then
			local k = sm((t - a[1]) / (b[1] - a[1]))
			if type(a[2]) == "number" then
				return a[2] + (b[2] - a[2]) * k
			end
			return a[2]:Lerp(b[2], k)
		end
	end
	return list[#list][2]
end
local function unit(v, fallback)
	return v.Magnitude > 1e-4 and v.Unit or (fallback or UP)
end
local function along(p, d, spin) -- frame at p whose +Y follows d
	local y = unit(d)
	local x = math.abs(y.Y) < 0.9 and UP:Cross(y).Unit or Vector3.xAxis:Cross(y).Unit
	local cf = CFrame.fromMatrix(p, x, y)
	return spin and cf * A(0, spin, 0) or cf
end
local function at(p, spin)
	return CFrame.new(p) * A(0, spin or 0, 0)
end
local function nearest(list, v)
	local best = list[1]
	for _, x in ipairs(list) do
		if math.abs(x - v) < math.abs(best - v) then
			best = x
		end
	end
	return best
end

-- ===== a clip = a set of parts driven every frame ========================================================================
local Clip = {}
Clip.__index = Clip

local function newClip(frame)
	local c = setmetatable({ F = frame, objs = {}, model = Instance.new("Model") }, Clip)
	c.model.Name = "GrimClip"
	c.model.Parent = folder
	return c
end

function Clip:mesh(name, color, base)
	local info = Kit.Mesh[name]
	local template = MESH:FindFirstChild(name)
	if not (info and template) then
		return nil
	end
	local p = template:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	local look = LOOK[color] or LOOK[PURPLE]
	p.Color, p.Material, p.Transparency = color, look[1], 1
	p.Parent = self.model
	local o = { p = p, size = info[1], centre = info[2], base = base or Vector3.one, tr = look[2], on = false }
	table.insert(self.objs, o)
	return o
end

-- cf is in the clip frame; sx / sy / sz = the preview's scale
function Clip:put(o, cf, sx, sy, sz)
	if not o then
		return
	end
	sx = sx or 1
	sy = sy or sx
	sz = sz or sx
	if math.min(sx, sy, sz) < 0.02 then
		if o.on then
			o.on = false
			o.p.Transparency = 1
		end
		return
	end
	local s = V(o.base.X * sx, o.base.Y * sy, o.base.Z * sz)
	o.p.Size = o.size * s
	o.p.CFrame = self.F * cf * CFrame.new(o.centre * s)
	if not o.on then
		o.on = true
		o.p.Transparency = o.tr
	end
end

function Clip:crystal(h, r, color, sides, base)
	sides, base = sides or 6, base or 0.18
	return self:mesh(string.format("F_cry_%d_%d", sides, math.floor(base * 100 + 0.5)), color, V(r, h, r))
end
function Clip:torus(radius, tube, color, gaps)
	local ratio = nearest({ 0.012, 0.03, 0.055, 0.09, 0.15, 0.25 }, tube / radius)
	return self:mesh(string.format("F_tor_%d_%d", math.floor(ratio * 1000 + 0.5), gaps or 0), color, V(radius, radius, radius))
end
function Clip:star(radius, color, points, skip)
	return self:mesh(string.format("F_star_%d_%d", points, skip), color, V(radius, radius, radius))
end
function Clip:rod(radius, color)
	return self:mesh("F_rod", color, V(radius, 1, radius))
end
function Clip:arc(radius, width, sweep, color)
	local s = nearest({ 115, 145, 170, 195 }, sweep)
	local w = nearest({ 0.1, 0.18, 0.3 }, width / radius)
	return self:mesh(string.format("F_arc_%d_%d", s, math.floor(w * 100 + 0.5)), color, V(radius, radius, radius))
end
function Clip:destroy()
	self.model:Destroy()
end

-- run a clip: step(t, dt) every frame for dur seconds (t starts at t0)
local function run(c, t0, dur, step, done)
	local start = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local el = os.clock() - start
		if el >= dur or not c.model.Parent then
			conn:Disconnect()
			c:destroy()
			if done then
				done()
			end
			return
		end
		step(t0 + el, el)
	end)
end

-- ===== effect pieces ======================================================================================================
local function Slash(c, r, sweep)
	local a, b = c:arc(r, r * 0.16, sweep, PALE), c:arc(r * 1.1, r * 0.36, sweep, PURPLE)
	return {
		a = a, b = b,
		play = function(t, t0, centre, roll, turn, flat, life)
			life = life or 0.26
			local on = t >= t0 and t < t0 + life
			local k = ramp(t, t0, t0 + life * 0.55)
			local s = on and (0.55 + 0.45 * k) * (1 - ramp(t, t0 + life * 0.55, t0 + life)) or 0
			local yaw = rad(roll - turn / 2 + turn * k)
			local cf = flat and CFrame.new(centre) * A(0, yaw, 0) or CFrame.new(centre) * A(0, 0, yaw) * A(rad(90), 0, 0)
			c:put(a, cf, s)
			c:put(b, cf, s)
		end,
	}
end
local function Cut(c, length)
	local o, g = c:rod(0.09, PALE), c:rod(0.22, PURPLE)
	return function(t, t0, t1, centre, ang)
		local d = V(math.cos(ang), math.sin(ang), 0)
		local v = ramp(t, t0, t0 + 0.07) * (1 - ramp(t, t1, t1 + 0.18))
		local w = (1 + 2.2 * bell(t, t1, 0.05)) * v
		local cf = along(centre - d * length / 2, d)
		c:put(o, cf, w, length * v, w)
		c:put(g, cf, w * 0.6, length * v, w * 0.6)
	end
end
local function Burst(c, size, n)
	local a, b = c:torus(1, 0.09, PALE), c:torus(1, 0.06, PURPLE)
	local bits = {}
	for i = 1, n or 9 do
		bits[i] = {
			c:crystal(rng:NextNumber(0.6, 1.2) * size, 0.13 * size, ({ PURPLE, VIOLET, PALE })[i % 3 + 1]),
			V(rng:NextNumber(-1, 1), rng:NextNumber(-0.3, 1), rng:NextNumber(-1, 1)).Unit,
		}
	end
	return function(t, t0, p, d)
		d = d or FW
		local on = t >= t0 and t < t0 + 0.45
		local k = ramp(t, t0, t0 + 0.22)
		local r = on and (0.3 + 2 * size * k) * (1 - ramp(t, t0 + 0.14, t0 + 0.3)) or 0
		c:put(a, along(p, d), r)
		c:put(b, along(p, unit(d:Cross(UP), Vector3.xAxis) + d * 0.4), r * 0.75)
		for _, bit in ipairs(bits) do
			local v = on and 1 - ramp(t, t0 + 0.18, t0 + 0.42) or 0
			c:put(bit[1], along(p + bit[2] * (0.3 + 2.4 * size * ramp(t, t0, t0 + 0.35)), bit[2]), v)
		end
	end
end
local function Smoke(c, n, size)
	local bits = {}
	for i = 1, n do
		bits[i] = {
			c:crystal(rng:NextNumber(0.9, 1.8) * size, rng:NextNumber(0.28, 0.55) * size, i % 2 == 0 and VOID or DEEP, 5, 0.4),
			rng:NextNumber(0, TAU), rng:NextNumber(0.2, 1), rng:NextNumber(),
		}
	end
	return function(t, t0, p, radius, rise, life)
		life = life or 0.6
		for _, b in ipairs(bits) do
			local o, a, r, h = b[1], b[2], b[3], b[4]
			local u = (t - t0 - h * 0.12) / life
			local v = (u > 0 and u < 1) and math.sin(math.pi * u) or 0
			local up = math.max(0, u)
			local q = p + V(math.cos(a + u) * radius * r * (0.4 + up), h * rise * up, math.sin(a + u) * radius * r * (0.4 + up))
			c:put(o, along(q, V(math.cos(a), 1.5, math.sin(a)), a + u * 3), v)
		end
	end
end
local function Pool(c, radius, thorns)
	local disc = c:mesh("F_pool", VOID, V(radius, radius, radius))
	local rim = c:torus(radius * 0.93, 0.12, VIOLET, 7)
	local list = {}
	for i = 1, thorns do
		list[i] = {
			c:crystal(rng:NextNumber(1.4, 3.2), rng:NextNumber(0.25, 0.45), ({ VOID, DEEP, VIOLET })[i % 3 + 1], 5, 0.12),
			i / thorns * TAU, rng:NextNumber(0.85, 1.02),
		}
	end
	return function(centre, s, t)
		c:put(disc, at(centre + V(0, 0.05, 0), t * 0.2), s)
		c:put(rim, at(centre + V(0, 0.14, 0), -t * 0.9), s)
		for _, th in ipairs(list) do
			local out = V(math.cos(th[2]), 0, math.sin(th[2]))
			c:put(th[1], along(centre + out * radius * th[3] * s, V(out.X * 0.35, 1, out.Z * 0.35)), s * (0.85 + 0.15 * math.sin(t * 5 + th[2] * 3)))
		end
	end
end
local function Sigil(c, r, pts, skip)
	pts, skip = pts or 7, skip or 3
	local p = { c:torus(r, 0.09, PURPLE), c:torus(r * 0.84, 0.05, VIOLET, 6), c:star(r * 0.84, VIOLET, pts, skip), c:torus(r * 0.36, 0.05, PALE, 4) }
	local spin = { 0.7, -1.1, 0.5, 1.8 }
	return function(centre, s, t)
		for i = 1, 4 do
			c:put(p[i], at(centre + V(0, 0.14 + 0.02 * i, 0), t * spin[i]), s)
		end
	end
end
local function Chain(c, n)
	local links = {}
	for i = 1, n do
		links[i] = c:torus(0.34, 0.09, (i % 3 == 1) and PURPLE or VIOLET)
	end
	return function(a, b, grow, _, sag)
		local d = b - a
		for i, o in ipairs(links) do
			local u = (i - 0.5) / n
			local p = a + d * u + V(0, -(sag or 0) * math.sin(math.pi * u), 0)
			c:put(o, along(p, d) * A(0, rad(i % 2 == 0 and 90 or 0), 0) * A(rad(90), 0, 0), u <= grow and 1 or 0)
		end
	end
end
local function Hand(c, h, th)
	local arm = c:mesh("F_hand", VOID, V(th / 0.45, h / 3.4, th / 0.45))
	local claws = {}
	for i = 1, 4 do
		claws[i] = c:crystal(th * 4, th * 0.3, i % 2 == 0 and PURPLE or VIOLET, 4, 0.15)
	end
	return function(base, s, yaw, bend)
		local m = CFrame.new(base) * A(0, yaw or 0, 0) * A(bend or 0, 0, 0)
		c:put(arm, m, s)
		for i, o in ipairs(claws) do
			local x = (i - 2.5) * th * 0.8
			local p = (m * CFrame.new(x * s, (h - 0.1) * s, -0.3 * s)).Position
			c:put(o, along(p, m:VectorToWorldSpace(V(x * 0.35, 1, -0.85))), s)
		end
	end
end

-- ===== the six shadows ====================================================================================================
local SPM = 2.85
local SLOOK = {
	dark = { Color3.fromRGB(30, 16, 56), Enum.Material.SmoothPlastic, 0.06 }, deep = { Color3.fromRGB(15, 7, 30), Enum.Material.SmoothPlastic, 0.2 },
	mid = { Color3.fromRGB(60, 34, 106), Enum.Material.SmoothPlastic, 0.1 }, plate = { Color3.fromRGB(48, 28, 88), Enum.Material.SmoothPlastic, 0.02 },
	edge = { Color3.fromRGB(112, 58, 200), Enum.Material.Neon, 0.3 }, rim = { Color3.fromRGB(122, 76, 205), Enum.Material.Neon, 0.2 },
	steel = { Color3.fromRGB(170, 134, 255), Enum.Material.Neon, 0.05 }, claw = { Color3.fromRGB(168, 100, 235), Enum.Material.Neon, 0.1 },
	glow = { Color3.fromRGB(196, 122, 255), Enum.Material.Neon, 0.05 }, hot = { Color3.fromRGB(242, 217, 255), Enum.Material.Neon, 0 },
	mask = { Color3.fromRGB(205, 196, 226), Enum.Material.SmoothPlastic, 0 },
}
local TORSO = { body = true, head = true, armL = true, armR = true, armL2 = true, armR2 = true, wingL = true, wingR = true, halo = true }
local function euler(v) -- Blender XYZ degrees (concept space) -> Roblox
	return CFrame.fromAxisAngle(UP, rad(v.Z)) * CFrame.fromAxisAngle(Vector3.zAxis, rad(v.Y)) * CFrame.fromAxisAngle(Vector3.xAxis, rad(-v.X))
end

local function Shadow(c, kind)
	local model = Instance.new("Model")
	model.Name = "Shadow" .. kind
	model.Parent = c.model
	local pieces = {}
	for name, info in pairs(Kit.Mesh) do
		local k, part, matName = string.match(name, "^S_(%w+)_(%w+)_(%w+)$")
		if k == kind then
			local template = MESH:FindFirstChild(name)
			local look = SLOOK[matName] or SLOOK.dark
			if template then
				local p = template:Clone()
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
				p.Color, p.Material, p.Transparency = look[1], look[2], 1
				p.Parent = model
				table.insert(pieces, { p = p, part = part, size = info[1], centre = info[2], tr = look[3] })
			end
		end
	end
	local hl = Instance.new("Highlight")
	hl.FillTransparency, hl.OutlineColor, hl.OutlineTransparency = 1, PURPLE, 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = model
	local waist = (kind:sub(1, 1) == "B") and 1.2 or 1.45
	local on = false
	-- pos = feet, face = flat look direction (both in the clip frame); angles in degrees, same values as the preview
	return function(pos, face, s, o)
		if s <= 0.03 then
			if on then
				on = false
				for _, pc in ipairs(pieces) do
					pc.p.Transparency = 1
				end
				hl.OutlineTransparency = 1
			end
			return
		end
		o = o or {}
		local k = s * SPM
		local root = c.F * CFrame.lookAt(pos, pos + unit(V(face.X, 0, face.Z), Vector3.zAxis))
		local w = V(0, waist * k, 0)
		local torso = root * CFrame.new(w) * A(-rad((o.lean or 0) * 0.85), 0, 0) * CFrame.new(-w)
		local wing = o.wing or 0
		local rot = {
			armR = o.armR, armL = o.armL, armR2 = o.arm2R, armL2 = o.arm2L, head = V((o.head or 0) * 0.5, 0, 0),
			wingR = V(0, -wing, 0), wingL = V(0, wing, 0), halo = V(0, os.clock() * 40 % 360, 0),
		}
		local joint = {}
		for _, pc in ipairs(pieces) do
			local j = joint[pc.part]
			if not j then
				if TORSO[pc.part] then
					local piv = (Kit.Pivot[kind .. "." .. pc.part] or Vector3.zero) * k
					j = torso * CFrame.new(piv) * euler(rot[pc.part] or Vector3.zero) * CFrame.new(-piv)
				else
					j = root
				end
				joint[pc.part] = j
			end
			pc.p.Size = pc.size * k
			pc.p.CFrame = j * CFrame.new(pc.centre * k)
		end
		if not on then
			on = true
			for _, pc in ipairs(pieces) do
				pc.p.Transparency = pc.tr
			end
			hl.OutlineTransparency = 0.35
		end
	end
end

-- ===== world helpers ======================================================================================================
local function groundY(pos)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local ex = { workspace:FindFirstChild("Enemies"), folder }
	for _, p in ipairs(Players:GetPlayers()) do
		if p.Character then
			table.insert(ex, p.Character)
		end
	end
	rp.FilterDescendantsInstances = ex
	local r = workspace:Raycast(pos + V(0, 8, 0), V(0, -60, 0), rp)
	return r and r.Position.Y or pos.Y - 3
end
local function frameAt(from, toward, dir)
	local g = V(from.X, groundY(from), from.Z)
	local d = V(toward.X - g.X, 0, toward.Z - g.Z)
	d = d.Magnitude > 0.5 and d.Unit or unit(V(dir.X, 0, dir.Z), FW)
	return CFrame.lookAt(g, g + d)
end
local function rootOf(player)
	local ch = player.Character
	return ch and ch:FindFirstChild("HumanoidRootPart")
end

-- an attack clip: frame at the caster, tgt() follows the target's feet
local function stage(caster, origin, dir, extra)
	local last = extra.at or (origin + dir * 16)
	local model = extra.target
	local from = extra.from or origin
	local c = newClip(frameAt(from, last, dir))
	local ty = groundY(last)
	local tl = c.F:PointToObjectSpace(V(last.X, ty, last.Z))
	local function track()
		if model and model.Parent and model.PrimaryPart then
			local p = model.PrimaryPart.Position
			tl = c.F:PointToObjectSpace(V(p.X, ty, p.Z))
		end
	end
	local function tgt(x, h, z)
		return tl + V(x or 0, h or 0, z or 0)
	end
	local function hit(power, dur)
		if caster == localPlayer then
			shake(power, dur or 0.12)
		end
	end
	local fired = {}
	local function once(key, t, when, power, dur)
		if t >= when and not fired[key] then
			fired[key] = true
			hit(power, dur)
		end
	end
	return c, tgt, track, once
end
local function toward(a, b)
	return V(b.X - a.X, 0, b.Z - a.Z)
end

-- ===== ATTACKS (t = the preview's clock: t == cast is the moment the release starts) ======================================
local Show = {}

Show.ShadowSwap = function(caster, origin, dir, extra, s)
	local cast, H = 0.9, s.HitTimes
	local S, b1, b2, fin = cast + 0.30, cast + H[1], cast + H[2], cast + H[3]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local mark = Sigil(c, 2.6, 5, 2)
	local comet = { c:crystal(3.4, 0.8, DEEP, 6, 0.65), c:crystal(2.2, 0.35, PALE, 5, 0.6) }
	local aSmoke, bSmoke, wSmoke = Smoke(c, 18, 0.9), Smoke(c, 14, 0.8), Smoke(c, 20, 1.0)
	local wing = Shadow(c, "A3")
	local cuts = { Slash(c, 3.6, 160), Slash(c, 3.6, 160), Slash(c, 5.0, 190) }
	local lines = { Cut(c, 6), Cut(c, 6), Cut(c, 7.5) }
	local bursts = { Burst(c, 0.9), Burst(c, 0.9), Burst(c, 2.0, 18) }
	local pillar = {}
	for i = 1, 5 do
		pillar[i] = c:crystal(9, 1.1, ({ VOID, DEEP, VIOLET })[i % 3 + 1], 6, 0.1)
	end
	run(c, cast, 2.7, function(t)
		track()
		local hp = tgt(0, 3, 0)
		mark(tgt(), window(t, cast, fin + 0.4, 0.2, 0.25), t * 2)
		local a, b = V(1.2, 3, -1.5), tgt(0, 3, 3)
		local k = ramp(t, cast + 0.12, S)
		local d = unit(b - a, FW)
		for i, o in ipairs(comet) do
			c:put(o, along(a:Lerp(b, k) - d * (2.4 - (i - 1) * 0.8), d, t * 14), (t >= cast + 0.12 and t < S) and 1 or 0)
		end
		aSmoke(t, S, V(0, 0.5, 0), 2.6, 4.5)
		bSmoke(t, S, tgt(0, 0.5, 4), 2.4, 4)
		local pos = lerpk(t, {
			{ S - 0.05, tgt(0, 3.5, -6) }, { b1 - 0.1, tgt(-3.6, 1, -2.5) }, { b1 + 0.1, tgt(-3.2, 1, -1.5) }, { b2 - 0.1, tgt(4, 1, -1) },
			{ b2 + 0.1, tgt(3.4, 1, 0) }, { fin - 0.18, tgt(0, 7.5, -3) }, { fin + 0.03, tgt(0, 0.4, -3.2) }, { fin + 0.9, tgt(0, 1.2, -3.6) },
		})
		wing(pos, toward(pos, tgt(0, 0, 0.5)), 1.2 * window(t, S - 0.02, fin + 0.9, 0.14, 0.25), {
			armR = lerpk(t, { { S, V(-50, 0, 40) }, { b1 - 0.1, V(-40, 0, 80) }, { b1 + 0.04, V(-10, 0, -70) }, { b2 - 0.1, V(-20, 0, -30) },
				{ b2 + 0.04, V(-60, 0, 80) }, { fin - 0.18, V(-160, 0, 20) }, { fin + 0.03, V(10, 0, -20) } }),
			armL = lerpk(t, { { S, V(-50, 0, -40) }, { b1 - 0.1, V(-20, 0, 30) }, { b1 + 0.04, V(-60, 0, -80) }, { b2 - 0.1, V(-40, 0, -80) },
				{ b2 + 0.04, V(-10, 0, 70) }, { fin - 0.18, V(-160, 0, -20) }, { fin + 0.03, V(10, 0, 20) } }),
			lean = lerpk(t, { { fin - 0.2, -15 }, { fin + 0.03, 30 } }),
			wing = lerpk(t, { { S, 35 }, { S + 0.18, -8 }, { b2, 15 }, { fin - 0.2, 40 }, { fin + 0.1, -25 }, { fin + 0.7, 5 } }),
		})
		wSmoke(t, fin + 0.75, pos + V(0, 2, 0), 3.5, 4)
		local angs, rolls, turns = { 0.55, -0.55, 1.57 }, { 50, -50, 0 }, { 150, -150, 200 }
		for i, beat in ipairs({ b1, b2, fin }) do
			cuts[i].play(t, beat - 0.05, hp, rolls[i], turns[i])
			lines[i](t, beat, fin + 0.18, hp + V(0, 1.2, 0), angs[i])
			bursts[i](t, beat + 0.02, hp)
			once(i, t, beat, i == 3 and 0.9 or 0.3, i == 3 and 0.16 or 0.1)
		end
		for i, o in ipairs(pillar) do
			local aa = i / 5 * TAU
			local v = window(t, fin + 0.02, fin + 0.6, 0.06, 0.25)
			c:put(o, along(tgt(math.cos(aa) * 2.4, -0.5, math.sin(aa) * 2.4), V(math.cos(aa) * 0.4, 1, math.sin(aa) * 0.4)), v)
		end
	end)
end

Show.GnawingShade = function(caster, origin, dir, extra, s)
	local cast, H = 0.9, s.HitTimes
	local S = cast + H[1]
	local times = { S, S + 0.2, S + 0.4, S + 0.72, S + 0.9 }
	local fin = cast + H[#H]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local onis, puffs = {}, {}
	for i = 1, 3 do
		onis[i], puffs[i] = Shadow(c, "A2"), Smoke(c, 9, 0.7)
	end
	local slashes, lines, bursts = {}, {}, {}
	for i = 1, 5 do
		slashes[i], lines[i], bursts[i] = Slash(c, 3.4, 165), Cut(c, 5.4), Burst(c, 0.7, 6)
	end
	local boom = Burst(c, 2.0, 20)
	local maw, wisps = {}, {}
	for i = 1, 12 do
		maw[i] = c:crystal(2.4, 0.42, ({ PURPLE, VIOLET, VOID })[i % 3 + 1], 4, 0.15)
	end
	for i = 1, 7 do
		wisps[i] = c:crystal(1.2, 0.26, ({ VOID, VIOLET, PURPLE })[i % 3 + 1], 5, 0.6)
	end
	local mark = Sigil(c, 3.0, 7, 3)
	local total = math.max(2.7, (s.DotTime or 0))
	run(c, cast, total, function(t)
		track()
		local hp = tgt(0, 3, 0)
		local dotEnd = cast + total
		mark(tgt(), window(t, cast, cast + 2.6, 0.15, 0.3), t * 3)
		for i = 1, 3 do
			local a = ({ 2.4, 0.75, -1.57 })[i]
			local out = V(math.cos(a), 0, math.sin(a))
			local born = times[i] - 0.16
			local reach = lerpk(t, { { born, 7.5 }, { times[i], 2.4 }, { times[i] + 0.15, -1 }, { fin - 0.2, -1.5 } })
			local sz
			if t >= S + 0.62 then -- all three come back for the X
				born = S + 0.58 + 0.06 * (i - 1)
				reach = lerpk(t, { { born, 6.5 }, { born + 0.2, 3.2 }, { fin - 0.12, 3 }, { fin + 0.06, 1.4 } })
				sz = window(t, born, fin + 0.55, 0.1, 0.25)
			else
				sz = window(t, born, born + 0.42, 0.08, 0.12)
			end
			onis[i](tgt(0, 0.5, 0) + out * reach, -out, sz, {
				armR = lerpk(t, { { born, V(-100, 0, 60) }, { times[i] - 0.04, V(-120, 0, 50) }, { times[i] + 0.06, V(30, 0, -75) }, { fin - 0.2, V(-140, 0, 40) }, { fin + 0.04, V(25, 0, -60) } }),
				armL = lerpk(t, { { born, V(-20, 0, -80) }, { times[i] - 0.04, V(-30, 0, -85) }, { times[i] + 0.06, V(-50, 0, 70) }, { fin - 0.2, V(-140, 0, -40) }, { fin + 0.04, V(25, 0, 60) } }),
				lean = lerpk(t, { { born, -6 }, { times[i] + 0.06, 24 }, { fin - 0.2, -10 }, { fin + 0.04, 30 } }),
			})
			puffs[i](t, times[i] - 0.2, tgt(0, 0.5, 0) + out * 6, 1.8, 3, 0.45)
		end
		local rolls, turns, angs = { 55, -55, 90, -20, 20 }, { 150, -150, 130, 160, -160 }, { 0.6, -0.6, 1.5, -0.2, 0.2 }
		for i, beat in ipairs(times) do
			slashes[i].play(t, beat - 0.04, hp, rolls[i], turns[i])
			lines[i](t, beat, fin, hp + V(0, 1.3, 0), angs[i])
			bursts[i](t, beat + 0.02, hp)
			once(i, t, beat, 0.22, 0.08)
		end
		local close = ramp(t, fin - 0.22, fin)
		local v = window(t, fin - 0.35, fin + 0.45, 0.12, 0.2)
		for i, o in ipairs(maw) do
			local aa = i / 12 * TAU + (i % 2 == 0 and 0.26 or 0)
			local out = V(math.cos(aa), math.sin(aa), 0.15)
			c:put(o, along(hp + out * (4.4 - 2.2 * close), -out), v)
		end
		boom(t, fin + 0.02, hp)
		once("fin", t, fin, 0.7, 0.14)
		for i, o in ipairs(wisps) do -- damage over time: shades keep gnawing
			local w = window(t, fin + 0.1, dotEnd - 0.05, 0.2, 0.25)
			local aa = (i - 1) / 7 * TAU + t * 6
			local p = tgt(math.cos(aa) * 2.1, 2.4 + math.sin(aa * 2 + i) * 1.4, math.sin(aa) * 2.1)
			c:put(o, along(p, V(-math.sin(aa), 0.2, math.cos(aa))), w * (0.8 + 0.35 * bell((t * 2.2) % 1, 0.5, 0.15)))
		end
	end)
end

Show.ShadowBind = function(caster, origin, dir, extra, s)
	local cast, H = 1.0, s.HitTimes
	local S, fin = cast + H[1], cast + H[2]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local hold = math.max(2.8, (s.StunDuration or 0) + H[1])
	local seals, chains, hands = {}, {}, {}
	for i = 1, 4 do
		seals[i], chains[i], hands[i] = Sigil(c, 1.7, 5, 2), Chain(c, 16), Hand(c, 3.0, 0.42)
	end
	local wraps = {}
	for i = 1, 3 do
		wraps[i] = c:torus(1.9, 0.14, PURPLE, 5)
	end
	local reaper = Shadow(c, "A1")
	local lock = Sigil(c, 5.2, 8, 3)
	local boom, smoke, rSmoke = Burst(c, 1.8, 18), Smoke(c, 18, 1.0), Smoke(c, 18, 1.0)
	local stars, spikes = {}, {}
	for i = 1, 5 do
		stars[i] = c:crystal(0.8, 0.22, i % 2 == 0 and PALE or PURPLE, 4, 0.5)
	end
	for i = 1, 8 do
		spikes[i] = c:crystal(3.6, 0.5, ({ VOID, DEEP, VIOLET })[i % 3 + 1], 5, 0.12)
	end
	run(c, cast, hold, function(t)
		track()
		local last = cast + hold
		for i = 1, 4 do
			local a = (i - 1) / 4 * TAU + 0.78
			local base = tgt(math.cos(a) * 5.6, 0, math.sin(a) * 5.6)
			local born = cast + (i - 1) * 0.04
			seals[i](base, window(t, born, last - 0.25, 0.12, 0.25), t * 3)
			local up = ramp(t, born + 0.06, born + 0.18) * (1 - ramp(t, last - 0.4, last - 0.15))
			hands[i](base, up, math.atan2(math.cos(a), math.sin(a)), -0.35 * ramp(t, S - 0.1, S + 0.1))
			local grab = (t < last - 0.35) and ramp(t, born + 0.12, S) or 0
			chains[i](base + V(0, 3, 0), tgt(math.cos(a) * 0.9, 2.2 + 0.6 * ((i - 1) % 2), math.sin(a) * 0.9), grab, t, 1.6 * (1 - ramp(t, S, S + 0.12)))
		end
		local squeeze = 1.45 - 0.5 * ramp(t, S, S + 0.15) - 0.12 * bell(t, fin, 0.08)
		for i, o in ipairs(wraps) do
			local v = window(t, S - 0.05, last - 0.25, 0.1, 0.2)
			c:put(o, at(tgt(0, 1.4 + (i - 1) * 1.25, 0), t * (i % 2 == 0 and 2.5 or -2.5)) * A(0.18 * (i % 2 == 0 and -1 or 1), 0, 0), v * squeeze)
		end
		local pos = lerpk(t, { { cast + 0.35, tgt(0, 12, -5) }, { fin - 0.18, tgt(0, 6, -4.2) }, { fin, tgt(0, -0.1, -3.8) }, { cast + 2.3, tgt(0, 0.2, -3.8) } })
		reaper(pos, V(0, 0, 1), 1.35 * window(t, cast + 0.3, cast + 2.4, 0.18, 0.25), {
			armR = lerpk(t, { { cast + 0.4, V(-40, 0, 20) }, { fin - 0.18, V(-120, 0, 10) }, { fin, V(35, 0, -35) } }),
			armL = lerpk(t, { { cast + 0.4, V(-30, 0, -20) }, { fin - 0.18, V(-110, 0, -10) }, { fin, V(15, 0, 40) } }),
			lean = lerpk(t, { { fin - 0.2, -14 }, { fin, 26 }, { cast + 2.0, 18 } }),
		})
		rSmoke(t, cast + 2.2, pos + V(0, 2.5, 0), 3, 4)
		smoke(t, fin, tgt(0, 0.3, -3), 4, 2)
		lock(tgt(), ramp(t, fin, fin + 0.15) * (1 - ramp(t, last - 0.3, last - 0.05)), t * 0.6)
		boom(t, fin, tgt(0, 1, -2.5), UP)
		once(1, t, S, 0.3)
		once(2, t, fin, 0.8, 0.16)
		for i, o in ipairs(spikes) do
			local aa = (i - 1) / 8 * TAU
			local out = V(math.cos(aa), 0, math.sin(aa))
			local v = ramp(t, fin + 0.02 * ((i - 1) % 3), fin + 0.12) * (1 - ramp(t, cast + 2.35, cast + 2.65))
			c:put(o, along(tgt() + out * 4.6, V(out.X * -0.45, 1, out.Z * -0.45)), v)
		end
		for i, o in ipairs(stars) do
			local aa = t * 6 + i / 5 * TAU
			c:put(o, along(tgt(math.cos(aa) * 1.3, 6 + 0.2 * math.sin(aa * 2), math.sin(aa) * 1.3), UP, aa), window(t, fin + 0.15, last - 0.05, 0.1, 0.2))
		end
	end)
end

Show.GiantsFist = function(caster, origin, dir, extra, s)
	local cast, H = 1.2, s.HitTimes
	local beats = { cast + H[1], cast + H[2] }
	local fin = cast + H[3]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local pool = Pool(c, 8.5, 16)
	local lord = Shadow(c, "B1")
	local shocks = { c:torus(1, 0.055, PALE), c:torus(1, 0.09, PURPLE), c:torus(1, 0.09, VIOLET) }
	local bursts = { Burst(c, 1.6, 14), Burst(c, 1.6, 14), Burst(c, 3.0, 26) }
	local smokes = { Smoke(c, 16, 1.1), Smoke(c, 16, 1.1), Smoke(c, 16, 1.1) }
	local spikes = {}
	for i = 1, 16 do
		spikes[i] = { c:crystal(rng:NextNumber(3, 5.5), rng:NextNumber(0.55, 0.9), ({ VOID, DEEP, VIOLET })[i % 3 + 1], 5, 0.12), (i - 1) / 16 * TAU, rng:NextNumber(5, 9) }
	end
	run(c, cast, 3.0, function(t)
		track()
		local back = tgt(0, 0, -9)
		pool(back, window(t, cast, fin + 1.2, 0.25, 0.35), t)
		local y = lerpk(t, { { cast, -13 }, { cast + 0.25, -0.5 }, { fin + 0.75, -0.5 }, { fin + 1.25, -13 } })
		lord(back + V(0, y, 0), V(0, 0, 1), t < fin + 1.25 and 1.45 or 0, {
			armR = lerpk(t, { { cast, V(0, 0, 20) }, { beats[1] - 0.16, V(-130, 0, 20) }, { beats[1], V(-18, 0, -22) }, { beats[2] - 0.2, V(-40, 0, 25) },
				{ beats[2], V(-50, 0, 0) }, { fin - 0.22, V(-150, 0, 5) }, { fin, V(-12, 0, -26) }, { fin + 0.6, V(-14, 0, -24) } }),
			armL = lerpk(t, { { cast, V(0, 0, -20) }, { beats[1], V(-40, 0, -25) }, { beats[2] - 0.16, V(-130, 0, -20) }, { beats[2], V(-18, 0, 22) },
				{ fin - 0.22, V(-150, 0, -5) }, { fin, V(-12, 0, 26) }, { fin + 0.6, V(-14, 0, 24) } }),
			lean = lerpk(t, { { cast, -8 }, { beats[1], 16 }, { beats[2] - 0.18, -4 }, { beats[2], 16 }, { fin - 0.24, -18 }, { fin, 30 }, { fin + 0.6, 26 } }),
			head = lerpk(t, { { cast, -14 }, { beats[1], 6 }, { fin - 0.25, -16 }, { fin, 8 } }),
		})
		local spots = { tgt(3.4, 0, -0.5), tgt(-3.4, 0, -0.5), tgt(0, 0, 0.5) }
		for i, beat in ipairs({ beats[1], beats[2], fin }) do
			local p = spots[i]
			bursts[i](t, beat, p + V(0, 1.2, 0), UP)
			smokes[i](t, beat, p, i == 3 and 6 or 4, 3)
			local on = t >= beat and t < beat + 0.5
			local k = ramp(t, beat, beat + 0.4)
			local w = on and (1 + (i < 3 and 6 or 13) * k) or 0
			c:put(shocks[i], at(p + V(0, 0.25, 0)), w, on and (1 - k) or 0, w)
			once(i, t, beat, i == 3 and 1.3 or 0.7, i == 3 and 0.22 or 0.14)
		end
		for _, sp in ipairs(spikes) do
			local o, a, r = sp[1], sp[2], sp[3]
			local out = V(math.cos(a), 0, math.sin(a))
			local v = ramp(t, fin + (r - 5) * 0.03, fin + (r - 5) * 0.03 + 0.1) * (1 - ramp(t, fin + 0.8, fin + 1.2))
			c:put(o, along(tgt() + out * r, V(out.X * 0.55, 1, out.Z * 0.55)), v)
		end
	end)
end

Show.DevouringMire = function(caster, origin, dir, extra, s)
	local cast, H = 1.2, s.HitTimes
	local S = cast + 0.38
	local waves = { cast + H[1], cast + H[2], cast + H[3] }
	local fin = cast + H[4]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local pool = Pool(c, 11.5, 22)
	local sig = Sigil(c, 11.0, 9, 4)
	local titan = Shadow(c, "B3")
	local hands = {}
	for i = 1, 18 do
		hands[i] = { Hand(c, rng:NextNumber(3, 5), rng:NextNumber(0.42, 0.62)), rng:NextNumber() }
	end
	local jaws = {}
	for _, side in ipairs({ -1, 1 }) do
		local gum, teeth = {}, {}
		for i = 1, 9 do
			gum[i] = c:torus(0.9, 0.25, DEEP)
			teeth[i] = c:crystal(i % 2 == 0 and 4.4 or 3.0, 0.55, ({ PALE, PURPLE, VIOLET })[i % 3 + 1], 4, 0.15)
		end
		table.insert(jaws, { side, gum, teeth })
	end
	local boom, smoke = Burst(c, 3.2, 28), Smoke(c, 26, 1.4)
	local bubbles = {}
	for i = 1, 14 do
		bubbles[i] = { c:torus(0.6, 0.09, VIOLET), rng:NextNumber(0, TAU), rng:NextNumber(2, 10), rng:NextNumber() }
	end
	run(c, cast, 3.2, function(t)
		track()
		local feet = tgt()
		local back = tgt(0, 0, -11)
		local v = window(t, cast, cast + 3.15, 0.3, 0.3)
		pool(feet, v, t)
		sig(feet, v, t * 0.5)
		for _, b in ipairs(bubbles) do
			local u = (t * 1.6 + b[4]) % 1
			c:put(b[1], at(feet + V(math.cos(b[2]) * b[3], 0.2 + u * 0.8, math.sin(b[2]) * b[3])), v * math.sin(math.pi * u))
		end
		local y = lerpk(t, { { cast, -14 }, { cast + 0.55, -2 }, { fin + 0.7, -2 }, { fin + 1.3, -14 } })
		titan(back + V(0, y, 0), V(0, 0, 1), t < fin + 1.3 and 1.4 or 0, {
			armR = lerpk(t, { { S, V(0, 0, 0) }, { S + 0.3, V(-20, 25, 25) }, { fin - 0.3, V(-25, 30, 30) }, { fin, V(20, -45, -25) } }),
			armL = lerpk(t, { { S, V(0, 0, 0) }, { S + 0.3, V(-20, -25, -25) }, { fin - 0.3, V(-25, -30, -30) }, { fin, V(20, 45, 25) } }),
			arm2R = lerpk(t, { { S, V(0, 0, 0) }, { waves[1], V(-60, 0, 25) }, { waves[2], V(-20, 0, 0) }, { waves[3], V(-60, 0, 25) }, { fin, V(-30, 0, -35) } }),
			arm2L = lerpk(t, { { S, V(0, 0, 0) }, { waves[1], V(-20, 0, 0) }, { waves[2], V(-60, 0, -25) }, { waves[3], V(-20, 0, 0) }, { fin, V(-30, 0, 35) } }),
			lean = lerpk(t, { { S, -6 }, { fin - 0.25, -16 }, { fin, 24 } }),
		})
		for i, h in ipairs(hands) do
			local w = (i - 1) % 3
			local a = (i - 1) / 18 * TAU * 3 + w
			local r = 2.6 + ((i - 1) % 6) * 1.35
			local born = waves[w + 1] - 0.14 + h[2] * 0.1
			local sc = ramp(t, born, born + 0.12) * (1 - ramp(t, born + 0.3, born + 0.55))
			h[1](feet + V(math.cos(a) * r, 0, math.sin(a) * r), sc, a + 1.57, -0.5 * ramp(t, born + 0.1, born + 0.35))
		end
		local close = ramp(t, fin - 0.12, fin + 0.02)
		local up = window(t, fin - 0.65, fin + 0.65, 0.2, 0.25)
		for _, j in ipairs(jaws) do
			local side, gum, teeth = j[1], j[2], j[3]
			for i = 1, 9 do
				local u = (i - 5) / 4
				local base = feet + V(side * (8.5 - 6.6 * close - u * u * 2.2), 0.4, u * 6)
				c:put(gum[i], at(base), up * 1.3)
				local d = V(-side * math.sin(rad(20 + 38 * close)), math.cos(rad(20 + 38 * close)), 0)
				c:put(teeth[i], along(base, d), up, up * (1 + 0.25 * close), up)
			end
		end
		boom(t, fin + 0.02, feet + V(0, 3.5, 0), UP)
		smoke(t, fin + 0.35, feet + V(0, 0.5, 0), 8, 4, 0.8)
		for i, w in ipairs(waves) do
			once(i, t, w, 0.3)
		end
		once("fin", t, fin, 1.2, 0.2)
	end)
end

Show.NightClap = function(caster, origin, dir, extra, s)
	local cast, H = 1.2, s.HitTimes
	local S, clap = cast + H[1], cast + H[2]
	local c, tgt, track, once = stage(caster, origin, dir, extra)
	local pool = Pool(c, 8.0, 14)
	local lord = Shadow(c, "B1")
	local palms = { Hand(c, 6.5, 1.15), Hand(c, 6.5, 1.15) }
	local vortex = {}
	for i, r in ipairs({ 9.5, 7.5, 5.5, 8.5, 6.5 }) do
		vortex[i] = c:arc(r, 0.9, 130, VIOLET)
	end
	local walls = { c:torus(1, 0.055, PALE), c:torus(1, 0.09, PURPLE) }
	local floorRing = c:torus(1, 0.09, PURPLE)
	local boom, smoke = Burst(c, 3.4, 28), Smoke(c, 24, 1.3)
	local hold = math.max(2.9, (s.StunDuration or 0) + H[2])
	local stars = {}
	for i = 1, 3 do
		stars[i] = c:crystal(0.9, 0.26, i % 2 == 0 and PALE or PURPLE, 4, 0.5)
	end
	run(c, cast, math.min(hold, 4.5), function(t)
		track()
		local centre = tgt()
		local back = tgt(0, 0, -10)
		pool(back, window(t, cast, clap + 1.2, 0.25, 0.35), t)
		local y = lerpk(t, { { cast, -13 }, { cast + 0.25, -0.5 }, { clap + 0.75, -0.5 }, { clap + 1.25, -13 } })
		lord(back + V(0, y, 0), V(0, 0, 1), t < clap + 1.25 and 1.45 or 0, {
			armR = lerpk(t, { { cast, V(0, 0, 20) }, { S, V(-45, 0, 85) }, { clap - 0.2, V(-55, 0, 100) }, { clap, V(-62, 0, -48) }, { clap + 0.7, V(-60, 0, -46) } }),
			armL = lerpk(t, { { cast, V(0, 0, -20) }, { S, V(-45, 0, -85) }, { clap - 0.2, V(-55, 0, -100) }, { clap, V(-62, 0, 48) }, { clap + 0.7, V(-60, 0, 46) } }),
			lean = lerpk(t, { { S, -14 }, { clap - 0.2, -18 }, { clap, 22 }, { clap + 0.7, 18 } }),
			head = lerpk(t, { { S, -16 }, { clap, 8 } }),
		})
		local gap = lerpk(t, { { cast + 0.1, 14 }, { clap - 0.2, 15 }, { clap, 1.4 }, { clap + 0.25, 1.6 }, { clap + 0.7, 8 } })
		local up = window(t, cast + 0.05, clap + 0.75, 0.2, 0.25)
		for i, side in ipairs({ -1, 1 }) do
			palms[i](centre + V(side * gap, -0.3, 0), up, rad(90 * side), -0.12 * ramp(t, clap - 0.2, clap))
		end
		for i, o in ipairs(vortex) do
			local u = ((t - S) * 1.5 + (i - 1) * 0.2) % 1
			local v = window(t, S - 0.1, clap, 0.15, 0.08)
			c:put(o, at(centre + V(0, 0.5 + (i - 1) * 0.5, 0), u * 7 + (i - 1) * 1.3), (1.25 - u) * v, v, (1.25 - u) * v)
		end
		local on = t >= clap and t < clap + 0.45
		local k = ramp(t, clap, clap + 0.35)
		for i, o in ipairs(walls) do
			local r = on and (1 + (9 - (i - 1) * 2) * k) * (1 - ramp(t, clap + 0.25, clap + 0.45)) or 0
			c:put(o, along(centre + V(0, 4, 0), Vector3.xAxis), r)
		end
		local fr = on and (1 + 16 * k) or 0
		c:put(floorRing, at(centre + V(0, 0.3, 0)), fr, on and (1 - k) or 0, fr)
		boom(t, clap, centre + V(0, 4, 0))
		smoke(t, clap, centre, 6, 4, 0.8)
		for i, o in ipairs(stars) do
			local aa = t * 7 + i / 3 * TAU
			c:put(o, along(centre + V(math.cos(aa) * 2.0, 6.6, math.sin(aa) * 2.0), UP, aa), window(t, clap + 0.2, cast + math.min(hold, 4.5) - 0.05, 0.1, 0.2))
		end
		once(1, t, clap, 1.4, 0.22)
	end)
end

-- ===== BUFFS (the emblem above the head is the client's original buffEmblem) ==============================================
local function onCaster(caster, dur, build)
	local root = rootOf(caster)
	if not root then
		return
	end
	local function frame()
		local r = rootOf(caster)
		if not r then
			return nil
		end
		local look = V(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z)
		local g = V(r.Position.X, r.Position.Y - 3, r.Position.Z)
		return CFrame.lookAt(g, g + unit(look, FW))
	end
	local c = newClip(frame())
	local step = build(c, caster)
	run(c, 0, dur, function(t, el)
		local f = frame()
		if f then
			c.F = f
			step(t, el, c)
		end
	end)
end
local CHEST = V(0, 3.2, 0)
local function bookLocal(caster, c)
	local ch = caster.Character
	local hand = ch and ch:FindFirstChild("LeftHand")
	return hand and c.F:PointToObjectSpace(hand.Position + V(0, 0.8, 0)) or V(-1.2, 3.4, -1)
end

local EV = {}
EV.DarkPact = function(caster)
	onCaster(caster, 2.0, function(c)
		local tethers = { Chain(c, 12), Chain(c, 12) }
		local rings = { c:torus(2.2, 0.12, PALE, 6), c:torus(2.0, 0.12, PURPLE, 6), c:torus(1.8, 0.12, PALE, 6) }
		local halo, boom, smoke = Sigil(c, 2.6, 6, 2), Burst(c, 1.1, 12), Smoke(c, 12, 0.7)
		local orbit = { Chain(c, 7), Chain(c, 7), Chain(c, 7) }
		return function(t)
			local S = 0.12
			local b = bookLocal(caster, c)
			for i, side in ipairs({ -1, 1 }) do
				tethers[i](b, CHEST + V(side * 0.55, 0.4 * side, 0.3), t < S + 0.45 and ramp(t, 0, S) or 0, t, -1.8 * side)
			end
			boom(t, S, CHEST)
			smoke(t, S, V(0, 0.4, 0), 2.4, 4.5)
			for i, o in ipairs(rings) do
				local u = ramp(t, S + (i - 1) * 0.12, S + 0.6 + (i - 1) * 0.12)
				c:put(o, at(V(0, 0.3 + 6 * u, 0), t * 4), (u > 0 and u < 1) and math.sin(math.pi * u) or 0)
			end
			halo(Vector3.zero, window(t, S, 2.0, 0.2, 0.3), t * 1.5)
			for i, ch in ipairs(orbit) do
				local aa = (i - 1) / 3 * TAU + t * 3.2
				local on = t < 1.75 and ramp(t, S + 0.2, S + 0.5) or 0
				local p = CHEST + V(math.cos(aa) * 2.5, -0.6 + 0.5 * math.sin(aa), math.sin(aa) * 2.5)
				local q = CHEST + V(math.cos(aa + 1.3) * 2.5, -0.6 + 0.5 * math.sin(aa + 1.3), math.sin(aa + 1.3) * 2.5)
				ch(p, q, on, t)
			end
		end
	end)
end
EV.TwinShade = function(caster)
	onCaster(caster, 2.2, function(c)
		local sigs = { Sigil(c, 1.9, 5, 2), Sigil(c, 1.9, 5, 2) }
		local pair = {}
		for i = 1, 2 do
			pair[i] = { c:arc(2.1, 0.55, 150, PURPLE), c:arc(2.2, 0.2, 150, PALE) }
		end
		local swirl = { c:arc(2.6, 0.45, 120, VIOLET), c:arc(2.6, 0.45, 120, VIOLET) }
		local boom, smoke = Burst(c, 1.0, 10), Smoke(c, 14, 0.8)
		return function(t)
			local S = 0.08
			boom(t, S, CHEST)
			smoke(t, S - 0.05, V(0, 0.4, 0), 2.6, 4)
			local v = window(t, 0, 2.2, 0.25, 0.3)
			local apart = lerpk(t, { { 0, 0 }, { S + 0.25, 2.7 } })
			for i, side in ipairs({ -1, 1 }) do
				sigs[i](V(side * apart * 0.8, 0, 0), v, t * 2 * side)
				local m = CFrame.new(side * apart * 0.18, 3.6 + 0.2 * math.sin(t * 4 + side), 0.9)
					* A(0, 0, rad(side * (96 + 6 * math.sin(t * 3)))) * A(rad(90), 0, 0)
				c:put(pair[i][1], m, v)
				c:put(pair[i][2], m, v)
			end
			for i, o in ipairs(swirl) do
				local u = ramp(t, 0, 0.85)
				c:put(o, at(V(0, 1 + (i - 1) * 2.2, 0), t * 8 * (i == 2 and 1 or -1) + (i - 1) * math.pi), (u > 0 and u < 1) and math.sin(math.pi * u) or 0)
			end
		end
	end)
end
EV.SoulHarvest = function(caster)
	onCaster(caster, 2.4, function(c)
		local big = Sigil(c, 12.0, 8, 3)
		local souls = {}
		for i = 1, 21 do
			souls[i] = { c:crystal(1.2, 0.3, i % 2 == 0 and PALE or PURPLE, 5, 0.6), (i - 1) / 21 * TAU, 4 + ((i - 1) % 5) * 1.9, ((i - 1) % 7) * 0.07 }
		end
		local ups = { c:torus(1.8, 0.11, PURPLE, 5), c:torus(1.8, 0.11, PURPLE, 5) }
		local wave = c:torus(1, 0.055, PALE)
		local boom = Burst(c, 1.2, 14)
		return function(t)
			big(Vector3.zero, window(t, 0, 2.4, 0.3, 0.35), t * 0.4)
			local k = ramp(t, 0.1, 0.6)
			local on = t >= 0.1 and t < 0.6
			local w = on and (1 + 11.5 * k) or 0
			c:put(wave, at(V(0, 0.35, 0)), w, on and (1 - k) or 0, w)
			local tip = bookLocal(caster, c) + V(0, 0.5, 0)
			for _, sl in ipairs(souls) do
				local o, a, r, ph = sl[1], sl[2], sl[3], sl[4]
				local u = (t - ph) / 0.85
				if u >= 0 and u < 1 then
					local from = V(math.cos(a) * r, 0.4, math.sin(a) * r)
					local mid = from * 0.6 + V(math.sin(a) * 2, 8, -math.cos(a) * 2)
					local p = from:Lerp(mid, sm(u)):Lerp(mid:Lerp(tip, sm(u)), sm(u))
					c:put(o, along(p, V(from.X * 0.3, -1, from.Z * 0.3)), math.sin(math.pi * u) * 0.8 + 0.15)
				else
					c:put(o, CFrame.identity, 0)
				end
			end
			boom(t, 0.9, tip)
			for i, o in ipairs(ups) do
				local u = ramp(t, 0.95 + (i - 1) * 0.18, 1.55 + (i - 1) * 0.18)
				c:put(o, at(V(0, 0.4 + 5.5 * u, 0), t * 3), (u > 0 and u < 1) and math.sin(math.pi * u) or 0)
			end
		end
	end)
end

-- ===== DEFENSE =============================================================================================================
EV.GiantsEmbrace = function(caster, _, extra)
	local dur = extra.duration or 8
	local cast = 0.7
	local S = cast + 0.2
	onCaster(caster, dur, function(c)
		local knight = Shadow(c, "B2")
		local pool = Pool(c, 5.5, 12)
		local ribs, plates = {}, {}
		for i = 1, 4 do
			ribs[i] = c:torus(5.6, 0.16, i % 2 == 0 and VIOLET or PURPLE)
		end
		for i = 1, 10 do
			plates[i] = c:crystal(3.4, 1.0, ({ DEEP, VIOLET, VOID })[i % 3 + 1], 4, 0.5)
		end
		local caps = { c:torus(5.6 * math.cos(rad(32)), 0.09, PALE, 6), c:torus(5.6 * math.cos(rad(62)), 0.09, PALE, 6) }
		return function(el)
			local t = el + cast
			local back = V(0, 0, 7)
			pool(back, window(t, cast, cast + 2.4, 0.25, 0.3), t)
			local y = lerpk(t, { { cast, -12 }, { S + 0.1, 0.6 }, { cast + 2.0, 0.6 }, { cast + 2.4, -12 } })
			knight(back + V(0, y, 0), V(0, 0, -1), t < cast + 2.4 and 1.15 or 0, {
				armR = lerpk(t, { { cast, V(0, 0, 20) }, { S - 0.08, V(-40, 0, 80) }, { S + 0.12, V(-38, 0, 6) } }),
				armL = lerpk(t, { { cast, V(0, 0, -20) }, { S - 0.08, V(-40, 0, -80) }, { S + 0.12, V(-38, 0, -6) } }),
				lean = lerpk(t, { { S - 0.08, -8 }, { S + 0.12, 20 } }),
				head = -6,
			})
			-- the cage stays (thinner) for as long as the shield does
			local broken = el > 0.8 and not caster:GetAttribute("Shield")
			local v = broken and 0 or ramp(t, cast, S + 0.1) * (1 - ramp(el, dur - 0.3, dur))
			local calm = ramp(el, 2.0, 2.6)
			for i, o in ipairs(ribs) do
				c:put(o, at(V(0, 0.2, 0)) * A(0, (i - 1) * math.pi / 4 + t * 0.7, 0) * A(rad(90), 0, 0), v * (1 - 0.05 * calm))
			end
			for i, o in ipairs(plates) do
				local aa = (i - 1) / 10 * TAU + t * 1.4
				local p = V(math.cos(aa) * 5.4, 0.3, math.sin(aa) * 5.4)
				c:put(o, along(p, V(-math.cos(aa) * 0.28, 1, -math.sin(aa) * 0.28)), v * (1 - 0.65 * calm) * (1 + 0.1 * math.sin(t * 5 + i * 3)))
			end
			for i, o in ipairs(caps) do
				c:put(o, at(V(0, 5.6 * math.sin(rad(i == 1 and 32 or 62)), 0), -t * 1.5), v * (1 - calm))
			end
		end
	end)
end
EV.UmbralVeil = function(caster, _, extra)
	local dur = extra.duration or 3
	onCaster(caster, math.max(dur, 1.8), function(c)
		local wing = Shadow(c, "A3")
		local s1, s2 = Smoke(c, 24, 1.3), Smoke(c, 14, 0.8)
		local swirl = {}
		for i = 1, 5 do
			swirl[i] = c:arc(3.0 - (i - 1) * 0.2, 0.7, 150, i % 2 == 0 and PURPLE or VIOLET)
		end
		local feathers = {}
		for i = 1, 22 do
			feathers[i] = { c:crystal(2.2, 0.26, ({ PURPLE, VIOLET, PALE })[i % 3 + 1], 4, 0.35), rng:NextNumber(0, TAU), rng:NextNumber(1, 4), rng:NextNumber(1, 6), rng:NextNumber(0, 0.25) }
		end
		local wisps = Smoke(c, 12, 0.8)
		return function(el)
			local S = 0.22
			local pos = lerpk(el, { { 0, V(0, 3.0, 1.6) }, { S, V(0, 0.3, 1.2) } })
			wing(pos, V(0, 0, -1), 1.25 * window(el, 0, S + 0.3, 0.1, 0.14), {
				armR = lerpk(el, { { 0, V(0, 0, 30) }, { S - 0.02, V(-60, 0, -55) } }),
				armL = lerpk(el, { { 0, V(0, 0, -30) }, { S - 0.02, V(-60, 0, 55) } }),
				wing = lerpk(el, { { 0, 30 }, { S, -62 } }),
				lean = lerpk(el, { { 0, 0 }, { S, 18 } }),
			})
			s1(el, S - 0.08, V(0, 0.5, 0), 3.4, 5.5, 0.8)
			s2(el, S + 0.05, Vector3.zero, 2.8, 4.5, 0.7)
			for i, o in ipairs(swirl) do
				local u = ramp(el, S - 0.1, S + 0.7)
				c:put(o, at(V(0, 0.6 + (i - 1), 0), (i - 1) / 5 * TAU + el * 11), (u > 0 and u < 1) and math.sin(math.pi * u) or 0)
			end
			for _, f in ipairs(feathers) do
				local u = (el - S - f[5]) / 1.2
				local v = (u > 0 and u < 1) and math.sin(math.pi * u) or 0
				c:put(f[1], along(V(math.cos(f[2] + u * 2) * f[3], f[4] - 2.2 * math.max(0, u), math.sin(f[2] + u * 2) * f[3]), V(math.sin(f[2]), -0.7, math.cos(f[2]))), v)
			end
			if el > 0.9 and el < dur then -- shade keeps clinging while the dodge lasts
				wisps((el - 0.9) % 0.8, 0, V(0, 0.4, 0), 1.6, 3.5, 0.7)
			else
				wisps(-1, 0, Vector3.zero, 1, 1)
			end
		end
	end)
end

-- ===== Twin Shade echo: a small shadow cut repeats on the target (no shadow creature) =====================================
local function Echo(pos)
	local c = newClip(CFrame.new(pos))
	local sl = Slash(c, 2.4, 150)
	local cut = Cut(c, 4.2)
	local roll = rng:NextNumber(-60, 60)
	run(c, 0, 0.5, function(t)
		sl.play(t, 0, V(0, 0.6, 0), roll, 120)
		cut(t, 0.03, 0.2, V(0, 0.6, 0), rad(roll))
	end)
end

-- ===== BASIC attack: page blades only. 1 = one blade, 2 = two crossed, 3 = one bigger blade ==============================
local function Basic(from, dest, travel, step, mine, hasTarget)
	local c = newClip(CFrame.identity)
	local size = ({ 1.5, 1.5, 2.4 })[step] or 1.5
	local rolls = ({ { 55 }, { 45, -45 }, { 90 } })[step] or { 55 }
	local blades = {}
	for i = 1, #rolls do
		blades[i] = Slash(c, size, 170)
	end
	local trail = {}
	for i = 1, 3 do
		trail[i] = c:crystal(1.7 * size, 0.2 * size, ({ VIOLET, DEEP, VOID })[i], 5, 0.6)
	end
	local burst = Burst(c, step == 3 and 1.2 or 0.8, step == 3 and 11 or 8)
	local T = math.max(travel, 0.08)
	local struck = false
	local lastDir = FW
	run(c, 0, T + 0.5, function(t)
		local to = dest()
		local k = math.clamp(t / T, 0, 1)
		local p = from:Lerp(to, k)
		lastDir = unit(to - from, FW)
		local d = lastDir
		for i, bl in ipairs(blades) do
			local m = along(p, d) * A(0, rad(rolls[i]), 0) * A(rad(90), 0, 0)
			c:put(bl.a, m, t < T and 1 or 0)
			c:put(bl.b, m, t < T and 1 or 0)
		end
		for j, o in ipairs(trail) do
			c:put(o, along(p - d * (0.8 + (j - 1) * 0.7) * size, -d), (t < T and k > 0.15) and (1 - 0.25 * (j - 1)) or 0)
		end
		if hasTarget then
			burst(t, T, to, d)
			if t >= T and not struck then
				struck = true
				if mine then
					shake(step == 3 and 0.35 or 0.16, 0.1)
				end
			end
		else
			burst(t, math.huge, to, d)
		end
	end)
end

return function(deps)
	folder, shake = deps.folder, deps.shake
	return { Show = Show, EV = EV, Echo = Echo, Basic = Basic }
end
