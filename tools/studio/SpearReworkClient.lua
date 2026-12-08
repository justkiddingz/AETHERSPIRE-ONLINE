-- SPEAR REWORK effects, style "the wind itself" (user 2026-12-08 "เอาเข้าเกมได้เลย"). Port of the approved Blender preview
-- Assets/Blender/scripts/spear_rework_all.py: every skill has its OWN wind shape, plus the new basic 3-hit. Replaces
-- SpearSkillClient (disabled, backup in ServerStorage) and SkillFXClient's spearThrustFX. This script also plays the spear
-- skill moves. Meshes: Assets.FX.SpearReworkFX (spear_rw_kit.py). Effect times are the move's own seconds / cast speed.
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
local LineLight = require(Shared:WaitForChild("LineLight")) -- light running along each effect line
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("SpearReworkFX")
local V = Vector3.new
local sin, cos, pi, exp, clamp, random = math.sin, math.cos, math.pi, math.exp, math.clamp, math.random
local TAU = pi * 2
local TIP = 5.13

-- Neon blooms in game: much darker than the Blender preview
local DEEP = Color3.fromRGB(8, 60, 40)
local GREEN = Color3.fromRGB(14, 95, 55)
local MINT = Color3.fromRGB(28, 135, 78)
local WHITE = Color3.fromRGB(100, 175, 140)
local RED = Color3.fromRGB(185, 28, 48)
local UP = V(0, 1, 0)

local folder = Instance.new("Folder")
folder.Name = "SpearReworkLive"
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
local function flat(v: Vector3): Vector3
	local f = V(v.X, 0, v.Z)
	return f.Magnitude > 0.01 and f.Unit or V(0, 0, -1)
end
local function unit(v: Vector3, fb: Vector3?): Vector3
	return v.Magnitude > 0.01 and v.Unit or (fb or V(0, 0, -1))
end
local function along(p: Vector3, d: Vector3, spin: number?): CFrame -- +Y follows d
	local y = unit(d, UP)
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
	l.Color, l.Brightness, l.Range = MINT, bright, range
	l.Parent = a
	a.Parent = folder
	game:GetService("TweenService"):Create(l, TweenInfo.new(dur), { Brightness = 0 }):Play()
	game:GetService("Debris"):AddItem(a, dur)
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
function Fx:mesh(name: string, color: Color3, tr: number?)
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	dress(p, color)
	table.insert(self.parts, p)
	return { p = p, light = color ~= DEEP and LineLight.new(p, name, color, "Spear") or nil, size = t.Size, off = t:GetAttribute("Off") or Vector3.zero, tr = math.min(0.85, (tr or 0) + (name:sub(1, 2) == "Em" and 0 or name:sub(1, 3) == "Sym" and 0 or 0.1)) }
end
function Fx:rod(color: Color3, width: number, tr: number?)
	local p = Instance.new("Part")
	dress(p, color)
	table.insert(self.parts, p)
	return { p = p, w = width, tr = tr or 0 }
end
function Fx:destroy()
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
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
			warn("[SpearRework] " .. tostring(stop))
			finish()
		elseif stop then
			finish()
		end
	end)
end

local function put(rec, cf: CFrame, sx: number, sy: number?, sz: number?)
	local y, z = sy or sx, sz or sx
	if math.min(sx, y, z) < 0.02 then
		rec.p.Transparency = 1
		if rec.light then
			rec.light:hide()
		end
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
local function ring(rec, cf: CFrame, r: number)
	put(rec, cf, r, math.min(r, 1.5), r)
end
-- a straight streak starting at p, running len along d
local function streak(rec, p: Vector3, d: Vector3, len: number, s: number)
	if s < 0.02 or len < 0.05 then
		rec.p.Transparency = 1
		return
	end
	rec.p.Size = V(rec.w * s, len, rec.w * s)
	rec.p.CFrame = along(p + unit(d) * (len / 2), d)
	rec.p.Transparency = rec.tr
end

-- flash + ring across the thrust
local function newHit(fx, size: number)
	local a, b, r = fx:mesh("Burst", WHITE, 0.1), fx:mesh("Burst16", MINT, 0.15), fx:mesh("RingGap", MINT, 0.15)
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		local on = t >= t0 and t < t0 + 0.35
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) or 0
		put(a, along(p, d, t), 2.2 * size * s)
		put(b, along(p - d * 0.3, d, -t), 2.9 * size * s)
		ring(r, along(p, d), on and (0.5 + 2.5 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * size or 0)
	end
end

local function newLeaves(fx, n: number, size: number?)
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Leaf", i % 3 ~= 0 and MINT or GREEN), random() * TAU, random(), random(), size or 1 }
	end
	return function(t: number, t0: number, t1: number, c: Vector3, r0: number, r1: number, height: number, spin: number?)
		for _, l in ipairs(list) do
			local born = t0 + l[3] * math.max(0.01, (t1 - t0) - 0.5)
			local u = (t - born) / 0.7
			local s = (u >= 0 and u <= 1) and (1 - ramp(u, 0.65, 1)) * ramp(u, 0, 0.15) or 0
			local a = l[2] + (t - born) * (spin or 6)
			local r = r0 + (r1 - r0) * l[4]
			local y = height * (0.15 + 0.85 * l[4]) * (u > 0 and 0.4 + 0.6 * u or 0)
			put(l[1], at(c + V(cos(a) * r, y, sin(a) * r)) * CFrame.Angles(a * 2.5, 0, 0), s * l[5])
		end
	end
end

local function many(fx, name: string, colors: { Color3 }, tr: number?)
	local out = {}
	for i, c in ipairs(colors) do
		out[i] = fx:mesh(name, c, tr)
	end
	return out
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
	function c.look() -- follow the target while it lives (keeps the last spot after it dies)
		local live = rootOf(c.target)
		if live then
			c.hitP = live.Position
		elseif not c.hitP then
			c.hitP = c.start + c.dir * 7
		end
		if not c.floor then
			c.floor = ground(c.hitP)
		end
		c.T = V(c.hitP.X, c.floor + 0.12, c.hitP.Z)
		return live ~= nil
	end
	c.look()
	-- preview coords relative to the target: x right, y up from its ground, z toward the caster
	function c.tp(x: number, y: number, z: number): Vector3
		return c.T + c.rot:VectorToWorldSpace(V(x, y, z))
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

local function once(c, key: string, t: number, when: number): boolean
	if t >= when and not c[key] then
		c[key] = true
		return true
	end
	return false
end

-- ===================================================================== the skills
local CAST = {}

-- 1 Gale Lunge: a drill that carries you through, leaving a tunnel
CAST.GaleLunge = function(c)
	local S = Config.Skills.GaleLunge.HitDelay
	local fx = newFx()
	local drill = many(fx, "Drill", { MINT, GREEN, WHITE, DEEP }, 0.15)
	local tunnel = many(fx, "RingGap", { MINT, WHITE, MINT, GREEN, MINT }, 0.2)
	local lines = {}
	for i = 1, 14 do
		lines[i] = { fx:rod(i % 3 == 0 and WHITE or MINT, 0.1, 0.2), random() * 4 - 2, random() * 3.8 - 1.6, random() }
	end
	local hit, leaves = newHit(fx, 1.3), newLeaves(fx, 18)
	local d = c.dir
	local right = d:Cross(UP)
	local length = c.target and clamp((c.hitP - c.start).Magnitude, 8, 30) or 14
	fx:run(1.4, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local has = c.look()
		local through = 4 * ramp(t, S, S + 0.18)
		local v = window(t, 0.04, S + 0.24, 0.05, 0.14)
		local base = r.Position + V(0, 0.3, 0) - d * (1.8 - through)
		for i, o in ipairs(drill) do
			put(o, along(base, d, t * 30 + i * 1.57), v)
		end
		for i, o in ipairs(tunnel) do
			local born = 0.06 + i * 0.045
			ring(o, along(c.start + d * (length * (i - 1) / 5), d), (0.9 + 1.6 * ramp(t, born, born + 0.45)) * window(t, born, born + 0.55, 0.03, 0.3))
		end
		for _, l in ipairs(lines) do
			local born = 0.04 + l[4] * 0.2
			local k = ramp(t, born, born + 0.2)
			local s = window(t, born, born + 0.28, 0.03, 0.1)
			streak(l[1], c.start + right * l[2] + V(0, l[3], 0) + d * (length * k - 3), d, 2.5 * s, s)
		end
		if has then
			hit(t, S, c.hitP, d)
			c.shake(t, S, 0.35, 0.12)
		end
		leaves(t, S, S + 0.9, c.T + V(0, 1, 0), 0.8, 3, 4)
		return nil
	end)
end

-- 2 Cyclone Sweep: a wide flat disc of storm round the caster
CAST.CycloneSweep = function(c)
	local sk = Config.Skills.CycloneSweep
	local strikes = sk.HitTimes
	local fx = newFx()
	local arms = {}
	for i, col in ipairs({ MINT, WHITE, GREEN, MINT, DEEP, GREEN }) do
		arms[i] = fx:mesh(i % 2 == 1 and "Arm" or "ArmThin", col, 0.25)
	end
	local head = many(fx, "Swirl", { MINT, WHITE, GREEN }, 0.2)
	local rim = { fx:mesh("RingThin", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.4) }
	local leaves = newLeaves(fx, 40)
	local wide = (sk.Radius or 11) / 11
	fx:run(1.8, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local beat = 0
		for _, s in ipairs(strikes) do
			beat += exp(-((t - s) / 0.07) ^ 2)
		end
		local grow = ramp(t, 0.45, strikes[1]) * (1 - ramp(t, 1.4, 1.75))
		local s = grow * (0.92 + 0.14 * beat) * wide
		for i, o in ipairs(arms) do
			put(o, at(p + V(0, 2.1 + ((i - 1) % 3) * 0.35, 0)) * yaw(-t * 11 - (i - 1) * (TAU / 6 + 0.05)), s, grow, s)
		end
		for i, o in ipairs(head) do
			local v = window(t, 0.28, 1.35, 0.15, 0.25)
			put(o, at(p + V(0, 7.1 + i * 0.25, 0)) * yaw(-t * 16 - i * 2.09), v)
		end
		for i, o in ipairs(rim) do
			ring(o, at(p + V(0, 0.04 * i, 0)) * yaw(t * (i == 2 and 2 or -3)), (6 + 4.6 * ramp(t, 0.5, strikes[1])) * window(t, 0.5, 1.7, 0.1, 0.3) * wide)
		end
		leaves(t, 0.5, 1.7, p, 2.5, 10 * wide, 4, 9)
		c.shake(t, strikes[#strikes], 0.4, 0.14)
		return nil
	end)
end

-- 3 Pinning Thrust: wind wraps the spear, three drills, then the pinning pillar
CAST.PinningThrust = function(c)
	local sk = Config.Skills.PinningThrust
	local S = sk.HitTimes
	local S4 = S[4]
	local fx = newFx()
	local wrap = many(fx, "Wrap", { MINT, WHITE, GREEN }, 0.15)
	local drills = {}
	for i = 1, 3 do
		drills[i] = { many(fx, "Drill", { MINT, GREEN, WHITE }, 0.15), { fx:mesh("RingGap", MINT, 0.15), fx:mesh("RingThin", WHITE, 0.3) } }
	end
	local tornado = many(fx, "Funnel", { MINT, GREEN, WHITE, MINT, DEEP }, 0.45)
	local nail = { fx:mesh("Blade", MINT, 0.2), fx:mesh("Blade", WHITE) }
	local hits = { newHit(fx, 0.6), newHit(fx, 0.6), newHit(fx, 0.6), newHit(fx, 1.4) }
	local floor = { fx:mesh("RingGap", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.35) }
	local leaves = newLeaves(fx, 28)
	local d = c.dir
	local pinned = sk.StunDuration or 4
	fx:run(S4 + pinned + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local grip, axis = spearOf(c.char)
		local v = window(t, 0.1, 1.5, 0.15, 0.25)
		local swell = 1 + 0.5 * exp(-((t - 0.3) / 0.15) ^ 2)
		for i, o in ipairs(wrap) do
			put(o, along(grip + axis * (TIP - 4.6), axis, t * 16 + i * 2.09), v * swell, v, v * swell)
		end
		for i, set in ipairs(drills) do
			local s = S[i]
			local k = ramp(t, s - 0.05, s + 0.07)
			local vv = window(t, s - 0.05, s + 0.22, 0.04, 0.12)
			local open = 1 + 0.4 * ramp(t, s + 0.05, s + 0.2)
			for j, o in ipairs(set[1]) do
				put(o, along(c.hitP - d * (5.2 - 5 * k), d, t * 26 + j * 2.09), vv * open, vv, vv * open)
			end
			for j, o in ipairs(set[2]) do
				ring(o, along(c.hitP + d * (0.4 - (j - 1) * 2.2), d), (0.6 + 2.2 * ramp(t, s, s + 0.2)) * window(t, s, s + 0.24, 0.02, 0.12))
			end
			if has then
				hits[i](t, s, c.hitP, d)
			end
		end
		local tv = window(t, S4 - 0.06, 2.35, 0.1, 0.3)
		local rise = ramp(t, S4 - 0.06, S4 + 0.2)
		for i, o in ipairs(tornado) do
			local w = 0.6 + 0.08 * i
			put(o, at(c.T - V(0, 0.12, 0)) * yaw(-t * (9 + i) - i * 1.26), tv * w, tv * (0.2 + 0.8 * rise), tv * w)
		end
		local drop = ramp(t, S4 - 0.12, S4 + 0.02)
		local nv = window(t, S4 - 0.14, 2.2, 0.03, 0.25)
		put(nail[1], along(c.T + V(0, 20 - 13.6 * drop, 0), -UP, t * 2), nv)
		put(nail[2], along(c.T + V(0, 20.4 - 13.6 * drop, 0), -UP, t * 2), nv * 0.45, nv * 1.06, nv * 0.45)
		if has then
			hits[4](t, S4 + 0.02, c.T + V(0, 1, 0), UP)
		end
		-- the seal on the ground stays as long as the target is pinned
		local hold = has
		for i, o in ipairs(floor) do
			local r = t >= S4 and (1 + (5 - 2 * (i - 1)) * ramp(t, S4, S4 + 0.3)) * (1 - ramp(t, hold and S4 + pinned - 0.4 or 2, hold and S4 + pinned or 2.4)) or 0
			ring(o, at(c.T + V(0, 0.05 * i, 0)) * yaw(t * (i == 2 and 1.4 or -0.8)), r)
		end
		leaves(t, S4, 2.4, c.T, 1.2, 3.4, 7, 8)
		if once(c, "boom", t, S4) then
			pulse(c.T + V(0, 3, 0), 4, 22, 0.4)
		end
		c.shake(t, S4, 0.55, 0.14)
		return nil
	end)
end

-- 4 Razor Gale: crescent wind blades sprayed in a cone
CAST.RazorGale = function(c)
	local sk = Config.Skills.RazorGale
	local strikes = sk.HitTimes
	local angles = { -34, 22, -8, 36, -24, 6 }
	local tilts = { -38, 38, -14, 24, -30, 12 }
	local fx = newFx()
	local blades = {}
	for i, s in ipairs(strikes) do
		blades[i] = {
			s = s,
			a = math.rad(angles[(i - 1) % 6 + 1]),
			tilt = math.rad(tilts[(i - 1) % 6 + 1]),
			parts = { { fx:mesh("Cres", MINT, 0.2), 3.5 }, { fx:mesh("CresThin", WHITE), 3.42 }, { fx:mesh("CresThin", RED, 0.1), 2.5 }, { fx:mesh("CresThin", GREEN, 0.2), 4.1 } },
		}
	end
	local cone = { fx:rod(MINT, 0.14, 0.4), fx:rod(MINT, 0.14, 0.4) }
	local leaves = newLeaves(fx, 24)
	local d = c.dir
	local half = math.rad((sk.ArcDegrees or 90) / 2)
	fx:run(1.8, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		for _, b in ipairs(blades) do
			local k = (t - (b.s - 0.03)) / 0.3
			local vis = (k >= 0 and k <= 1) and (1 - ramp(k, 0.7, 1)) * ramp(k, 0, 0.12) or 0
			local dd = yaw(-b.a):VectorToWorldSpace(d)
			local pos = p + V(0, 3, 0) + dd * (1.5 + 10 * sm(k))
			local sc = vis * (0.65 + 0.65 * sm(k))
			for _, part in ipairs(b.parts) do
				local R = part[2] * sc
				put(part[1], along(pos - dd * 3.5 * sc, dd) * yaw(1.15 + b.tilt), R)
			end
		end
		for i, o in ipairs(cone) do
			local dd = yaw(i == 1 and half or -half):VectorToWorldSpace(d)
			local v = window(t, 0.45, 1.45, 0.1, 0.25)
			streak(o, p + dd * 1.5, dd, (sk.Reach or 11) * 0.9 * ramp(t, 0.45, 0.65), v)
		end
		leaves(t, 0.5, 1.8, p + d * 6 + V(0, 1, 0), 1, 5, 3.5)
		c.shake(t, strikes[#strikes], 0.35, 0.12)
		return nil
	end)
end

-- 5 Rending Flurry: coils bind the target ring by ring, then rip off
CAST.RendingFlurry = function(c)
	local sk = Config.Skills.RendingFlurry
	local strikes = sk.HitTimes
	local heavy = strikes[#strikes]
	local fx = newFx()
	local coils, stabs, hits = {}, {}, {}
	for i = 1, 5 do
		coils[i] = { fx:mesh("Coil", i % 2 == 1 and MINT or GREEN, 0.15), fx:mesh("Coil", WHITE, 0.2) }
		stabs[i] = { fx:rod(WHITE, 0.18), fx:rod(MINT, 0.44, 0.45), random() * 1.2 - 0.6, random() * 1.6 - 0.7 }
		hits[i] = newHit(fx, 0.5)
	end
	local big = newHit(fx, 1.5)
	local rip = many(fx, "Cres", { MINT, RED, WHITE, GREEN }, 0.15)
	local drill = many(fx, "Drill", { MINT, GREEN, WHITE }, 0.15)
	local reds = {}
	for i = 1, 22 do
		reds[i] = { fx:mesh("Leaf", RED), random() * TAU, random() * 3 + 1.5, random() * 3 }
	end
	local leaves = newLeaves(fx, 20)
	local d = c.dir
	local right = d:Cross(UP)
	fx:run(2.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		for i = 1, 5 do
			local s, st = strikes[i], stabs[i]
			local off = right * st[3] + V(0, st[4], 0)
			if has then
				hits[i](t, s, c.hitP + off - d * 0.5, d)
			end
			local v = window(t, s - 0.04, s + 0.1, 0.02, 0.06)
			local tip = c.hitP + off - d * (1.2 - 2.6 * ramp(t, s - 0.04, s + 0.03))
			streak(st[1], tip - d * 4, d, 4 * v, v)
			streak(st[2], tip - d * 3, d, 2.6 * v, v)
		end
		local tight = ramp(t, strikes[5] + 0.08, heavy)
		local gone = ramp(t, heavy, heavy + 0.14)
		for i, co in ipairs(coils) do
			local s = strikes[i]
			local on = ramp(t, s, s + 0.09)
			local r = (1.6 - 0.6 * on) * (1 - 0.42 * tight) + 1.8 * gone
			local vis = (t >= s and has) and 1 - gone or 0
			local cf = at(c.T + V(0, 0.4 + (i - 1) * 0.95, 0)) * yaw(t * (i % 2 == 1 and 7 or -7)) * CFrame.Angles(0.18 * (-1) ^ i, 0, 0)
			for _, o in ipairs(co) do
				put(o, cf, r * vis, vis, r * vis)
			end
		end
		local v = window(t, heavy - 0.1, heavy + 0.2, 0.04, 0.1)
		for i, o in ipairs(drill) do
			put(o, along(c.hitP - d * (6 - 5.5 * ramp(t, heavy - 0.08, heavy + 0.04)), d, t * 26 + i * 2.09), v)
		end
		if has then
			big(t, heavy, c.hitP, d)
			for i, o in ipairs(rip) do
				local k = ramp(t, heavy, heavy + 0.3)
				local vis = window(t, heavy, heavy + 0.42, 0.02, 0.2)
				local a = (i - 1) * pi / 2 + 0.5
				local dd = c.rot:VectorToWorldSpace(V(cos(a), sin(a), 0))
				local R = 2.8 * vis * (0.6 + 0.6 * k)
				put(o, along(c.hitP + dd * (0.3 + 2.6 * k) - dd * 2.8, dd), R)
			end
			for _, rd in ipairs(reds) do
				local u = (t - heavy) / 0.7
				local s = (u >= 0 and u <= 1) and 1 - ramp(u, 0.6, 1) or 0
				local out = V(cos(rd[2]), 0, sin(rd[2]))
				local pos = c.T + out * rd[3] * sm(u) + V(0, 3 + rd[4] * 0.6 - 4 * math.max(0, u) ^ 2, 0)
				put(rd[1], along(pos, out + V(0, 0.4, 0)), s * 1.2)
			end
		end
		leaves(t, strikes[1], 2.2, c.T, 1.6, 2.8, 5, 10)
		if once(c, "boom", t, heavy) then
			pulse(c.hitP, 4, 20, 0.35)
		end
		c.shake(t, heavy, 0.5, 0.14)
		return nil
	end)
end

-- 6 Skyfall: leap on a jet of wind, ride it down inside a column from the sky
CAST.Skyfall = function(c)
	local sk = Config.Skills.Skyfall
	local S = sk.HitDelay
	local r0 = rootOf(c.char) :: BasePart
	local from = feet(c.char)
	local fx = newFx()
	local lift = { fx:mesh("RingGap", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.35) }
	local jet = many(fx, "Jet", { MINT, WHITE, GREEN }, 0.2)
	local ride = many(fx, "Drill", { MINT, GREEN, WHITE }, 0.25)
	local column = many(fx, "Column", { MINT, GREEN, WHITE, DEEP, MINT }, 0.45)
	local wave = { fx:mesh("RingGap", MINT, 0.15), fx:mesh("RingThin", WHITE, 0.25), fx:mesh("RingGap", GREEN, 0.3) }
	local spikes = {}
	for i = 1, 14 do
		spikes[i] = { fx:mesh("Blade", i % 2 == 0 and GREEN or MINT, 0.2), i / 14 * TAU, (random() * 2.6 + 2) / 6 }
	end
	local hit = newHit(fx, 1.8)
	local leaves = newLeaves(fx, 36, 1.2)
	-- where the caster will land (same rule as the server)
	local land
	local tr = rootOf(c.target)
	if tr then
		local back = flat(r0.Position - tr.Position)
		land = tr.Position + back * ((c.target:GetAttribute("Radius") or 1.5) + (sk.StopShort or 1.5))
	end
	fx:run(2.5, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		for i, o in ipairs(lift) do
			local born = 0.3 + 0.04 * (i - 1)
			ring(o, at(from + V(0, 0.05 * i, 0)), (0.8 + (3.4 - (i - 1)) * ramp(t, born, 0.55)) * window(t, born, 0.7, 0.02, 0.2))
		end
		local v = window(t, 0.3, 0.66, 0.04, 0.18)
		for i, o in ipairs(jet) do
			put(o, at(from) * yaw(t * 18 + i * 2.09), v, v * ramp(t, 0.3, 0.5), v)
		end
		v = window(t, 0.5, S + 0.04, 0.08, 0.05)
		for i, o in ipairs(ride) do
			put(o, along(r.Position + V(0, 3.4, 0), -UP, -t * 20 + i * 2.09), v)
		end
		if t >= S - 0.14 and not c.spot then
			local sp = c.strikeOrigin or land or r.Position
			c.spot = V(sp.X, ground(sp) + 0.12, sp.Z)
		end
		local p = c.spot
		if p then
			local cv = window(t, S - 0.14, 1.75, 0.05, 0.35)
			local fall = ramp(t, S - 0.14, S + 0.02)
			local thin = 1 - 0.75 * ramp(t, 1.2, 1.75)
			for i, o in ipairs(column) do
				local w = (1.3 - 0.13 * (i - 1)) * thin * cv
				put(o, at(p + V(0, 22 * (1 - fall), 0)) * yaw(-t * (10 + i) - i * 1.26), w, cv, w)
			end
			hit(t, S, p + V(0, 1.1, 0), UP)
			for i, o in ipairs(wave) do
				local born = S + 0.05 * (i - 1)
				local rr = t >= born and (1.5 + (9.5 - 1.5 * (i - 1)) * ramp(t, born, born + 0.35)) * (1 - ramp(t, 1.7, 2.2)) or 0
				ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i - 2)), rr)
			end
			for _, sp in ipairs(spikes) do
				local s = ramp(t, S + 0.03, S + 0.16) * (1 - ramp(t, 1.7, 2.2))
				local out = V(cos(sp[2]), 0, sin(sp[2]))
				put(sp[1], along(p + out * 4.2, V(out.X * 0.6, 1, out.Z * 0.6)), 0.55 * s, sp[3] * s * 1.6, 0.55 * s)
			end
			leaves(t, S, 2.5, p, 2, 8, 5, 6)
			if once(c, "boom", t, S) then
				pulse(p + V(0, 4, 0), 6, 34, 0.5)
			end
		end
		c.shake(t, S, 1.0, 0.2)
		return nil
	end)
end

-- ===================================================================== buffs: emblem flat to the screen + wind on the body only
local function emblem(c, symbol: string, S: number, last: number)
	local fx = newFx()
	local parts = {
		{ fx:mesh("EmDisc", DEEP, 0.15), -0.1, 0 },
		{ fx:mesh("EmRing", MINT, 0.1), 0, 1.2 },
		{ fx:mesh("EmArcA", WHITE), 0.03, -2.4 },
		{ fx:mesh("EmArcB", GREEN), 0.04, -2.4 },
		{ fx:mesh(symbol, WHITE), 0.12, symbol == "SymStorm" and -3 or 0 },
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
	local rs = { fx:mesh("RingGap", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.4) }
	return function(t: number, t0: number, t1: number, p: Vector3)
		for i, o in ipairs(rs) do
			local r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * (i - 1)) * window(t, t0, t1, 0.1, 0.3)
			ring(o, at(p + V(0, 0.05 * i, 0)) * yaw(t * (i == 1 and 2.5 or -3.5)), r)
		end
	end
end

CAST.KeenPoint = function(c)
	local S = Config.Skills.KeenPoint.HitDelay
	local fx = newFx()
	local squeeze = many(fx, "RingGap", { MINT, WHITE, GREEN, MINT }, 0.2)
	local feetFx, leaves = feetRings(fx), newLeaves(fx, 14, 0.8)
	local flash = fx:mesh("Burst", WHITE)
	emblem(c, "SymNeedle", S, 2.4)
	fx:run(2.4, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local grip, axis = spearOf(c.char)
		for i, o in ipairs(squeeze) do
			local born = 0.15 + (i - 1) * 0.1
			local k = ramp(t, born, born + 0.22)
			ring(o, along(grip + axis * (0.8 + (i - 1) * 1.1), axis), (2.4 - 2.1 * k) * window(t, born, born + 0.26, 0.04, 0.06))
		end
		put(flash, along(grip + axis * TIP, camera.CFrame.LookVector), 1.6 * window(t, S, S + 0.14, 0.02, 0.09))
		feetFx(t, S - 0.2, 2.4, feet(c.char))
		leaves(t, 0.2, 2.4, feet(c.char), 1.2, 2.2, 4, 7)
		return nil
	end)
end

CAST.Tailwind = function(c)
	local S = Config.Skills.Tailwind.HitDelay
	local fx = newFx()
	local legs = many(fx, "Legs", { MINT, WHITE, GREEN, MINT, GREEN, WHITE }, 0.2)
	local wings = { { fx:mesh("Cres", MINT, 0.2), -1, 1.7 }, { fx:mesh("Cres", MINT, 0.2), 1, 1.7 }, { fx:mesh("CresThin", WHITE), -1, 1.2 }, { fx:mesh("CresThin", WHITE), 1, 1.2 } }
	local stomp = fx:mesh("RingGap", MINT, 0.2)
	local feetFx, leaves = feetRings(fx), newLeaves(fx, 22)
	emblem(c, "SymSwift", S, 2.4)
	fx:run(2.5, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local p = feet(c.char)
		local v = ramp(t, S - 0.1, S + 0.15) * (1 - ramp(t, 2.1, 2.5))
		for i, o in ipairs(legs) do
			put(o, at(p + V(0, 0.3 + ((i - 1) % 3) * 0.55, 0)) * yaw(t * (8 + (i - 1) % 2 * 2) + i * 1.05), v)
		end
		local face = CFrame.lookAt(p, p + flat(r.CFrame.LookVector))
		for i, w in ipairs(wings) do
			local s = v * (0.9 + 0.1 * sin(t * 7 + i)) * w[3]
			local high = i > 2 and -0.5 or 0
			put(w[1], face * CFrame.new(w[2] * 0.7, 0.9 + high, 0.6) * CFrame.Angles(0, 0, -w[2] * 1.2) * yaw(w[2] * 1.1), s)
		end
		ring(stomp, at(p), (0.8 + 3 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.34, 0.02, 0.2))
		feetFx(t, S - 0.1, 2.5, p)
		leaves(t, S, 2.5, p, 1.4, 2.4, 3, 11)
		return nil
	end)
end

CAST.StormAvatar = function(c)
	local S = Config.Skills.StormAvatar.HitDelay
	local fx = newFx()
	local armor = many(fx, "Armor", { MINT, GREEN, WHITE, MINT }, 0.4)
	local halos = { fx:mesh("RingThin", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.4), fx:mesh("RingGap", GREEN, 0.25) }
	local upw = many(fx, "Wrap", { MINT, WHITE }, 0.2)
	local crash = fx:mesh("RingGap", WHITE, 0.2)
	local feetFx, leaves = feetRings(fx), newLeaves(fx, 40)
	emblem(c, "SymStorm", S, 2.6)
	fx:run(2.7, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local grip, axis = spearOf(c.char)
		local v = window(t, 0.3, S + 0.35, 0.2, 0.2)
		for i, o in ipairs(upw) do
			put(o, along(grip - axis * 1.5, axis, t * 16 + i * pi), v, v * 1.4, v)
		end
		local a = ramp(t, S - 0.05, S + 0.2) * (1 - ramp(t, 2.3, 2.7))
		for i, o in ipairs(armor) do
			local w = (1.05 - 0.07 * (i - 1)) * a
			put(o, at(p + V(0, 0.1, 0)) * yaw(-t * (7 + i) - i * 1.57), w, a, w)
		end
		for i, o in ipairs(halos) do
			ring(o, at(p + V(0, 1.2 + (i - 1) * 1.7, 0)) * yaw(t * (4 - (i - 1) * 3)) * CFrame.Angles(0.22 * (i - 2), 0, 0), (2.3 + 0.2 * (i - 1)) * a)
		end
		ring(crash, at(p), (1 + 5 * ramp(t, S, S + 0.35)) * window(t, S, S + 0.4, 0.02, 0.2))
		feetFx(t, S - 0.2, 2.7, p)
		leaves(t, S - 0.2, 2.7, p, 1.8, 3, 6.5, 8)
		if once(c, "boom", t, S) then
			pulse(p + V(0, 4, 0), 4, 26, 0.6)
		end
		return nil
	end)
end

-- ===================================================================== defence
CAST.WindVault = function(c)
	local fx = newFx()
	local from = feet(c.char)
	local kick = { fx:mesh("RingGap", MINT, 0.15), fx:mesh("RingThin", WHITE, 0.3), fx:mesh("RingGap", GREEN, 0.3) }
	local spring = many(fx, "Jet", { MINT, WHITE, GREEN }, 0.2)
	local under = many(fx, "Under", { MINT, WHITE, GREEN }, 0.2)
	local land = { fx:mesh("RingGap", MINT, 0.2), fx:mesh("RingThin", WHITE, 0.35) }
	local leaves = newLeaves(fx, 20)
	local landAt: Vector3? = nil
	fx:run(1.4, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		for i, o in ipairs(kick) do
			local born = 0.28 + 0.04 * (i - 1)
			ring(o, at(from + V(0, 0.3 * (i - 1), 0)), (0.7 + (3.2 - 0.6 * (i - 1)) * ramp(t, born, born + 0.25)) * window(t, born, born + 0.32, 0.02, 0.18))
		end
		local v = window(t, 0.28, 0.62, 0.04, 0.2)
		for i, o in ipairs(spring) do
			put(o, at(from) * yaw(t * 20 + i * 2.09), v, v * (0.3 + 0.7 * ramp(t, 0.28, 0.45)), v)
		end
		v = window(t, 0.36, 0.8, 0.06, 0.12)
		for i, o in ipairs(under) do
			put(o, at(r.Position + V(0, -1.7, 0)) * yaw(-t * 18 - i * 2.09), v)
		end
		if t >= 0.74 and not landAt then
			landAt = feet(c.char)
		end
		for i, o in ipairs(land) do
			local born = 0.74 + 0.04 * (i - 1)
			ring(o, at((landAt or from) + V(0, 0.05 * i, 0)), (0.8 + 2.6 * ramp(t, born, born + 0.3)) * window(t, born, born + 0.35, 0.02, 0.22))
		end
		leaves(t, 0.28, 1.4, from, 1, 2.8, 3.5, 9)
		return nil
	end)
end

CAST.GaleWall = function(c)
	local sk = Config.Skills.GaleWall
	local over = (sk.HitDelay or 0.3) + (sk.EvadeTime or 4)
	local fx = newFx()
	local walls = many(fx, "Wall", { MINT, GREEN, WHITE, MINT, GREEN, DEEP }, 0.55)
	local bands = { fx:mesh("RingThin", MINT, 0.3), fx:mesh("RingThin", WHITE, 0.5), fx:mesh("RingThin", GREEN, 0.3) }
	local footR = fx:mesh("RingGap", MINT, 0.2)
	local leaves = {}
	for i = 1, 4 do
		leaves[i] = newLeaves(fx, 14)
	end
	fx:run(over + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		local v = ramp(t, 0.18, 0.38) * (1 - ramp(t, over, over + 0.3))
		local out = 1 + 0.45 * ramp(t, over, over + 0.3)
		for i, o in ipairs(walls) do
			local spin = (i % 3 == 0 and -1 or 1) * t * 11
			put(o, at(p + V(0, ((i - 1) % 2) * 0.3, 0)) * yaw(spin - i * TAU / 6), v * out, ramp(t, 0.18, 0.45) * v, v * out)
		end
		for i, o in ipairs(bands) do
			ring(o, at(p + V(0, 1 + (i - 1) * 2.4, 0)) * yaw(t * (5 - (i - 1) * 4)), 3.75 * v)
		end
		ring(footR, at(p), 4.2 * v)
		for i, l in ipairs(leaves) do
			local t0 = 0.25 + (i - 1) * over / 4
			l(t, t0, t0 + over / 4 + 0.4, p, 3.5, 4.3, 6, 7)
		end
		return nil
	end)
end

-- ===================================================================== thin signs that live as long as the buff does
local AURA = {
	{ attr = "SpKeenUntil", build = function(fx)
		local sheath = { fx:mesh("Blade", MINT, 0.45), fx:mesh("Blade", WHITE, 0.2) }
		local coil = fx:mesh("Wrap", MINT, 0.35)
		return function(t, char)
			local grip, axis = spearOf(char)
			put(sheath[1], along(grip + axis * (TIP - 1.7), axis, t * 3), 0.55, 0.58, 0.55)
			put(sheath[2], along(grip + axis * (TIP - 1.5), axis, t * 3), 0.18, 0.6, 0.18)
			put(coil, along(grip + axis * (TIP - 3.2), axis, t * 12), 0.5, 0.72, 0.5)
		end
	end },
	{ attr = "SpTailwindUntil", build = function(fx)
		local legs = many(fx, "Legs", { MINT, WHITE }, 0.5)
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(legs) do
				put(o, at(p + V(0, 0.2 + i * 0.35, 0)) * yaw(t * 7 + i * pi), 0.8)
			end
		end
	end },
	{ attr = "SpStormUntil", build = function(fx)
		local halo = { fx:mesh("RingThin", MINT, 0.5), fx:mesh("RingThin", GREEN, 0.5) }
		local leaf = many(fx, "Leaf", { MINT, GREEN, MINT, WHITE, GREEN, MINT }, 0.1)
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(halo) do
				ring(o, at(p + V(0, 1.4 + i * 1.5, 0)) * yaw(t * (i == 1 and 3 or -2)) * CFrame.Angles(0.25 * (i * 2 - 3), 0, 0), 2.1)
			end
			for i, o in ipairs(leaf) do
				local a = i / 6 * TAU + t * 3
				put(o, at(p + V(cos(a) * 2.4, 1 + (i % 3) * 1.5, sin(a) * 2.4)) * CFrame.Angles(a * 2, 0, 0), 1)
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

local function smallHits(models, p0: Vector3, delay_: number, size: number, up: boolean)
	task.delay(delay_, function()
		local fx = newFx()
		local list = {}
		for _, m in ipairs(models) do
			local mr = rootOf(m)
			if mr then
				table.insert(list, { newHit(fx, size), mr.Position, up and UP or flat(mr.Position - p0) })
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
		if id == "Skyfall" and c and pos then
			c.strikeOrigin = pos
		end
		if extra.hits and type(extra.hits) == "table" and pos then
			if id == "CycloneSweep" then
				smallHits(extra.hits, pos, 0, 0.7, false)
			elseif id == "RazorGale" then
				smallHits(extra.hits, pos, 0.1, 0.55, false)
			elseif id == "Skyfall" then
				smallHits(extra.hits, pos, 0.1, 0.8, true)
			end
		end
	end)
	if not ok then
		warn("[SpearRework] " .. id .. ": " .. tostring(err))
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
	local strike = a.StrikeAt - (a.StartAt or 0)
	local fx = newFx()
	local wrap = many(fx, "Wrap", { MINT, WHITE }, 0.25)
	local hit = newHit(fx, n == 3 and 1.0 or 0.55)
	local r1 = fx:mesh("RingGap", MINT, 0.2)
	local rise = n == 2 and { { fx:mesh("Cres", MINT, 0.25), 1.9 }, { fx:mesh("CresThin", WHITE, 0.1), 1.85 } } or nil
	local twirl = n == 3 and many(fx, "Swirl", { MINT, WHITE, GREEN }, 0.3) or nil
	local drill = n == 3 and many(fx, "Drill", { MINT, GREEN, WHITE }, 0.2) or nil
	local tail = n == 3 and { fx:mesh("RingThin", WHITE, 0.25), fx:mesh("RingGap", GREEN, 0.25) } or nil
	local leaves = n == 3 and newLeaves(fx, 12, 0.8) or nil
	local contact: Vector3? = nil
	local cdir: Vector3? = nil
	local stabTip: Vector3? = nil
	local stabAxis: Vector3? = nil
	local own = attacker == player
	local shaken = false
	fx:run(n == 3 and 1.2 or strike + 0.4, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local grip, axis = spearOf(char)
		local v = window(t, strike - 0.12, strike + 0.14, 0.05, 0.08)
		for i, o in ipairs(wrap) do
			put(o, along(grip + axis * (TIP - 3.2), axis, t * 20 + i * pi), v * 0.95, v * 0.76, v * 0.95)
		end
		if t >= strike and not contact then
			local tip = grip + axis * TIP
			local tr = rootOf(target)
			cdir = tr and unit(tr.Position - r.Position) or axis
			contact = (tr and (tr.Position - r.Position).Magnitude < 14) and V(tr.Position.X, tip.Y, tr.Position.Z) - flat(cdir) * 0.6 or tip
		end
		if contact then
			if rootOf(target) then
				hit(t, strike, contact, cdir :: Vector3)
			end
			ring(r1, along(contact, cdir :: Vector3), (0.4 + 1.4 * ramp(t, strike, strike + 0.18)) * window(t, strike, strike + 0.22, 0.02, 0.12))
		end
		local f = flat(r.CFrame.LookVector)
		if rise then
			local k = ramp(t, strike - 0.04, strike + 0.18)
			local vv = window(t, strike - 0.04, strike + 0.22, 0.03, 0.12)
			local d = unit(f + V(0, 0.55, 0))
			for _, part in ipairs(rise) do
				local R = part[2] * vv * (0.7 + 0.4 * k)
				put(part[1], along(feet(char) + V(0, 2.1, 0) + f * 2.5 + d * (3.5 * k - 1.9), d) * yaw(1.25), R)
			end
		end
		if twirl and drill and tail then
			local vv = window(t, 0.06, 0.34, 0.06, 0.1)
			for i, o in ipairs(twirl) do
				put(o, at(feet(char) + V(0, 6.8 + 0.2 * i, 0)) * yaw(-t * 22 - i * 2.09), vv * 0.9)
			end
			local k = ramp(t, strike - 0.06, strike + 0.08)
			vv = window(t, strike - 0.06, strike + 0.22, 0.03, 0.12)
			for i, o in ipairs(drill) do
				put(o, along(grip + axis * (TIP - 5.5 + 4 * k), axis, t * 26 + i * 2.09), vv * 0.76, vv * 0.8, vv * 0.76)
			end
			local tip = grip + axis * TIP
			if t >= strike and not stabTip then -- the rings stay where the point went in
				stabTip, stabAxis = tip, axis
			end
			for i, o in ipairs(tail) do
				if stabTip then
					ring(o, along(stabTip + stabAxis * (0.3 + (i - 1) * 1.3), stabAxis), (0.5 + 1.3 * ramp(t, strike, strike + 0.25)) * window(t, strike, strike + 0.3, 0.02, 0.15))
				end
			end
			if leaves then
				leaves(t, strike, 1.2, V(tip.X, footY(char) + 1, tip.Z), 0.6, 2.2, 3)
			end
			if own and rootOf(target) and t >= strike and not shaken then
				shaken = true
				shake(0.35, 0.1)
			end
		end
		return nil
	end)
end)
