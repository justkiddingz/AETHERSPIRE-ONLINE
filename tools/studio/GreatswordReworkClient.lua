-- GREATSWORD REWORK effects, style "eruption and raging fire" (user 2026-12-08 "เอาเข้าเกมได้เลย"). Port of the approved Blender
-- preview Assets/Blender/scripts/gs_rework_all.py. Rule of the set: ROCK is what stands (holds, blocks, stuns), FIRE is what moves.
-- Replaces GreatswordSkillClient (disabled, backup in ServerStorage) and SkillFXClient's greatbladeSlashFX. This script also plays the
-- skill moves and the parry counter dash. Meshes: Assets.FX.GsReworkFX (gs_rw_kit.py). Light along the shapes: Shared.LineLight.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local PlayerSettings = require(Shared:WaitForChild("PlayerSettings"))
local WeaponMoves = require(Shared:WaitForChild("WeaponMoves"))
local LineLight = require(Shared:WaitForChild("LineLight"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("GsReworkFX")
local V = Vector3.new
local sin, cos, pi, exp, clamp, random = math.sin, math.cos, math.pi, math.exp, math.clamp, math.random
local TAU = pi * 2

-- Neon blooms in game: much darker than the Blender preview
local CHAR = Color3.fromRGB(34, 16, 12)
local ROCK = Color3.fromRGB(58, 40, 36)
local RED = Color3.fromRGB(135, 18, 6)
local ORANGE = Color3.fromRGB(188, 70, 6)
local HOT = Color3.fromRGB(228, 150, 46)
local UP = V(0, 1, 0)
local FLOORM = CFrame.Angles(-pi / 2, 0, 0) -- an XY shape laid on the ground, +y = forward

local folder = Instance.new("Folder")
folder.Name = "GsReworkLive"
folder.Parent = camera
task.spawn(function()
	game:GetService("ContentProvider"):PreloadAsync(KIT:GetChildren())
end)

-- ===================================================================== maths
local function sm(k: number): number
	k = clamp(k, 0, 1)
	return k * k * (3 - 2 * k)
end
local function ramp(t: number, a: number, b: number): number
	return sm((t - a) / (b - a))
end
local function window(t: number, a: number, b: number, fi: number?, fo: number?): number
	return ramp(t, a, a + (fi or 0.06)) * (1 - ramp(t, b - (fo or 0.12), b))
end
local function curveAt(c, t: number): number
	if t <= c[1][1] then
		return c[1][2]
	end
	for i = 2, #c do
		local a, b = c[i - 1], c[i]
		if t <= b[1] then
			return a[2] + (b[2] - a[2]) * (t - a[1]) / (b[1] - a[1])
		end
	end
	return c[#c][2]
end
local function flat(v: Vector3): Vector3
	local f = V(v.X, 0, v.Z)
	return f.Magnitude > 0.01 and f.Unit or V(0, 0, -1)
end
local function along(p: Vector3, d: Vector3, spin: number?): CFrame -- +Y follows d
	local y = d.Magnitude > 0.01 and d.Unit or UP
	local x = math.abs(y.Y) < 0.9 and UP:Cross(y).Unit or y:Cross(V(0, 0, 1)).Unit
	return CFrame.fromMatrix(p, x, y) * CFrame.Angles(0, spin or 0, 0)
end
local function at(p: Vector3): CFrame
	return CFrame.new(p)
end
local function yaw(a: number): CFrame
	return CFrame.Angles(0, a, 0)
end
local function roll(a: number): CFrame
	return CFrame.Angles(0, 0, a)
end
local function tilt(a: number): CFrame
	return CFrame.Angles(a, 0, 0)
end

local function rootOf(m: Instance?): BasePart?
	return m and (m:FindFirstChild("HumanoidRootPart") or (m:IsA("Model") and m.PrimaryPart)) :: BasePart? or nil
end
local function footY(char: Model): number
	local r = rootOf(char)
	local hum = char:FindFirstChildOfClass("Humanoid")
	return r and (r.Position.Y - r.Size.Y / 2 - (hum and hum.HipHeight or 2)) or 0
end
local function feet(char: Model): Vector3
	local r = rootOf(char) :: BasePart
	return V(r.Position.X, footY(char) + 0.12, r.Position.Z)
end
local function ground(p: Vector3): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local ex: { Instance } = { folder }
	local en = workspace:FindFirstChild("Enemies")
	if en then
		table.insert(ex, en)
	end
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl.Character then
			table.insert(ex, pl.Character)
		end
	end
	rp.FilterDescendantsInstances = ex
	local r = workspace:Raycast(p + V(0, 4, 0), V(0, -40, 0), rp)
	return r and r.Position.Y or p.Y - 3
end
local function gripOf(char: Model): BasePart?
	local wv = char:FindFirstChild("WeaponVisual")
	return wv and wv:FindFirstChild("Grip") :: BasePart? or nil
end

local function findTarget(caster: Player, char: Model, range: number): Model?
	local r = rootOf(char)
	if not r then
		return nil
	end
	if caster == player then
		local t = player:FindFirstChild("CurrentTarget", true)
		local m = t and t:IsA("ObjectValue") and t.Value
		local mr = m and rootOf(m)
		if mr and (mr.Position - r.Position).Magnitude <= range + 4 then
			return m :: Model
		end
	end
	local best, bd = nil, range + 3
	local en = workspace:FindFirstChild("Enemies")
	for _, m in ipairs(en and en:GetChildren() or {}) do
		local mr = rootOf(m)
		if mr then
			local d = mr.Position - r.Position
			if d.Magnitude < bd and flat(d):Dot(flat(r.CFrame.LookVector)) > 0.6 then
				best, bd = m, d.Magnitude
			end
		end
	end
	return best
end

local function shake(power: number, dur: number)
	local ok, on = pcall(function()
		return PlayerSettings.Get("ScreenShake")
	end)
	if ok and on == false then
		return
	end
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local k = (os.clock() - t0) / dur
		if k >= 1 then
			conn:Disconnect()
			return
		end
		local m = power * (1 - k)
		camera.CFrame *= CFrame.new((random() - 0.5) * m, (random() - 0.5) * m, 0)
	end)
end

-- ===================================================================== an effect = parts + one step(t), removes itself
local Fx = {}
Fx.__index = Fx

local function newFx()
	return setmetatable({ parts = {} }, Fx)
end
local function dress(p: BasePart, color: Color3)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = color
	p.Material = (color == ROCK or color == CHAR) and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = 1
	p.Parent = folder
end
function Fx:mesh(name: string, color: Color3, tr: number?, plain: boolean?) -- plain = no line light
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	dress(p, color)
	table.insert(self.parts, p)
	return {
		p = p,
		size = t.Size,
		off = t:GetAttribute("Off") or Vector3.zero,
		tr = tr or 0.05,
		light = not plain and LineLight.new(p, name, (color == ROCK or color == CHAR) and ORANGE or color, "Gs") or nil,
	}
end
-- a square pillar: put with rod(rec, base, height, halfDiagonal)
function Fx:rod(color: Color3, tr: number?)
	local p = Instance.new("Part")
	dress(p, color)
	table.insert(self.parts, p)
	return { p = p, tr = tr or 0.2 }
end
function Fx:destroy()
	for _, p in ipairs(self.parts) do
		if p:GetAttribute("Fire") then -- let the flames that are already out burn away
			for _, d in ipairs(p:GetDescendants()) do
				if d:IsA("ParticleEmitter") then
					d.Enabled = false
				end
			end
			Debris:AddItem(p, 1)
		else
			p:Destroy()
		end
	end
end

-- ===================================================================== FIRE AURA (user 2026-12-08: flat flame plates looked like
-- pasted paper): every flame is soft particle fire that really rises, never a cut-out shape
-- hand-drawn looping flames, 4x4 frames (user picked style A "anime tongues"): Assets/Blender/scripts/gs_fire_flipbook.py
local FIRE_TEX = "rbxassetid://74412269576828"
local function sizeSeq(k: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7 * k), NumberSequenceKeypoint.new(0.35, 1.1 * k), NumberSequenceKeypoint.new(1, 0.45 * k) })
end
local function firePart(fx): BasePart
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = V(0.2, 0.2, 0.2)
	p:SetAttribute("Fire", true)
	p.Parent = folder
	table.insert(fx.parts, p)
	return p
end
local function emitter(parent: Instance, color: Color3?, rate: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = FIRE_TEX
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
	e.FlipbookFramerate = NumberRange.new(18, 24)
	e.FlipbookStartRandom = true
	e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp -- flames stay upright
	-- the colours are in the drawing: only the "deep" flames are tinted redder
	e.Color = ColorSequence.new(color == RED and Color3.fromRGB(255, 165, 140) or Color3.new(1, 1, 1))
	e.LightEmission = 0.2 -- low, or the cel bands wash out into a smooth glow
	e.LightInfluence = 0
	e.Brightness = 1.8
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.12, 0.2), NumberSequenceKeypoint.new(0.7, 0.35),
		NumberSequenceKeypoint.new(1, 1) })
	e.Size = sizeSeq(1)
	e.SpreadAngle = Vector2.new(6, 6)
	e.Lifetime = NumberRange.new(0.3, 0.52)
	e.Acceleration = V(0, 5, 0)
	e.Rate = rate
	e.ZOffset = 0.2
	e.TimeScale = 1 / (workspace:GetAttribute("GsFXSlow") or 1)
	e.Enabled = false
	e.Parent = parent
	return e
end
-- a column of flame: put() it like the old flame shape (unit = 2 wide, 4 tall, base at the CFrame)
local function putFire(rec, cf: CFrame, sx: number, sy: number, sz: number)
	local w = math.floor((sx + sz) * 5 + 0.5) / 10 -- steps of 0.1: sequences are only rebuilt when the size really changes
	local h = math.floor(sy * 10 + 0.5) / 10
	if w < 0.1 or h < 0.1 then
		rec.em.Enabled = false
		return
	end
	rec.p.Size = V(1.1 * sx, 0.9 * sy, 0.7 * sz)
	rec.p.CFrame = cf * CFrame.new(0, 0.75 * sy, 0)
	if rec.w ~= w or rec.h ~= h then
		rec.w, rec.h = w, h
		rec.em.Size = sizeSeq(1.7 * w)
		rec.em.Speed = NumberRange.new(1.6 * h, 3.2 * h)
		rec.em.Acceleration = V(0, 2 + 3 * h, 0)
	end
	rec.em.Enabled = true
end
-- fire strung along a curve (a cut or a spiral): the points ride the shape, the flames they leave behind make the sweep
local function newTrailFire(fx, points: { Vector3 }, color: Color3?, size: number, rate: number)
	local p = firePart(fx)
	local atts, ems = {}, {}
	for i = 1, #points do
		local a = Instance.new("Attachment")
		a.Parent = p
		atts[i] = a
		local e = emitter(a, color, rate)
		e.Lifetime = NumberRange.new(0.2, 0.34)
		e.Speed = NumberRange.new(0.2, 0.9)
		e.Acceleration = V(0, 4, 0)
		e.SpreadAngle = Vector2.new(180, 180)
		ems[i] = e
	end
	return { trail = true, p = p, atts = atts, ems = ems, points = points, size = size }
end
local function putTrail(rec, cf: CFrame, sx: number, sy: number, sz: number)
	local k = math.floor(math.min(2.2, rec.size * (0.55 + 0.28 * sx)) * 10 + 0.5) / 10
	rec.p.CFrame = cf
	local s = V(sx, sy, sz)
	for i, a in ipairs(rec.atts) do
		a.Position = rec.points[i] * s
	end
	if rec.k ~= k then
		rec.k = k
		for _, e in ipairs(rec.ems) do
			e.Size = sizeSeq(k)
		end
	end
	for _, e in ipairs(rec.ems) do
		e.Enabled = true
	end
end
function Fx:run(dur: number, speed: number, step: (number) -> (boolean?))
	local t0 = os.clock()
	speed /= workspace:GetAttribute("GsFXSlow") or 1 -- DEV: slow motion for screenshots
	local conn
	local function finish()
		conn:Disconnect()
		self:destroy()
	end
	conn = RunService.RenderStepped:Connect(function()
		local t = (os.clock() - t0) * speed
		if t >= dur then
			finish()
			return
		end
		local ok, stop = pcall(step, t)
		if not ok then
			warn("[GsRework] " .. tostring(stop))
			finish()
		elseif stop then
			finish()
		end
	end)
end

local function hide(rec)
	if rec.trail then
		for _, e in ipairs(rec.ems) do
			e.Enabled = false
		end
		return
	elseif rec.em then
		rec.em.Enabled = false
		return
	end
	rec.p.Transparency = 1
	if rec.light then
		rec.light:hide()
	end
end
local function put(rec, cf: CFrame, sx: number, sy: number?, sz: number?)
	local y, z = sy or sx, sz or sx
	if math.min(sx, y, z) < 0.02 then
		hide(rec)
		return
	end
	if rec.trail then
		putTrail(rec, cf, sx, y, z)
		return
	elseif rec.em then
		putFire(rec, cf, sx, y, z)
		return
	end
	local s = V(sx, y, z)
	rec.p.Size = rec.size * s
	rec.p.CFrame = cf * CFrame.new(rec.off * s)
	rec.p.Transparency = rec.tr
	if rec.light then
		rec.light:set(s, rec.off)
	end
end
local function group(list, cf: CFrame, s: number, sy: number?, sz: number?)
	for _, o in ipairs(list) do
		put(o, cf, s, sy, sz)
	end
end
local function ring(rec, cf: CFrame, r: number)
	put(rec, cf, r, math.min(r, 1.5), r)
end
local function rod(rec, base: CFrame, height: number, radius: number)
	if height < 0.05 or radius < 0.02 then
		hide(rec)
		return
	end
	rec.p.Size = V(radius * 1.414, height, radius * 1.414)
	rec.p.CFrame = base * CFrame.new(0, height / 2, 0)
	rec.p.Transparency = rec.tr
end
local function dia(rec, cf: CFrame, rx: number, ry: number, rz: number, s: number)
	put(rec, cf, rx * 2 * s, ry * 2 * s, rz * 2 * s)
end

-- ===================================================================== shared pieces
local function newColumn(fx) -- a basalt column with lava seams
	return { fx:mesh("Rock", ROCK, 0), fx:mesh("SeamF", ORANGE, 0.05), fx:mesh("SeamB", ORANGE, 0.05, true) }
end
-- rising out of the floor (q 0..1) and sinking back (down 0..1); base = ground point, rot = facing
local function column(parts, base: Vector3, rot: CFrame, q: number, down: number, height: number, width: number, lean: number)
	local on = q > 0.02 and down < 0.98
	local cf = at(base - V(0, 4.6 * height * (1 - q) + 4.6 * height * down, 0)) * rot * tilt(lean)
	group(parts, cf, on and width or 0, on and height or 0, on and width or 0)
end
local ARC = {} -- points along a cut (the slash meshes' radius-1 arc)
for i = 0, 8 do
	local a = pi / 2 - 1.25 + 2.5 * i / 8
	ARC[i + 1] = V(cos(a), sin(a), 0)
end
local function helixPoints(r0: number, r1: number, height: number, turns: number, n: number): { Vector3 }
	local out = {}
	for i = 0, n do
		local u = i / n
		local a, r = u * turns * TAU, r0 + (r1 - r0) * u
		out[i + 1] = V(cos(a) * r, u * height, sin(a) * r)
	end
	return out
end
-- a cut of fire: a thin hot edge, its light line, and flame trailing off the arc (no solid plates)
local function newSlash(fx, k: number?)
	return { fx:mesh("JagEdge", HOT, 0.25 + (k or 0)), newTrailFire(fx, ARC, nil, 0.85, 15) }
end
-- a spiral of fire: only a light line to show the shape, the flames are the body
local function newFireCoil(fx, name: string, points: { Vector3 }, color: Color3)
	return { newTrailFire(fx, points, color, 0.85, 9) } -- (name: the old ribbon shape, no longer drawn - it read as wind)
end
local function flame(fx, _i: number, color: Color3?, _tr: number?)
	local p = firePart(fx)
	return { p = p, em = emitter(p, color, 12) }
end
local function flick(t: number, i: number): number
	return 1 + 0.16 * sin(t * 22 + i * 2.1)
end

-- star flash + ring across the blow
local function newHit(fx, size: number)
	local a, b, r = fx:mesh("Burst", HOT, 0.1, true), fx:mesh("Burst16", ORANGE, 0.2, true), fx:mesh("RingGap", ORANGE, 0.15)
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		local on = t >= t0 and t < t0 + 0.35
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) or 0
		put(a, along(p, d, t), 2.2 * size * s)
		put(b, along(p - d * 0.3, d, -t), 2.9 * size * s)
		ring(r, along(p, d), on and (0.5 + 2.5 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * size or 0)
	end
end
local function newSparks(fx, n: number, size: number?)
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Dia", ({ ORANGE, HOT, RED })[i % 3 + 1], 0), random() * TAU, random() * 6 + 2, random() * 6 + 2 }
	end
	local sz = size or 1
	return function(t: number, t0: number, p: Vector3, k: number?)
		local kk = k or 1
		for _, sp in ipairs(list) do
			local u = (t - t0) / 0.65
			local s = (u >= 0 and u <= 1) and 1 - ramp(u, 0.6, 1) or 0
			local d = V(cos(sp[2]), 0, sin(sp[2]))
			local pos = p + d * (sp[3] * 0.6 * kk * sm(u)) + V(0, (sp[4] * 0.8 * u - 5 * u * u) * kk, 0)
			dia(sp[1], along(pos, d + V(0, 0.8, 0)), 0.12 * sz, 0.45 * sz, 0.08 * sz, s)
		end
	end
end
local function newRubble(fx, n: number)
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Chunk", ROCK, 0), i / n * TAU + random() * 0.4 - 0.2, random() * 0.6 + 0.5 }
	end
	return function(t: number, t0: number, p: Vector3, dist: number, k: number)
		for _, r in ipairs(list) do
			local u = (t - t0) / 0.75
			local q = (u >= 0 and u <= 1) and 1 - ramp(u, 0.65, 1) or 0
			local out = V(cos(r[2]), 0, sin(r[2]))
			put(r[1], at(p + out * (1 + dist * sm(u)) + V(0, 5 * u - 5.2 * u * u, 0)) * yaw(r[2] + u * 6), q * r[3] * k)
		end
	end
end
local function newLicks(fx, n: number) -- small flames rising from a patch of ground
	local list = {}
	for i = 1, n do
		list[i] = { flame(fx, i, nil, 0.2), random() * 2 - 1, random() * 2 - 1, random() }
	end
	return function(t: number, t0: number, t1: number, centre: Vector3, rot: CFrame, rx: number, rz: number, size: number)
		for i, l in ipairs(list) do
			local u = ((t - t0) * 1.7 + l[4]) % 1
			local s = sin(pi * u) * window(t, t0, t1, 0.15, 0.3) * size
			put(l[1], at(centre + rot:VectorToWorldSpace(V(l[2] * rx, 0.7 * u, l[3] * rz))) * yaw(l[4] * 6 + t * 2), s, s * flick(t, i), s)
		end
	end
end

-- ===================================================================== what a cast knows
local STATE: { [Player]: any } = {}

local function newCtx(caster: Player, char: Model, range: number, spd: number)
	local r = rootOf(char) :: BasePart
	local c = { caster = caster, char = char, spd = spd, own = caster == player }
	c.target = findTarget(caster, char, range)
	local tr = rootOf(c.target)
	c.dir = tr and flat(tr.Position - r.Position) or flat(r.CFrame.LookVector)
	c.start = r.Position
	c.rot = CFrame.lookAt(Vector3.zero, c.dir)
	c.from = feet(char)
	function c.look() -- follow the target while it lives (keeps the last spot after it dies)
		local live = rootOf(c.target)
		if live then
			c.hitP = live.Position
			c.had = true
		elseif not c.hitP then
			c.hitP = c.start + c.dir * 6
		end
		if not c.floor then
			c.floor = ground(c.hitP)
		end
		c.T = V(c.hitP.X, c.floor + 0.12, c.hitP.Z)
		return c.had == true
	end
	c.look()
	-- preview coords: x right, y up from the ground, z toward the caster
	function c.tp(x: number, y: number, z: number): Vector3 -- relative to the target
		return c.T + c.rot:VectorToWorldSpace(V(x, y, z))
	end
	function c.cp(base: Vector3, x: number, y: number, z: number): Vector3 -- relative to a point
		return base + c.rot:VectorToWorldSpace(V(x, y, z))
	end
	function c.shake(t: number, when: number, power: number, dur: number)
		if c.own and t >= when and not c["s" .. when] then
			c["s" .. when] = true
			shake(power, dur)
		end
	end
	STATE[caster] = c
	return c
end

-- two ragged cuts crossing on the target
local function crossCut(cut, c, centre: Vector3, t: number, s: number, rl: number, dirSign: number, size: number)
	local k = ramp(t, s - 0.08, s + 0.06)
	local av = window(t, s - 0.08, s + 0.22, 0.02, 0.14)
	group(cut, at(centre) * c.rot * roll(rl) * FLOORM * roll((0.7 - 1.4 * k) * dirSign), av * size, av * size, av)
end

-- ===================================================================== the skills
local CAST = {}

-- 1 Cinder Cleave: lava drags behind your dash, two crossed fire cuts, three basalt blades stab up under the target
CAST.CinderCleave = function(c)
	local S = Config.Skills.CinderCleave.HitTimes
	local fx = newFx()
	local drag = { fx:mesh("Fissure", ORANGE, 0.2), fx:mesh("FissureHot", HOT, 0.1, true) }
	local cut1, cut2 = newSlash(fx), newSlash(fx)
	local cols = { newColumn(fx), newColumn(fx), newColumn(fx) }
	local hits = { newHit(fx, 1.2), newHit(fx, 1.3), newHit(fx, 1.8) }
	local sps = { newSparks(fx, 10), newSparks(fx, 10), newSparks(fx, 24) }
	local rb = newRubble(fx, 7)
	local star = fx:mesh("Cracks", ORANGE, 0.25)
	local licks = newLicks(fx, 10)
	local reach = 0
	fx:run(2.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local p = feet(c.char)
		if t < S[3] then
			reach = math.max(reach, (p - c.from):Dot(c.dir))
		end
		local T = has and c.T or c.cp(V(c.from.X, c.from.Y, c.from.Z), 0, 0, -(reach + 4))
		local v = 1 - ramp(t, 1.6, 2.1)
		local start = at(c.from + V(0, 0.05, 0)) * c.rot * FLOORM
		group(drag, start, reach > 0.4 and 0.8 * v or 0, math.max(0.01, reach * v), reach > 0.4 and v or 0)
		licks(t, 0.2, 2.1, c.cp(c.from, 0, 0, -reach / 2), c.rot, 0.7, math.max(0.5, reach / 2), 0.32)
		local hp = T + V(0, 2.8, 0)
		crossCut(cut1, c, c.cp(T, 0, 2.8, 2), t, S[1], 0.6, 1, 3.4)
		crossCut(cut2, c, c.cp(T, 0, 2.8, 2), t, S[2], -0.7, -1, 3.4)
		for i, s in ipairs(S) do
			if has then
				hits[i](t, s, hp - c.dir * 0.8, c.dir)
				c.shake(t, s, i == 3 and 0.6 or 0.3, 0.12)
			end
			sps[i](t, s, hp)
		end
		for i, parts in ipairs(cols) do
			local a = (i - 2) * 1.15
			local q = ramp(t, S[3] - 0.04 + 0.03 * (i - 1), S[3] + 0.1 + 0.03 * (i - 1))
			column(parts, c.cp(T, sin(a) * 1.7, 0, -cos(a) * 1), c.rot * yaw(a + pi), q, ramp(t, 1.65, 2.1), i == 2 and 1.45 or 1.05, 1, -0.28)
		end
		put(star, at(T + V(0, 0.05, 0)) * c.rot * FLOORM, ramp(t, S[3], S[3] + 0.1) * (1 - ramp(t, 1.7, 2.15)) * 0.7)
		rb(t, S[3], T, 3.5, 0.8)
		return nil
	end)
end

-- 2 Molten Twist: a fire cut, one coil of fire per wrist twist climbing the target, then it all bursts; flames cling while it burns
CAST.SearingUppercut = function(c)
	local sk = Config.Skills.SearingUppercut
	local S = sk.HitDelay
	local burnT = sk.DotTime or 6
	local END = 1.35
	local fx = newFx()
	local cut = newSlash(fx)
	local coils = {}
	for i, color in ipairs({ RED, ORANGE, HOT, ORANGE }) do
		coils[i] = newFireCoil(fx, "Coil", helixPoints(2.1, 1.5, 1.9, 1.15, 10), color)
	end
	local petals = {}
	for i = 1, 8 do
		petals[i] = { flame(fx, i, i % 2 == 0 and ORANGE or RED), i / 8 * TAU }
	end
	local hit, boom = newHit(fx, 1.2), newHit(fx, 1.8)
	local sp1, sp2 = newSparks(fx, 14), newSparks(fx, 24)
	local licks = newLicks(fx, 12)
	local last = S + burnT
	fx:run(last + 0.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local T = has and c.T or c.cp(c.from, 0, 0, -4)
		local k = ramp(t, S - 0.1, S + 0.05)
		local av = window(t, S - 0.1, S + 0.26, 0.02, 0.14)
		group(cut, at(c.cp(T, 0, 3, 2.6)) * c.rot * yaw(-0.6) * yaw(pi / 2) * roll(math.rad(-20 + 150 * k)), av * 3.6)
		if has then
			hit(t, S, T + V(0, 3, 0) - c.dir * 0.7, c.dir)
		end
		sp1(t, S, T + V(0, 3, 0))
		for i, o in ipairs(coils) do
			local born = 0.46 + (i - 1) * 0.2
			local q = ramp(t, born, born + 0.14) * (1 - ramp(t, END, END + 0.18))
			local open = 1 + 1.4 * ramp(t, END, END + 0.18)
			group(o, at(T + V(0, 0.2 + 1.15 * (i - 1), 0)) * yaw(t * (i % 2 == 0 and 9 or -9)), q * open, q, q * open)
		end
		for _, pt in ipairs(petals) do
			local q = window(t, END, END + 0.5, 0.05, 0.28) * (0.6 + 0.5 * ramp(t, END, END + 0.25))
			local out = V(sin(pt[2]), 0, cos(pt[2]))
			put(pt[1], along(T + V(0, 3, 0) + out * (0.6 + 2.2 * ramp(t, END, END + 0.4)), out + V(0, 0.7, 0)), q)
		end
		boom(t, END, T + V(0, 3, 0), UP)
		sp2(t, END, T + V(0, 3, 0), 1.2)
		if has and rootOf(c.target) then
			licks(t, END, last, T, c.rot, 1.3, 1.3, 0.5)
		end
		c.shake(t, END, 0.5, 0.12)
		return (not has and t > 2.2) or nil
	end)
end

-- 3 Magma Crusher: a crack runs to the target, stones follow it, basalt jaws snap shut and stay as a cage while it is stunned
CAST.MagmaCrusher = function(c)
	local sk = Config.Skills.MagmaCrusher
	local S = sk.HitDelay
	local stun = sk.StunDuration or 4
	local fx = newFx()
	local crack = { fx:mesh("Fissure", ORANGE, 0.15), fx:mesh("FissureHot", HOT, 0.05, true) }
	local stones = {}
	for i = 1, 4 do
		stones[i] = { newColumn(fx), i % 2 == 0 and 0.8 or -0.8, 1.2 + (i - 1) * 0.9 }
	end
	local jaw = {}
	for i = 1, 6 do
		jaw[i] = newColumn(fx)
	end
	local pool = { fx:mesh("RingGap", RED, 0.15), fx:mesh("RingThin", HOT, 0.2) }
	local core = { flame(fx, 1, HOT), flame(fx, 2, ORANGE) }
	local hit = newHit(fx, 1.7)
	local sp = newSparks(fx, 24)
	local rb = newRubble(fx, 7)
	local last = S + stun
	fx:run(last + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local T = has and c.T or c.cp(c.from, 0, 0, -6)
		local len = flat(T - c.from):Dot(c.dir) > 0 and V(T.X - c.from.X, 0, T.Z - c.from.Z).Magnitude or 6
		local v = 1 - ramp(t, 1.6, 2)
		local run = ramp(t, S - 0.16, S)
		group(crack, at(c.from + V(0, 0.05, 0) + c.dir * 0.8) * c.rot * FLOORM, run > 0.02 and v or 0, math.max(0.01, (len - 0.8) * run * v), run > 0.02 and v or 0)
		for _, s in ipairs(stones) do
			local z = s[3] * len / 6.4
			local q = ramp(t, S - 0.14 + s[3] * 0.02, S - 0.02 + s[3] * 0.02)
			column(s[1], c.cp(c.from, s[2], 0, -z), c.rot * yaw(s[2] > 0 and pi / 2 or -pi / 2), q, ramp(t, 1.5, 1.9), 0.34, 0.6, 0.45)
		end
		local stay = has and last or 1.9
		for i, parts in ipairs(jaw) do
			local a = (i - 1) / 6 * TAU + 0.3
			local snap = ramp(t, S + 0.04, S + 0.12)
			local low = ramp(t, 1.2, 1.5)
			column(parts, c.cp(T, sin(a) * 2.4, 0, cos(a) * 2.4), c.rot * yaw(a), ramp(t, S - 0.08, S + 0.04), ramp(t, stay - 0.35, stay), 1.35 - 0.7 * low, 1,
				0.45 - 0.78 * snap + 0.2 * low)
		end
		for i, o in ipairs(pool) do
			ring(o, at(T + V(0, 0.05 * i, 0)), (2.4 + 0.5 * (i - 1)) * window(t, S, stay + 0.2, 0.08, 0.3))
		end
		for i, o in ipairs(core) do
			local q = window(t, S + 0.1, 1.15, 0.05, 0.35)
			put(o, at(T) * yaw(t * 5 + i * 2), q * 0.9, q * 1.7 * flick(t, i), q * 0.9)
		end
		if has then
			hit(t, S + 0.1, T + V(0, 3.4, 0), UP)
		end
		sp(t, S + 0.1, T + V(0, 4.5, 0))
		rb(t, S, T, 3.5, 0.8)
		c.shake(t, S + 0.1, 0.9, 0.16)
		return (not has and t > 2.2) or nil
	end)
end

-- 4 Volcanic Plunge: three presses on the planted blade, three rings of basalt, each taller, lava spouts on the last
CAST.PowerSlash = function(c)
	local sk = Config.Skills.PowerSlash
	local S = sk.HitTimes
	local k = (sk.Radius or 11) / 11
	local fx = newFx()
	local rings = {}
	for ri, spec in ipairs({ { 6, 3.3, 0.55, 0.75 }, { 9, 6.8, 0.95, 0.9 }, { 12, 10.4, 1.45, 1 } }) do
		for i = 1, spec[1] do
			local radius = spec[2] * k
			table.insert(rings, { newColumn(fx), (i - 1) / spec[1] * TAU + radius, radius, spec[3], spec[4], ri, i })
		end
	end
	local geys = {}
	for i = 1, 5 do
		geys[i] = { fx:rod(RED, 0.6), fx:rod(ORANGE, 0.45), (i - 1) / 5 * TAU + 0.5 }
	end
	local blade = fx:mesh("Cracks", HOT, 0.2, true)
	local cracks = { fx:mesh("Cracks", ORANGE, 0.3), fx:mesh("Cracks", ORANGE, 0.35), fx:mesh("Cracks", RED, 0.3, true) }
	local waves = { fx:mesh("RingThin", ORANGE, 0.15), fx:mesh("RingThin", RED, 0.2), fx:mesh("RingGap", ORANGE, 0.25) }
	local hits = { newHit(fx, 1), newHit(fx, 1.3), newHit(fx, 1.9) }
	local sps = { newSparks(fx, 10), newSparks(fx, 14), newSparks(fx, 26) }
	local rb = newRubble(fx, 10)
	local base: Vector3? = nil
	fx:run(3.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		if not base then
			if t < 0.42 then
				return nil
			end
			local p = feet(c.char)
			base = V(p.X, ground(p) + 0.1, p.Z)
		end
		local o = base :: Vector3
		put(blade, at(c.cp(o, 0, 0.12, -3.2)) * c.rot * FLOORM, ramp(t, 0.46, 0.56) * (1 - ramp(t, 2.6, 3.1)) * 0.55)
		for _, col in ipairs(rings) do
			local s = S[col[6]]
			local q = ramp(t, s + 0.006 * col[7], s + 0.12 + 0.006 * col[7])
			local a = col[2]
			column(col[1], c.cp(o, sin(a) * col[3], 0, cos(a) * col[3]), c.rot * yaw(a), q, ramp(t, 2.5, 2.95), col[4], col[5], 0.18)
		end
		for i, star in ipairs(cracks) do
			local r = ({ 0.6, 1.25, 2.1 })[i] * k
			put(star, at(o + V(0, 0.03 * i, 0)) * c.rot * yaw((i - 1) * 0.35) * FLOORM, r * ramp(t, S[i], S[i] + 0.08) * (1 - ramp(t, 2.6, 3.1)))
		end
		for i, w in ipairs(waves) do
			local r = ({ 3.7, 7.3, 11 })[i] * k * ramp(t, S[i], S[i] + 0.25) * window(t, S[i], S[i] + 0.4, 0.02, 0.18)
			ring(w, at(o + V(0, 0.2, 0)), r)
		end
		for _, g in ipairs(geys) do
			local q = window(t, S[3] + 0.05, S[3] + 0.75, 0.08, 0.3)
			local pos = c.cp(o, sin(g[3]) * 8 * k, 0, cos(g[3]) * 8 * k)
			rod(g[1], at(pos) * yaw(t * 4), 8 * q, 0.45 * q)
			rod(g[2], at(pos) * yaw(-t * 4), 10 * q, 0.18 * q)
		end
		for i, s in ipairs(S) do
			hits[i](t, s, c.cp(o, 0, 1, -3.2), UP)
			sps[i](t, s, c.cp(o, 0, 0.8, -3.2), 0.7 + 0.35 * (i - 1))
			c.shake(t, s, ({ 0.35, 0.55, 0.9 })[i], 0.15)
		end
		rb(t, S[3], o, 6 * k, 0.9)
		return nil
	end)
end

-- 5 Flame Wave: a scythe of fire, a jagged wave that widens as it flows, a row of basalt spikes closes it
CAST.FlameWave = function(c)
	local sk = Config.Skills.FlameWave
	local S = sk.HitDelay
	local L, W = (sk.LineLength or 16) / 16, (sk.LineWidth or 16) / 16
	local burnT = math.min(sk.DotTime or 6, 2.2)
	local fx = newFx()
	local sweep = newSlash(fx)
	local front = { newSlash(fx, 0.05), newSlash(fx, 0.15) }
	local tongues = {}
	for i = 1, 15 do
		tongues[i] = { flame(fx, i), -7 + (i - 1), random() * 0.8 - 0.4 }
	end
	local spikes = {}
	for i = 1, 9 do
		spikes[i] = newColumn(fx)
	end
	local edges = { { fx:mesh("Fissure", ORANGE, 0.2), fx:mesh("FissureHot", HOT, 0.15, true) }, { fx:mesh("Fissure", ORANGE, 0.2), fx:mesh("FissureHot", HOT, 0.15, true) } }
	local licks = newLicks(fx, 24)
	local sp = newSparks(fx, 24)
	local base: Vector3? = nil
	fx:run(S + burnT + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		if not base then
			if t < S - 0.14 then
				return nil
			end
			local p = feet(c.char)
			base = V(p.X, ground(p) + 0.12, p.Z)
		end
		local o = base :: Vector3
		local last = S + burnT
		local k = ramp(t, S - 0.12, S + 0.06)
		local av = window(t, S - 0.12, S + 0.2, 0.02, 0.12)
		group(sweep, at(c.cp(o, 0, 2.2, -1)) * c.rot * FLOORM * roll(1 - 2 * k), av * 5.2, av * 5.2, av)
		local go = ramp(t, S, S + 0.45)
		local z = (-3 - 13 * go) * L
		local v = window(t, S, S + 0.75, 0.04, 0.25)
		local wide = (0.35 + 0.65 * go) * W
		for i, parts in ipairs(front) do
			local j = i - 1
			group(parts, at(c.cp(o, 0, 0.9 + 0.9 * j, z + 1.6 * j)) * c.rot * tilt(-pi / 2 + 0.35), v * (8 - 1.5 * j) * wide, v * (4.2 - j), v)
		end
		for i, tg in ipairs(tongues) do
			put(tg[1], at(c.cp(o, tg[2] * wide, 0, z + 1.2 + tg[3] + math.abs(tg[2]) * 0.3)) * c.rot * tilt(0.45), v, v * (1 - math.abs(tg[2]) * 0.06) * flick(t, i), v)
		end
		for i, parts in ipairs(spikes) do
			local x = -7.2 + 1.8 * (i - 1)
			local q = ramp(t, S + 0.42 + math.abs(x) * 0.012, S + 0.52 + math.abs(x) * 0.012)
			column(parts, c.cp(o, x * W, 0, (-16 + math.abs(x) * 0.28) * L), c.rot * yaw(pi), q, ramp(t, 1.5, 1.95), 0.75 + 0.35 * ((i - 1) % 2), 0.9, -0.3)
		end
		for i, parts in ipairs(edges) do
			local x = i == 1 and -1 or 1
			local q = 1 - ramp(t, last - 0.4, last)
			group(parts, at(c.cp(o, x * 0.8, 0.05, -1.5)) * c.rot * yaw(-x * 0.45) * FLOORM, go > 0.05 and 0.55 * q or 0, math.max(0.01, 15 * L * go * q), go > 0.05 and q or 0)
		end
		licks(t, S + 0.2, last, c.cp(o, 0, 0, -9 * L), c.rot, 5.5 * W, 6.5 * L, 0.42)
		sp(t, S + 0.45, c.cp(o, 0, 1.5, -15 * L))
		c.shake(t, S, 0.5, 0.13)
		return nil
	end)
end

-- 6 Leap Slam: a fire spiral follows the leap, the floor breaks into a crater, two crowns of slabs and a wall of fire
local LIFT = { { 0, 0 }, { 0.3, 0 }, { 0.46, 2.3 }, { 0.62, 3.6 }, { 0.72, 3.4 }, { 0.8, 0 }, { 3, 0 } }
CAST.LeapSlam = function(c)
	local sk = Config.Skills.LeapSlam
	local S = sk.HitDelay
	local k = (sk.Radius or 11) / 11
	local fx = newFx()
	local twist = {}
	for i, color in ipairs({ RED, ORANGE, HOT }) do
		twist[i] = newFireCoil(fx, "Spiral", helixPoints(1.3, 3, 7.5, 1.7, 14), color)
	end
	local slabs = {}
	for ri, spec in ipairs({ { 8, 4.2, 0, 0.3, 1.3, 0.85 }, { 14, 8.8, 0.09, 0.5, 2, 1.05 } }) do
		for i = 1, spec[1] do
			table.insert(slabs, { newColumn(fx), (i - 1) / spec[1] * TAU + spec[2], spec, i })
		end
	end
	local wall = {}
	for i = 1, 10 do
		wall[i] = { flame(fx, i, i % 3 == 2 and ORANGE or RED), (i - 1) / 10 * TAU }
	end
	local claws = {}
	for i = 1, 6 do
		claws[i] = { newTrailFire(fx, ARC, i % 2 == 0 and ORANGE or RED, 0.6, 9), (i - 1) / 6 * TAU }
	end
	local crater = { fx:mesh("Cracks", ORANGE, 0.25), fx:mesh("Cracks", HOT, 0.25, true) }
	local waves = { fx:mesh("RingGap", RED, 0.2), fx:mesh("RingThin", HOT, 0.25) }
	local boom = newHit(fx, 2)
	local sp = newSparks(fx, 30, 1.2)
	local rb = newRubble(fx, 12)
	local spot: Vector3? = nil
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local q = window(t, 0.25, S + 0.3, 0.2, 0.2)
		local squash, widen = 1 - 0.55 * ramp(t, S, S + 0.25), 1 + 0.7 * ramp(t, S, S + 0.25)
		for i, o in ipairs(twist) do
			group(o, at(p + V(0, curveAt(LIFT, t) + 0.1, 0)) * yaw(t * 9 + i * TAU / 3), q * widen, q * squash, q * widen)
		end
		if not spot then
			if t < S - 0.05 then
				return nil
			end
			spot = V(p.X, ground(p) + 0.12, p.Z)
		end
		local o = spot :: Vector3
		local down = ramp(t, 2.3, 2.75)
		for _, sl in ipairs(slabs) do
			local a, spec = sl[2], sl[3]
			local qq = ramp(t, S + spec[3] + 0.006 * sl[4], S + spec[3] + 0.12 + 0.006 * sl[4])
			column(sl[1], c.cp(o, sin(a) * spec[2] * k, 0, cos(a) * spec[2] * k), c.rot * yaw(a), qq, down, spec[4], spec[5], spec[6])
		end
		for i, st in ipairs(crater) do
			put(st, at(o + V(0, 0.05 * i, 0)) * c.rot * yaw((i - 1) * 0.4) * FLOORM, ({ 2, 1.1 })[i] * k * ramp(t, S, S + 0.1) * (1 - ramp(t, 2.45, 2.9)))
		end
		local out = (2.5 + 8.5 * ramp(t, S + 0.05, S + 0.45)) * k
		local wv = ramp(t, S, S + 0.08) * (1 - ramp(t, 1.55, 2.1))
		for i, w in ipairs(wall) do
			local a = w[2]
			put(w[1], at(c.cp(o, sin(a) * out, 0, cos(a) * out)) * c.rot * yaw(a) * tilt(0.35), wv * 0.62, wv * 0.55 * flick(t, i), wv * 0.62)
		end
		for _, cl in ipairs(claws) do
			local s = window(t, S, S + 0.55, 0.04, 0.3) * (2 + 6.5 * ramp(t, S, S + 0.4)) * k
			put(cl[1], at(o + V(0, 0.4, 0)) * yaw(cl[2] + 3 * ramp(t, S, S + 0.5)) * FLOORM, s, s, s > 0.02 and 1 or 0)
		end
		for i, w in ipairs(waves) do
			local j = i - 1
			ring(w, at(o + V(0, 0.2 + 0.06 * j, 0)), (1.5 + (9.5 - 2.5 * j) * ramp(t, S + 0.04 * j, S + 0.35)) * k * window(t, S, 2, 0.02, 0.4))
		end
		boom(t, S, o + V(0, 1, 0) + c.dir * 1.5, UP)
		sp(t, S, o + V(0, 0.8, 0), 1.2)
		rb(t, S, o, 6 * k, 1)
		c.shake(t, S, 1.1, 0.22)
		return nil
	end)
end

-- ===================================================================== buffs: emblem flat to the screen + pieces on the body only
local function emblem(c, symbol: string, color1: Color3, symbol2: string, color2: Color3, S: number, last: number)
	local fx = newFx()
	local parts = {
		{ fx:mesh("EmDisc", CHAR, 0.2, true), -0.1, 0 },
		{ fx:mesh("EmRing", ORANGE, 0.1), 0, 0.7 },
		{ fx:mesh("EmArcA", HOT, 0.2, true), 0.03, -1.8 },
		{ fx:mesh("EmArcB", RED, 0.1, true), 0.04, -1.8 },
		{ fx:mesh(symbol, color1, 0.05, true), 0.1, 0 },
		{ fx:mesh(symbol2, color2, 0.05, true), 0.18, 0 },
	}
	fx:run(last, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local v = window(t, S, last, 0.12, 0.25) * (1 + 0.45 * exp(-((t - S - 0.12) / 0.08) ^ 2))
		local pivot = CFrame.new(V(r.Position.X, footY(c.char) + 10.6, r.Position.Z)) * camera.CFrame.Rotation
		for _, p in ipairs(parts) do
			local s = v * 0.68
			put(p[1], pivot * CFrame.new(0, 0, p[2]) * roll(p[3] * t), s, s, v > 0.02 and 1 or 0)
		end
		return nil
	end)
end
local function feetRings(fx)
	local rs = { fx:mesh("RingGap", ORANGE, 0.25), fx:mesh("RingThin", HOT, 0.4) }
	return function(t: number, t0: number, t1: number, p: Vector3)
		for i, o in ipairs(rs) do
			local r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * (i - 1)) * window(t, t0, t1, 0.1, 0.3)
			ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i == 1 and 1.5 or -2)), r)
		end
	end
end

CAST.BlazingBlade = function(c)
	local S = Config.Skills.BlazingBlade.HitDelay
	local fx = newFx()
	local snakes = { newFireCoil(fx, "Snake", helixPoints(1.7, 0.9, 5, 1.6, 12), ORANGE), newFireCoil(fx, "Snake", helixPoints(1.7, 0.9, 5, 1.6, 12), RED) }
	local feetFx, sp = feetRings(fx), newSparks(fx, 14, 0.8)
	emblem(c, "SymBlade", HOT, "SymBladeFire", ORANGE, S, 2.85)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local up = ramp(t, 0.05, S)
		local v = window(t, 0.05, S + 0.35, 0.1, 0.25)
		for i, o in ipairs(snakes) do
			group(o, at(p) * yaw(t * 7 + i * pi), v, v * up, v)
		end
		feetFx(t, S - 0.1, 2.85, p)
		sp(t, S, p + V(0, 4.5, 0), 0.7)
		return nil
	end)
end

CAST.BloodfireRage = function(c)
	local S = Config.Skills.BloodfireRage.HitDelay
	local fx = newFx()
	local star = fx:mesh("Cracks", ORANGE, 0.25)
	local plates = {}
	for i = 1, 8 do
		plates[i] = { fx:mesh("Chunk", ROCK, 0), (i - 1) / 8 * TAU }
	end
	local inward = {}
	for i = 1, 10 do
		inward[i] = { flame(fx, i, i % 2 == 0 and RED or ORANGE), (i - 1) / 10 * TAU }
	end
	local feetFx, sp = feetRings(fx), newSparks(fx, 20, 0.9)
	emblem(c, "SymFang", HOT, "SymFangLow", RED, S, 2.85)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		put(star, at(p) * FLOORM, ramp(t, S - 0.2, S - 0.08) * (1 - ramp(t, 1.4, 1.8)) * 0.75)
		for _, pl in ipairs(plates) do
			local q = window(t, S - 0.2, S + 0.55, 0.08, 0.25)
			local a = pl[2]
			put(pl[1], at(p + V(sin(a) * 2.9, 1.6 * ramp(t, S - 0.2, S + 0.3), cos(a) * 2.9)) * yaw(a + t * 2), q * 0.8)
		end
		for _, f in ipairs(inward) do
			local k = ramp(t, S - 0.25, S + 0.02)
			local q = window(t, S - 0.25, S + 0.1, 0.1, 0.08)
			local out = V(sin(f[2]), 0, cos(f[2]))
			put(f[1], along(p + V(0, 2.6, 0) + out * (5 - 4.2 * k), out + V(0, 0.5, 0)), q * 0.55)
		end
		feetFx(t, S - 0.1, 2.85, p)
		sp(t, S, p + V(0, 0.5, 0), 0.7)
		c.shake(t, S, 0.45, 0.2)
		return nil
	end)
end

CAST.EmberHeart = function(c)
	local S = Config.Skills.EmberHeart.HitDelay
	local fx = newFx()
	local orbit = {}
	for i = 1, 9 do
		orbit[i] = fx:mesh("Dia", ({ ORANGE, HOT, RED })[i % 3 + 1], 0.05)
	end
	local beats = { { fx:mesh("RingGap", RED, 0.15), 0 }, { fx:mesh("RingThin", ORANGE, 0.15), 0.38 } }
	local motes = {}
	for i = 1, 18 do
		motes[i] = { fx:mesh("Dia", i % 2 == 0 and ORANGE or HOT, 0.1), random() * TAU, math.sqrt(random()), random() }
	end
	local feetFx = feetRings(fx)
	emblem(c, "SymHeart", RED, "SymHeartCrack", HOT, S, 2.85)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local pulse = 1 + 0.3 * exp(-((t - S - 0.1) / 0.07) ^ 2) + 0.3 * exp(-((t - S - 0.48) / 0.07) ^ 2)
		local v = ramp(t, 0.1, S) * (1 - ramp(t, 2.6, 2.85))
		for i, o in ipairs(orbit) do
			local a = i / 9 * TAU + t * 2.4
			dia(o, at(p + V(cos(a) * 2.3 * pulse, 2.4 + 0.5 * sin(a * 2), sin(a) * 2.3 * pulse)), 0.22, 0.4, 0.22, v * pulse)
		end
		for _, b in ipairs(beats) do
			local s = S + b[2]
			ring(b[1], at(p + V(0, 2.6, 0)), (1.2 + 6 * ramp(t, s, s + 0.4)) * window(t, s, s + 0.5, 0.03, 0.3))
		end
		for _, m in ipairs(motes) do
			local u = ((t - S) * 0.8 + m[4]) % 1
			local s = sin(pi * u) * window(t, S, 2.8, 0.2, 0.3)
			dia(m[1], at(p + V(cos(m[2]) * 2 * m[3], 0.2 + 5 * u, sin(m[2]) * 2 * m[3])), 0.1, 0.3, 0.1, s)
		end
		feetFx(t, S - 0.1, 2.85, p)
		return nil
	end)
end

-- ===================================================================== defence
-- Parry: three smouldering slabs stand in front for the window; the hit that triggers the counter smashes them
CAST.GreatParry = function(c)
	local sk = Config.Skills.GreatParry
	local dur = sk.ParryWindow or 3
	local fx = newFx()
	local guard = { newColumn(fx), newColumn(fx), newColumn(fx) }
	local licks = newLicks(fx, 10)
	local rb = newRubble(fx, 10)
	local block = newHit(fx, 1.5)
	local sp = newSparks(fx, 16)
	local broke: number? = nil
	fx:run(dur + 1.2, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local p = feet(c.char)
		local rot = CFrame.lookAt(Vector3.zero, flat(r.CFrame.LookVector))
		if c.parryHit and not broke then
			broke = t
		end
		for i, parts in ipairs(guard) do
			local a = (i - 2) * 0.75
			local q = ramp(t, 0.1 + 0.03 * (i - 1), 0.27 + 0.03 * (i - 1))
			local down = broke and ramp(t, broke, broke + 0.04) or ramp(t, dur - 0.25, dur)
			column(parts, p + rot:VectorToWorldSpace(V(sin(a) * 2.7, 0, -cos(a) * 2.7)), rot * yaw(a + pi), q, down, i == 2 and 0.9 or 0.7, 1.1, 0.12)
		end
		licks(t, 0.25, broke or dur, p + rot.LookVector * 2.8, rot, 2.4, 0.6, 0.4)
		if broke then
			if not c.smash then
				c.smash = p + rot.LookVector * 2.9
				c.smashD = rot.LookVector
			end
			block(t, broke, c.smash + V(0, 2.6, 0), c.smashD)
			rb(t, broke, c.smash + V(0, 1.2, 0), 3, 0.8)
			sp(t, broke, c.smash + V(0, 2.6, 0))
			return t > broke + 0.85 or nil
		end
		return t > dur + 0.1 or nil
	end)
end

-- Sanguine Bulwark: six basalt columns, the red light between them climbs as the block runs, then they break
CAST.SanguineBulwark = function(c)
	local sk = Config.Skills.SanguineBulwark
	local S = sk.HitDelay
	local BREAK = S + (sk.BlockTime or 2.5) - 0.05
	local fx = newFx()
	local cols, glow = {}, {}
	for i = 1, 6 do
		cols[i] = newColumn(fx)
		glow[i] = { fx:rod(RED, 0.2), fx:rod(HOT, 0.15), i / 6 * TAU + pi / 6 }
	end
	local foot = { fx:mesh("RingGap", RED, 0.15), fx:mesh("RingThin", ORANGE, 0.2) }
	local belts = { fx:mesh("RingThin", RED, 0.35), fx:mesh("RingThin", ORANGE, 0.35) }
	local rb = newRubble(fx, 10)
	local boom = newHit(fx, 1.5)
	fx:run(BREAK + 0.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local up = ramp(t, S - 0.2, S)
		local broke = ramp(t, BREAK, BREAK + 0.05)
		local charge = ramp(t, S + 0.2, BREAK - 0.2)
		for i, parts in ipairs(cols) do
			local a = i / 6 * TAU
			column(parts, p + V(sin(a) * 3.3, 0, cos(a) * 3.3), yaw(a), ramp(t, S - 0.2 + 0.015 * i, S + 0.015 * i), broke, 1, 0.95, -0.2)
		end
		for _, g in ipairs(glow) do
			local v = up * (1 - broke)
			local h = (1 + 3 * charge) * v
			local pos = p + V(sin(g[3]) * 3, 0, cos(g[3]) * 3)
			rod(g[1], at(pos), h, 0.12 * v)
			rod(g[2], at(pos), h * 0.8, 0.06 * v)
		end
		for i, o in ipairs(foot) do
			ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i == 2 and 0.8 or -0.8)), (4.2 - 0.9 * (i - 1)) * up * (1 - ramp(t, BREAK, BREAK + 0.3)))
		end
		for i, o in ipairs(belts) do
			ring(o, at(p + V(0, 1 + 1.8 * (i - 1) * charge, 0)) * yaw(t * (i == 2 and 1.2 or -1.2)), 3.1 * up * (1 - broke))
		end
		rb(t, BREAK, p + V(0, 1.5, 0), 4, 0.9)
		boom(t, BREAK, p + V(0, 3, 0), UP)
		c.shake(t, S, 0.4, 0.14)
		return nil
	end)
end

-- the stored fire pours back into the body = the heal
local function healBack(char: Model)
	local fx = newFx()
	local back = {}
	for i = 1, 10 do
		back[i] = { flame(fx, i, i % 2 == 0 and RED or ORANGE), i / 10 * TAU }
	end
	local rr = fx:mesh("RingGap", ORANGE, 0.2)
	fx:run(0.65, 1, function(t)
		if not rootOf(char) then
			return true
		end
		local p = feet(char)
		for _, b in ipairs(back) do
			local k = ramp(t, 0.05, 0.5)
			local q = window(t, 0.02, 0.58, 0.06, 0.15)
			local out = V(sin(b[2]), 0, cos(b[2]))
			put(b[1], along(p + V(0, 2.8, 0) + out * (4.6 - 3.9 * k), out + V(0, 0.4, 0)), q * 0.6)
		end
		ring(rr, at(p + V(0, 0.1, 0)), 4 * (1 - ramp(t, 0.1, 0.6)))
		return nil
	end)
end

-- Parry counter: the owner's client dashes the caster to the attacker (stops 2.2 short); every client plays the counter move
-- (user 2026-12-08 "stands still for a second after the counter") let go of the parry root right after the second cut
local function releaseParry(char: Model)
	local times = Config.Skills.GreatParry.CounterTimes
	task.delay(times[#times] + 0.15, function()
		local hum = char.Parent and char:FindFirstChildOfClass("Humanoid")
		if not hum then
			return
		end
		player:SetAttribute("ParryReleasedAt", os.clock())
		player:SetAttribute("Guarding", nil)
		player:SetAttribute("CastLocked", nil)
		hum.AutoRotate = true
		hum.WalkSpeed = Config.Player.WalkSpeed
		-- the counter move still has its follow-through: walking away or attacking cuts it short
		local conn
		conn = RunService.Heartbeat:Connect(function()
			if hum.MoveDirection.Magnitude > 0.1 then
				conn:Disconnect()
				WeaponMoves.Stop(char)
			end
		end)
		task.delay(0.35, function()
			conn:Disconnect()
		end)
	end)
end
local function parryCounter(caster: Player, pos: Vector3, dir: Vector3)
	local char = caster.Character
	local root = char and rootOf(char)
	if not (char and root) then
		return
	end
	local st = STATE[caster]
	if st then
		st.parryHit = true
	end
	WeaponMoves.Play(char, "GsParryCounter", 1)
	if caster == player then
		releaseParry(char)
		local from = root.Position
		local to = Vector3.new(pos.X, from.Y, pos.Z) - dir * 2.2
		local t0 = os.clock()
		local conn
		conn = RunService.Heartbeat:Connect(function()
			local k = math.min(1, (os.clock() - t0) / 0.22)
			if not root.Parent then
				conn:Disconnect()
				return
			end
			root.CFrame = CFrame.lookAt(from:Lerp(to, k), from:Lerp(to, k) + dir)
			if k >= 1 then
				conn:Disconnect()
			end
		end)
	end
end
local function parryHit(caster: Player, pos: Vector3, dir: Vector3, n: number)
	local fx = newFx()
	local cut = newSlash(fx)
	local hit, sp = newHit(fx, n == 1 and 1.3 or 1.8), newSparks(fx, n == 1 and 14 or 24)
	local d = flat(dir)
	local c = { rot = CFrame.lookAt(Vector3.zero, d) }
	local shaken = false
	fx:run(0.65, 1, function(t)
		crossCut(cut, c, pos - d * 2 + V(0, 0.1, 0), t + 0.08, 0.08, n == 1 and 0.7 or -0.6, n == 1 and 1 or -1, n == 1 and 3.4 or 4.1)
		hit(t, 0, pos - d * 0.8, d)
		sp(t, 0, pos)
		if caster == player and not shaken then
			shaken = true
			shake(n == 1 and 0.35 or 0.6, 0.12)
		end
		return nil
	end)
end

-- ===================================================================== signs that live as long as the buff does
local AURA = {
	{ attr = "BlazingUntil", build = function(fx) -- flames licking along the blade
		local list = {}
		for i = 1, 6 do
			list[i] = flame(fx, i, nil, 0.25)
		end
		return function(t, char)
			local grip = gripOf(char)
			for i, o in ipairs(list) do
				if grip then
					local axis = grip.CFrame.UpVector
					local side = grip.CFrame.RightVector * (i % 2 == 0 and 0.18 or -0.18)
					local pos = (grip.CFrame * CFrame.new(0, 1.1 + (i - 1) * 0.55, 0)).Position
					put(o, along(pos + side, UP + axis * 0.7, t * 6 + i), 0.36, 0.28 * flick(t, i), 0.36)
				else
					hide(o)
				end
			end
		end
	end },
	{ attr = "GsRageUntil", build = function(fx) -- fire behind the shoulders, taller the lower your HP
		local list = {}
		for i = 1, 6 do
			list[i] = { flame(fx, i, i % 2 == 0 and RED or ORANGE, 0.3), (i - 1) % 3, i <= 3 and -1 or 1 }
		end
		local body = {} -- the aura proper: fire welling up round the legs and waist
		for i = 1, 3 do
			body[i] = flame(fx, i, i % 2 == 0 and RED or ORANGE)
		end
		return function(t, char)
			local torso = char:FindFirstChild("UpperTorso") :: BasePart?
			local hum = char:FindFirstChildOfClass("Humanoid")
			local rise = 1 + (hum and 1 - hum.Health / math.max(1, hum.MaxHealth) or 0) * 0.8
			for i, o in ipairs(body) do
				if torso then
					local a = i / 3 * TAU + t * 1.4
					put(o, at(feet(char) + V(cos(a) * 1.5, 0, sin(a) * 1.5)), 0.42, 0.22 * rise * flick(t, i + 3), 0.42)
				else
					hide(o)
				end
			end
			for i, s in ipairs(list) do
				if torso then
					local j, side = s[2], s[3]
					local pos = (torso.CFrame * CFrame.new(side * (0.7 + 0.3 * j), 0.35 - 0.15 * j, 0.75)).Position
					local face = CFrame.lookAt(Vector3.zero, flat(torso.CFrame.LookVector))
					put(s[1], at(pos) * face * roll(-side * (0.35 + 0.22 * j)), 0.42, (0.42 - 0.08 * j) * rise * flick(t, i), 0.42)
				else
					hide(s[1])
				end
			end
		end
	end },
	{ attr = "LifestealUntil", build = function(fx) -- small embers orbiting the waist
		local list = {}
		for i = 1, 5 do
			list[i] = fx:mesh("Dia", ({ ORANGE, HOT, RED })[i % 3 + 1], 0.15)
		end
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(list) do
				local a = i / 5 * TAU + t * 1.8
				dia(o, at(p + V(cos(a) * 1.9, 2.4 + 0.35 * sin(a * 2), sin(a) * 1.9)), 0.14, 0.26, 0.14, 1)
			end
		end
	end },
}
local auras: { [string]: any } = {}
RunService.RenderStepped:Connect(function()
	local now = workspace:GetServerTimeNow()
	for _, p in ipairs(Players:GetPlayers()) do
		local char = p.Character
		for _, a in ipairs(AURA) do
			local key = p.Name .. a.attr
			local live = auras[key]
			local on = char ~= nil and rootOf(char) ~= nil and p:GetAttribute("Weapon") == "Greatsword" and (p:GetAttribute(a.attr) or 0) > now
			if on and not live then
				local fx = newFx()
				live = { fx = fx, step = a.build(fx), t0 = os.clock() }
				auras[key] = live
			elseif live and not on then
				live.fx:destroy()
				auras[key] = nil
				live = nil
			end
			if live then
				live.step(os.clock() - live.t0, char)
			end
		end
	end
end)

-- ===================================================================== events
local function smallHits(models, p0: Vector3, delay_: number, size: number)
	task.delay(delay_, function()
		local fx = newFx()
		local list = {}
		for i, m in ipairs(models) do
			local mr = rootOf(m)
			if mr and i <= 8 then
				table.insert(list, { newHit(fx, size), mr.Position, flat(mr.Position - p0) })
			end
		end
		fx:run(0.4, 1, function(t)
			for _, h in ipairs(list) do
				h[1](t, 0, h[2], h[3])
			end
			return nil
		end)
	end)
end

Remotes:WaitForChild("SkillFX").OnClientEvent:Connect(function(caster: Player, id: string, pos: Vector3?, dir: Vector3?, extra: any)
	if typeof(id) ~= "string" or typeof(caster) ~= "Instance" then
		return
	end
	extra = type(extra) == "table" and extra or {}
	local ok, err = pcall(function()
		if id == "GreatParryCounter" and pos and dir then
			parryCounter(caster, pos, dir)
			return
		elseif id == "GreatParryHit" and pos and dir then
			parryHit(caster, pos, dir, extra.hit or 1)
			return
		elseif id == "SanguineHeal" and caster.Character then
			healBack(caster.Character)
			return
		end
		local base = id:match("^(.+)Cast$")
		local s = Config.Skills[base or id]
		if not s or s.Weapon ~= "Greatsword" or not s.Move then
			return
		end
		if base then
			local char = caster.Character
			if not (char and rootOf(char)) then
				return
			end
			local spd = extra.Speed or 1
			WeaponMoves.Play(char, s.Move, spd)
			if CAST[base] then
				CAST[base](newCtx(caster, char, s.Range or s.Radius or 11, spd))
			end
			return
		end
		local c = STATE[caster]
		if c and extra.target then
			c.target = extra.target
		end
		if type(extra.hits) == "table" and pos then
			smallHits(extra.hits, pos, id == "FlameWave" and 0.2 or 0.05, id == "LeapSlam" and 0.8 or 0.7)
		end
	end)
	if not ok then
		warn("[GsRework] " .. id .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC 3-hit (light fire on 1-2, a little broken ground on 3)
Remotes:WaitForChild("AttackFX").OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	local char = attacker.Character
	if weaponName ~= "Greatsword" or not (char and rootOf(char)) then
		return
	end
	local n = step or 1
	local key = Config.Weapons.Greatsword.Combo[n]
	local a = key and Config.Animations[key]
	if not a then
		return
	end
	local spd = a.Speed * (speedMult or 1)
	local S = a.StrikeAt - (a.StartAt or 0)
	local fx = newFx()
	local hit = newHit(fx, n == 3 and 1.1 or 0.6)
	local sp = newSparks(fx, n == 3 and 14 or 7, 0.75)
	local cut = n ~= 3 and { fx:mesh("JagEdge", n == 1 and HOT or ORANGE, 0.3), newTrailFire(fx, ARC, n == 1 and ORANGE or RED, 0.55, 13) } or nil
	local star, wave, pops, rb
	if n == 3 then
		star, wave = fx:mesh("Cracks", ORANGE, 0.25), fx:mesh("RingThin", ORANGE, 0.2)
		pops = { newColumn(fx), newColumn(fx), newColumn(fx) }
		rb = newRubble(fx, 6)
	end
	local own = attacker == player
	local contact: Vector3? = nil
	local floor: Vector3? = nil
	local shaken = false
	fx:run(S + 0.75, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local f = flat(r.CFrame.LookVector)
		local rot = CFrame.lookAt(Vector3.zero, f)
		local tr = rootOf(target)
		local near = tr and (tr.Position - r.Position).Magnitude < 12
		local p = feet(char)
		if t >= S and not contact then
			contact = near and (tr :: BasePart).Position - f * 0.6 or r.Position + f * 4
			floor = p + f * 4.2
		end
		if cut then
			local k = ramp(t, S - 0.07, S + 0.08)
			local av = window(t, S - 0.07, S + 0.2, 0.02, 0.12)
			local cf
			if n == 1 then -- down across the front
				cf = at(p + f * 2.4 + V(0, 2.9, 0)) * rot * yaw(-0.6) * yaw(pi / 2) * roll(math.rad(125 * k))
			else -- reverse flat sweep
				cf = at(p + f * 1.2 + V(0, 2.6, 0)) * rot * FLOORM * roll(-1.3 + 1.8 * k)
			end
			local size = (n == 1 and 3 or 3.4) * av
			group(cut, cf, size, size, av)
		end
		if contact then
			if near then
				hit(t, S, contact, n == 3 and UP or f)
			end
			sp(t, S, n == 3 and (floor :: Vector3) + V(0, 0.6, 0) or contact, 0.7)
		end
		if floor then
			local o = floor
			if star then
				put(star, at(o) * rot * FLOORM, ramp(t, S, S + 0.07) * (1 - ramp(t, S + 0.45, S + 0.72)) * 0.6)
				ring(wave, at(o + V(0, 0.1, 0)), (1 + 3.2 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.42, 0.02, 0.2))
				for i, parts in ipairs(pops) do
					local ang = (i - 2) * 1.1
					column(parts, o + rot:VectorToWorldSpace(V(sin(ang) * 2, 0, -cos(ang) * 1.6)), rot * yaw(ang + pi), ramp(t, S, S + 0.08), ramp(t, S + 0.4, S + 0.7), 0.45, 0.7, -0.4)
				end
				rb(t, S, o, 2.2, 0.55)
				if own and not shaken then
					shaken = true
					shake(0.4, 0.12)
				end
			end
		end
		return nil
	end)
end)
