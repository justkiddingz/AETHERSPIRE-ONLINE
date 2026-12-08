-- SWORD & SHIELD REWORK effects, style "fortress of light" (user 2026-12-08 "เอาของดาบโล่เข้าเกมได้เลย"). Port of the approved Blender
-- preview Assets/Blender/scripts/sws_rework_all.py: every skill uses its own PIECE of the fortress, plus the new basic 3-hit.
-- Replaces SwsSkillClient (disabled, backup in ServerStorage) and SkillFXClient's S.cut / S.bash. This script also plays the skill
-- moves. Meshes: Assets.FX.SwsReworkFX (sws_rw_kit.py). Light along the outlines: Shared.LineLight. Times are the move's own seconds.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local PlayerSettings = require(Shared:WaitForChild("PlayerSettings"))
local WeaponMoves = require(Shared:WaitForChild("WeaponMoves"))
local LineLight = require(Shared:WaitForChild("LineLight"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("SwsReworkFX")
local V = Vector3.new
local sin, cos, pi, exp, clamp, random, rad = math.sin, math.cos, math.pi, math.exp, math.clamp, math.random, math.rad
local TAU = pi * 2

-- Neon blooms in game: much darker than the Blender preview
local DEEP = Color3.fromRGB(62, 40, 8)
local GOLD = Color3.fromRGB(150, 96, 18)
local PALE = Color3.fromRGB(185, 138, 48)
local WHITE = Color3.fromRGB(215, 195, 140)
local AMBER = Color3.fromRGB(190, 82, 8)
local SILVER = Color3.fromRGB(110, 135, 170)
local UP = V(0, 1, 0)
local FLOORM = CFrame.Angles(-pi / 2, 0, 0) -- an XY shape laid on the ground, +y = forward

local folder = Instance.new("Folder")
folder.Name = "SwsReworkLive"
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

-- ===================================================================== an effect = parts + one step(t), removes itself
local Fx = {}
Fx.__index = Fx

local function newFx()
	return setmetatable({ parts = {} }, Fx)
end
local function dress(p: BasePart, color: Color3)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = color
	p.Material = color == DEEP and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = 1
	p.Parent = folder
end
function Fx:mesh(name: string, color: Color3, tr: number?, plain: boolean?) -- plain = no line light (big crossing ribs wash out)
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	dress(p, color)
	table.insert(self.parts, p)
	local emblem = name:sub(1, 2) == "Em" or name:sub(1, 3) == "Sym"
	return {
		p = p,
		size = t.Size,
		off = t:GetAttribute("Off") or Vector3.zero,
		tr = math.min(0.85, (tr or 0) + (emblem and 0 or 0.1)),
		light = not plain and LineLight.new(p, name, color == DEEP and PALE or color, "Sws") or nil,
	}
end
-- a square pillar: put with rod(rec, base, height, halfDiagonal)
function Fx:rod(color: Color3, tr: number?, lit: boolean?)
	local p = Instance.new("Part")
	dress(p, color)
	table.insert(self.parts, p)
	return { p = p, tr = tr or 0.1, light = lit and LineLight.new(p, "Rod", color, "Sws") or nil }
end
function Fx:destroy()
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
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
			warn("[SwsRework] " .. tostring(stop))
			finish()
		elseif stop then
			finish()
		end
	end)
end

local function hide(rec)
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
	local s = V(radius * 1.414, height, radius * 1.414)
	rec.p.Size = s
	rec.p.CFrame = base * CFrame.new(0, height / 2, 0)
	rec.p.Transparency = rec.tr
	if rec.light then
		rec.light:set(s, Vector3.zero)
	end
end
local function dia(rec, cf: CFrame, rx: number, ry: number, rz: number, s: number)
	put(rec, cf, rx * 2 * s, ry * 2 * s, rz * 2 * s)
end

-- ===================================================================== shared pieces
local function newWall(fx, tr: number?)
	return { fx:mesh("WallBody", DEEP, tr or 0.15), fx:mesh("WallBase", GOLD, tr), fx:mesh("WallBand", PALE, tr), fx:mesh("WallCross", WHITE, tr) }
end
local function newFrameWall(fx, color: Color3?, tr: number?)
	return { fx:mesh("FrameWall", color or GOLD, tr or 0.15), fx:mesh("FrameCross", PALE, tr or 0.2) }
end
local function newGate(fx, tr: number?)
	return { fx:mesh("GatePosts", GOLD, tr), fx:mesh("GateArch", PALE, tr), fx:mesh("GateBars", DEEP, 0.3), fx:mesh("GateRails", GOLD, tr), fx:mesh("GateSpire", WHITE, tr) }
end
local function newCross(fx, c1: Color3?, c2: Color3?)
	return { fx:mesh("CrossLong", c1 or PALE, 0.25), fx:mesh("CrossBar", c2 or WHITE, 0.25) }
end

-- star flash + ring across the blow
local function newHit(fx, size: number)
	local a, b, r = fx:mesh("Burst", WHITE, 0.1), fx:mesh("Burst16", PALE, 0.2), fx:mesh("RingGap", PALE, 0.15)
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		local on = t >= t0 and t < t0 + 0.35
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) or 0
		put(a, along(p, d, t), 2.2 * size * s)
		put(b, along(p - d * 0.3, d, -t), 2.9 * size * s)
		ring(r, along(p, d), on and (0.5 + 2.5 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * size or 0)
	end
end
local function newSparks(fx, n: number, color: Color3?, size: number?)
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Dia", color or (i % 3 == 0 and WHITE or PALE), 0), random() * TAU, random() * 6 + 2, random() * 6 + 2 }
	end
	local sz = size or 1
	return function(t: number, t0: number, p: Vector3, k: number?)
		local kk = k or 1
		for _, sp in ipairs(list) do
			local u = (t - t0) / 0.6
			local s = (u >= 0 and u <= 1) and 1 - ramp(u, 0.6, 1) or 0
			local d = V(cos(sp[2]), 0, sin(sp[2]))
			local pos = p + d * (sp[3] * 0.6 * kk * sm(u)) + V(0, (sp[4] * 0.8 * u - 5 * u * u) * kk, 0)
			dia(sp[1], along(pos, d + V(0, 0.8, 0)), 0.12 * sz, 0.45 * sz, 0.07 * sz, s)
		end
	end
end
local function newMotes(fx, n: number, colors: { Color3 })
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Dia", colors[(i - 1) % #colors + 1], 0.1), random() * TAU, math.sqrt(random()), random() }
	end
	return function(t: number, t0: number, t1: number, c: Vector3, radius: number, height: number, speed: number?)
		for _, m in ipairs(list) do
			local u = ((t - t0) * (speed or 1) + m[4]) % 1
			local s = sin(pi * u) * window(t, t0, t1, 0.2, 0.35)
			dia(m[1], at(c + V(cos(m[2]) * radius * m[3], 0.2 + height * u, sin(m[2]) * radius * m[3])), 0.14, 0.4, 0.14, s)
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
		elseif not c.hitP then
			c.hitP = c.start + c.dir * 6
		end
		if not c.floor then
			c.floor = ground(c.hitP)
		end
		c.T = V(c.hitP.X, c.floor + 0.12, c.hitP.Z)
		return live ~= nil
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

-- ===================================================================== the skills
local CAST = {}

-- 1 Shield Charge: a gate of light runs ahead of you, posts planted along the way, it slams into the target
CAST.ShieldCharge = function(c)
	local S = Config.Skills.ShieldCharge.HitDelay
	local fx = newFx()
	local gate = newGate(fx, 0.1)
	local posts = {}
	for i = 0, 3 do
		for _, side in ipairs({ -1, 1 }) do
			table.insert(posts, { fx:rod(GOLD, 0.15, true), fx:rod(WHITE, 0.1), side, i })
		end
	end
	local lines = {}
	for i = 1, 12 do
		lines[i] = { fx:rod(i % 3 == 0 and WHITE or PALE, 0.25), random() * 4.8 - 2.4, random() * 3.8 + 0.2, random() }
	end
	local hit, sparks = newHit(fx, 1.5), newSparks(fx, 20)
	local d = c.dir
	local length = c.target and clamp((c.hitP - c.start).Magnitude, 8, 30) or 14
	local stop: Vector3? = nil
	fx:run(1.7, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local has = c.look()
		local fy = c.from.Y
		local ahead = V(r.Position.X, footY(c.char), r.Position.Z) + d * (3.4 - 0.9 * ramp(t, 0.06, 0.16))
		if t >= S and not stop then
			stop = has and (c.T - d * 0.9) or ahead
		end
		local v = window(t, 0.06, S + 0.45, 0.08, 0.2)
		local slam = 1 + 0.25 * exp(-((t - S) / 0.07) ^ 2)
		group(gate, at(stop or ahead) * c.rot, v * slam * 0.95)
		for _, p in ipairs(posts) do
			local i = p[4]
			local born = 0.1 + i * 0.07
			local q = ramp(t, born, born + 0.07) * (1 - ramp(t, 1.05 + i * 0.08, 1.4 + i * 0.08))
			local pos = c.cp(V(c.start.X, fy, c.start.Z), p[3] * 2.6, 0, -(length - 2) * (i + 0.5) / 4)
			local base = at(pos) * c.rot
			rod(p[1], base, 3.2 * q, 0.28 * q)
			rod(p[2], base * CFrame.new(0, 3.2 * q, 0), 0.7 * q, 0.12 * q)
		end
		for _, l in ipairs(lines) do
			local born = 0.1 + l[4] * 0.2
			local k = ramp(t, born, born + 0.2)
			local s = window(t, born, born + 0.26, 0.03, 0.1)
			rod(l[1], along(c.cp(V(c.start.X, fy, c.start.Z), l[2], l[3], 2 - length * k), d), 2.4 * s, 0.07 * s)
		end
		if has then
			hit(t, S, c.hitP - d * 0.6, d)
			c.shake(t, S, 0.65, 0.14)
		end
		sparks(t, S, (stop or ahead) + V(0, 2.5, 0))
		return nil
	end)
end

-- 2 Radiant Smite: a square pillar of light drops from the sky, the cross it leaves keeps burning
CAST.RadiantSmite = function(c)
	local sk = Config.Skills.RadiantSmite
	local S = sk.HitDelay
	local fx = newFx()
	local pillar = { fx:rod(GOLD, 0.45, true), fx:rod(PALE, 0.35, true), fx:rod(WHITE, 0.2) }
	local halos = { fx:mesh("RingGap", PALE, 0.15), fx:mesh("RingThin", WHITE, 0.2), fx:mesh("RingGap", GOLD, 0.2) }
	local hit, sparks = newHit(fx, 1.2), newSparks(fx, 18)
	local cross = newCross(fx, AMBER, PALE)
	local flames = newMotes(fx, 18, { AMBER, PALE })
	local burn = sk.DotTime or 6
	fx:run(S + burn + 0.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local drop = ramp(t, S - 0.14, S)
		local v = window(t, S - 0.16, 1.2, 0.04, 0.3)
		local thin = 1 - 0.8 * ramp(t, 0.8, 1.2)
		for i, o in ipairs(pillar) do
			local radius = ({ 0.95, 0.55, 0.25 })[i]
			rod(o, at(c.T + V(0, 18 * (1 - drop), 0)) * yaw(t * (3 - (i - 1) * 2.2)), 18 * v, radius * v * thin)
		end
		for i, o in ipairs(halos) do
			local born = 0.18 + (i - 1) * 0.1
			local k = ramp(t, born, S + 0.1)
			ring(o, at(c.T + V(0, 9 - (6.5 - (i - 1) * 2.4) * k, 0)) * yaw(t * (i == 2 and 4 or -4)), (2.6 - 0.3 * (i - 1)) * window(t, born, 1.15, 0.08, 0.3))
		end
		if has then
			hit(t, S, c.hitP, UP)
		end
		-- the burning cross stays as long as the burn ticks (only on a real target)
		local last = has and S + burn or 2.0
		local cs = ramp(t, S, S + 0.1) * (1 - ramp(t, last - 0.35, last))
		group(cross, at(c.tp(0, 0.05, -0.6)) * c.rot * FLOORM, cs)
		if has then
			flames(t, S + 0.1, last, c.T, 1.8, 2.4, 1.6)
		end
		sparks(t, S, c.T + V(0, 1, 0))
		c.shake(t, S, 0.6, 0.12)
		return nil
	end)
end

-- 3 Shield Bash: two walls clap together, then bars of light cage the stunned target
CAST.ShieldBash = function(c)
	local sk = Config.Skills.ShieldBash
	local S = sk.HitDelay
	local stun = sk.StunDuration or 4
	local fx = newFx()
	local walls = { newWall(fx), newWall(fx) }
	local bars, tips = {}, {}
	for i = 1, 8 do
		bars[i] = fx:rod(PALE, 0.15, true)
		tips[i] = fx:mesh("Dia", SILVER, 0)
	end
	local lids = { fx:mesh("RingGap", GOLD, 0.15), fx:mesh("RingThin", SILVER, 0.2), fx:mesh("RingGap", GOLD, 0.15) }
	local hit, sparks = newHit(fx, 1.6), newSparks(fx, 22)
	fx:run(S + stun + 0.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local appear = ramp(t, 0.3, 0.48)
		local close = ramp(t, S - 0.09, S)
		local gone = ramp(t, S + 0.12, S + 0.34)
		for i, w in ipairs(walls) do
			local s = i == 1 and -1 or 1
			local x = s * (4.4 - 3.4 * close + 2 * gone)
			local h = appear * (1 - gone)
			-- turned into a V so both faces read from behind the caster
			group(w, at(c.tp(x, 0, 0)) * c.rot * yaw(-s * (pi / 2 - 0.55)), h > 0.02 and 1 or 0, h > 0.02 and h or 0, h > 0.02 and 1 or 0)
		end
		if has then
			hit(t, S, c.hitP, c.dir)
		end
		sparks(t, S, c.T + V(0, 3, 0))
		local drop = ramp(t, S + 0.14, S + 0.3)
		local q = (has and t >= S + 0.12) and 1 - ramp(t, S + stun - 0.3, S + stun) or 0
		for i = 1, 8 do
			local a = i / 8 * TAU
			local p = c.T + V(cos(a) * 2.1, 9 * (1 - drop), sin(a) * 2.1)
			rod(bars[i], at(p), 5.2 * q, 0.11 * q)
			dia(tips[i], at(p + V(0, 5.4, 0)), 0.18, 0.42, 0.18, q)
		end
		for i, o in ipairs(lids) do
			local r = 2.15 * q * ramp(t, S + 0.18, S + 0.34)
			ring(o, at(c.T + V(0, ({ 0.2, 2.8, 5.2 })[i], 0)) * yaw(t * (i == 2 and 0.8 or -0.8)), r)
		end
		c.shake(t, S, 0.9, 0.16)
		return nil
	end)
end

-- 4 Sanctified Cleave: a row of battlements sweeps round with the spin
CAST.SanctifiedCleave = function(c)
	local sk = Config.Skills.SanctifiedCleave
	local S = sk.HitDelay
	local wide = (sk.Radius or 11) / 11
	local fx = newFx()
	local teeth = {}
	for i = 1, 12 do
		teeth[i] = { fx:mesh("Merlon", GOLD, 0.15), fx:mesh("MerlonBand", WHITE, 0.15) }
	end
	local rings = { fx:mesh("RingThin", PALE, 0.2), fx:mesh("RingThin", WHITE, 0.35) }
	local trail = { fx:mesh("RingGap", GOLD, 0.2), fx:mesh("RingGap", PALE, 0.3) }
	local sparks = newSparks(fx, 26)
	fx:run(1.5, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local spin = TAU * 1.25 * sm((t - 0.46) / 0.4)
		local grow = ramp(t, 0.42, 0.6) * (1 - ramp(t, 1.05, 1.35))
		local radius = (2.5 + 8 * ramp(t, 0.46, 0.72)) * wide
		for i, parts in ipairs(teeth) do
			local a = i / 12 * TAU - spin
			local pos = p + V(sin(a) * radius, 1.6 * (1 - ramp(t, 0.9, 1.2)), cos(a) * radius)
			group(parts, at(pos) * yaw(a), grow)
		end
		for i, o in ipairs(rings) do
			ring(o, at(p + V(0, 1.8 + (i - 1) * 0.6, 0)) * yaw(-spin * i), (radius - 0.3 - (i - 1) * 0.9) * grow)
		end
		for i, o in ipairs(trail) do
			ring(o, at(p + V(0, 0.05 * i, 0)), (3 + 8 * ramp(t, S + 0.04 * i, S + 0.3)) * window(t, S, 1.2, 0.04, 0.3) * wide)
		end
		sparks(t, S, p + V(0, 1.5, 0), 1.4)
		c.shake(t, S, 0.45, 0.13)
		return nil
	end)
end

-- 5 Consecration: walls erupt row by row through the fan, the floor stays paved with burning crosses
CAST.Consecration = function(c)
	local sk = Config.Skills.Consecration
	local S = sk.HitDelay
	local reach = sk.Reach or 14
	local half = rad((sk.ArcDegrees or 90) / 2)
	local fx = newFx()
	local rows = {}
	for ri, spec in ipairs({ { 0.25, 2 }, { 0.46, 3 }, { 0.68, 4 }, { 0.9, 5 } }) do
		for i = 1, spec[2] do
			local a = -half * 0.84 + half * 1.68 * (i - 0.5) / spec[2]
			table.insert(rows, { newWall(fx), { fx:mesh("Tile", DEEP, 0.3), fx:mesh("TileCross", AMBER, 0.15) }, spec[1] * reach, a, ri - 1 })
		end
	end
	local edges = { fx:rod(PALE, 0.25), fx:rod(PALE, 0.25) }
	local hit = newHit(fx, 1.0)
	local flames = {}
	for i = 1, 30 do
		flames[i] = { fx:mesh("Dia", i % 2 == 0 and AMBER or PALE, 0.1), -half * 0.9 + random() * half * 1.8, 3 + random() * (reach - 3), random() }
	end
	local base: Vector3? = nil
	fx:run(2.6, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		if not base then
			if t < S - 0.1 then
				return nil
			end
			base = feet(c.char)
		end
		local b = base :: Vector3
		for _, row in ipairs(rows) do
			local born = S + row[5] * 0.09
			local dist, a = row[3], row[4]
			local pos = c.cp(b, sin(a) * dist, 0, -cos(a) * dist)
			pos = V(pos.X, ground(pos) + 0.02, pos.Z)
			local up = ramp(t, born, born + 0.09) * (1 - ramp(t, born + 0.42, born + 0.62))
			local cf = c.rot * yaw(-a)
			local on = up > 0.04
			group(row[1], at(pos - V(0, 0.1, 0)) * cf, on and 0.78 or 0, on and 0.92 * up or 0, on and 0.78 or 0)
			group(row[2], at(pos + V(0, 0.08, 0)) * cf * FLOORM, ramp(t, born + 0.02, born + 0.1) * (1 - ramp(t, 2.1, 2.5)))
		end
		for i, o in ipairs(edges) do
			local a = i == 1 and -half or half
			local d = c.rot:VectorToWorldSpace(V(sin(a), 0, -cos(a)))
			local v = window(t, S, 2.4, 0.06, 0.3)
			rod(o, along(b + d * 1.5, d), (reach - 1.5) * ramp(t, S, S + 0.35) * v, 0.09 * v)
		end
		hit(t, S, c.cp(b, 0, 0.8, -2.2), UP)
		for _, fl in ipairs(flames) do
			local u = ((t - S) * 1.5 + fl[4]) % 1
			local s = sin(pi * u) * window(t, S + 0.35, 2.4, 0.2, 0.3)
			dia(fl[1], at(c.cp(b, sin(fl[2]) * fl[3], 0.2 + 2 * u, -cos(fl[2]) * fl[3])), 0.15, 0.45, 0.15, s)
		end
		c.shake(t, S, 0.5, 0.13)
		return nil
	end)
end

-- 6 Bastion Slam: the whole fort rises round you on the landing
CAST.BastionSlam = function(c)
	local sk = Config.Skills.BastionSlam
	local S = sk.HitDelay
	local R = (sk.Radius or 11) * 0.92
	local fx = newFx()
	local walls = {}
	for i = 1, 8 do
		walls[i] = newWall(fx, 0.2)
	end
	local towers = {}
	for i = 1, 8 do
		towers[i] = { fx:rod(GOLD, 0.2, true), fx:rod(WHITE, 0.1) }
	end
	local seal = { fx:mesh("RingGap", PALE, 0.2), fx:mesh("RingThin", WHITE, 0.3), fx:mesh("RingGap", GOLD, 0.25) }
	local dome = { fx:mesh("RingThin", GOLD, 0.55, true), fx:mesh("RingThin", GOLD, 0.55, true) }
	local boom, sparks = newHit(fx, 2.0), newSparks(fx, 30, nil, 1.2)
	local cross = newCross(fx)
	local spot: Vector3? = nil
	fx:run(2.5, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		if not spot and t >= S - 0.1 then
			spot = V(p.X, ground(p) + 0.12, p.Z)
		end
		local o = spot or V(c.from.X, c.from.Y, c.from.Z)
		for i, rr in ipairs(seal) do
			ring(rr, at(o + V(0, 0.05 * i, 0)) * yaw(t * (i == 2 and 0.8 or -0.8)), (R - 0.4 - (i - 1) * 1.5) * window(t, 0.2 + 0.1 * (i - 1), 2.45, 0.2, 0.3))
		end
		if spot then
			for i, w in ipairs(walls) do
				local a = i / 8 * TAU
				local rise = ramp(t, S + 0.015 * i, S + 0.16 + 0.015 * i)
				local down = ramp(t, 1.7, 2.05)
				local pos = o + c.rot:VectorToWorldSpace(V(sin(a) * R, -4.4 * (1 - rise) - 4.4 * down, cos(a) * R))
				group(w, at(pos) * c.rot * yaw(a), (rise > 0.02 and down < 0.98) and 1 or 0)
			end
			for i, tw in ipairs(towers) do
				local a = i / 8 * TAU + pi / 8
				local q = ramp(t, S + 0.06, S + 0.2) * (1 - ramp(t, 1.8, 2.2))
				local base = at(o + c.rot:VectorToWorldSpace(V(sin(a) * R, 0, cos(a) * R))) * c.rot
				rod(tw[1], base, 6 * q, 0.45 * q)
				rod(tw[2], base * CFrame.new(0, 6 * q, 0), 1.2 * q, 0.2 * q)
			end
			for i, o2 in ipairs(dome) do
				local q = window(t, S + 0.1, 2.0, 0.15, 0.3)
				ring(o2, at(o) * yaw((i - 1) * pi / 2 + t * 0.7) * CFrame.Angles(pi / 2, 0, 0), R * q)
			end
			boom(t, S, o + V(0, 0.9, 0) + c.dir * 2, UP)
			group(cross, at(o + c.dir * 2) * c.rot * FLOORM, ramp(t, S, S + 0.1) * (1 - ramp(t, 2.1, 2.5)) * 1.3)
			sparks(t, S, o + c.dir * 2 + V(0, 0.8, 0), 1.4)
		end
		c.shake(t, S, 1.1, 0.2)
		return nil
	end)
end

-- ===================================================================== buffs: emblem flat to the screen + pieces on the body only
local function emblem(c, symbol: string, symbol2: string, S: number, last: number)
	local fx = newFx()
	local parts = {
		{ fx:mesh("EmDisc", DEEP, 0.2), -0.1, 0 },
		{ fx:mesh("EmRing", GOLD, 0.05), 0, 0.7 },
		{ fx:mesh("EmArcA", PALE, 0.1, true), 0.03, -1.8 },
		{ fx:mesh("EmArcB", GOLD), 0.04, -1.8 },
		{ fx:mesh(symbol, GOLD, 0.05), 0.1, 0 },
		{ fx:mesh(symbol2, symbol2 == "SymShieldCross" and DEEP or PALE, 0.05, true), 0.18, 0 },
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
			put(p[1], pivot * CFrame.new(0, 0, p[2]) * CFrame.Angles(0, 0, p[3] * t), s, s, v > 0.02 and 1 or 0)
		end
		return nil
	end)
end
local function feetRings(fx)
	local rs = { fx:mesh("RingGap", PALE, 0.2), fx:mesh("RingThin", WHITE, 0.4) }
	return function(t: number, t0: number, t1: number, p: Vector3)
		for i, o in ipairs(rs) do
			local r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * (i - 1)) * window(t, t0, t1, 0.1, 0.3)
			ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i == 1 and 1.5 or -2)), r)
		end
	end
end

CAST.BulwarkStance = function(c)
	local S = Config.Skills.BulwarkStance.HitDelay
	local fx = newFx()
	local plates = { newFrameWall(fx), newFrameWall(fx), newFrameWall(fx) }
	local feetFx, hit, sparks = feetRings(fx), newHit(fx, 0.9), newSparks(fx, 14, nil, 0.8)
	emblem(c, "SymShield", "SymShieldCross", S, 2.85)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local rise = ramp(t, S - 0.12, S + 0.08)
		local v = rise * (1 - ramp(t, 2.5, 2.85))
		for i, parts in ipairs(plates) do
			local a = i / 3 * TAU + t * 1.7
			local radius = 3 + 2 * (1 - ramp(t, S - 0.1, S + 0.1))
			group(parts, at(p + V(sin(a) * radius, 0.9 - 2 * (1 - rise), cos(a) * radius)) * yaw(a), 0.55 * v)
		end
		hit(t, S, p + V(0, 0.3, 0), UP)
		feetFx(t, S - 0.1, 2.85, p)
		sparks(t, S, p, 0.6)
		return nil
	end)
end

CAST.SteadfastOath = function(c)
	local S = Config.Skills.SteadfastOath.HitDelay
	local fx = newFx()
	local pins, chains = {}, {}
	for i = 1, 4 do
		pins[i] = { fx:rod(GOLD, 0.15, true), fx:rod(WHITE, 0.1), fx:mesh("Dia", PALE, 0) }
		chains[i] = {}
		for j = 1, 7 do
			chains[i][j] = fx:mesh("Dia", j % 2 == 0 and SILVER or PALE, 0.05)
		end
	end
	local feetFx, hit, sparks = feetRings(fx), newHit(fx, 1.0), newSparks(fx, 18, SILVER, 0.8)
	emblem(c, "SymNail", "SymLinks", S, 2.85)
	fx:run(2.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local drive = ramp(t, S - 0.1, S)
		local v = ramp(t, 0.2, 0.35) * (1 - ramp(t, 2.5, 2.85))
		local pts = {}
		for i, pin in ipairs(pins) do
			local a = i / 4 * TAU + pi / 4
			local pos = p + V(cos(a) * 3, 5 * (1 - drive), sin(a) * 3)
			local base = at(pos)
			rod(pin[1], base, 2 * v, 0.34 * v)
			rod(pin[2], base * CFrame.new(0, 2 * v, 0), 0.5 * v, 0.16 * v)
			dia(pin[3], at(pos + V(0, 2.8, 0)), 0.34, 0.5, 0.34, v)
			pts[i] = V(pos.X, p.Y + 1.5, pos.Z)
		end
		local link = ramp(t, S + 0.02, S + 0.25)
		for i, chain in ipairs(chains) do
			local a, b = pts[i], pts[i % 4 + 1]
			for j, o in ipairs(chain) do
				local u = (j - 0.5) / #chain
				local pos = a:Lerp(b, u) - V(0, 0.55 * sin(pi * u), 0)
				dia(o, along(pos, b - a, (j % 2) * pi / 2), 0.14, 0.38, 0.09, u <= link and v or 0)
			end
		end
		hit(t, S, p + V(0, 0.3, 0), UP)
		feetFx(t, S - 0.1, 2.85, p)
		sparks(t, S, p, 0.7)
		return nil
	end)
end

CAST.SecondWind = function(c)
	local S = Config.Skills.SecondWind.HitDelay
	local fx = newFx()
	local win = { fx:mesh("WinArch", GOLD, 0.15), fx:mesh("WinBars", PALE, 0.45) }
	local rose = { fx:mesh("RingGap", WHITE, 0.15), fx:mesh("RingThin", PALE, 0.15) }
	local motes = newMotes(fx, 28, { WHITE, PALE, PALE })
	local bells = { fx:mesh("RingThin", PALE, 0.25), fx:mesh("RingThin", PALE, 0.25), fx:mesh("RingThin", PALE, 0.25) }
	local feetFx = feetRings(fx)
	emblem(c, "SymHeal", "SymWings", S, 3.0)
	fx:run(3.1, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local p = feet(c.char)
		local face = CFrame.lookAt(p, p + flat(r.CFrame.LookVector))
		local rise = ramp(t, 0.15, S)
		local v = ramp(t, 0.15, 0.35) * (1 - ramp(t, 2.6, 3.0))
		group(win, face * CFrame.new(0, -7 * (1 - rise), 2.4), v)
		for i, o in ipairs(rose) do
			ring(o, face * CFrame.new(0, 5.4, 2.4) * CFrame.Angles(pi / 2, 0, 0) * yaw(t * (i == 2 and 1.5 or -1.5)), (1 - (i - 1) * 0.4) * window(t, S, 2.8, 0.15, 0.3))
		end
		motes(t, S - 0.1, 2.9, p, 2.1, 6, 0.8)
		for i, o in ipairs(bells) do -- three soft rings climbing the body = heal pulses
			local u = (t - (S + (i - 1) * 0.35)) / 0.7
			local s = (u >= 0 and u <= 1) and sin(pi * u) or 0
			ring(o, at(p + V(0, 0.4 + 5 * clamp(u, 0, 1), 0)), 2.4 * s)
		end
		feetFx(t, S - 0.1, 3.0, p)
		return nil
	end)
end

-- ===================================================================== defence (lives as long as the real shield does)
local function shieldGone(caster: Player, t: number): boolean
	return t > 0.9 and (caster:GetAttribute("Shield") or 0) <= 0
end

CAST.HoldTheLine = function(c)
	local sk = Config.Skills.HoldTheLine
	local S = sk.HitDelay
	local dur = sk.ShieldTime or 8
	local fx = newFx()
	local walls = {}
	for i = 1, 6 do
		walls[i] = newFrameWall(fx, GOLD, 0.2)
	end
	local ribs = { fx:mesh("RingThin", GOLD, 0.6, true), fx:mesh("RingThin", GOLD, 0.6, true), fx:mesh("RingThin", GOLD, 0.6, true) }
	local crown = { fx:mesh("RingGap", GOLD, 0.2), fx:mesh("RingThin", SILVER, 0.2) }
	local foot = { fx:mesh("RingGap", PALE, 0.2), fx:mesh("RingThin", WHITE, 0.35) }
	local boom, sparks = newHit(fx, 1.4), newSparks(fx, 22)
	local broke: number? = nil
	fx:run(S + dur + 0.4, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		if not broke and (t >= S + dur - 0.3 or shieldGone(c.caster, t)) then
			broke = t
		end
		local up = ramp(t, S, S + 0.2)
		local down = broke and ramp(t, broke, broke + 0.3) or 0
		local v = (t >= S and 1 or 0) * (1 - down)
		for i, parts in ipairs(walls) do
			local a = i / 6 * TAU
			group(parts, at(p + V(sin(a) * 4.2, -3 * (1 - up) - 3 * down, cos(a) * 4.2)) * yaw(a), v > 0.02 and 0.7 or 0)
		end
		for i, o in ipairs(ribs) do
			ring(o, at(p) * yaw((i - 1) * pi / 3 + 0.15) * CFrame.Angles(pi / 2, 0, 0), 4.4 * v * ramp(t, S + 0.06, S + 0.28))
		end
		for i, o in ipairs(crown) do
			ring(o, at(p + V(0, 4.55 + (i - 1) * 0.12, 0)) * yaw(t * (i == 2 and 1.2 or -0.9)), (1.6 - 0.5 * (i - 1)) * v * up)
		end
		for i, o in ipairs(foot) do
			ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i == 2 and 0.5 or -0.4)), (4.9 - (i - 1) * 0.7) * v * up)
		end
		boom(t, S, p + V(0, 0.4, 0), UP)
		sparks(t, S, p, 1.1)
		c.shake(t, S, 0.45, 0.14)
		return broke ~= nil and t > broke + 0.35 or nil
	end)
end

CAST.GuardedRetreat = function(c)
	local sk = Config.Skills.GuardedRetreat
	local dur = sk.ShieldTime or 5
	local fx = newFx()
	local wall = newFrameWall(fx, GOLD, 0.1)
	local core = fx:mesh("WallBase", WHITE, 0.15)
	local footR = fx:mesh("RingGap", PALE, 0.15)
	local sparks = newSparks(fx, 16, SILVER, 0.9)
	local dust = { fx:mesh("RingThin", SILVER, 0.2), fx:mesh("RingThin", SILVER, 0.2) }
	local guard = { fx:mesh("RingThin", SILVER, 0.45), fx:mesh("RingThin", PALE, 0.5) }
	local from, d = c.from, c.dir
	local broke: number? = nil
	fx:run(0.25 + dur + 0.4, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local up = ramp(t, 0.1, 0.22)
		local v = 1 - ramp(t, 1.35, 1.75)
		local spot = from + d * 1.8
		local cf = at(V(spot.X, from.Y - 4.4 * (1 - up) - 4.4 * (1 - v), spot.Z)) * c.rot
		local s = (up > 0.02 and v > 0.02) and 1.15 or 0
		group(wall, cf, s)
		put(core, cf, s)
		ring(footR, at(spot), (1 + 3 * ramp(t, 0.12, 0.4)) * window(t, 0.12, 0.55, 0.02, 0.2))
		for i, o in ipairs(dust) do
			local born = 0.36 + 0.08 * (i - 1)
			ring(o, at(from - d * (5 - 1.4 * (i - 1))), (0.8 + 2.4 * ramp(t, born, born + 0.3)) * window(t, born, born + 0.36, 0.02, 0.2))
		end
		sparks(t, 0.14, spot + V(0, 0.4, 0), 0.8)
		-- two thin bands round the body while the shield pool holds
		if not broke and (t >= dur or shieldGone(c.caster, t)) then
			broke = t
		end
		local g = ramp(t, 0.35, 0.55) * (1 - (broke and ramp(t, broke, broke + 0.3) or 0))
		for i, o in ipairs(guard) do
			ring(o, at(feet(c.char) + V(0, 1.2 + (i - 1) * 2.2, 0)) * yaw(t * (i == 1 and 1.5 or -1.8)), 2.2 * g)
		end
		return broke ~= nil and t > math.max(1.8, broke + 0.35) or nil
	end)
end

-- ===================================================================== thin signs that live as long as the buff does
local AURA = {
	{ attr = "SwsBulwarkUntil", build = function(fx)
		local plates = { newFrameWall(fx, GOLD, 0.45), newFrameWall(fx, GOLD, 0.45) }
		return function(t, char)
			local p = feet(char)
			for i, parts in ipairs(plates) do
				local a = i * pi + t * 1.2
				group(parts, at(p + V(sin(a) * 2.6, 1.1, cos(a) * 2.6)) * yaw(a), 0.32)
			end
		end
	end },
	{ attr = "SwsOathUntil", build = function(fx)
		local rr = fx:mesh("RingThin", SILVER, 0.45)
		local pins = {}
		for i = 1, 4 do
			pins[i] = fx:rod(GOLD, 0.3)
		end
		return function(t, char)
			local p = feet(char)
			ring(rr, at(p + V(0, 0.1, 0)) * yaw(t * 0.5), 2.4)
			for i, o in ipairs(pins) do
				local a = i / 4 * TAU + pi / 4
				rod(o, at(p + V(cos(a) * 2.4, 0, sin(a) * 2.4)), 0.9, 0.18)
			end
		end
	end },
	{ attr = "SwsWindUntil", build = function(fx)
		local list = {}
		for i = 1, 6 do
			list[i] = fx:mesh("Dia", i % 2 == 0 and WHITE or PALE, 0.2)
		end
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(list) do
				local u = (t * 0.45 + i / 6) % 1
				local a = i / 6 * TAU + t * 0.6
				dia(o, at(p + V(cos(a) * 1.9, 0.2 + 5 * u, sin(a) * 1.9)), 0.12, 0.34, 0.12, sin(pi * u))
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
			local on = char ~= nil and rootOf(char) ~= nil and p:GetAttribute("Weapon") == "SwordShield" and (p:GetAttribute(a.attr) or 0) > now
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
				CAST[base](newCtx(caster, char, s.Range or s.Reach or 11, spd))
			end
			return
		end
		extra = type(extra) == "table" and extra or {}
		local c = STATE[caster]
		if c and extra.target then
			c.target = extra.target
		end
		if type(extra.hits) == "table" and pos then
			smallHits(extra.hits, pos, id == "Consecration" and 0.2 or 0.05, id == "BastionSlam" and 0.8 or 0.7)
		end
	end)
	if not ok then
		warn("[SwsRework] " .. id .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC 3-hit (light on 1-2, a small gate on 3)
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
	local fx = newFx()
	local hit = newHit(fx, n == 3 and 1.0 or 0.55)
	local cut = n ~= 3 and { { fx:mesh("Cres", PALE, 0.25), 2.6 }, { fx:mesh("CresThin", WHITE, 0.1), 2.5 } } or nil
	local crest = n == 1 and { fx:mesh("Crest", GOLD, 0.15), fx:mesh("CrestCross", WHITE, 0.1) } or nil
	local bricks = nil
	if n == 2 then
		bricks = {}
		for i = 1, 12 do
			bricks[i] = { fx:rod(i % 2 == 0 and GOLD or PALE, 0.1), random() * TAU, random() * 2.5 + 1.5, random() }
		end
	end
	local door = n == 3 and newGate(fx, 0.15) or nil
	local floorRing = n == 3 and fx:mesh("RingGap", PALE, 0.2) or nil
	local sparks = n == 3 and newSparks(fx, 14, nil, 0.8) or nil
	local own = attacker == player
	local contact: Vector3? = nil
	local shaken = false
	fx:run(S + 0.5, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local f = flat(r.CFrame.LookVector)
		local rot = CFrame.lookAt(Vector3.zero, f)
		local tr = rootOf(target)
		local near = tr and (tr.Position - r.Position).Magnitude < 12
		if t >= S and not contact then
			contact = near and (tr :: BasePart).Position - f * 0.6 or r.Position + f * 4
		end
		local p = feet(char)
		if cut then
			local sweep = n == 1 and 1 or -1
			local k = ramp(t, S - 0.06, S + 0.12)
			local v = window(t, S - 0.06, S + 0.18, 0.04, 0.1)
			local centre = p + f * 1.6 + rot.RightVector * (sweep * (1.2 - 2.4 * k)) + V(0, 3.0 + (n == 2 and -1 + 2 * k or 0), 0)
			-- laid almost flat, bulging forward; the backhand one is tilted so it rises
			local cf = at(centre) * rot * CFrame.Angles(0, 0, n == 2 and 0.6 or 0) * FLOORM * CFrame.Angles(0, 0, (n == 1 and 0.12 or -0.75) + sweep * (0.5 - k))
			for _, part in ipairs(cut) do
				put(part[1], cf, part[2] * v, part[2] * v, v)
			end
		end
		if contact then
			if near then
				hit(t, S, contact, f)
			end
			if crest then
				local v = window(t, S, S + 0.28, 0.03, 0.14)
				group(crest, at(contact + V(0, 0.2, 0) - f * 0.5) * rot, v * (1 + 0.4 * ramp(t, S, S + 0.25)))
			end
			if bricks then
				for _, b in ipairs(bricks) do
					local u = (t - S) / 0.45
					local s = (u >= 0 and u <= 1) and 1 - ramp(u, 0.6, 1) or 0
					local d = V(cos(b[2]), 0, sin(b[2]))
					local pos = contact + d * (b[3] * 0.6 * sm(u)) + V(0, (1 + 2.5 * b[4]) * u - 3.5 * u * u, 0)
					rod(b[1], at(pos) * yaw(b[2]) * CFrame.Angles(u * 6, 0, 0), 0.28 * s, 0.3 * s)
				end
			end
		end
		if door then
			local up = ramp(t, S - 0.1, S)
			local v = window(t, S - 0.1, S + 0.34, 0.03, 0.16)
			group(door, at(p + f * (2.2 + 1.8 * up) + V(0, 1.0, 0)) * rot, 0.55 * v)
		end
		if floorRing and contact then
			ring(floorRing, at(V(contact.X, p.Y + 0.05, contact.Z)), (0.8 + 3 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.4, 0.02, 0.2))
		end
		if sparks and contact then
			sparks(t, S, contact, 0.8)
			if own and near and not shaken then
				shaken = true
				shake(0.35, 0.1)
			end
		end
		return nil
	end)
end)
