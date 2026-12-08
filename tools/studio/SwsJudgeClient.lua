-- SWORD & SHIELD "HEAVENLY JUDGE" effects (user 2026-12-08: white silver + deep navy, "เอาเข้าเกมได้เลย"). Port of the approved Blender
-- preview Assets/Blender/scripts/sws_judge_all.py v2: same shapes, paths and timings. Replaces SwsReworkClient (disabled).
-- This script also plays the sword & shield skill moves. Meshes: Assets.FX.SwsJudgeFX (sws_judge_kit.py).
-- Preview space -> game: a "base" CFrame on the ground; x right, y = height above the ground, z NEGATIVE = forward.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local PlayerSettings = require(Shared:WaitForChild("PlayerSettings"))
local WeaponMoves = require(Shared:WaitForChild("WeaponMoves"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("SwsJudgeFX")
local V = Vector3.new
local sin, cos, pi, exp, clamp, random, floor, max, min, rad = math.sin, math.cos, math.pi, math.exp, math.clamp, math.random, math.floor, math.max, math.min, math.rad
local TAU = pi * 2
local UP = V(0, 1, 0)
local ZERO = Vector3.zero

-- Neon blooms in game: much darker than the Blender preview
local COLOR = {
	K = Color3.fromRGB(10, 16, 44),
	R = Color3.fromRGB(20, 48, 150),
	A = Color3.fromRGB(30, 96, 205),
	S = Color3.fromRGB(100, 126, 172),
	W = Color3.fromRGB(176, 200, 238),
}

local folder = Instance.new("Folder")
folder.Name = "SwsJudgeLive"
folder.Parent = camera
task.spawn(function()
	game:GetService("ContentProvider"):PreloadAsync(KIT:GetChildren())
end)

-- ===================================================================== maths (same names as the preview)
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
local function bell(t: number, c: number, w: number): number
	return exp(-((t - c) / w) ^ 2)
end
local function unit(v: Vector3, fb: Vector3?): Vector3
	return v.Magnitude > 0.001 and v.Unit or (fb or V(0, 0, -1))
end
local function flat(v: Vector3): Vector3
	return unit(V(v.X, 0, v.Z))
end
local function at(p: Vector3): CFrame
	return CFrame.new(p)
end
local function yaw(a: number): CFrame
	return CFrame.Angles(0, a, 0)
end
local function rx(a: number): CFrame
	return CFrame.Angles(a, 0, 0)
end
local function rz(a: number): CFrame
	return CFrame.Angles(0, 0, a)
end
local function along(p: Vector3, d: Vector3, spin: number?): CFrame -- +Y follows d
	local y = unit(d, UP)
	local x = math.abs(y.Y) < 0.9 and UP:Cross(y).Unit or y:Cross(V(0, 0, 1)).Unit
	return CFrame.fromMatrix(p, x, y) * CFrame.Angles(0, spin or 0, 0)
end
local function frame(p: Vector3, d: Vector3, face: Vector3?): CFrame -- +Y along d, +Z as close to face as possible
	local y = unit(d, UP)
	local f = face or V(0, 0, 1)
	local z = f - y * f:Dot(y)
	if z.Magnitude < 0.001 then
		z = UP - y * UP:Dot(y)
	end
	z = unit(z, V(1, 0, 0))
	return CFrame.fromMatrix(p, y:Cross(z), y, z)
end

-- ===================================================================== the world
local function rootOf(m: Instance?): BasePart?
	return m and (m:FindFirstChild("HumanoidRootPart") or (m:IsA("Model") and m.PrimaryPart)) :: BasePart? or nil
end
local function footY(char: Model): number
	local r = rootOf(char)
	local hum = char:FindFirstChildOfClass("Humanoid")
	return r and (r.Position.Y - r.Size.Y / 2 - (hum and hum.HipHeight or 2)) or 0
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
local function gripOf(char: Model, name: string): BasePart?
	local wv = char:FindFirstChild(name)
	local g = wv and wv:FindFirstChild("Grip")
	return (g and g:IsA("BasePart")) and g or nil
end
local function handCF(char: Model, name: string): CFrame
	local g = gripOf(char, name)
	if g then
		return g.CFrame
	end
	local r = rootOf(char) :: BasePart
	return r.CFrame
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
	local ok, scale = pcall(function()
		return PlayerSettings.Get().ScreenShake
	end)
	if ok and type(scale) == "number" then
		power *= scale
	end
	if power <= 0.01 then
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

-- ===================================================================== parts (made the first time they are shown)
-- an effect = parts + one step(t). fx.base = where preview space sits in the world.
local Fx = {}
Fx.__index = Fx

local function newFx(base: CFrame?)
	return setmetatable({ parts = {}, cleanups = {}, alive = true, base = base or CFrame.identity }, Fx)
end

-- a shape = one record per colour mesh of the kit (name_K/R/A/S/W); a neutral mesh (rings, Dia) takes `key`
function Fx:shape(name: string, key: string?, tr: number?)
	local list = {}
	local neutral = KIT:FindFirstChild(name) :: BasePart?
	if neutral then
		list[1] = { t = neutral, key = key or "S", tr = tr or 0.05, fx = self }
	else
		for _, k in ipairs({ "K", "R", "A", "S", "W" }) do
			local t = KIT:FindFirstChild(name .. "_" .. k) :: BasePart?
			if t then
				table.insert(list, { t = t, key = k, tr = tr or (k == "K" and 0.12 or 0.05), fx = self })
			end
		end
	end
	assert(#list > 0, "no mesh " .. name)
	return list
end
function Fx:ring(width: number, key: string, gaps: boolean?)
	return self:shape((gaps == false and "RingS" or "RingG") .. width, key, 0.1)
end
function Fx:dia(key: string)
	return self:shape("Dia", key, 0.05)
end
-- a bar from y 0 to 1 (radius like the preview's rod)
function Fx:rod(radius: number, key: string, tr: number?)
	return { { rod = radius, key = key, tr = tr or 0.12, fx = self } }
end

local function make(rec): BasePart
	local p
	if rec.rod then
		p = Instance.new("Part")
	else
		p = rec.t:Clone()
	end
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = COLOR[rec.key]
	p.Material = rec.key == "K" and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Parent = folder
	table.insert(rec.fx.parts, p)
	rec.p = p
	return p
end

local function put(shape, cf: CFrame, sx: number, sy: number?, sz: number?)
	local y, z = sy or sx, sz or sx
	local hide = min(sx, y, z) < 0.02
	for _, rec in ipairs(shape) do
		local p = rec.p
		local fx = rec.fx
		if hide or not fx.alive then
			if p then
				p.Transparency = 1
			end
			continue
		end
		p = p or make(rec)
		if rec.rod then
			p.Size = V(rec.rod * 1.5 * sx, y, rec.rod * 1.5 * z)
			p.CFrame = fx.base * cf * CFrame.new(0, y / 2, 0)
		else
			local off = rec.t:GetAttribute("Off") or ZERO
			local s = V(sx, y, z)
			p.Size = rec.t.Size * s
			p.CFrame = fx.base * cf * CFrame.new(off * s)
		end
		p.Transparency = rec.tr
	end
end

local function ringPut(shape, cf: CFrame, r: number)
	put(shape, cf, r, r > 0.02 and 1 or 0, r)
end

function Fx:destroy()
	if not self.alive then
		return
	end
	self.alive = false
	for _, f in ipairs(self.cleanups) do
		pcall(f)
	end
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
	table.clear(self.parts)
end

function Fx:run(dur: number, speed: number, step: (number) -> (boolean?))
	local t0 = os.clock()
	speed /= workspace:GetAttribute("SwsFXSlow") or 1 -- DEV: slow motion for screenshots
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
			warn("[SwsJudge] " .. tostring(stop))
			finish()
		elseif stop then
			finish()
		end
	end)
end

-- ===================================================================== shared pieces (the preview's helpers)
local function newCut(fx, mesh: string)
	local o = fx:shape(mesh)
	return function(t: number, t0: number, M: CFrame, radius: number, turn: number?, life: number?)
		local l = life or 0.28
		local on = t >= t0 - 0.05 and t < t0 + l
		local k = ramp(t, t0 - 0.05, t0 + 0.07)
		local s = on and radius * (0.8 + 0.2 * k) * (1 - 0.3 * ramp(t, t0 + l * 0.55, t0 + l)) or 0
		put(o, M * rz((turn or 0.9) * (0.5 - k)), s, s * (1 - 0.6 * ramp(t, t0 + l * 0.6, t0 + l)), s)
	end
end

local function newShards(fx, n: number, size: number)
	local list = {}
	for i = 1, n do
		list[i] = { fx:dia(i % 3 == 0 and "W" or (i % 3 == 1 and "S" or "A")), random() * TAU, 3 + random() * 6, 1 + random() * 6 }
	end
	return function(t: number, t0: number, p: Vector3, k: number?, life: number?)
		local kk = k or 1
		for _, sp in ipairs(list) do
			local u = (t - t0) / (life or 0.55)
			local s = (u >= 0 and u <= 1) and 1 - ramp(u, 0.55, 1) or 0
			local d = V(cos(sp[2]), 0, sin(sp[2]))
			local pos = p + d * (sp[3] * 0.6 * kk * sm(u)) + UP * ((sp[4] * 0.75 * u - 4.5 * u * u) * kk)
			put(sp[1], along(pos, d + UP * 0.7), 0.18 * size * s, 1.0 * size * s, 0.1 * size * s)
		end
	end
end

local function newWave(fx, key: string?, width: number?)
	local o = fx:ring(width or 7, key or "S")
	return function(t: number, t0: number, p: Vector3, r0: number, r1: number, life: number?)
		local l = life or 0.4
		local r = (t >= t0 and t < t0 + l) and r0 + (r1 - r0) * ramp(t, t0, t0 + l * 0.7) or 0
		r *= 1 - ramp(t, t0 + l * 0.7, t0 + l)
		ringPut(o, at(p), r)
	end
end

local FEET = V(0, 0.12, 0)

local function newSeal(fx, size: number)
	local o = fx:shape("Sigil")
	return function(t: number, t0: number, t1: number, p: Vector3?)
		local r = size * (0.5 + 0.5 * ramp(t, t0, t0 + 0.25)) * window(t, t0, t1, 0.08, 0.3)
		put(o, at(p or FEET) * yaw(t * 0.7), r)
	end
end

local function newChain(fx, n: number)
	local links = {}
	for i = 1, n do
		links[i] = fx:shape("Link")
	end
	return links
end
local function layChain(links, a: Vector3, b: Vector3, size: number, sag: number?, grow: number?, wob: number?, phase: number?)
	local n = #links
	local pts = {}
	for i = 0, n do
		local u = i / n * max(0.001, grow or 1)
		local p = a:Lerp(b, u) + UP * ((sag or 0) * sin(pi * u))
		p += V(cos((phase or 0) + u * 9), 0, sin((phase or 0) + u * 7)) * ((wob or 0) * sin(pi * u))
		pts[i] = p
	end
	for i, o in ipairs(links) do
		local d = pts[i] - pts[i - 1]
		if d.Magnitude < 0.05 or size < 0.02 then
			put(o, CFrame.identity, 0)
			continue
		end
		local face = (i % 2 == 0) and UP or d:Cross(UP)
		put(o, frame(pts[i - 1] - d * 0.12, d, face.Magnitude > 0.01 and face or nil), size, d.Magnitude * 1.3, size)
	end
end

-- a ribbon behind the real sword tip
local function newTrail(fx, char: Model, n: number?)
	local count = n or 8
	local q = {}
	for i = 1, count do
		q[i] = fx:rod(1, i <= 2 and "W" or (i <= 5 and "A" or "R"), 0.2)
	end
	local hist = {}
	return function(on: boolean)
		local now = os.clock()
		table.insert(hist, 1, { now, handCF(char, "WeaponVisual") * V(0, 2.7, 0) })
		while #hist > 20 do
			table.remove(hist)
		end
		for i, o in ipairs(q) do
			local a, b = hist[i + 1], hist[i]
			local d = (a and b) and b[2] - a[2] or ZERO
			if not on or not a or d.Magnitude < 0.05 or now - a[1] > 0.2 then
				put(o, CFrame.identity, 0)
				continue
			end
			local w = 0.16 * (1 - (i - 1) / count) + 0.02
			put(o, fx.base:Inverse() * along(a[2], d), w, d.Magnitude, w * 0.35)
		end
	end
end

-- a loose copy of the held shield; take() hides the one on the arm until release() (or the effect ends)
local function newShieldProp(fx, char: Model)
	local visual = char:FindFirstChild("WeaponVisual2")
	local grip = gripOf(char, "WeaponVisual2")
	local parts = {}
	local hidden = nil
	if visual and grip then
		for _, d in ipairs(visual:GetDescendants()) do
			if d:IsA("BasePart") and d ~= grip and d.Transparency < 1 then
				local c = d:Clone()
				c:ClearAllChildren()
				for _, ch in ipairs(d:GetChildren()) do
					if ch:IsA("SurfaceAppearance") or ch:IsA("SpecialMesh") then
						ch:Clone().Parent = c
					end
				end
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Massless = true, false, false, false, false, true
				c.Transparency = 1
				c.Parent = folder
				table.insert(fx.parts, c)
				table.insert(parts, { c = c, src = d, rel = grip.CFrame:ToObjectSpace(d.CFrame), size = d.Size, tr = d.Transparency })
			end
		end
	end
	local prop = {}
	local function release()
		if hidden then
			for _, p in ipairs(parts) do
				if p.src.Parent then
					p.src.Transparency = p.tr
				end
			end
			hidden = nil
		end
	end
	table.insert(fx.cleanups, release)
	prop.release = release
	function prop.take()
		if not hidden then
			for _, p in ipairs(parts) do
				p.src.Transparency = 1
			end
			hidden = true
		end
	end
	-- cf is in preview space (nil = not shown)
	function prop.play(cf: CFrame?, s: number)
		for _, p in ipairs(parts) do
			if cf and s > 0.02 then
				p.c.Size = p.size * s
				p.c.CFrame = fx.base * cf * (p.rel.Rotation + p.rel.Position * s)
				p.c.Transparency = p.tr
			else
				p.c.Transparency = 1
			end
		end
	end
	return prop
end

-- ===================================================================== what a cast knows
local STATE: { [Player]: any } = {}

-- near = how far in front of the caster the preview's dummy stood
local function newCtx(caster: Player, char: Model, range: number, spd: number, near: number)
	local r = rootOf(char) :: BasePart
	local c = { caster = caster, char = char, spd = spd, own = caster == player, near = near, shaken = {}, hits = {}, beat = 0 }
	c.target = findTarget(caster, char, range)
	local tr = rootOf(c.target)
	c.dir = tr and flat(tr.Position - r.Position) or flat(r.CFrame.LookVector)
	c.rot = CFrame.lookAt(ZERO, c.dir)
	c.start = V(r.Position.X, footY(char), r.Position.Z)
	function c.casterBase(): CFrame -- follows the character
		local root = rootOf(char)
		if root then
			c.last = V(root.Position.X, footY(char), root.Position.Z)
		end
		return CFrame.new(c.last or c.start) * c.rot
	end
	function c.startBase(): CFrame -- stays where the cast began
		return CFrame.new(c.start) * c.rot
	end
	function c.targetBase(): (CFrame, boolean) -- preview dummy = (0, 0, -near)
		local live = rootOf(c.target)
		if live then
			local g = c.targetFloor or ground(live.Position)
			c.targetFloor = g
			c.targetPos = V(live.Position.X, g, live.Position.Z)
			local ok, size = pcall(function()
				return (c.target :: Model):GetExtentsSize()
			end)
			c.targetHeight = ok and size.Y or 5
		elseif not c.targetPos then
			local p = c.start + c.dir * near
			c.targetPos = V(p.X, ground(p + V(0, 2, 0)), p.Z)
		end
		return CFrame.new(c.targetPos - c.dir * near) * c.rot, live ~= nil
	end
	function c.shake(t: number, when: number, power: number, dur: number)
		if c.own and t >= when and not c.shaken[when] then
			c.shaken[when] = true
			shake(power, dur)
		end
	end
	STATE[caster] = c
	return c
end

local function headY(model: Model): number
	local ok, cf, size = pcall(function()
		return model:GetBoundingBox()
	end)
	local r = rootOf(model)
	if ok and r then
		return clamp(cf.Position.Y + size.Y / 2, r.Position.Y + 1, r.Position.Y + 14)
	end
	return r and r.Position.Y + 3 or 0
end

-- ===================================================================== status signs that follow a target
local function stunMarks(model: Model, duration: number, delay_: number?)
	task.delay(delay_ or 0, function()
		if not rootOf(model) then
			return
		end
		local fx = newFx()
		local stars = {}
		for i = 1, 4 do
			stars[i] = { fx:rod(0.1, "W", 0.05), fx:rod(0.1, "A", 0.05) }
		end
		local daze = fx:ring(6, "S")
		fx:run(duration, 1, function(t)
			local r = rootOf(model)
			if not r or (model:GetAttribute("Dead") == true) then
				return true
			end
			local s = window(t, 0, duration, 0.15, 0.3)
			local top = V(r.Position.X, headY(model) + 0.9, r.Position.Z)
			for i, o in ipairs(stars) do
				local b = i / 4 * TAU + t * 5
				local cf = at(top + V(cos(b) * 1.9, 0.15 * sin(t * 8 + i), sin(b) * 1.9)) * rz(t * 4 + i)
				put(o[1], cf * rz(pi / 2) * at(V(0, -0.5 * s, 0)), s, s, s)
				put(o[2], cf * at(V(0, -0.5 * s, 0)), s, s, s)
			end
			ringPut(daze, at(top) * yaw(-t * 2), 1.9 * s)
			return nil
		end)
	end)
end

local function burnMarks(model: Model, duration: number)
	local r0 = rootOf(model)
	if not r0 then
		return
	end
	local fx = newFx()
	local list = {}
	for i = 1, 8 do
		list[i] = { fx:dia(i % 3 == 0 and "W" or "A"), random() * TAU, 0.8 + random() * 1.2, random() }
	end
	local g = ground(r0.Position)
	fx:run(duration, 1, function(t)
		local r = rootOf(model)
		if not r then
			return true
		end
		local k = window(t, 0, duration, 0.2, 0.4)
		for _, f in ipairs(list) do
			local u = (t / 0.7 + f[4]) % 1
			local s = sin(pi * u) * k
			put(f[1], at(V(r.Position.X + cos(f[2]) * f[3], g + 0.3 + 2.2 * u, r.Position.Z + sin(f[2]) * f[3])), 0.45 * s, 1.5 * s, 0.2 * s)
		end
		return nil
	end)
end

-- a small verdict burst on anything an area beat caught
local function impact(model: Model, from: Vector3, size: number)
	local r = rootOf(model)
	if not r then
		return
	end
	local fx = newFx()
	local sh, cut = newShards(fx, 10, 0.9 * size), newCut(fx, "CresH")
	local wave = newWave(fx, "S")
	local p = r.Position
	local g = V(p.X, ground(p) + 0.2, p.Z)
	local d = flat(p - from)
	fx:run(0.65, 1, function(t)
		sh(t, 0, p, 0.8 * size)
		cut(t, 0.05, CFrame.lookAt(p, p + d) * rz(0.6), 3.2 * size, 1.2, 0.3)
		wave(t, 0.02, g, 0.5, 3.6 * size)
		return nil
	end)
end

-- ===================================================================== the buff emblem (flat to the screen, feet + 10.6)
local function emblem(c, symbol: string, t0: number, t1: number)
	local fx = newFx()
	local parts = {
		{ fx:shape("EmBase0", nil, 0.2), 0 },
		{ fx:shape("EmBase1"), 0.5 },
		{ fx:shape("EmBase2"), -1.8 },
		{ fx:shape("EmBase3"), -1.8 },
	}
	for i = 1, 4 do
		local name = "Em_" .. symbol .. i
		for _, k in ipairs({ "K", "R", "A", "S", "W" }) do
			if KIT:FindFirstChild(name .. "_" .. k) then
				table.insert(parts, { fx:shape(name, nil, 0.02), 0 })
				break
			end
		end
	end
	fx:run(t1 + 0.05, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * bell(t, t0 + 0.12, 0.08))
		fx.base = CFrame.new(V(r.Position.X, footY(c.char) + 10.6, r.Position.Z)) * camera.CFrame.Rotation
		for _, p in ipairs(parts) do
			local s = v * 0.7
			put(p[1], rz(p[2] * t), s, s, v > 0.02 and 1 or 0)
		end
		return nil
	end)
end

-- ===================================================================== the skills (t = the move's own seconds)
local CAST = {}
local NEARS = { ShieldCharge = 8.4 }

-- 1 Aegis Surf: throw the shield down, ride it to the target, ram, kick it back to the arm, slash up
CAST.ShieldCharge = function(c)
	local S1, S2 = 0.55, 0.90
	local fx = newFx(c.startBase())
	local board = newShieldProp(fx, c.char)
	local rails = {}
	for i, spec in ipairs({ { -1.0, "A" }, { 1.0, "A" }, { -0.45, "W" }, { 0.45, "W" } }) do
		rails[i] = { fx:rod(0.12, spec[2]), spec[1] }
	end
	local sparks, where = {}, {}
	for i = 1, 4 do
		sparks[i] = newShards(fx, 8, 0.6)
	end
	local big = fx:shape("Seal")
	local rise, rise2 = newCut(fx, "CresD"), newCut(fx, "CresE")
	local sh1, sh2 = newShards(fx, 22, 1.2), newShards(fx, 18, 1.1)
	local w1, w2 = newWave(fx, "S"), newWave(fx, "A", 12)
	local thrownFrom: Vector3? = nil
	fx:run(1.6, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local base = c.startBase()
		fx.base = base
		local b = base:PointToObjectSpace(V(r.Position.X, c.start.Y, r.Position.Z)) -- how far the body has come
		local underP = V(b.X, 0.45, b.Z - 0.2)
		local hand = fx.base:ToObjectSpace(handCF(c.char, "WeaponVisual2"))
		if t >= 0.14 and t < 0.82 then
			board.take()
		else
			board.release()
		end
		if t < 0.14 or t >= 0.82 then
			board.play(nil, 0)
		elseif t < 0.24 then
			thrownFrom = thrownFrom or hand.Position
			local u = ramp(t, 0.14, 0.24)
			board.play(at((thrownFrom :: Vector3):Lerp(underP, u)) * rx(pi / 2 * u), 1 + 0.9 * u)
		elseif t < 0.64 then
			local tilt = 0.12 * sin(t * 22) * (1 - ramp(t, 0.5, 0.64))
			board.play(at(underP) * rx(pi / 2) * rz(tilt), 1.9)
		else -- kicked up, spins back onto the arm
			local u = ramp(t, 0.64, 0.82)
			local p = underP:Lerp(hand.Position, u) + UP * (3 * sin(pi * u))
			board.play(at(p) * yaw(u * TAU * 2) * rx(pi / 2 * (1 - u)), 1.9 - 0.9 * u)
		end
		for _, o in ipairs(rails) do
			local k = window(t, 0.26, 0.75, 0.05, 0.2)
			put(o[1], along(V(o[2], 0.12, b.Z + 1.2), V(0, 0, 1)), k, k > 0 and max(0, min(5.5, -b.Z + 0.5)) or 0, k * 0.4)
		end
		for i, s in ipairs(sparks) do
			local a = 0.28 + 0.07 * (i - 1)
			if t >= a then
				where[i] = where[i] or V(0, 0.3, b.Z + 1.4)
				s(t, a, where[i], 0.7, 0.35)
			end
		end
		-- the ram and the upward cut happen ON the target
		local tbase, has = c.targetBase()
		fx.base = tbase
		local tp = V(0, 3.2, -c.near)
		local v = window(t, S1 - 0.02, S1 + 0.32, 0.03, 0.18)
		put(big, at(tp + V(0, 0.2, 0.9 - 1.8 * ramp(t, S1, S1 + 0.2))), (2.0 + 1.6 * ramp(t, S1, S1 + 0.14)) * v)
		sh1(t, S1, tp, 1.1)
		w1(t, S1, V(0, 0.2, -c.near), 0.6, 5)
		rise(t, S2, at(tp + V(0, 0.6, 1.2)) * yaw(pi / 2) * rz(0.35), 5.6, -1.6, 0.4)
		rise2(t, S2 + 0.06, at(tp + V(0, 1.0, 1.0)) * rz(-0.6), 4.8, -1.0, 0.34)
		sh2(t, S2, tp + V(0, 1, 0), 1.1)
		w2(t, S2, V(0, 0.24, -c.near), 0.8, 6)
		fx.base = base
		if has then
			c.shake(t, S1, 0.65, 0.14)
			c.shake(t, S2, 0.4, 0.12)
		end
		return nil
	end)
end

-- 2 Sentence Blade: the sword grows to a colossus, one chop, the split burns
CAST.RadiantSmite = function(c)
	local S = 0.85
	local fx = newFx(c.startBase())
	local giant = fx:shape("Sword", nil, 0.1)
	local halo = { fx:ring(9, "S", false), fx:ring(6, "W"), fx:ring(10, "A") }
	local gather = {}
	for i = 1, 18 do
		gather[i] = { fx:dia(i % 2 == 0 and "A" or "W"), random() * TAU, 1.8 + random() * 1.6, random() }
	end
	local cut = newCut(fx, "CresF")
	local split = { fx:rod(0.28, "W"), fx:rod(0.2, "A"), fx:rod(0.2, "A") }
	local flames = {}
	for i = 0, 17 do
		flames[i + 1] = { fx:dia(i % 3 == 0 and "W" or "A"), 2.0 + 0.62 * i, random() - 0.5, random() }
	end
	local sh, wave = newShards(fx, 30, 1.4), newWave(fx, "S")
	fx:run(2.6, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.startBase()
		local M = fx.base:ToObjectSpace(handCF(c.char, "WeaponVisual"))
		local hand = M.Position
		local d = unit(M.UpVector:Lerp(unit(V(0, -0.04, -1)), ramp(t, S - 0.09, S)), UP)
		local grow = ramp(t, 0.30, 0.72)
		local v = window(t, 0.28, 1.35, 0.06, 0.3)
		local ln = (2.9 + 10.5 * grow) * v
		put(giant, frame(hand + d * 0.1, d, M:VectorToWorldSpace(V(0, 0, 1))), ln * 1.25, ln, ln * 1.25)
		for i, o in ipairs(halo) do
			local h = hand + d * (2.0 + 3.2 * (i - 1) * grow)
			local r = (2.2 - 0.45 * (i - 1)) * window(t, 0.34 + 0.08 * (i - 1), S - 0.08, 0.1, 0.08)
			ringPut(o, frame(h, d) * yaw(t * (3 - 2.5 * (i - 1))), r)
		end
		for _, g in ipairs(gather) do
			local u = (t - (0.18 + g[4] * 0.4)) / 0.28
			local k = (u >= 0 and u <= 1) and sin(pi * u) or 0
			local ce = hand + d * 3
			local p = ce + V(cos(g[2]) * g[3], 0.6 * sin(g[2] * 2), sin(g[2]) * g[3]) * (1 - clamp(u, 0, 1))
			put(g[1], along(p, ce - p), 0.2 * k, 1.6 * k, 0.12 * k)
		end
		cut(t, S, at(V(0, 4, -1.2)) * yaw(pi / 2) * rz(-0.2), 9.0, 1.5, 0.34)
		local k = ramp(t, S, S + 0.14)
		local w = window(t, S, S + 1.1, 0.02, 0.4)
		for i, o in ipairs(split) do
			local x = ({ 0, -0.65, 0.65 })[i]
			put(o, along(V(x, 0.14, -1.6), V(x * 0.06, 0, -1)), w, w > 0 and 13 * k or 0, w * 0.35)
		end
		for _, f in ipairs(flames) do
			local u = (t - (S + 0.05 + 0.02 * f[2] + f[4] * 0.25)) / 0.7
			local s = (u >= 0 and u <= 1) and sin(pi * u) or 0
			put(f[1], at(V(f[3], 0.3 + 1.6 * max(0, u), -f[2])), 0.56 * s, 2.8 * s, 0.2 * s)
		end
		local tbase, has = c.targetBase()
		fx.base = tbase
		sh(t, S, V(0, 1, -c.near), 1.6)
		wave(t, S, V(0, 0.2, -c.near), 1, 6, 0.4)
		if has then
			c.shake(t, S, 0.75, 0.15)
		end
		return nil
	end)
end

-- 3 Gavel of Law: a judge's mallet falls with the swing; stun marks
CAST.ShieldBash = function(c)
	local S = 0.70
	local fx = newFx()
	local head = fx:shape("Gavel", nil, 0.08)
	local handle, grip = fx:rod(0.28, "S"), fx:rod(0.36, "K", 0.1)
	local block = fx:shape("Pan")
	local w0, w1, w2 = newWave(fx, "W", 5), newWave(fx, "S"), newWave(fx, "A", 12)
	local sh = newShards(fx, 28, 1.3)
	local ghost = newCut(fx, "CresG")
	fx:run(1.7, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local tbase, has = c.targetBase()
		local lift = max(0, (c.targetHeight or 5) - 5.2) -- taller monsters: the mallet lands on top of them
		fx.base = tbase * CFrame.new(0, 0, -(c.near - 6))
		local v = window(t, 0.14, 1.25, 0.12, 0.25)
		local a = -0.15 * ramp(t, 0.2, 0.54) + (pi / 2 + 0.15) * ramp(t, S - 0.13, S) ^ 1.8 - 0.35 * bell(t, S + 0.13, 0.08)
		local pivot = V(0, 6.0 + lift, -0.4)
		local d = V(0, cos(a), -sin(a))
		local top = V(0, 5.0 + lift, -6)
		put(handle, along(pivot, d), v, 5.0 * v, v)
		put(grip, along(pivot - d * 0.4, d), v, 1.8 * v, v)
		put(head, at(pivot + d * 5.6) * rx(-a), 4.0 * v)
		local k = window(t, 0.2, 1.4, 0.15, 0.3)
		local br = (2.4 + 0.5 * bell(t, S + 0.04, 0.06)) * k
		put(block, at(V(0, 0.2, -6)) * yaw(t * 0.5), br, k, br)
		ghost(t, S, at(V(0, 6.4 + lift, -2.4)) * yaw(pi / 2) * rz(-0.35), 5.0, 1.4, 0.24)
		w0(t, S, top, 0.8, 4, 0.3)
		w1(t, S + 0.04, top + V(0, -1.6, 0), 0.8, 4.8, 0.4)
		w2(t, S + 0.09, V(0, 0.4, -6), 1, 7, 0.45)
		sh(t, S, top, 1.2)
		if has then
			c.shake(t, S, 0.9, 0.17)
		end
		return nil
	end)
end

-- 4 Orbit Aegis: the shield flies a full circle and comes home
CAST.SanctifiedCleave = function(c)
	local S1, S3 = 0.45, 1.10
	local fx = newFx(c.casterBase())
	local disc = newShieldProp(fx, c.char)
	local arcs = {}
	for i = 1, 16 do
		arcs[i] = fx:rod(0.5, i <= 3 and "W" or (i <= 10 and "A" or "R"), 0.35)
	end
	local rim = { fx:ring(7, "S"), fx:ring(10, "A") }
	local seal = newSeal(fx, 5)
	local c0, c1, c2 = newWave(fx, "W", 5), newWave(fx, "S"), newWave(fx, "A", 12)
	local sh = newShards(fx, 20, 1.0)
	local R, T0, T1 = 8.2, 0.38, S3
	local function orbit(u: number): Vector3
		u = clamp(u, 0, 1)
		local a = rad(-60) + u * TAU
		local r = (u > 0 and u < 1) and R * sin(pi * u) ^ 0.35 or 0
		r = max(r, 1.2)
		return V(sin(a) * r, 3.0 + 0.5 * sin(u * TAU), -cos(a) * r)
	end
	local function prog(t: number): number
		return ramp(t, T0, T1) * 0.35 + 0.65 * clamp((t - T0) / (T1 - T0), 0, 1)
	end
	fx:run(2.0, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.casterBase()
		if t >= T0 - 0.04 and t < T1 - 0.02 then
			disc.take()
			local p = orbit(prog(t))
			local k = min(ramp(t, T0 - 0.04, T0 + 0.12), 1 - ramp(t, T1 - 0.16, T1 - 0.02))
			disc.play(at(p) * yaw(t * 26) * rx(pi / 2 - 0.25), 1.0 + 1.9 * k)
			for i, o in ipairs(rim) do
				ringPut(o, at(p) * yaw(-t * (18 - 30 * (i - 1))) * rx(0.25), (3.2 + 0.6 * (i - 1)) * k)
			end
		else
			disc.release()
			disc.play(nil, 0)
			for _, o in ipairs(rim) do
				put(o, CFrame.identity, 0)
			end
		end
		for i, o in ipairs(arcs) do
			local t1, t0 = t - (i - 1) * 0.022, t - i * 0.022
			if t0 < T0 or t1 > T1 then
				put(o, CFrame.identity, 0)
				continue
			end
			local a, b = orbit(prog(t0)), orbit(prog(t1))
			local w = 1.4 * (1 - (i - 1) / #arcs) + 0.1
			local d = b - a
			put(o, along(a, d), w, d.Magnitude > 0.05 and d.Magnitude * 1.15 or 0, w * 0.2)
		end
		seal(t, S3, 1.8)
		c0(t, S3, FEET + V(0, 3, 0), 1, 4.5, 0.3)
		c1(t, S3 + 0.03, FEET, 1, 8, 0.45)
		c2(t, S3 + 0.1, FEET + V(0, 0.05, 0), 1, 11, 0.5)
		sh(t, S3, V(-0.6, 3.2, -1.6), 1.0)
		c.shake(t, S1, 0.2, 0.08)
		c.shake(t, S3, 0.55, 0.14)
		return nil
	end)
end

-- 5 Chains of Verdict: stab, chains fan out, wrap the targets, wrench -> crosses burst
CAST.Consecration = function(c)
	local S1, S2, S3 = 0.50, 0.85, 1.25
	local fx = newFx(c.startBase())
	local src = V(0.2, 0.35, -2.4)
	local fan = {}
	for i = 1, 5 do
		fan[i] = newChain(fx, 15)
	end
	local bound = {} -- one per caught target
	for j = 1, 4 do
		bound[j] = {
			coil = newChain(fx, 14),
			post = fx:shape("Seal"),
			barV = fx:rod(0.4, "W"),
			barH = fx:rod(0.4, "A"),
			burst = newShards(fx, 14, 1.1),
			wave = newWave(fx, "S"),
		}
	end
	local seal, w0 = newSeal(fx, 3.4), newWave(fx, "A", 12)
	fx:run(1.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.startBase()
		seal(t, 0.46, 1.5, V(0.2, 0.14, -2.4))
		w0(t, 0.46, V(0.2, 0.2, -2.4), 0.6, 4)
		local shoot = ramp(t, 0.46, S1 + 0.1)
		local alive = window(t, 0.46, S3 + 0.12, 0.02, 0.1)
		for i, links in ipairs(fan) do
			local a = rad(-42 + 21 * (i - 1))
			local finish = V(sin(a) * 13, 0.35, -cos(a) * 13 - 0.6)
			layChain(links, src, finish, 1.9 * alive, 1.2 * bell(t, S3, 0.1), shoot, 0.5 * (1 - ramp(t, S1, S2)), t * 30 + i)
		end
		for j, b in ipairs(bound) do
			local model = c.hits[j]
			local r = rootOf(model)
			if r then
				local p = fx.base:PointToObjectSpace(r.Position)
				b.spot = V(p.X, fx.base:PointToObjectSpace(V(r.Position.X, ground(r.Position), r.Position.Z)).Y, p.Z)
			end
			if not b.spot then
				continue
			end
			local x, y, z = b.spot.X, b.spot.Y, b.spot.Z
			local wrap = ramp(t, S1 + 0.1, S2)
			local tight = 1 - 0.35 * ramp(t, S2, S2 + 0.1) - 0.2 * ramp(t, S3 - 0.12, S3)
			local k = window(t, S1 + 0.1, S3 + 0.04, 0.03, 0.06)
			local n = #b.coil
			local function hel(u: number): Vector3
				local a = u * TAU * 2.2 + t * 2.5 + j
				return V(x + cos(a) * 2 * tight, y + 0.4 + 4.2 * u, z + sin(a) * 2 * tight)
			end
			for i, o in ipairs(b.coil) do
				local u0, u1 = (i - 1) / n, i / n
				if k < 0.02 or u0 > wrap then
					put(o, CFrame.identity, 0)
					continue
				end
				local p, q = hel(u0), hel(u1)
				put(o, frame(p, q - p, (i % 2 == 0) and UP or (q - p):Cross(UP)), 1.6 * k, (q - p).Magnitude * 1.25, 1.6 * k)
			end
			local v = window(t, S2, S3 + 0.25, 0.04, 0.2)
			put(b.post, at(V(x, y + 6.4 - 1.2 * ramp(t, S2, S2 + 0.08), z)), (1.5 + 0.5 * bell(t, S2 + 0.05, 0.06)) * v)
			local ce = V(x, y + 3.2, z)
			local k2 = ramp(t, S3, S3 + 0.07)
			local w = window(t, S3, S3 + 0.5, 0.01, 0.25)
			put(b.barV, along(ce - V(0, 4.5, 0) * k2, UP), w, w > 0 and 9 * k2 or 0, w * 0.3)
			put(b.barH, along(ce - V(3.2, -0.8, 0) * k2, V(1, 0, 0)), w, w > 0 and 6.4 * k2 or 0, w * 0.3)
			b.burst(t, S3, ce, 1.2)
			b.wave(t, S3, V(x, y + 0.2, z), 0.6, 4.5)
		end
		c.shake(t, S1, 0.35, 0.1)
		c.shake(t, S3, 0.6, 0.14)
		return nil
	end)
end

-- 6 Scales of Judgment: the left pan slams, the right pan slams, the whole beam falls
CAST.BastionSlam = function(c)
	local S1, S2, S3 = 1.00, 1.30, 1.70
	local fx = newFx(c.startBase())
	local CZ, H = -4.5, 13.0
	local beam, beam2 = fx:rod(0.45, "S"), fx:rod(0.28, "K", 0.1)
	local hub = fx:shape("Seal")
	local stem = fx:rod(0.3, "S")
	local needle = fx:shape("Sword", nil, 0.1)
	local pans = { fx:shape("Pan"), fx:shape("Pan") }
	local chains = { {}, {} }
	for s = 1, 2 do
		for j = 1, 3 do
			chains[s][j] = newChain(fx, 9)
		end
	end
	local halo = { fx:ring(5, "W"), fx:ring(8, "S", false) }
	local slams = {}
	for s = 1, 2 do
		slams[s] = { newWave(fx, "W", 5), newWave(fx, "S"), newShards(fx, 22, 1.3), newSeal(fx, 4.4) }
	end
	local big = newSeal(fx, 11)
	local w0, w1, w2 = newWave(fx, "W", 4), newWave(fx, "S"), newWave(fx, "A", 12)
	local sh = newShards(fx, 40, 1.7)
	local cracks = {}
	for i = 0, 13 do
		cracks[i + 1] = { fx:rod(0.12, i % 2 == 1 and "S" or "A"), i / 14 * TAU + random() * 0.3 - 0.15, 6 + random() * 4.5 }
	end
	local mid = V(0, 0.12, CZ)
	fx:run(2.75, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.startBase()
		local v = window(t, 0.24, 2.55, 0.25, 0.4)
		local appear = ramp(t, 0.24, 0.62)
		local tilt = 0.48 * ramp(t, S1 - 0.18, S1) - 0.96 * ramp(t, S2 - 0.16, S2) + 0.48 * ramp(t, S2 + 0.1, S2 + 0.3)
			+ 0.07 * sin(t * 5) * (1 - ramp(t, 0.7, 0.9))
		local drop = ramp(t, S3 - 0.12, S3) ^ 2
		local ce = V(0, H + 3 * (1 - appear) - 4 * drop, CZ)
		local d = V(cos(tilt), sin(tilt), 0)
		local half = 7 * (0.3 + 0.7 * appear)
		put(beam, along(ce - d * half, d), v, 2 * half * v, v)
		put(beam2, along(ce - d * half * 0.5 + V(0, 0.55, 0), d), v, half * v, v)
		put(hub, at(ce + V(0, 0.2, 0.5)), 1.7 * v * (1 + 0.4 * bell(t, S3, 0.1)))
		put(stem, along(ce, UP), v, 2.6 * v, v)
		local ln = 6.5 * v
		put(needle, frame(ce + V(0, -0.5, 0), -UP, V(0, 0, 1)), ln, ln * (1 + 0.35 * drop), ln)
		for i, o in ipairs(halo) do
			ringPut(o, at(ce + V(0, 0, 0.3)) * rx(pi / 2) * yaw(t * (1.4 - 2.6 * (i - 1))), (2.5 + 0.5 * (i - 1)) * v)
		end
		for s = 1, 2 do
			local side = s == 1 and -1 or 1
			local tip = ce + d * (half * side)
			local hitT = s == 1 and S1 or S2
			local slam = ramp(t, hitT - 0.14, hitT) ^ 2 * (1 - ramp(t, hitT + 0.16, hitT + 0.4))
			local hang = tip.Y - 6
			local y = hang + (0.9 - hang) * slam
			y += (0.9 - y) * drop
			local p = V(tip.X, y, CZ)
			put(pans[s], at(p), 3 * v)
			for j, links in ipairs(chains[s]) do
				local a = (j - 1) / 3 * TAU + 0.5
				layChain(links, tip, p + V(cos(a) * 2.8 * v, 0.1, sin(a) * 2.8 * v), 0.75 * v)
			end
			local floorP = V(side * half, 0.2, CZ)
			local sl = slams[s]
			sl[1](t, hitT, floorP, 1, 5, 0.35)
			sl[2](t, hitT + 0.05, floorP, 1.5, 7, 0.45)
			sl[3](t, hitT, floorP + V(0, 0.6, 0), 1.4)
			sl[4](t, hitT, 2.2, floorP)
		end
		big(t, S3, 2.7, mid)
		w0(t, S3, mid, 1, 7, 0.35)
		w1(t, S3 + 0.05, mid + V(0, 0.05, 0), 1, 12, 0.5)
		w2(t, S3 + 0.12, mid + V(0, 0.1, 0), 3, 13, 0.55)
		sh(t, S3, mid + V(0, 1, 0), 2, 0.8)
		for _, cr in ipairs(cracks) do
			local k = ramp(t, S3, S3 + 0.16)
			local s = window(t, S3, S3 + 0.9, 0.03, 0.4)
			put(cr[1], along(mid, V(cos(cr[2]), 0.01, sin(cr[2]))), s, s > 0 and cr[3] * k or 0, s)
		end
		c.shake(t, S1, 0.55, 0.13)
		c.shake(t, S2, 0.55, 0.13)
		c.shake(t, S3, 1.1, 0.22)
		return nil
	end)
end

-- 7 Iron Mantle: plates fly in and lock onto the body
CAST.BulwarkStance = function(c)
	local S = 0.50
	local fx = newFx(c.casterBase())
	local plates = {
		{ fx:shape("PadR"), V(1.35, 4.4, 0), V(7, 7, 1), 1.6 },
		{ fx:shape("PadL"), V(-1.35, 4.4, 0), V(-7, 7, 1), 1.6 },
		{ fx:shape("Seal"), V(0, 3.3, -1), V(0, 5, -7.5), 1.35 },
		{ fx:shape("Seal"), V(0, 3.3, 1), V(0, 5, 7.5), 1.35 },
		{ fx:shape("Seal"), V(1.5, 1.7, 0), V(7.5, 0.8, -2), 0.95 },
		{ fx:shape("Seal"), V(-1.5, 1.7, 0), V(-7.5, 0.8, -2), 0.95 },
	}
	local bands = { fx:ring(7, "S", false), fx:ring(8, "A") }
	local seal, wave, sh = newSeal(fx, 4.4), newWave(fx, "S"), newShards(fx, 14, 0.7)
	emblem(c, "shield", S, 2.8)
	fx:run(2.7, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.casterBase()
		for i, p in ipairs(plates) do
			local born = 0.12 + 0.045 * (i - 1)
			local u = ramp(t, born, S) ^ 1.6
			local pos = (p[3] :: Vector3):Lerp(p[2], u)
			local v = window(t, born, 2.6, 0.08, 0.4)
			local face = i >= 5 and yaw(pi / 2) or CFrame.identity
			local breathe = V(p[2].X, 0, p[2].Z) * (0.06 * sin(t * 3) * ramp(t, S, S + 0.3))
			put(p[1], at(pos + breathe) * face * yaw((1 - u) * 4), p[4] * v * (1 + 0.3 * bell(t, S, 0.07)))
		end
		for i, o in ipairs(bands) do
			ringPut(o, at(FEET + V(0, 1.2 + 2.2 * (i - 1), 0)) * yaw(t * (1.5 - 3 * (i - 1))), (2.3 + 0.3 * (i - 1)) * window(t, S, 2.5, 0.1, 0.4))
		end
		seal(t, S, 2.6)
		wave(t, S, FEET + V(0, 0.05, 0), 1, 6.5, 0.45)
		sh(t, S, V(0, 3.2, -1), 0.7, 0.4)
		c.shake(t, S, 0.3, 0.1)
		return nil
	end)
end

-- 8 King's Oath: kneel, a crown of light comes down, the oath circles the knight
CAST.SteadfastOath = function(c)
	local S = 0.70
	local fx = newFx(c.casterBase())
	local band = { fx:ring(10, "S", false), fx:ring(5, "W", false), fx:ring(5, "A") }
	local spikes, gems = {}, {}
	for i = 1, 8 do
		spikes[i] = fx:dia(i % 2 == 1 and "W" or "S")
		gems[i] = fx:dia("A")
	end
	local runes = {}
	for i = 1, 6 do
		runes[i] = fx:shape("SealOpen")
	end
	local seal = newSeal(fx, 4.2)
	local w0, w1, sh = newWave(fx, "S"), newWave(fx, "W", 5), newShards(fx, 16, 0.7)
	emblem(c, "crown", S + 0.05, 2.75)
	fx:run(2.7, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.casterBase()
		local down = ramp(t, 0.3, S) ^ 1.4
		local v = window(t, 0.28, 2.6, 0.2, 0.4)
		local h = 9.0 - 4.3 * down + 1.3 * ramp(t, 0.85, 1.15)
		local ce = FEET + V(0, h, 0)
		for i = 1, 2 do
			ringPut(band[i], at(ce + V(0, 0.32 * (i - 1), 0)) * yaw(t), 1.35 * v)
		end
		for i = 1, 8 do
			local a = (i - 1) / 8 * TAU + t
			put(spikes[i], at(ce + V(cos(a) * 1.35 * v, 0.75, sin(a) * 1.35 * v)), 0.56 * v, 2.2 * v * (i % 2 == 1 and 1 or 0.65), 0.28 * v)
			put(gems[i], at(ce + V(cos(a) * 1.42 * v, 0.16, sin(a) * 1.42 * v)), 0.28 * v, 0.64 * v, 0.24 * v)
		end
		for i, o in ipairs(runes) do
			local a = (i - 1) / 6 * TAU - 1.8 * t
			local k = window(t, 0.4 + 0.05 * (i - 1), 2.5, 0.12, 0.35)
			put(o, at(FEET + V(cos(a) * 3.2, 2.2 + 0.15 * sin(t * 4 + i), sin(a) * 3.2)) * yaw(pi / 2 - a), 0.95 * k * (1 + 0.4 * bell(t, S, 0.07)))
		end
		ringPut(band[3], at(FEET + V(0, 2.2, 0)) * yaw(t * 1.6), 3.2 * window(t, 0.4, 2.5, 0.15, 0.35))
		seal(t, S, 2.6)
		w0(t, 0.40, FEET, 0.6, 4.5)
		w1(t, S, FEET + V(0, 0.05, 0), 0.8, 6)
		sh(t, S, FEET + V(0, 4.8, 0), 0.7, 0.4)
		return nil
	end)
end

-- 9 Dawn Bell: a great bell tolls three times, rings of sound drop over you, healing climbs
CAST.SecondWind = function(c)
	local tolls = { 0.60, 0.95, 1.30 }
	local fx = newFx(c.casterBase())
	local body = fx:shape("Bell", nil, 0.12)
	local yoke = fx:rod(0.16, "S")
	local halo = { fx:ring(5, "S"), fx:ring(4, "W") }
	local sound = { fx:ring(7, "W", false), fx:ring(7, "S", false), fx:ring(7, "A", false) }
	local climb = { fx:ring(6, "S"), fx:ring(6, "A"), fx:ring(6, "S") }
	local crosses = {}
	for i = 1, 16 do
		local key = i % 2 == 0 and "W" or "A"
		crosses[i] = { fx:rod(0.1, key), fx:rod(0.1, key), random() * TAU, 1.3 + random() * 2.1, random() }
	end
	local seal = newSeal(fx, 5)
	local waves = { newWave(fx, "S"), newWave(fx, "S"), newWave(fx, "S") }
	emblem(c, "bell", tolls[3] + 0.2, 3.1)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		fx.base = c.casterBase()
		local v = window(t, 0.12, 2.05, 0.25, 0.4)
		local swing = 0
		for i, s in ipairs(tolls) do
			swing += 0.5 * (i % 2 == 1 and 1 or -1) * sin(max(0, t - s) * 11) * exp(-max(0, t - s) * 3.5)
		end
		swing -= 0.4 * ramp(t, 0.3, 0.5) * (1 - ramp(t, 0.5, tolls[1]))
		local top = FEET + V(0, 12.6 - 1.2 * ramp(t, 0.12, 0.45), 0)
		put(body, at(top) * rz(swing), 3.6 * v)
		put(yoke, along(top + V(-2.2, 0.45, 0), V(1, 0, 0)), v, 4.4 * v, v)
		for i, o in ipairs(halo) do
			ringPut(o, at(top + V(0, 0.5, 0)) * yaw(t * (0.9 - 1.8 * (i - 1))), (2.9 + 0.4 * (i - 1)) * v)
		end
		for i, s in ipairs(tolls) do
			local u = (t - s) / 0.55
			local on = u >= 0 and u <= 1
			local r = on and (1.8 + 2.4 * sm(u)) * (1 - ramp(u, 0.8, 1)) or 0
			ringPut(sound[i], at(FEET + V(0, on and 8 - 7.6 * sm(u) or 0, 0)), r)
			waves[i](t, s + 0.45, FEET + V(0, 0.05 * (i - 1), 0), 1, 5 + (i - 1), 0.4)
		end
		for i, o in ipairs(climb) do
			local u = (t - 1.45 - 0.2 * (i - 1)) / 0.8
			local r = (u >= 0 and u <= 1) and 2.4 * sin(pi * u) ^ 0.4 or 0
			ringPut(o, at(FEET + V(0, 0.2 + 5.8 * clamp(u, 0, 1), 0)), r)
		end
		for _, cr in ipairs(crosses) do
			local u = (t - (tolls[1] + 0.3 + cr[5] * 1.4)) / 0.9
			local k = (u >= 0 and u <= 1) and sin(pi * u) or 0
			local p = FEET + V(cos(cr[3]) * cr[4], 0.4 + 4.6 * max(0, u), sin(cr[3]) * cr[4])
			put(cr[1], at(p + V(-0.3 * k, 0, 0)) * rz(-pi / 2), k, 0.6 * k, k)
			put(cr[2], at(p + V(0, -0.3 * k, 0)), k, 0.6 * k, k)
		end
		seal(t, tolls[1], 2.8)
		for i, s in ipairs(tolls) do
			c.shake(t, s, 0.2, 0.1)
		end
		return nil
	end)
end

-- 10 Holy Portcullis: four gates drop round you; they stand as long as the shield does
CAST.HoldTheLine = function(c)
	local sk = Config.Skills.HoldTheLine
	local S = 0.35
	local dur = sk.ShieldTime or 8
	local fx = newFx(c.casterBase()) -- rooted: the gates stay where they fell
	local gates, posts, puffs = {}, {}, {}
	for i = 1, 4 do
		gates[i] = fx:shape("Gate", nil, 0.45)
		for _, rec in ipairs(gates[i]) do -- one step darker: the neon bars washed the character out in game
			rec.key = rec.key == "W" and "A" or "R"
		end
		posts[i] = { fx:rod(0.28, "K", 0.1), fx:dia("A") }
		puffs[i] = newShards(fx, 8, 0.8)
	end
	local lockSeal = fx:shape("Seal")
	local seal = newSeal(fx, 5.6)
	local w0, w1 = newWave(fx, "S"), newWave(fx, "A", 12)
	local glint = newWave(fx, "W", 3)
	local R = 4.2
	local broke: number? = nil
	fx:run(S + dur + 0.6, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		if not broke and (t >= S + dur - 0.3 or (t > 0.9 and (c.caster:GetAttribute("Shield") or 0) <= 0)) then
			broke = t
		end
		local last = (broke or (S + dur - 0.3)) + 0.35
		for i, o in ipairs(gates) do
			local a = (i - 1) * pi / 2
			local hit = S + 0.06 * (i - 1)
			local u = ramp(t, hit - 0.16, hit) ^ 2
			local v = window(t, hit - 0.16, last, 0.04, 0.3)
			local p = V(sin(a) * R, 9 * (1 - u) + 0.35 * bell(t, hit + 0.05, 0.04), -cos(a) * R)
			put(o, at(p) * yaw(-a), 7.4 * v, 4.4 * v, 7.4 * v)
			puffs[i](t, hit, V(p.X, 0.3, p.Z), 0.8, 0.4)
		end
		for i, o in ipairs(posts) do
			local a = (i - 1) * pi / 2 + pi / 4
			local k = ramp(t, S + 0.15, S + 0.4)
			local v = window(t, S + 0.15, last, 0.05, 0.3)
			local p = V(sin(a) * R * 1.4, 0, -cos(a) * R * 1.4)
			put(o[1], along(p, UP), v, 5 * k * v, v)
			put(o[2], at(p + V(0, 5 * k + 0.4, 0)), 0.45 * v, 1.3 * v, 0.45 * v)
		end
		local v = window(t, S + 0.28, last, 0.08, 0.3)
		put(lockSeal, at(V(0, 5.6, -R)), 1.5 * v * (1 + 0.5 * bell(t, S + 0.34, 0.06)))
		seal(t, S, last)
		w0(t, S, FEET + V(0, 0.05, 0), 1, 7)
		w1(t, S + 0.12, FEET + V(0, 0.1, 0), 1, 8, 0.55)
		if t < last - 0.6 and t > 0.9 then
			glint((t - 0.95) % 0.65, 0, FEET + V(0, 0.2, 0), 1, 5.8, 0.6)
		else
			glint(-1, 0, FEET, 1, 1)
		end
		c.shake(t, S, 0.45, 0.14)
		return broke ~= nil and t > last or nil
	end)
end

-- 11 Knight's Echo: flip away, a stone knight takes your place, then bursts
CAST.GuardedRetreat = function(c)
	local sk = Config.Skills.GuardedRetreat
	local dur = sk.ShieldTime or 5
	local BOOM = 1.45
	local fx = newFx(c.startBase())
	local helm, chest = fx:shape("Helm"), fx:shape("Chest")
	local pads = { fx:shape("PadL"), fx:shape("PadR") }
	local legs = { fx:shape("Leg"), fx:shape("Leg") }
	local big = fx:shape("Seal")
	local blade = fx:shape("Sword")
	local mark = newSeal(fx, 3.6)
	local w0, w1, w2 = newWave(fx, "S"), newWave(fx, "A", 12), newWave(fx, "W", 5)
	local sh, land = newShards(fx, 30, 1.2), newShards(fx, 10, 0.8)
	local lines = {}
	for i = 1, 9 do
		lines[i] = { fx:rod(0.05, i % 2 == 0 and "A" or "S"), random() * 3.6 - 1.8, 0.8 + random() * 3.8, random() }
	end
	-- two thin bands round the body while the shield pool holds
	local guardFx = newFx()
	local guard = { guardFx:ring(4, "S"), guardFx:ring(4, "A") }
	local broke: number? = nil
	guardFx:run(dur + 0.4, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		if not broke and (t >= dur or (t > 0.9 and (c.caster:GetAttribute("Shield") or 0) <= 0)) then
			broke = t
		end
		local g = ramp(t, 0.6, 0.8) * (1 - (broke and ramp(t, broke, broke + 0.3) or 0))
		local p = V(r.Position.X, footY(c.char), r.Position.Z)
		for i, o in ipairs(guard) do
			ringPut(o, at(p + V(0, 1.2 + (i - 1) * 2.2, 0)) * yaw(t * (i == 1 and 1.5 or -1.8)), 2.2 * g)
		end
		return broke ~= nil and t > broke + 0.35 or nil
	end)
	fx:run(2.1, c.spd, function(t)
		local k = ramp(t, 0.10, 0.2)
		local v = window(t, 0.10, BOOM, 0.05, 0.02)
		local s = 0.95 * v
		local base = V(0, -1.2 * (1 - k), -0.4)
		for i, o in ipairs(legs) do
			put(o, at(base + V(-0.55 + 1.1 * (i - 1), 0, 0)), s)
		end
		local top = base + V(0, 4, 0)
		put(chest, at(top), s * 0.85, s * 0.8, s * 0.85)
		put(helm, at(top + V(0, 1.15, 0)), s * 0.9)
		for i, o in ipairs(pads) do
			put(o, at(top + V(i == 1 and -1.35 or 1.35, 0.05, 0)), s * 0.85)
		end
		put(big, at(base + V(0, 2.6, -1.5)), 2.3 * v)
		put(blade, frame(base + V(1.9, 3.7, -0.2), -UP, V(0, 0, 1)), 3.9 * v)
		mark(t, 0.14, BOOM + 0.1, FEET)
		w0(t, 0.18, FEET + V(0, 0.05, 0), 0.8, 5)
		w1(t, 0.58, V(0, 0.2, 7.5), 0.6, 4)
		w2(t, BOOM, V(0, 0.3, -0.4), 1, 6.5)
		sh(t, BOOM, V(0, 2.6, -0.4), 1.2)
		land(t, 0.58, V(0, 0.4, 7.5), 0.8)
		for _, l in ipairs(lines) do
			local a = 0.14 + l[4] * 0.22
			local q = window(t, a, a + 0.3, 0.03, 0.18)
			put(l[1], along(V(l[2], l[3], 0.8 + 4 * l[4]), V(0, 0, 1)), q, 2.8 * q, q)
		end
		c.shake(t, BOOM, 0.3, 0.1)
		return nil
	end)
end

-- ===================================================================== thin signs that live as long as the buff does
local AURA = {
	{ attr = "SwsBulwarkUntil", build = function(fx)
		local plates = { fx:shape("Seal", nil, 0.35), fx:shape("Seal", nil, 0.35) }
		return function(t, p)
			for i, o in ipairs(plates) do
				local a = i * pi + t * 1.2
				put(o, at(p + V(sin(a) * 2.6, 2.2, cos(a) * 2.6)) * yaw(a), 0.6)
			end
		end
	end },
	{ attr = "SwsOathUntil", build = function(fx)
		local rr = fx:ring(5, "S")
		local pins = {}
		for i = 1, 4 do
			pins[i] = fx:dia(i % 2 == 0 and "W" or "A")
		end
		return function(t, p)
			ringPut(rr, at(p + V(0, 0.1, 0)) * yaw(t * 0.5), 2.4)
			for i, o in ipairs(pins) do
				local a = i / 4 * TAU + t * 0.5
				put(o, at(p + V(cos(a) * 2.4, 0.7, sin(a) * 2.4)), 0.3, 1.1, 0.3)
			end
		end
	end },
	{ attr = "SwsWindUntil", build = function(fx)
		local list = {}
		for i = 1, 6 do
			list[i] = fx:dia(i % 2 == 0 and "W" or "A")
		end
		return function(t, p)
			for i, o in ipairs(list) do
				local u = (t * 0.45 + i / 6) % 1
				local a = i / 6 * TAU + t * 0.6
				local s = sin(pi * u)
				put(o, at(p + V(cos(a) * 1.9, 0.2 + 5 * u, sin(a) * 1.9)), 0.24 * s, 0.68 * s, 0.24 * s)
			end
		end
	end },
}
local auras: { [string]: any } = {}
RunService.RenderStepped:Connect(function()
	local now = workspace:GetServerTimeNow()
	for _, pl in ipairs(Players:GetPlayers()) do
		local char = pl.Character
		for _, a in ipairs(AURA) do
			local key = pl.Name .. a.attr
			local live = auras[key]
			local on = char ~= nil and rootOf(char) ~= nil and pl:GetAttribute("Weapon") == "SwordShield" and (pl:GetAttribute(a.attr) or 0) > now
			if on and not live then
				local fx = newFx()
				live = { fx = fx, step = a.build(fx), t0 = os.clock() }
				auras[key] = live
			elseif live and not on then
				live.fx:destroy()
				auras[key] = nil
				live = nil
			end
			if live and char then
				local r = rootOf(char) :: BasePart
				live.step(os.clock() - live.t0, V(r.Position.X, footY(char), r.Position.Z))
			end
		end
	end
end)

-- ===================================================================== events
Remotes:WaitForChild("SkillFX").OnClientEvent:Connect(function(caster: Player, id: string, pos: Vector3?, _dir: Vector3?, extra: any)
	if typeof(id) ~= "string" or not caster then
		return
	end
	local base = id:match("^(.+)Cast$")
	local s = Config.Skills[base or id]
	if not s or s.Weapon ~= "SwordShield" or not s.Move then
		return
	end
	local ok, err = pcall(function()
		local char = caster.Character
		if base then
			if not (char and rootOf(char)) then
				return
			end
			local spd = type(extra) == "table" and extra.Speed or 1
			WeaponMoves.Play(char, s.Move, spd)
			if CAST[base] then
				CAST[base](newCtx(caster, char, s.Range or s.Reach or 11, spd, NEARS[base] or 6))
			end
			return
		end
		-- a damage beat landed (server)
		extra = type(extra) == "table" and extra or {}
		local c = STATE[caster]
		local beat = extra.beat or 1
		local last = beat >= (s.HitShares and #s.HitShares or 1)
		if c and extra.target then
			c.target = extra.target
		end
		local models = type(extra.hits) == "table" and extra.hits or (extra.target and { extra.target } or {})
		if c and id == "Consecration" and beat == 1 then
			c.hits = models
		end
		for i, m in ipairs(models) do
			if i > 8 or not rootOf(m) then
				continue
			end
			if s.StunDuration and beat == 1 then
				stunMarks(m, s.StunDuration, 0.1)
			end
			if s.DotTime and last then
				burnMarks(m, s.DotTime)
			end
			if (id == "SanctifiedCleave" or id == "BastionSlam") and pos then
				impact(m, pos, id == "BastionSlam" and 1.1 or 0.9)
			end
		end
	end)
	if not ok then
		warn("[SwsJudge] " .. id .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC 3-hit: flat sweep | shield rim hook | hop and cross cut
Remotes:WaitForChild("AttackFX").OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	local char = attacker.Character
	if weaponName ~= "SwordShield" or not (char and rootOf(char)) then
		return
	end
	local n = step or 1
	local key = Config.Weapons.SwordShield.Combo[n]
	local a = key and Config.Animations[key]
	if not a then
		return
	end
	local spd = a.Speed * (speedMult or 1)
	local S = a.StrikeAt - (a.StartAt or 0)
	local r0 = rootOf(char) :: BasePart
	local tr = rootOf(target)
	local near = tr ~= nil and (tr.Position - r0.Position).Magnitude < 12
	local f = near and flat((tr :: BasePart).Position - r0.Position) or flat(r0.CFrame.LookVector)
	local rot = CFrame.lookAt(ZERO, f)
	local fx = newFx()
	local trail = newTrail(fx, char)
	local cuts = {}
	local sh = newShards(fx, n == 3 and 18 or 9, n == 3 and 1.0 or 0.75)
	if n == 1 then
		cuts[1] = newCut(fx, "CresA")
	elseif n == 2 then
		cuts[1] = newCut(fx, "CresB")
	else
		cuts[1], cuts[2] = newCut(fx, "CresC"), newCut(fx, "CresC")
	end
	local print_ = n == 2 and fx:shape("SealOpen") or nil
	local cross = n == 3 and { fx:rod(0.22, "W"), fx:rod(0.22, "A") } or nil
	local wave = n == 3 and newWave(fx, "S") or nil
	local own = attacker == player
	local shaken = false
	local hitAt: Vector3? = nil
	fx:run(S + 0.55, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local p = V(r.Position.X, footY(char), r.Position.Z)
		local live = rootOf(target)
		if not hitAt and t >= S then
			if near and live then
				hitAt = live.Position - f * 0.9
			else
				hitAt = p + f * 5 + V(0, 3, 0)
			end
		end
		fx.base = CFrame.identity
		trail(t >= S - 0.1 and t <= S + 0.1)
		-- the cuts sit in front of the swordsman (preview: 3.6 studs forward, 3.2 up)
		fx.base = CFrame.new(p) * rot
		local c = V(0, 3.2, -3.6)
		if n == 1 then
			cuts[1](t, S, at(c) * rx(-1.35) * rz(0.25), 5.0, 1.2)
		elseif n == 2 then
			cuts[1](t, S, at(c + V(0, 0.4, -0.6)) * yaw(pi / 2) * rz(0.2), 3.6, -1.4)
		else
			cuts[1](t, S, at(c) * rz(0.7), 4.6, 1.0)
			cuts[2](t, S + 0.03, at(c) * rz(-0.7), 4.6, -1.0)
		end
		if hitAt then
			fx.base = CFrame.new(hitAt) * rot
			if print_ then
				local v = window(t, S, S + 0.32, 0.03, 0.18)
				put(print_, at(V(0, 0.5 + 1.2 * ramp(t, S, S + 0.28), 0.4)), (1 + ramp(t, S, S + 0.14)) * v)
			end
			sh(t, S, ZERO, n < 3 and 0.7 or 1.1)
			if cross and wave then
				local g = V(hitAt.X, p.Y, hitAt.Z)
				fx.base = CFrame.new(g + f * 0.9) * rot
				local k = ramp(t, S, S + 0.1)
				local w = window(t, S, S + 0.45, 0.02, 0.25)
				for j, o in ipairs(cross) do
					local ang = pi / 4 + (j - 1) * pi / 2
					local d = V(cos(ang), 0, sin(ang))
					put(o, along(V(0, 0.2, 0) - d * (3.6 * k), d), w, w > 0 and 7.2 * k or 0, w * 0.3)
				end
				wave(t, S + 0.02, V(0, 0.24, 0), 0.5, 4.6)
			end
			if own and near and not shaken then
				shaken = true
				if n == 3 then
					shake(0.35, 0.1)
				end
			end
		end
		return nil
	end)
end)
