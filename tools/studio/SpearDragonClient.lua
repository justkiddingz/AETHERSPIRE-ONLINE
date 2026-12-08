-- SPEAR "THUNDER DRAGON" effects (user 2026-12-08: black + gold lightning dragon, "ไม่ต้องแก้แล้ว"). Port of the approved Blender
-- preview Assets/Blender/scripts/spear_dragon_all.py: same shapes, same paths, same timings. Replaces SpearReworkClient (disabled).
-- This script also plays the spear skill moves. Meshes: Assets.FX.SpearDragonFX (spear_dragon_kit.py).
-- Preview space -> game: x right, y = height above the ground, z NEGATIVE = forward.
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
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("SpearDragonFX")
local V = Vector3.new
local sin, cos, pi, exp, clamp, random, floor, max, min = math.sin, math.cos, math.pi, math.exp, math.clamp, math.random, math.floor, math.max, math.min
local TAU = pi * 2
local TIP = 5.13
local UP = V(0, 1, 0)
local FW = V(0, 0, -1)

-- Neon blooms in game: darker than the Blender preview
local COLOR = { K = Color3.fromRGB(14, 12, 9), G = Color3.fromRGB(204, 142, 8), P = Color3.fromRGB(235, 208, 112) }
local BODY_GOLD = Color3.fromRGB(190, 130, 6) -- the dragon itself, a shade dimmer than the sparks

local folder = Instance.new("Folder")
folder.Name = "SpearDragonLive"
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
local function bell(t: number, c: number, w: number): number
	return exp(-((t - c) / w) ^ 2)
end
local function unit(v: Vector3, fb: Vector3?): Vector3
	return v.Magnitude > 0.001 and v.Unit or (fb or FW)
end
local function flat(v: Vector3): Vector3
	return unit(V(v.X, 0, v.Z))
end
local function frame(p: Vector3, d: Vector3): CFrame -- +Y along d, +Z up
	local y = unit(d)
	local u = math.abs(y.Y) < 0.93 and UP or V(0, 0, 1)
	local z = unit(u - y * u:Dot(y), V(1, 0, 0))
	return CFrame.fromMatrix(p, y:Cross(z), y, z)
end
local function along(p: Vector3, d: Vector3, spin: number?): CFrame -- +Y follows d
	local y = unit(d, UP)
	local x = math.abs(y.Y) < 0.9 and UP:Cross(y).Unit or y:Cross(V(0, 0, 1)).Unit
	return CFrame.fromMatrix(p, x, y) * CFrame.Angles(0, spin or 0, 0)
end
local function yaw(p: Vector3, a: number?): CFrame
	return CFrame.new(p) * CFrame.Angles(0, a or 0, 0)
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
local function spearOf(char: Model): (Vector3, Vector3)
	local wv = char:FindFirstChild("WeaponVisual")
	local g = wv and wv:FindFirstChild("Grip")
	if g and g:IsA("BasePart") then
		return g.Position, g.CFrame.UpVector
	end
	local r = rootOf(char) :: BasePart
	return r.Position, r.CFrame.LookVector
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

local function pulse(p: Vector3, bright: number, range: number, dur: number)
	local a = Instance.new("Part")
	a.Anchored, a.CanCollide, a.CanQuery, a.CanTouch, a.Transparency, a.Size = true, false, false, false, 1, V(0.2, 0.2, 0.2)
	a.Position = p
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range = COLOR.G, bright, range
	l.Parent = a
	a.Parent = folder
	game:GetService("TweenService"):Create(l, TweenInfo.new(dur), { Brightness = 0 }):Play()
	game:GetService("Debris"):AddItem(a, dur)
end

-- ===================================================================== parts (created the first time they are shown)
local Fx = {}
Fx.__index = Fx

local function newFx()
	return setmetatable({ parts = {}, alive = true }, Fx)
end

-- a shape = one record per colour mesh of the kit: name_K / name_G / name_P
function Fx:shape(name: string, noTop: boolean?, tr: number?)
	local list = {}
	for _, key in ipairs({ "K", "G", "P" }) do
		local t = KIT:FindFirstChild(name .. "_" .. key) :: BasePart?
		if t then
			table.insert(list, { t = t, key = key, size = t.Size, off = t:GetAttribute("Off") or Vector3.zero, tr = tr or 0, noTop = noTop, fx = self })
		end
	end
	return list
end

local function make(rec): BasePart
	local p = rec.t:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = (rec.noTop and rec.key == "G") and BODY_GOLD or COLOR[rec.key]
	p.Material = rec.key == "K" and Enum.Material.SmoothPlastic or Enum.Material.Neon
	if rec.noTop then
		p:SetAttribute("NoTop", true)
	end
	p.Parent = folder
	table.insert(rec.fx.parts, p)
	rec.p = p
	return p
end

local function put(shape, cf: CFrame, sx: number, sy: number?, sz: number?)
	local y, z = sy or sx, sz or sx
	local hide = min(sx, y, z) < 0.02
	local s = V(sx, y, z)
	for _, rec in ipairs(shape) do
		local p = rec.p
		if hide or not rec.fx.alive then
			if p then
				p.Transparency = 1
			end
			continue
		end
		p = p or make(rec)
		p.Size = rec.size * s
		p.CFrame = cf * CFrame.new(rec.off * s)
		p.Transparency = rec.tr
	end
end

function Fx:destroy()
	self.alive = false
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
	table.clear(self.parts)
end

function Fx:run(dur: number, speed: number, step: (number) -> (boolean?))
	local t0 = os.clock()
	speed /= workspace:GetAttribute("SpearFXSlow") or 1 -- DEV: slow motion for screenshots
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
			warn("[SpearDragon] " .. tostring(stop))
			finish()
		elseif stop then
			finish()
		end
	end)
end

-- ===================================================================== flight paths
local function polyline(points: { Vector3 })
	local n = #points
	local pts = { points[1] * 2 - points[2] }
	for _, p in ipairs(points) do
		table.insert(pts, p)
	end
	table.insert(pts, points[n] * 2 - points[n - 1])
	local fine = {}
	for i = 2, #pts - 2 do
		local p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
		for j = 0, 9 do
			local t = j / 10
			table.insert(fine, 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ^ 3))
		end
	end
	table.insert(fine, pts[#pts - 1])
	local dist = { 0 }
	for i = 2, #fine do
		dist[i] = dist[i - 1] + (fine[i] - fine[i - 1]).Magnitude
	end
	local total = dist[#dist]
	local path = { length = total }
	function path.at(u: number): Vector3
		if u <= 0 then
			return fine[1] + unit(fine[1] - fine[2]) * -u
		end
		if u >= total then
			return fine[#fine] + unit(fine[#fine] - fine[#fine - 1]) * (u - total)
		end
		local lo, hi = 1, #dist
		while hi - lo > 1 do
			local mid = (lo + hi) // 2
			if dist[mid] <= u then
				lo = mid
			else
				hi = mid
			end
		end
		return fine[lo]:Lerp(fine[hi], (u - dist[lo]) / max(1e-6, dist[hi] - dist[lo]))
	end
	return path
end

local function helixPoints(base: Vector3, axis: Vector3, r0: number, r1: number, length: number, turns: number, n: number, phase: number)
	local M = frame(base, axis)
	local out = {}
	for k = 0, n do
		local a, r = phase + k / n * turns * TAU, r0 + (r1 - r0) * k / n
		out[k + 1] = M * V(cos(a) * r, length * k / n, sin(a) * r)
	end
	return out
end

-- ===================================================================== THE DRAGON
local Dragon = {}
Dragon.__index = Dragon

local function newDragon(fx, n: number, claws: boolean?, boost: number?, wave: number?)
	local d = setmetatable({ n = n, boost = boost or 1.7, wave = wave or 0.75 }, Dragon)
	d.head, d.jaw, d.tail = fx:shape("Head", true), fx:shape("Jaw", true), fx:shape("Tail", true)
	d.seg = {}
	for i = 1, n do
		d.seg[i] = fx:shape(i % 2 == 1 and "Seg" or "Seg2", true)
	end
	d.claws = {}
	if claws ~= false then
		for _, k in ipairs({ 3, floor(n * 0.62) + 1 }) do
			table.insert(d.claws, { k, fx:shape("ClawL", true), fx:shape("ClawR", true) })
		end
	end
	return d
end

-- u = how far along the path the head is; size; vis 0..1; jaw 0..1; lead = forced head direction
function Dragon:play(path, u: number, size: number, vis: number?, jaw: number?, lead: Vector3?)
	vis = vis or 1
	jaw = jaw or 0.3
	size *= self.boost
	local function wavy(x: number): Vector3
		local q = path.at(x)
		local back = max(0, u - x)
		local amp = self.wave * size * min(1, back / (3 * size + 0.1))
		if amp <= 0.001 then
			return q
		end
		local e = unit(path.at(x + 0.15) - path.at(x - 0.15))
		local side = unit(e:Cross(math.abs(e.Y) < 0.9 and UP or V(0, 0, 1)), V(1, 0, 0))
		local up = unit(side:Cross(e), UP)
		local ph = back / (size * 1.25) - u * 0.35
		return q + up * sin(ph) * amp + side * cos(ph) * amp * 0.8
	end
	local function atU(x: number): CFrame
		return frame(wavy(x), wavy(x + 0.15) - wavy(x - 0.15))
	end
	local hidden = vis < 0.02 or u <= 0
	local M = atU(max(u, 0))
	if lead then
		M = frame(M.Position, lead)
	end
	local s = hidden and 0 or size * vis
	put(self.head, M, s * 1.35)
	put(self.jaw, M * CFrame.new(0, -0.2, -0.03) * CFrame.Angles(-0.8 * jaw, 0, 0), s * 1.35)
	local gap = 0.92 * size
	local centres = {}
	for i, o in ipairs(self.seg) do
		local k = (i - 1) / self.n
		local x = u - 0.95 * size - (i - 1) * gap
		local r = size * (1.08 - 0.62 * k) * vis
		if hidden or x <= 0 then
			put(o, M, 0)
		else
			local Mi = atU(x)
			centres[i] = { Mi, r }
			put(o, Mi, r, vis > 0.12 and size * 0.78 or 0, r)
		end
	end
	for _, c in ipairs(self.claws) do
		local seg = centres[c[1]]
		for j = 2, 3 do
			if seg then
				put(c[j], seg[1], seg[2])
			else
				put(c[j], M, 0)
			end
		end
	end
	local x = u - 0.95 * size - self.n * gap + 0.3 * size
	if hidden or x <= 0 then
		put(self.tail, M, 0)
	else
		put(self.tail, atU(x), size * 0.55 * vis)
	end
end

function Dragon:hide()
	self:play({ at = function()
		return Vector3.zero
	end }, 0, 1, 0)
end

-- ===================================================================== lightning
local boltSeed = 0
local function newBolt(fx, thick: number?)
	boltSeed += 1
	local shape = fx:shape("Bolt" .. (boltSeed % 3 + 1))
	local thickness, phase = thick or 1, boltSeed * 1.7
	return function(t: number, t0: number, t1: number, a: Vector3, b: Vector3, w: number?)
		local d = b - a
		local len = d.Magnitude
		if t < t0 or t >= t1 or len < 0.05 then
			put(shape, CFrame.identity, 0)
			return
		end
		local k = ramp(t, t0, t0 + 0.04)
		local s = (w or 1) * thickness * (1 - 0.65 * ramp(t, t0 + (t1 - t0) * 0.4, t1))
		local ww = s * max(1, min(4, len * 0.55))
		-- turning about its own axis 30 times a second = the flicker
		put(shape, along(a, d, phase + floor(t * 30) * 2.3), ww, len * (0.35 + 0.65 * k), ww)
	end
end

-- a bolt from the sky + a burst and a ring where it lands
local function newStrike(fx, size: number)
	local b1, b2 = newBolt(fx, 1.3), newBolt(fx, 0.8)
	local star, core, rim = fx:shape("Burst"), fx:shape("Burst"), fx:shape("RingWide")
	return function(t: number, t0: number, p: Vector3, height: number?)
		local h = height or 14
		local top = p + V(1.5 * size, h, -1)
		b1(t, t0 - 0.03, t0 + 0.16, top, p, size)
		b2(t, t0 + 0.02, t0 + 0.22, top + V(-3, -2, 2), p, size)
		local on = t >= t0 and t < t0 + 0.4
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and size * (1 - ramp(t, t0 + 0.1, t0 + 0.3)) * (0.4 + 0.6 * k) or 0
		put(star, CFrame.new(p + V(0, 0.12, 0)), 2.4 * s, s > 0 and 1 or 0, 2.4 * s)
		put(core, yaw(p + V(0, 0.18, 0), 0.5), 1.2 * s, s > 0 and 1 or 0, 1.2 * s)
		local r = on and size * (0.6 + 3.4 * ramp(t, t0, t0 + 0.3)) * (1 - ramp(t, t0 + 0.22, t0 + 0.38)) or 0
		put(rim, CFrame.new(p + V(0, 0.1, 0)), r, r > 0 and 1 or 0, r)
	end
end

-- lightning running along the ground
local function newCracks(fx, n: number, length: number, ang0: number?)
	local list = {}
	for i = 1, n do
		list[i] = { newBolt(fx, 1), (ang0 or 0) + (i - 1) / n * TAU + (random() - 0.5) * 0.4, length * (0.75 + 0.25 * random()) }
	end
	return function(t: number, t0: number, c: Vector3, life: number?)
		for i, b in ipairs(list) do
			local k = 0.35 + 0.65 * ramp(t, t0, t0 + 0.16)
			b[1](t, t0 + 0.004 * i, t0 + (life or 0.7), c, c + V(cos(b[2]) * b[3] * k, 0.05, sin(b[2]) * b[3] * k), 0.8)
		end
	end
end

local function newFang(fx, length: number, width: number?)
	local shape = fx:shape("Fang")
	local wide = (width or 0.3) / 0.06
	return function(t: number, t0: number, p: Vector3, d: Vector3, life: number?)
		local l = life or 0.28
		local s = (t >= t0 and t < t0 + l) and ramp(t, t0, t0 + 0.05) * (1 - ramp(t, t0 + l * 0.55, t0 + l)) or 0
		put(shape, frame(p, d), s * wide, s > 0 and length * (0.4 + 0.6 * ramp(t, t0, t0 + 0.08)) or 0, s * length)
	end
end

-- flash + ring across the thrust
local function newHit(fx, size: number)
	local a, b, r = fx:shape("Burst"), fx:shape("Burst"), fx:shape("RingWide")
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		local on = t >= t0 and t < t0 + 0.35
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) or 0
		put(a, along(p, d, t), 2.0 * size * s)
		put(b, along(p - unit(d) * 0.3, d, -t), 2.6 * size * s)
		local rr = on and (0.5 + 2.5 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * size or 0
		put(r, along(p, d), rr, min(rr, 1.5), rr)
	end
end

local function ringAt(shape, cf: CFrame, r: number)
	put(shape, cf, r, r > 0 and 1 or 0, r)
end

-- ghost copies of the character (dashes)
local function afterimage(char: Model, life: number)
	local made = {}
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") and d.Transparency < 0.9 and d.Name ~= "HumanoidRootPart" and d.Name ~= "Grip" then
			local ok, c = pcall(function()
				d.Archivable = true
				return d:Clone()
			end)
			if ok and c then
				for _, ch in ipairs(c:GetChildren()) do
					if not ch:IsA("SpecialMesh") then
						ch:Destroy()
					end
				end
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
				c.Material, c.Color, c.Transparency = Enum.Material.Neon, Color3.fromRGB(150, 100, 6), 0.7
				pcall(function()
					(c :: any).TextureID = ""
				end)
				c.CFrame = d.CFrame
				c:SetAttribute("NoTop", true)
				c.Parent = folder
				table.insert(made, c)
			end
		end
	end
	for _, c in ipairs(made) do
		game:GetService("TweenService"):Create(c, TweenInfo.new(life), { Transparency = 1 }):Play()
		game:GetService("Debris"):AddItem(c, life)
	end
end

-- buff emblem: always parallel to the screen, above the head
local function newEmblem(fx, symbol: string)
	local parts = { { fx:shape("EmDisc", true), 0 }, { fx:shape("EmRing", true), 0 }, { fx:shape("EmArcA", true), -2 }, { fx:shape("EmArcB", true), -2 } }
	local extra = symbol == "Mark" and { "SymMark", "SymMarkCore" } or symbol == "Banner" and { "SymBanner", "SymBannerCore" } or { "SymStorm", "SymStormEyes", "SymStormCore" }
	for _, n in ipairs(extra) do
		table.insert(parts, { fx:shape(n, true), 0 })
	end
	return function(t: number, t0: number, t1: number, p: Vector3)
		local v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * bell(t, t0 + 0.12, 0.08))
		local cc = camera.CFrame
		local base = CFrame.fromMatrix(p + V(0, 10.5, 0), cc.RightVector, cc.UpVector)
		for _, e in ipairs(parts) do
			put(e[1], base * CFrame.Angles(0, 0, e[2] * t), v * 0.85, v * 0.85, v > 0.02 and 0.85 or 0)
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
	c.base = CFrame.lookAt(feet(char) - V(0, 0.12, 0), feet(char) - V(0, 0.12, 0) + c.dir)
	function c.w(x: number, h: number, z: number): Vector3 -- relative to where the cast began
		return c.base:PointToWorldSpace(V(x, h, z))
	end
	function c.look() -- follow the target while it lives
		local live = rootOf(c.target)
		if live then
			c.hitP = live.Position
		elseif not c.hitP then
			c.hitP = c.w(0, 3, -7)
		end
		if not c.gy then
			c.gy = ground(c.hitP)
		end
		c.T = CFrame.new(V(c.hitP.X, c.gy, c.hitP.Z)) * c.base.Rotation
		c.D = max(3, (V(c.hitP.X, 0, c.hitP.Z) - V(c.base.X, 0, c.base.Z)).Magnitude)
		return live ~= nil
	end
	c.look()
	function c.t(x: number, h: number, z: number): Vector3 -- relative to the target's ground
		return c.T:PointToWorldSpace(V(x, h, z))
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

local function ghosts(c, t: number, times: { number })
	for _, when in ipairs(times) do
		if t >= when and not c["g" .. when] then
			c["g" .. when] = true
			afterimage(c.char, 0.28)
		end
	end
end

local CAST = {}

-- ===================================================================== 1 Dragon Pierce
CAST.GaleLunge = function(c)
	local S1, S2, S3, FIN = 0.28, 0.40, 0.52, 0.84
	local fx = newFx()
	local fly, rise = newDragon(fx, 18), newDragon(fx, 22)
	local jabs = { newHit(fx, 0.6), newHit(fx, 0.6), newHit(fx, 0.7) }
	local fangs = { newFang(fx, 7, 0.35), newFang(fx, 7, 0.35), newFang(fx, 7, 0.35) }
	local bolts = {}
	for i = 1, 9 do
		bolts[i] = newBolt(fx, 0.9)
	end
	local lines = {}
	for i = 1, 10 do
		lines[i] = { newFang(fx, 4, 0.12), (random() - 0.5) * 4.4, (random() - 0.5) * 4.2, random() }
	end
	local sky, crack = newStrike(fx, 1.3), newCracks(fx, 8, 5)
	local flyPath, upPath
	fx:run(2.0, c.spd, function(t)
		c.look()
		local hp = c.t(0, 3.2, 0)
		flyPath = flyPath or polyline({ c.w(0.6, 2.2, 1), c.w(-1.3, 3.8, -c.D * 0.25), c.w(1.2, 3, -c.D * 0.6), c.t(0, 3.1, -0.5), c.t(-0.6, 5, -5) })
		fly:play(flyPath, flyPath.length * (0.05 + 1.02 * ramp(t, 0.03, 0.36)), 0.8, window(t, 0.02, 0.62, 0.05, 0.16), 1 - ramp(t, S1 - 0.03, S1 + 0.05))
		for _, l in ipairs(lines) do
			local born = 0.05 + l[4] * 0.18
			l[1](t, born, c.w(l[2], 3 + l[3], -3 - (c.D - 4) * ramp(t, born, born + 0.2)), c.dir, 0.2)
		end
		for i, s in ipairs({ S1, S2, S3 }) do
			jabs[i](t, s, hp + V(0, ({ 0, 0.8, -0.6 })[i], 0), c.dir)
			fangs[i](t, s, hp, c.T:VectorToWorldSpace(V(({ 0.9, -0.9, 0.2 })[i], ({ 0.4, 0.5, 1 })[i], -0.2)))
			for j = 1, 3 do
				local a = (j - 1) * 2.1 + (i - 1) * 1.3
				bolts[(i - 1) * 3 + j](t, s, s + 0.16, hp, hp + c.T:VectorToWorldSpace(V(cos(a) * 3, sin(a) * 2.6, 0)), 0.5)
			end
			if rootOf(c.target) then
				c.shake(t, s, 0.18, 0.08)
			end
		end
		upPath = upPath or (t > FIN - 0.25 and polyline({ c.t(0.8, 0.2, 3), c.t(-1.8, 1.8, 0.4), c.t(0, 3, -1.7), c.t(1.7, 4.6, 0.2), c.t(0, 6.4, 1), c.t(-0.6, 10.5, -0.5), c.t(0.2, 16, -1) }) or nil)
		if upPath then
			rise:play(upPath, upPath.length * 1.15 * ramp(t, FIN - 0.2, FIN + 0.55), 1.05, window(t, FIN - 0.2, FIN + 0.8, 0.05, 0.22), 0.9)
		end
		sky(t, FIN + 0.02, c.t(0, 0.1, 0), 15)
		crack(t, FIN + 0.02, c.t(0, 0.15, 0))
		c.shake(t, FIN, 0.55, 0.14)
		ghosts(c, t, { 0.1, 0.16, 0.22 })
		return nil
	end)
end

-- ===================================================================== 2 Dragon Circle
CAST.CycloneSweep = function(c)
	local S = { 0.62, 0.86, 1.10 }
	local FIN = 1.38
	local fx = newFx()
	local dr, little = newDragon(fx, 30), newDragon(fx, 10, false)
	local arcs = {}
	for i = 1, 30 do
		arcs[i] = newBolt(fx, 0.9)
	end
	local rim = { fx:shape("Ring"), fx:shape("RingThin") }
	local fin = newCracks(fx, 14, 11)
	local pillars = {}
	for i = 1, 8 do
		pillars[i] = newStrike(fx, 1)
	end
	local pts, small = {}, {}
	for k = 0, 24 do
		local a, r, h = k / 24 * TAU * 2.4, 4 + 5.5 * k / 24, 5.6 - 3.2 * k / 24
		pts[k + 1] = c.w(cos(-a) * r, h, sin(-a) * r)
	end
	for k = 0, 8 do
		small[k + 1] = c.w(cos(-k / 8 * TAU) * 2.2, 7.4, sin(-k / 8 * TAU) * 2.2)
	end
	local path, headPath = polyline(pts), polyline(small)
	fx:run(2.3, c.spd, function(t)
		local p = feet(c.char)
		dr:play(path, path.length * ramp(t, 0.34, FIN + 0.22), 1.05, window(t, 0.34, FIN + 0.5, 0.1, 0.2), 0.7)
		little:play(headPath, headPath.length * ramp(t, 0.12, 0.8) * 1.2, 0.45, window(t, 0.12, 0.9, 0.08, 0.2))
		for i, s in ipairs(S) do
			local r = 5 + 2.5 * (i - 1)
			for j = 0, 9 do
				local a0, a1 = j / 10 * TAU + i, (j + 1) / 10 * TAU + i
				arcs[(i - 1) * 10 + j + 1](t, s, s + 0.18, p + V(cos(a0) * r, 2.5, sin(a0) * r), p + V(cos(a1) * r, 2.5, sin(a1) * r), 0.6)
			end
			c.shake(t, s, 0.2, 0.08)
		end
		for i, o in ipairs(rim) do
			local r = 11 * ramp(t, 0.4, 0.7) * (1 - ramp(t, FIN + 0.5, FIN + 0.8)) * (1 - 0.1 * (i - 1))
			ringAt(o, yaw(p + V(0, 0.05 * i, 0), t * (2 - 4 * (i - 1))), r)
		end
		fin(t, FIN, p, 0.8)
		for i, s in ipairs(pillars) do
			local a = (i - 1) / 8 * TAU + 0.4
			s(t, FIN + 0.015 * (i - 1), p + V(cos(a) * 10, 0, sin(a) * 10), 12)
		end
		c.shake(t, FIN, 0.6, 0.15)
		return nil
	end)
end

-- ===================================================================== 3 Heaven Nail
CAST.PinningThrust = function(c)
	local S = { 0.36, 0.52, 0.68 }
	local FIN = 1.12
	local fx = newFx()
	local hits = { newHit(fx, 0.5), newHit(fx, 0.5), newHit(fx, 0.5) }
	local nails = {}
	for i = 1, 3 do
		nails[i] = { (i - 1) / 3 * TAU + 0.5, newFang(fx, 6.5, 0.7), newStrike(fx, 0.6) }
	end
	local web = {}
	for j = 1, 9 do
		web[j] = newBolt(fx, 1)
	end
	local dive = newDragon(fx, 24)
	local big, crack = newStrike(fx, 1.4), newCracks(fx, 12, 7)
	local blade = fx:shape("Nail")
	local path
	fx:run(2.2, c.spd, function(t)
		c.look()
		local hp = c.t(0, 3, 0)
		local feetAt = {}
		for i, n in ipairs(nails) do
			feetAt[i] = c.t(cos(n[1]) * 3, 0.1, sin(n[1]) * 3)
		end
		for i, s in ipairs(S) do
			hits[i](t, s, hp, c.dir)
			nails[i][2](t, s, feetAt[i] + V(0, 3, 0), (c.t(0, 0.1, 0) - feetAt[i]) * 0.15 - UP, FIN + 0.55 - s)
			nails[i][3](t, s, feetAt[i], 12)
			c.shake(t, s, 0.18, 0.08)
		end
		local on = window(t, S[3], FIN + 0.5, 0.05, 0.2)
		for j = 0, 8 do
			local i = j % 3 + 1
			local h = V(0, 1 + 1.8 * (j // 3), 0)
			web[j + 1](t, S[3] + 0.02 * j, FIN + 0.5, feetAt[i] + h, feetAt[i % 3 + 1] + h, 0.55 * on)
		end
		path = path or polyline({ c.t(-3, 13, 8), c.t(2.2, 15, 3), c.t(-1.5, 12, -2), c.t(0.4, 8.5, 0.8), c.t(0, 3.6, 0), c.t(0, 0.6, -2.5) })
		dive:play(path, path.length * (0.1 + 0.9 * ramp(t, 0.72, FIN + 0.02)), 0.82, window(t, 0.72, FIN + 0.42, 0.1, 0.25), 1 - 0.6 * ramp(t, FIN - 0.04, FIN + 0.04))
		local v = window(t, FIN - 0.03, FIN + 0.75, 0.03, 0.25)
		put(blade, CFrame.new(c.t(0, 0.1, 0)) * c.base.Rotation, 1.25 * v)
		big(t, FIN, c.t(0, 0.15, 0), 18)
		crack(t, FIN, c.t(0, 0.15, 0), 0.8)
		if t >= FIN and not c.boom then
			c.boom = true
			pulse(hp, 4, 22, 0.5)
		end
		c.shake(t, FIN, 0.8, 0.18)
		return nil
	end)
end

-- ===================================================================== 4 Dragon Fangs
CAST.RazorGale = function(c)
	local strikes = { 0.40, 0.52, 0.64, 0.76 }
	local S = 1.08
	local angles = { -30, 26, -12, 14 }
	local fx = newFx()
	local minis, muzzle = {}, {}
	for i = 1, 4 do
		minis[i] = newDragon(fx, 8, false, 1.5)
		muzzle[i] = newHit(fx, 0.35)
	end
	local great = newDragon(fx, 24)
	local fan = {}
	for i = 1, 6 do
		fan[i] = newFang(fx, 9, 0.25)
	end
	local ends = {}
	for i, x in ipairs({ -5, 0, 5 }) do
		ends[i] = { x, newStrike(fx, 0.9), newCracks(fx, 6, 3.5) }
	end
	local paths = {}
	for i = 1, 4 do
		local a = math.rad(angles[i])
		local d = V(sin(a), 0, -cos(a))
		local side = V(d.Z, 0, -d.X)
		local o = V(0, 3.2, -1.8)
		local function P(v: Vector3): Vector3
			return c.w(v.X, v.Y, v.Z)
		end
		paths[i] = { polyline({ P(o - d * 2), P(o + d * 2.5 + side * 0.9), P(o + d * 6 - side * 0.9), P(o + d * 10 + side * 0.5), P(o + d * 14) }), P(o + d * 1.6), c.base:VectorToWorldSpace(d) }
	end
	local bigPath = polyline({ c.w(0.5, 2.4, 2), c.w(-1.8, 4.2, -2.5), c.w(1.8, 3, -6.5), c.w(-0.6, 3.4, -10.5), c.w(0, 3.6, -16) })
	fx:run(2.2, c.spd, function(t)
		for i = 1, 4 do
			local s = strikes[i]
			minis[i]:play(paths[i][1], paths[i][1].length * (0.12 + 0.88 * ramp(t, s - 0.03, s + 0.24)), 0.58, window(t, s - 0.04, s + 0.34, 0.03, 0.12), 0.9)
			muzzle[i](t, s, paths[i][2], paths[i][3])
		end
		for i, o in ipairs(fan) do
			local a = math.rad(-35 + (i - 1) * 14)
			local d = V(sin(a), 0, -cos(a))
			local q = d * (3 + 6 * ramp(t, S, S + 0.2))
			o(t, S, c.w(q.X, 0.4, q.Z), c.base:VectorToWorldSpace(d), 0.4)
		end
		great:play(bigPath, bigPath.length * (0.08 + ramp(t, S - 0.1, S + 0.3)), 1.2, window(t, S - 0.12, S + 0.55, 0.05, 0.22), 1)
		for i, e in ipairs(ends) do
			local p = c.w(e[1], 0.15, e[1] == 0 and -9 or -8.5)
			e[2](t, S + 0.14 + 0.02 * (i - 1), p, 13)
			e[3](t, S + 0.14, p)
		end
		c.shake(t, S, 0.55, 0.14)
		return nil
	end)
end

-- ===================================================================== 5 Dragon Coil
CAST.RendingFlurry = function(c)
	local strikes = { 0.40, 0.51, 0.62, 0.73, 0.84 }
	local FIN = 1.38
	local fx = newFx()
	local hits, fangs, zap = {}, {}, {}
	for i = 1, 5 do
		hits[i], fangs[i] = newHit(fx, 0.5), newFang(fx, 5, 0.25)
		zap[i * 2 - 1], zap[i * 2] = newBolt(fx, 0.9), newBolt(fx, 0.9)
	end
	local last = newHit(fx, 1.5)
	local dr = newDragon(fx, 30, true, nil, 0.15)
	local ends, crack = newStrike(fx, 1.5), newCracks(fx, 10, 6)
	local cross = { newFang(fx, 10, 0.6), newFang(fx, 10, 0.6) }
	fx:run(2.3, c.spd, function(t)
		c.look()
		local hp = c.t(0, 3, 0)
		local R = c.base.Rotation
		for i, s in ipairs(strikes) do
			hits[i](t, s, hp + V(0, ({ -0.9, 0.5, -0.2, 0.9, 0.1 })[i], 0) - c.dir * 0.6, c.dir)
			fangs[i](t, s, hp, R:VectorToWorldSpace(V(({ 1, -1, 0.7, -0.7, 0.1 })[i], ({ 0.3, 0.4, -0.8, 0.8, 1 })[i], 0)))
			for j = 0, 1 do
				local a = j * 3 + (i - 1) * 1.9
				zap[(i - 1) * 2 + j + 1](t, s, s + 0.14, hp, hp + R:VectorToWorldSpace(V(cos(a) * 2.6, sin(a) * 2.4, 0)), 0.5)
			end
			if rootOf(c.target) then
				c.shake(t, s, 0.14, 0.06)
			end
		end
		local squeeze = 1 - 0.45 * ramp(t, 1, FIN - 0.05)
		local pts = {}
		for k = 0, 32 do
			pts[k + 1] = c.t(cos(k / 8 * TAU) * 2.9 * squeeze, 0.4 + k / 8 * 1.45, sin(k / 8 * TAU) * 2.9 * squeeze)
		end
		table.insert(pts, c.t(2.6, 8.2, 1))
		table.insert(pts, c.t(0.4, 8.6, 3))
		table.insert(pts, c.t(0, 5, 0.6))
		local path = polyline(pts)
		local prog = 0
		for _, s in ipairs(strikes) do
			prog += ramp(t, s - 0.06, s + 0.05) * 0.145
		end
		prog += 0.2 * ramp(t, 0.98, FIN - 0.16) + 0.095 * ramp(t, FIN - 0.14, FIN)
		dr:play(path, path.length * prog, 0.52, window(t, 0.3, FIN + 0.5, 0.1, 0.25), 0.4 + 0.6 * window(t, 1.05, FIN, 0.15, 0.04))
		last(t, FIN, hp, -UP)
		cross[1](t, FIN + 0.02, hp, R:VectorToWorldSpace(V(0.8, 0.8, 0)), 0.5)
		cross[2](t, FIN + 0.05, hp, R:VectorToWorldSpace(V(-0.8, 0.8, 0)), 0.5)
		ends(t, FIN + 0.02, c.t(0, 0.15, 0), 15)
		crack(t, FIN + 0.02, c.t(0, 0.15, 0))
		c.shake(t, FIN, 0.7, 0.16)
		return nil
	end)
end

-- ===================================================================== 6 Heaven Dive
CAST.Skyfall = function(c)
	local S = 0.98
	local skill = Config.Skills.Skyfall
	local fx = newFx()
	local up, down = newDragon(fx, 20), newDragon(fx, 26)
	local take, big = newStrike(fx, 0.8), newStrike(fx, 2.2)
	local crack = { newCracks(fx, 14, 11), newCracks(fx, 10, 7, 0.3) }
	local ringers = {}
	for i = 1, 8 do
		ringers[i] = newStrike(fx, 0.8)
	end
	local rim = { fx:shape("Ring"), fx:shape("RingThin") }
	-- where you will land (the server centres the blast there)
	local reach = (Config.Weapons.Bow and Config.Weapons.Bow.Range) or 30
	local mr = rootOf(c.target)
	if mr then
		reach = max(0, c.D - (c.target:GetAttribute("Radius") or 1.5) - (skill.StopShort or 1.5))
	end
	local landing = c.w(0, 0, -reach)
	landing = V(landing.X, ground(landing + V(0, 3, 0)) + 0.15, landing.Z)
	local R = c.base.Rotation
	local function L(x: number, h: number, z: number): Vector3 -- relative to the blast centre
		return landing + R:VectorToWorldSpace(V(x, h, z))
	end
	local p1 = polyline({ c.w(-2, 0.5, 1.5), c.w(1.8, 3.5, -0.5), c.w(-1.2, 7.5, -reach * 0.2), c.w(1, 11.5, -reach * 0.4), c.w(0, 13.5, -reach * 0.65) })
	local p2 = polyline({ L(-11, 13, 9), L(-6, 16, 3), L(1, 14, -2), L(2, 8, -4), L(0, 2.2, -2.5), L(-1.5, 0.4, -6) })
	fx:run(2.6, c.spd, function(t)
		take(t, 0.30, c.w(0, 0.15, 0), 8)
		up:play(p1, p1.length * 1.2 * ramp(t, 0.28, 0.8), 0.8, window(t, 0.28, 0.82, 0.08, 0.1), 0.5)
		down:play(p2, p2.length * (0.12 + 0.88 * ramp(t, 0.68, S + 0.02)), 1.05, window(t, 0.68, S + 0.4, 0.08, 0.18), 1 - 0.5 * ramp(t, S - 0.05, S))
		big(t, S, landing, 20)
		crack[1](t, S, landing, 0.85)
		crack[2](t, S + 0.14, landing, 0.6)
		for i, o in ipairs(rim) do
			local born = S + 0.05 * (i - 1)
			local r = t >= born and (1 + 10 * ramp(t, born, born + 0.28)) * (1 - ramp(t, S + 0.7, S + 1)) or 0
			ringAt(o, CFrame.new(landing + V(0, 0.05 * i, 0)), r)
		end
		for i, s in ipairs(ringers) do
			local a = (i - 1) / 8 * TAU
			s(t, S + 0.14 + 0.012 * (i - 1), landing + V(cos(a) * 9, 0, sin(a) * 9), 14)
		end
		if t >= S and not c.boom then
			c.boom = true
			pulse(landing + V(0, 3, 0), 5, 30, 0.6)
		end
		c.shake(t, S, 1.2, 0.22)
		c.shake(t, S + 0.34, 0.45, 0.14)
		ghosts(c, t, { 0.82, 0.9 })
		return nil
	end)
end

-- ===================================================================== 7-9 buffs (nothing flies out of the character)
CAST.KeenPoint = function(c)
	local S = 0.55
	local fx = newFx()
	local dr = newDragon(fx, 14, false, 1.2, 0)
	local em = newEmblem(fx, "Mark")
	local glint = { newFang(fx, 2.4, 0.28), newFang(fx, 1.7, 0.2) }
	local zap = {}
	for i = 1, 5 do
		zap[i] = newBolt(fx, 0.8)
	end
	local rim = fx:shape("Ring")
	fx:run(2.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local grip, axis = spearOf(c.char)
		local path = polyline(helixPoints(grip - axis * 1.2, axis, 0.75, 0.55, TIP + 1.3, 2.6, 24, t * 3))
		dr:play(path, path.length * (0.15 + 0.85 * ramp(t, 0.18, S + 0.1)), 0.3, window(t, 0.15, 2.0, 0.12, 0.3), 0.35, axis)
		local tip = grip + axis * TIP
		for i, o in ipairs(glint) do
			o(t, S + 0.05 * i, tip, V(1, 0.2 + (i - 1), 0.2), 0.45)
		end
		for i, o in ipairs(zap) do
			local a = (i - 1) * 1.3 + t * 3
			o(t, S, S + 0.5, tip, tip + V(cos(a) * 1.6, sin(a) * 1.6, sin(a * 2) * 0.8), 0.45)
		end
		em(t, S, 2.2, p)
		ringAt(rim, yaw(p, t * 2), 3.2 * ramp(t, S, S + 0.25) * (1 - ramp(t, 1.3, 1.6)))
		return nil
	end)
end

CAST.Tailwind = function(c)
	local S = 0.46
	local fx = newFx()
	local ds = { newDragon(fx, 16, false, nil, 0.3), newDragon(fx, 16, false, nil, 0.3) }
	local em = newEmblem(fx, "Banner")
	local hit, crack = newStrike(fx, 0.9), newCracks(fx, 9, 6)
	local rim = { fx:shape("Ring"), fx:shape("RingThin") }
	local paths = {}
	for n, off in ipairs({ 0, pi }) do
		local pts = {}
		for k = 0, 16 do
			local a, r = k / 8 * TAU + off, 1.4 + 0.2 * k
			pts[k + 1] = c.w(cos(a) * r, 0.6 + 0.36 * k, sin(a) * r)
		end
		paths[n] = polyline(pts)
	end
	fx:run(2.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local hp = c.w(1, 0.15, -1)
		hit(t, S, hp, 11)
		crack(t, S, hp)
		for i, d in ipairs(ds) do
			d:play(paths[i], paths[i].length * 1.15 * ramp(t, S, S + 1.15), 0.55, window(t, S, S + 1.45, 0.08, 0.3), 0.5)
		end
		for i, o in ipairs(rim) do
			local born = S + 0.1 * (i - 1)
			ringAt(o, CFrame.new(p + V(0, 0.05 * i, 0)), t >= born and (1 + 13 * ramp(t, born, born + 0.45)) * (1 - ramp(t, S + 0.8, S + 1.1)) or 0)
		end
		em(t, S + 0.05, 2.2, p)
		c.shake(t, S, 0.3, 0.1)
		return nil
	end)
end

CAST.StormAvatar = function(c)
	local S = 0.80
	local fx = newFx()
	local dr = newDragon(fx, 34)
	local em = newEmblem(fx, "Storm")
	local sky = {}
	for i, size in ipairs({ 1.0, 1.4, 0.8, 0.8, 0.8, 0.8 }) do
		sky[i] = newStrike(fx, size)
	end
	local tipz, orbit = {}, {}
	for i = 1, 6 do
		tipz[i] = newBolt(fx, 1.4)
	end
	for i = 1, 8 do
		orbit[i] = newBolt(fx, 0.8)
	end
	local crack = newCracks(fx, 12, 8)
	local rim = { fx:shape("Ring"), fx:shape("RingThin") }
	local pts = {}
	for k = 0, 30 do
		local a, r = k / 10 * TAU, 4.2 - 1.2 * k / 30
		pts[k + 1] = c.w(cos(a) * r, 0.3 + 0.31 * k, sin(a) * r)
	end
	table.insert(pts, c.w(-2, 11.5, -1.5))
	table.insert(pts, c.w(0, 12.6, -4.5))
	local path = polyline(pts)
	fx:run(3.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local grip, axis = spearOf(c.char)
		local tip = grip + axis * TIP
		sky[1](t, 0.40, p, 20)
		for i, o in ipairs(tipz) do
			local a = (i - 1) / 6 * TAU + t * 5
			o(t, 0.42 + 0.02 * (i - 1), S + 0.3, tip + V(cos(a) * 4, 9, sin(a) * 4), tip, 0.7)
		end
		sky[2](t, S, p, 22)
		crack(t, S, p, 0.8)
		for i = 3, 6 do
			local a = (i - 3) / 4 * TAU + 0.6
			sky[i](t, S + 0.15 + 0.08 * (i - 3), p + V(cos(a) * 7, 0, sin(a) * 7), 14)
		end
		dr:play(path, path.length * 1.02 * ramp(t, 0.35, 1.7), 1.15, window(t, 0.35, 2.85, 0.15, 0.45), 0.25 + 0.75 * window(t, 1.55, 2.4, 0.15, 0.3))
		for i, o in ipairs(rim) do
			local r = t >= S and (2 + 5 * ramp(t, S, S + 0.3) - 1.2 * (i - 1)) * (1 - ramp(t, 2.6, 3)) or 0
			ringAt(o, yaw(p + V(0, 0.05 * i, 0), t * (1.5 - 3 * (i - 1))), r)
		end
		for i, o in ipairs(orbit) do
			local a = (i - 1) / 8 * TAU + t * 4
			local q = p + V(cos(a) * 2.4, 1 + ((i - 1) % 4) * 1.4, sin(a) * 2.4)
			o(t, S + 0.2, 3, q, q + V(-sin(a) * 1.6, 0.8, cos(a) * 1.6), 0.35)
		end
		em(t, S + 0.35, 3.1, p)
		if t >= S and not c.boom then
			c.boom = true
			pulse(p + V(0, 4, 0), 4, 28, 0.7)
		end
		c.shake(t, S, 0.5, 0.15)
		return nil
	end)
end

-- ===================================================================== 10-11 defence
CAST.WindVault = function(c)
	local fx = newFx()
	local dr = newDragon(fx, 18, false)
	local zig = {}
	for i = 1, 5 do
		zig[i] = newBolt(fx, 1.6)
	end
	local go, land = newStrike(fx, 0.7), newStrike(fx, 0.8)
	local from = feet(c.char)
	local pts = nil
	local path = nil
	local to: Vector3? = nil
	local d = c.dir
	fx:run(1.5, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		if t >= 0.2 and not path then -- the dash direction follows the keys held, so read it once you are moving
			local moved = feet(c.char) - from
			d = V(moved.X, 0, moved.Z).Magnitude > 0.3 and flat(moved) or flat(r.CFrame.LookVector)
			local side = d:Cross(UP)
			pts = { from + V(0, 3, 0) - d * 1.5 }
			for _, q in ipairs({ { 1.6, 4.4, 1.6 }, { -1.4, 5.4, 4 }, { 1.3, 4.6, 6.6 }, { 0, 3, 9 }, { 0, 2.6, 11.5 } }) do
				local gain = 15 / 9
				table.insert(pts, from + side * q[1] + V(0, q[2], 0) + d * q[3] * gain)
			end
			path = polyline(pts)
			to = from + d * 15
		end
		go(t, 0.15, from, 9)
		local prev = from + V(0, 2.8, 0)
		for i, o in ipairs(zig) do
			local u = i / 5
			local q = from + d * (15 * u) + d:Cross(UP) * (i < 5 and (i % 2 == 0 and 1.2 or -1.2) or 0) + V(0, 2.8 + 1.4 * sin(pi * u), 0)
			o(t, 0.2 + 0.07 * (i - 1), 0.55 + 0.07 * (i - 1), prev, q, 0.7)
			prev = q
		end
		if path then
			dr:play(path, path.length * (0.08 + 0.92 * ramp(t, 0.2, 0.74)), 0.6, window(t, 0.2, 0.98, 0.05, 0.25), 0.4)
			land(t, 0.62, to :: Vector3, 11)
		end
		ghosts(c, t, { 0.2, 0.3, 0.4, 0.5 })
		return nil
	end)
end

CAST.GaleWall = function(c)
	local sk = Config.Skills.GaleWall
	local over = 0.3 + (sk.EvadeTime or 4)
	local fx = newFx()
	local dr = newDragon(fx, 34, true, nil, 0.25)
	local disc = { fx:shape("RingWide"), fx:shape("Ring") }
	local zap = {}
	for i = 1, 6 do
		zap[i] = newBolt(fx, 1)
	end
	local rim = fx:shape("Ring")
	local start = newStrike(fx, 0.9)
	fx:run(over + 0.2, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local p = feet(c.char)
		local v = window(t, 0.25, over, 0.1, 0.3)
		start(t, 0.3, p, 11)
		local f = flat(r.CFrame.LookVector)
		local centre = p + V(0, 3.3, 0) + f * 2.3
		local spinning = window(t, 0.25, 2.4, 0.1, 0.3)
		for i, o in ipairs(disc) do
			local rr = (2.5 - 0.7 * (i - 1)) * spinning
			put(o, along(centre, f, t * (14 - 28 * (i - 1))), rr, min(rr, 1), rr)
		end
		for i, o in ipairs(zap) do
			local born = 0.3 + ((t - 0.3) // 0.96) * 0.96 + 0.16 * (i - 1)
			local a = (i - 1) * 2.4
			local right = f:Cross(UP)
			o(t, born, min(born + 0.2, over), centre, centre + right * cos(a) * 2.8 + V(0, sin(a) * 2.8, 0), 0.5 * v)
		end
		-- the dragon keeps circling for as long as the dodge lasts
		local pts = {}
		for k = 0, 36 do
			local a = k / 12 * TAU + t * 4.2
			pts[k + 1] = p + V(cos(a) * 4, 1.3 + 1.7 * (k / 36) + 0.5 * sin(a * 2), sin(a) * 4)
		end
		local path = polyline(pts)
		dr:play(path, path.length * (0.1 + 0.9 * ramp(t, 0.15, 1.2)), 0.82, v, 0.5)
		ringAt(rim, yaw(p, -t * 2.5), 4.2 * ramp(t, 0.3, 0.55) * (1 - ramp(t, over - 0.3, over)))
		return nil
	end)
end

-- ===================================================================== small signs that live as long as the buff does
local AURA = {
	{ attr = "SpKeenUntil", build = function(fx)
		local dr = newDragon(fx, 8, false, 1, 0)
		return function(t, char)
			local grip, axis = spearOf(char)
			local path = polyline(helixPoints(grip + axis * (TIP - 3.4), axis, 0.5, 0.35, 3.4, 1.6, 16, t * 5))
			dr:play(path, path.length, 0.22, 1, 0.3, axis)
		end
	end },
	{ attr = "SpTailwindUntil", build = function(fx)
		local arcs = { newBolt(fx, 1), newBolt(fx, 1), newBolt(fx, 1) }
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(arcs) do
				local a = i / 3 * TAU + t * 4
				o(1, 0, 3, p + V(cos(a) * 2, 0.15, sin(a) * 2), p + V(cos(a + 1.1) * 2, 0.5, sin(a + 1.1) * 2), 0.45)
			end
		end
	end },
	{ attr = "SpStormUntil", build = function(fx)
		local dr = newDragon(fx, 14, false, 1, 0.2)
		local arcs = { newBolt(fx, 1), newBolt(fx, 1) }
		return function(t, char)
			local p = feet(char)
			local pts = {}
			for k = 0, 16 do
				local a = k / 12 * TAU + t * 3
				pts[k + 1] = p + V(cos(a) * 2.5, 2.6 + 1.6 * (k / 16), sin(a) * 2.5)
			end
			local path = polyline(pts)
			dr:play(path, path.length, 0.38, 1, 0.3)
			for i, o in ipairs(arcs) do
				local a = -t * 5 + i * pi
				o(1, 0, 3, p + V(cos(a) * 2.2, 0.3, sin(a) * 2.2), p + V(cos(a) * 2.6, 3.4, sin(a) * 2.6), 0.3)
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
			local on = char ~= nil and rootOf(char) ~= nil and p:GetAttribute("Weapon") == "Spear" and (p:GetAttribute(a.attr) or 0) > now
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
local function spearSkill(id: string)
	local s = Config.Skills[id]
	return (s and s.Weapon == "Spear") and s or nil
end

-- a spark of lightning on every monster the server says was hit
local function sparks(models, size: number)
	local fx = newFx()
	local list = {}
	for _, m in ipairs(models) do
		local mr = rootOf(m)
		if mr then
			table.insert(list, { newHit(fx, size), newBolt(fx, 1), newBolt(fx, 1), mr.Position })
		end
	end
	fx:run(0.4, 1, function(t)
		for i, h in ipairs(list) do
			local p = h[4]
			h[1](t, 0, p, UP)
			h[2](t, 0, 0.2, p, p + V(cos(i * 2.1) * 2.4, 1.6, sin(i * 2.1) * 2.4), 0.5)
			h[3](t, 0.03, 0.22, p, p + V(cos(i * 2.1 + 3) * 2.2, -1, sin(i * 2.1 + 3) * 2.2), 0.5)
		end
		return nil
	end)
end

Remotes:WaitForChild("SkillFX").OnClientEvent:Connect(function(caster: Player, id: string, pos: Vector3?, dir: Vector3?, extra: any)
	if typeof(id) ~= "string" or not caster then
		return
	end
	local base = id:match("^(.+)Cast$")
	local s = spearSkill(base or id)
	if not s then
		return
	end
	local ok, err = pcall(function()
		local char = caster.Character
		if base then
			if not (char and rootOf(char)) then
				return
			end
			local spd = type(extra) == "table" and extra.Speed or 1
			if s.Move then
				WeaponMoves.Play(char, s.Move, spd)
			end
			if CAST[base] then
				CAST[base](newCtx(caster, char, s.Range or s.MaxDistance or s.Reach or 11, spd))
			end
			return
		end
		extra = type(extra) == "table" and extra or {}
		local c = STATE[caster]
		if c and extra.target then
			c.target = extra.target
		end
		if type(extra.hits) == "table" then
			sparks(extra.hits, id == "Skyfall" and 0.7 or 0.5)
		end
	end)
	if not ok then
		warn("[SpearDragon] " .. id .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC 3-hit (light on 1-2, bigger on 3)
Remotes:WaitForChild("AttackFX").OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	local char = attacker.Character
	if weaponName ~= "Spear" or not (char and rootOf(char)) then
		return
	end
	local n = step or 1
	local key = Config.Weapons.Spear.Combo[n]
	local a = key and Config.Animations[key]
	if not a then
		return
	end
	local spd = a.Speed * (speedMult or 1)
	local S = a.StrikeAt - (a.StartAt or 0)
	local r = rootOf(char) :: BasePart
	target = target or findTarget(attacker, char, 10) -- no lock-on: the server sends no target
	local tr = rootOf(target)
	local dir = tr and flat(tr.Position - r.Position) or flat(r.CFrame.LookVector)
	local base = CFrame.lookAt(feet(char), feet(char) + dir)
	local dist = tr and clamp((V(tr.Position.X, 0, tr.Position.Z) - V(r.Position.X, 0, r.Position.Z)).Magnitude, 3, 10) or 7
	local function w(x: number, h: number, z: number): Vector3
		return base:PointToWorldSpace(V(x, h, z))
	end
	local hp = (tr and (tr.Position - r.Position).Magnitude < 14) and V(tr.Position.X, base.Y + 3.2, tr.Position.Z) - dir * 0.6 or w(0, 3.2, -dist)
	local fx = newFx()
	local hit = newHit(fx, ({ 0.55, 0.7, 1.1 })[n] or 0.6)
	local sparkles = { newBolt(fx, 0.8), newBolt(fx, 0.8), newBolt(fx, 0.8) }
	local trail = {}
	for i = 1, 9 do
		trail[i] = fx:shape("Trail", true)
	end
	local history = {}
	local fang = n == 2 and newFang(fx, 6.5, 0.45) or nil
	local dr, path, last = nil, nil, nil
	if n == 2 then
		dr = newDragon(fx, 9, false, 1.15)
		path = polyline({ w(0.9, 1, -dist + 2.6), w(0.2, 2.2, -dist + 0.6), w(-0.5, 4.4, -dist - 0.2), w(-1, 7.2, -dist + 0.4) })
	elseif n == 3 then
		dr = newDragon(fx, 12, true, 1.25)
		path = polyline({ w(0.4, 3, -2.6), w(-1.1, 4.2, -dist * 0.57), w(1, 3.4, -dist * 0.8), w(0, 3.2, -dist - 1), w(-0.5, 4.6, -dist - 4) })
		last = newStrike(fx, 0.8)
	end
	local own = attacker == player
	local shaken = false
	fx:run(n == 3 and 1.1 or S + 0.45, spd, function(t)
		if not rootOf(char) then
			return true
		end
		-- ribbon behind the spear head
		local grip, axis = spearOf(char)
		local from = n < 3 and S - 0.12 or 0.06
		if t >= from and t <= S + 0.04 then
			table.insert(history, 1, grip + axis * (TIP - 0.35))
		elseif #history > 0 then
			table.remove(history)
		end
		while #history > 10 do
			table.remove(history)
		end
		for i, o in ipairs(trail) do
			local p1, p0 = history[i], history[i + 1]
			if p1 and p0 and (p1 - p0).Magnitude > 0.06 then
				local wd = (0.5 + 0.1 * (n - 1)) * (1 - (i - 1) / 9)
				put(o, frame(p0, p1 - p0), wd, (p1 - p0).Magnitude, wd)
			else
				put(o, CFrame.identity, 0)
			end
		end
		if rootOf(target) then
			hit(t, S, hp, dir)
		end
		for j, o in ipairs(sparkles) do
			local q = (j - 1) * 2.2 + (n - 1)
			o(t, S, S + 0.2, hp, hp + base:VectorToWorldSpace(V(cos(q) * 2.4, sin(q) * 2, -0.8)), 0.55)
		end
		if fang then
			fang(t, S, hp + dir * 1, base:VectorToWorldSpace(V(-0.55, 0.8, -0.1)))
		end
		if n == 2 and dr then
			dr:play(path, path.length * ramp(t, S - 0.08, S + 0.28) * 1.25, 0.5, window(t, S - 0.08, S + 0.36, 0.05, 0.14), 0.5)
		elseif n == 3 and dr then
			dr:play(path, path.length * ramp(t, S - 0.2, S + 0.1), 0.85, window(t, S - 0.2, S + 0.42, 0.05, 0.18), 1 - ramp(t, S - 0.02, S + 0.06))
			if last then
				last(t, S + 0.04, w(0, 0.1, -dist), 11)
			end
			if own and rootOf(target) and t >= S and not shaken then
				shaken = true
				shake(0.4, 0.12)
			end
		end
		return nil
	end)
end)
