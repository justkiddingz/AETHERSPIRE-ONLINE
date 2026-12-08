-- STAFF REWORK effects: SPELL RINGS + PRISMS joined by light lines (user 2026-12-08 "ชอบ B กับ C" ... "เอาเข้าเกมได้").
-- Port of the approved Blender preview Assets/Blender/scripts/staff_rework_all.py (same times, in "preview seconds").
-- Replaces StaffSkillClient (disabled, backup in ServerStorage) and SkillFXClient's old staff basic effects.
-- Also owns the mage cast bar + cast lock and plays the staff cast loops / release moves.
-- Meshes: Assets.FX.StaffReworkFX (staff_rw_kit.py).
-- Events (Remotes.SkillFX): "<id>CastStart" {Time, Style, Point, Radius, Target}; "<id>CastCancel"; "<id>Cast" = release;
-- "<id>" = first strike {target, hits}; "StaffWarp" (from, {to, kind}).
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
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("StaffReworkFX")
local V = Vector3.new
local sin, cos, pi, clamp, random, exp = math.sin, math.cos, math.pi, math.clamp, math.random, math.exp
local TAU = pi * 2
local TIP = 3.68 -- grip -> crystal

-- Neon blooms in game: much darker than the Blender preview
local NIGHT = Color3.fromRGB(8, 22, 48)
local DEEP = Color3.fromRGB(10, 48, 112)
local BLUE = Color3.fromRGB(16, 82, 165)
local CYAN = Color3.fromRGB(34, 140, 195)
local WHITE = Color3.fromRGB(135, 200, 230)
local GOLD = Color3.fromRGB(170, 125, 50)
local UP = V(0, 1, 0)

local folder = Instance.new("Folder")
folder.Name = "StaffReworkLive"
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
	return ramp(t, a, a + (fi or 0.08)) * (1 - ramp(t, b - (fo or 0.2), b))
end
local function bell(t: number, c: number, w: number): number
	return exp(-((t - c) / w) ^ 2)
end
local function flat(v: Vector3): Vector3
	local f = V(v.X, 0, v.Z)
	return f.Magnitude > 0.01 and f.Unit or V(0, 0, -1)
end
local function unit(v: Vector3, fb: Vector3?): Vector3
	return v.Magnitude > 0.001 and v.Unit or (fb or UP)
end
local function along(p: Vector3, d: Vector3, spin: number?): CFrame -- +Y follows d
	local y = unit(d)
	local x = math.abs(y.Y) < 0.9 and UP:Cross(y).Unit or y:Cross(V(0, 0, 1)).Unit
	return CFrame.fromMatrix(p, x, y) * CFrame.Angles(0, spin or 0, 0)
end
local function at(p: Vector3, spin: number?): CFrame
	return CFrame.new(p) * CFrame.Angles(0, spin or 0, 0)
end
local function circ(a: number, r: number, y: number?): Vector3
	return V(cos(a) * r, y or 0, sin(a) * r)
end

local function rootOf(m: Instance?): BasePart?
	return m and (m:FindFirstChild("HumanoidRootPart") or (m:IsA("Model") and m.PrimaryPart)) :: BasePart? or nil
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
	local r = workspace:Raycast(p + V(0, 4, 0), V(0, -60, 0), rp)
	return r and r.Position.Y or p.Y - 3
end
local function floorOf(p: Vector3): Vector3
	return V(p.X, ground(p) + 0.1, p.Z)
end
local function frame(p: Vector3, d: Vector3): CFrame -- ground frame: -Z = forward
	return CFrame.lookAt(p, p + flat(d))
end
local function staffTip(char: Model): Vector3
	local wv = char:FindFirstChild("WeaponVisual")
	local g = wv and wv:FindFirstChild("Grip")
	if g and g:IsA("BasePart") then
		return (g.CFrame * CFrame.new(0, TIP, 0)).Position
	end
	local r = rootOf(char)
	return r and (r.Position + V(0, 2.5, 0)) or Vector3.zero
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

-- ===================================================================== shapes
-- a shape = { items = {rec}, base = Vector3 } ; put(shape, cframe, sx, sy, sz) like the preview
local Fx = {}
Fx.__index = Fx
local function newFx()
	return setmetatable({ parts = {} }, Fx)
end
local function dress(p: BasePart, color: Color3, transp: number)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = color
	p.Material = (color == NIGHT or color == DEEP) and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = 1
	p.Parent = folder
end
function Fx:rec(name: string, color: Color3, tr: number, light: boolean?)
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	dress(p, color, tr)
	table.insert(self.parts, p)
	return { p = p, size = t.Size, off = t:GetAttribute("Off") or Vector3.zero, tr = tr, hidden = true,
		light = light and LineLight.new(p, name, color, "Stf") or nil }
end
function Fx:one(name: string, color: Color3, tr: number?, base: Vector3?, light: boolean?)
	return { items = { self:rec(name, color, tr or 0.1, light) }, base = base or V(1, 1, 1) }
end
function Fx:torus(r: number, tube: number, color: Color3, gaps: number?, light: boolean?)
	local k = tube / r
	local name
	if gaps == 6 then
		name = k < 0.01 and "RingGapHair" or "RingGap"
	elseif gaps == 4 then
		name = "RingGap4"
	else
		name = k < 0.01 and "RingHair" or k < 0.025 and "RingThin" or k < 0.055 and "Ring" or "RingFat"
	end
	return self:one(name, color, 0.12, V(r, r, r), light)
end
function Fx:star(r: number, color: Color3, points: number, skip: number, light: boolean?)
	return self:one("Star" .. points .. skip, color, 0.15, V(r, r, r), light)
end
-- kind: "ice" = two-tone crystal, "white" = white heart, "mix"/"cyan"/"blue" = one-colour shard
function Fx:crystal(h: number, r: number, kind: string?, gem: boolean?, light: boolean?)
	local nm = gem and "Gem" or "Shard"
	local items
	kind = kind or "ice"
	if kind == "ice" then
		items = { self:rec(nm .. "A", CYAN, 0.18, light), self:rec(nm .. "B", BLUE, 0.12) }
	else
		local c = kind == "white" and WHITE or kind == "blue" and BLUE or kind == "mix" and (random() < 0.5 and CYAN or WHITE) or CYAN
		items = { self:rec(nm, c, kind == "white" and 0.05 or 0.2) }
	end
	return { items = items, base = V(r, h, r) }
end
function Fx:tail(r0: number, height: number, color: Color3)
	return self:one("Tail", color, 0.2, V(r0, height / 6, r0))
end
function Fx:rod(radius: number, color: Color3)
	local p = Instance.new("Part")
	dress(p, color, 0.1)
	table.insert(self.parts, p)
	return { p = p, r = radius }
end
function Fx:destroy()
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
	table.clear(self.parts)
end

local function hide(rec)
	if not rec.hidden then
		rec.hidden = true
		rec.p.Transparency = 1
		if rec.light then
			rec.light:hide()
		end
	end
end
local function put(shape, cf: CFrame, sx: number?, sy: number?, sz: number?)
	local x = sx or 1
	local y, z = sy or x, sz or x
	if math.min(x, y, z) < 0.02 then
		for _, rec in ipairs(shape.items) do
			hide(rec)
		end
		return
	end
	local s = V(shape.base.X * x, shape.base.Y * y, shape.base.Z * z)
	for _, rec in ipairs(shape.items) do
		rec.hidden = false
		rec.p.Size = rec.size * s
		rec.p.CFrame = cf * CFrame.new(rec.off * s)
		rec.p.Transparency = rec.tr
		if rec.light then
			rec.light:set(s, rec.off)
		end
	end
end
local function link(rod, p: Vector3, q: Vector3, grow: number, thick: number)
	local d = q - p
	local len = d.Magnitude * grow
	if thick < 0.05 or len < 0.05 then
		rod.p.Transparency = 1
		return
	end
	local w = rod.r * 1.8 * math.min(2.5, thick)
	rod.p.Size = V(w, len, w)
	rod.p.CFrame = along(p + d.Unit * (len / 2), d)
	rod.p.Transparency = 0.1
end

-- ----- spell ring (B): outer band, broken inner band, star glyph, crystal teeth. normal = d
local function newRing(fx, r: number, pts: number, skip: number, main: Color3?, glyph: Color3?, gems: boolean?, thick: number?)
	local k = thick or 1
	local outer = fx:torus(r, (0.03 + r * 0.022) * k, main or CYAN, nil, true)
	local inner = fx:torus(r * 0.8, (0.02 + r * 0.01) * k, BLUE, 6)
	local star = fx:star(r * 0.8, glyph or CYAN, pts, skip, r > 2)
	local teeth = {}
	if gems ~= false then
		for i = 1, pts do
			teeth[i] = fx:crystal(0.25 + r * 0.17, 0.06 + r * 0.035, i % 2 == 0 and "cyan" or "blue")
		end
	end
	return function(p: Vector3, d: Vector3, s: number, spin: number?)
		local a0 = spin or 0
		local M = along(p, d)
		put(outer, M * CFrame.Angles(0, a0, 0), s)
		put(inner, M * CFrame.Angles(0, -a0 * 1.6, 0), s)
		put(star, M * CFrame.Angles(0, a0 * 1.3, 0), s)
		for i, o in ipairs(teeth) do
			local a = i / #teeth * TAU + a0
			local out = M:VectorToWorldSpace(circ(a, 1))
			put(o, along(p + out * r * s, out), s)
		end
	end
end
-- ----- prism (C): crystal with a white heart and a gold band. base = lower tip, d = axis
local function newPrism(fx, h: number, r: number?)
	local rr = r or h * 0.15
	local body = fx:crystal(h, rr, "ice", true, true)
	local heart = fx:crystal(h * 1.07, rr * 0.26, "white", true)
	local band = fx:torus(rr * 1.35, rr * 0.12, GOLD)
	return function(base: Vector3, d: Vector3, s: number, spin: number?)
		d = unit(d)
		local a = spin or 0
		put(body, along(base, d, a), s)
		put(heart, along(base - d * h * 0.035 * s, d), s)
		put(band, along(base + d * h * 0.5 * s, d, a * 3), s)
	end
end
-- ----- impact: two short rings across the hit + shards thrown off
local function newBurst(fx, size: number, n: number?)
	local a, b = fx:torus(1, 0.09, WHITE), fx:torus(1, 0.06, CYAN)
	local bits = {}
	for i = 1, n or 8 do
		local u = V(random() * 2 - 1, random() * 1.4 - 0.4, random() * 2 - 1)
		bits[i] = { fx:crystal((0.5 + random() * 0.6) * size, 0.13 * size, i % 3 == 0 and "white" or i % 3 == 1 and "cyan" or "blue"), unit(u) }
	end
	return function(t: number, t0: number, p: Vector3, d: Vector3?)
		local on = t >= t0 and t < t0 + 0.45
		local k = ramp(t, t0, t0 + 0.22)
		local r = on and (0.3 + 2.0 * size * k) * (1 - ramp(t, t0 + 0.14, t0 + 0.3)) or 0
		local dir = unit(d or V(0, 0, -1))
		local side = unit(dir:Cross(math.abs(dir.Y) < 0.9 and UP or V(1, 0, 0)))
		put(a, along(p, dir), r)
		put(b, along(p, side + dir * 0.4), r * 0.75)
		for _, bit in ipairs(bits) do
			local v = on and 1 - ramp(t, t0 + 0.18, t0 + 0.42) or 0
			put(bit[1], along(p + bit[2] * (0.3 + 2.4 * size * ramp(t, t0, t0 + 0.35)), bit[2]), v)
		end
	end
end
-- ----- ground ring running out + ice spikes where it passes
local function newShock(fx, radius: number, n: number, tall: number, rings: { Color3 }?, area: number)
	local rs, spikes = {}, {}
	for i, c in ipairs(rings or { CYAN }) do
		rs[i] = fx:torus(1, 0.03, c)
	end
	for i = 1, n do
		local a = (i + random() * 0.5 - 0.25) / n * TAU
		spikes[i] = { fx:crystal(tall * (0.6 + random() * 0.55), tall * 0.16, "ice"), a, radius * (0.86 + random() * 0.18) }
	end
	return function(floor: Vector3, t: number, t0: number, hold: number?)
		local keep = hold or 1
		for i, o in ipairs(rs) do
			local lag = 0.05 * (i - 1)
			local r = 0.5 + (radius - 0.5) * ramp(t, t0 + lag, t0 + 0.28 + lag)
			local v = window(t, t0 + lag, t0 + 0.55, 0.02, 0.2)
			put(o, at(floor + V(0, 0.15, 0)), r * v, math.min(1, v) * r * 0.5, r * v)
		end
		for _, sp in ipairs(spikes) do
			local born = t0 + 0.16 * sp[3] / area
			local up = ramp(t, born, born + 0.12)
			local down = ramp(t, t0 + keep, t0 + keep + 0.45)
			local s = (t >= born and t < t0 + keep + 0.45) and up * (1 - down * 0.6) or 0
			local out = circ(sp[2], 1)
			put(sp[1], along(floor + out * sp[3] + V(0, -0.3 - down * 1.2, 0), V(out.X * 0.4, 1, out.Z * 0.4)), s)
		end
	end
end
-- ----- the finisher growth in the middle
local function newGlacier(fx, tall: number, area: number)
	local items = { { fx:crystal(tall, tall * 0.17, "ice", false, true), UP, Vector3.zero } }
	for i = 1, 9 do
		local a = i / 9 * TAU + 0.3
		local out = circ(a, 1)
		local h = tall * (0.4 + random() * 0.35)
		table.insert(items, { fx:crystal(h, h * 0.18, "ice"), V(out.X * 0.75, 1, out.Z * 0.75), out * (0.8 + random() * 1.4) })
	end
	local core = fx:crystal(tall * 1.08, tall * 0.05, "white")
	local bits = {}
	for i = 1, 18 do
		bits[i] = { fx:crystal(0.7 + random() * 0.8, 0.22, i % 3 == 0 and "white" or i % 3 == 1 and "cyan" or "blue"), random() * TAU, 0.4 + random() * 0.6 }
	end
	return function(floor: Vector3, t: number, t0: number, tEnd: number)
		local up = ramp(t, t0, t0 + 0.14)
		local down = ramp(t, tEnd - 0.45, tEnd)
		local s = t >= t0 and up * (1 - down) or 0
		for _, it in ipairs(items) do
			put(it[1], along(floor + it[3] + V(0, -0.5 - 2.0 * down, 0), it[2]), s)
		end
		put(core, at(floor), window(t, t0, t0 + 0.3, 0.02, 0.2))
		for _, b in ipairs(bits) do
			local u = (t - t0) / 0.9
			local v = (u >= 0 and u <= 1) and 1 - ramp(u, 0.6, 1.0) or 0
			u = math.max(0, u)
			local p = floor + circ(b[2], 1 + u * b[3] * (area - 2), 0.6 + sin(math.min(1, u) * pi) * 6 * b[3])
			put(b[1], at(p) * CFrame.Angles(u * 9 + b[2], 0, 0), v)
		end
	end
end
-- ----- casting circle at the feet + motes gathering on the staff crystal
local function newCircle(fx, motes: number?)
	local a, b, c = fx:torus(3, 0.07, CYAN, nil, true), fx:torus(2.5, 0.04, BLUE, 6), fx:star(2.5, BLUE, 6, 2)
	local list = {}
	local n = motes or 7
	for i = 1, n do
		list[i] = { fx:crystal(0.55, 0.12, "mix"), i / n * TAU, i * 0.13 }
	end
	return function(feet: Vector3, tip: Vector3, t: number, cast: number)
		local v = ramp(t, 0.05, 0.35) * (1 - ramp(t, cast + 0.15, cast + 0.5))
		put(a, at(feet, t * 0.8), v)
		put(b, at(feet, -t * 1.3), v)
		put(c, at(feet, t * 0.6), v * ramp(t, 0.2, cast))
		for _, m in ipairs(list) do
			local u = (t * 1.4 + m[3]) % 1.0
			local s = ramp(u, 0, 0.15) * (1 - ramp(u, 0.8, 1.0)) * window(t, 0.1, cast + 0.2, 0.1, 0.1)
			local aa = m[2] + t * 4
			local p = tip + V(cos(aa), 0.5 * sin(aa * 0.7), sin(aa)) * (2.0 * (1 - u) + 0.15)
			put(m[1], along(p, tip - p + V(0, 0.001, 0)), s)
		end
	end
end
-- ----- buff emblem: flat to the screen over the head, nothing flies away
local EMBLEM = {
	intellect = { { "SymGem", CYAN }, { "SymStarI", WHITE }, { "SymChev", WHITE } },
	flow = { { "SymClock", CYAN }, { "SymHands", WHITE }, { "SymTurn", WHITE, -1.5 } },
	surge = { { "SymDrop", CYAN }, { "SymStarS", WHITE }, { "SymArrows", WHITE } },
}
local function newEmblem(fx, symbol: string)
	local list = { { "EmDisc", NIGHT, 0, 0.15 }, { "EmRing", CYAN, 0 }, { "EmArcA", WHITE, -2.0 }, { "EmArcB", BLUE, 2.6 } }
	for _, e in ipairs(EMBLEM[symbol]) do
		table.insert(list, e)
	end
	local pieces = {}
	for i, e in ipairs(list) do
		pieces[i] = { fx:one(e[1], e[2], e[4] or 0), e[3] or 0 }
	end
	return function(head: Vector3, t: number, t0: number, t1: number)
		local v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * bell(t, t0 + 0.12, 0.08)) * 0.85
		local cf = CFrame.new(head) * camera.CFrame.Rotation
		for _, pc in ipairs(pieces) do
			put(pc[1], cf * CFrame.Angles(0, 0, pc[2] * t), v, v, v < 0.02 and 0 or 1)
		end
	end
end

-- ===================================================================== one cast = one effect controller
-- preview cast seconds (the Blender cast bar) and length of the release part
local PLAN = {
	AetherOrb = { 1.0, 2.7 }, RimeNeedle = { 0.8, 2.5 }, IceShackle = { 1.0, 2.9 }, ArcaneComet = { 1.4, 3.2 }, Blizzard = { 1.5, 3.6 },
	GlacialSlam = { 1.2, 2.8 }, ArcaneIntellect = { 0.7, 2.7 }, TemporalFlow = { 0.7, 2.7 }, ManaSurge = { 0.7, 2.7 },
	FrostBarrier = { 0.7, 2.9 }, BlinkAway = { 0.45, 2.0 },
}
local BUILD = {}

local function alive(m: Model?): boolean
	if not (m and m.Parent and rootOf(m)) then
		return false
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	return not (m:GetAttribute("Dead") == true or (hum and hum.Health <= 0))
end

-- the target's ground frame (follows it while it lives, keeps the last spot afterwards)
local function targetFrame(c)
	local tr = alive(c.target) and rootOf(c.target)
	if tr then
		if not c.tpos or (tr.Position - c.tpos).Magnitude > 0.05 then
			if not c.tfloor or flat(tr.Position - (c.tpos or Vector3.zero)).Magnitude > 1.5 or not c.tpos then
				c.tfloor = ground(tr.Position)
			end
			c.tpos = tr.Position
		end
	elseif not c.tpos then
		c.tpos = c.start + c.dir * 16
		c.tfloor = ground(c.tpos)
	end
	return frame(V(c.tpos.X, c.tfloor + 0.1, c.tpos.Z), c.dir)
end
local function casterFeet(c): Vector3
	local r = rootOf(c.char)
	if r then
		if not c.cpos or (r.Position - c.cpos).Magnitude > 1 then
			c.cpos = r.Position
			c.cfloor = ground(r.Position)
		end
		return V(r.Position.X, c.cfloor + 0.1, r.Position.Z)
	end
	return c.start
end
local function once(c, key: string): boolean
	if c.done[key] then
		return false
	end
	c.done[key] = true
	return true
end
local function quake(c, t: number, when: number, power: number, dur: number)
	if c.own and t >= when and once(c, "q" .. when) then
		shake(power, dur)
	end
end

BUILD.AetherOrb = function(c, fx)
	local PC = c.pc
	local S = PC + 0.30
	local hit = S + 0.45
	local beats, fin = { hit, hit + 0.27, hit + 0.54 }, PC + 1.42
	local circle = newCircle(fx)
	local line = {}
	for i, d in ipairs({ { 1.8, 3.6 }, { 2.4, 6.4 }, { 3.0, 9.4 } }) do
		line[i] = { newRing(fx, d[1], 6 + 2 * (i - 1), 2 + (i - 1) % 2, CYAN, i == 3 and WHITE or CYAN), d[2] }
	end
	local body, heart = fx:crystal(2.6, 1.1, "ice", true, true), fx:crystal(3.2, 0.55, "white", true)
	local petals = {}
	for i = 1, 6 do
		petals[i] = fx:crystal(2.0, 0.3, i % 2 == 0 and "cyan" or "blue")
	end
	local orbit = { fx:torus(1.5, 0.07, CYAN), fx:torus(1.8, 0.05, WHITE, 4) }
	local squeeze = {}
	for i = 1, 3 do
		squeeze[i] = newRing(fx, 2.6, 6, 2, CYAN, WHITE)
	end
	local bursts = { newBurst(fx, 0.7), newBurst(fx, 0.7), newBurst(fx, 0.7), newBurst(fx, 1.8, 18) }
	local shock = newShock(fx, 5.5, 14, 2.8, { WHITE, CYAN }, 5.5)
	return c.pc + c.len, function(t: number)
		local T = targetFrame(c)
		local hitp = T.Position + V(0, 2.9, 0)
		local C = frame(casterFeet(c), T.Position - casterFeet(c))
		local dist = flat(T.Position - C.Position) == Vector3.zero and 16 or (V(T.X, C.Y, T.Z) - C.Position).Magnitude
		local zk = clamp((dist - 2) / 14, 0.25, 1)
		local fw = C.LookVector
		local tip = staffTip(c.char)
		circle(C.Position, tip, t, PC)
		for i, r in ipairs(line) do
			local born = PC * (0.25 + 0.2 * (i - 1))
			local passed = S + 0.1 + 0.11 * (i - 1)
			local s = ramp(t, born, born + 0.2) * (1 + 0.35 * bell(t, passed, 0.05)) * (1 - ramp(t, passed + 0.2, passed + 0.4))
			r[1](C * V(0, 3.2, -r[2] * zk), fw, s, t * (i % 2 == 0 and 2 or -2))
		end
		if t <= S or not c.mouth then
			c.mouth = tip
		end
		local k = clamp((t - S) / 0.45, 0, 1)
		local p = c.mouth:Lerp(hitp, k)
		local size = 0.45 + 0.2 * ramp(t, S + 0.08, S + 0.14) + 0.25 * ramp(t, S + 0.19, S + 0.25) + 0.35 * ramp(t, S + 0.3, S + 0.36)
		local v = size * ramp(t, PC - 0.3, S) * (1 - ramp(t, hit, hit + 0.05))
		if t < S then
			p = tip + fw * 0.4
		end
		put(body, along(p - fw * 1.3 * v, fw, t * 9), v)
		put(heart, along(p - fw * 1.6 * v, fw, t * 9), v)
		for i, o in ipairs(petals) do
			local a = i / 6 * TAU + t * 11
			local out = C:VectorToWorldSpace(V(cos(a), sin(a), 0))
			put(o, along(p + out * 0.8 * v, out * 0.5 - fw), v)
		end
		for i, o in ipairs(orbit) do
			put(o, at(p) * CFrame.Angles(t * 8 + (i - 1) * 1.6, 0, t * 5), v)
		end
		local axes = { UP, V(0.9, 0.45, 0), V(-0.9, 0.45, 0) }
		for i, ring in ipairs(squeeze) do
			local b = beats[i]
			local kk = ramp(t, b - 0.12, b + 0.04)
			local s = window(t, b - 0.14, fin + 0.08, 0.05, 0.1) * (1.7 - 1.0 * kk)
			ring(hitp, C:VectorToWorldSpace(axes[i]), s, t * 6 * (i % 2 == 0 and -1 or 1))
		end
		for i, burst in ipairs(bursts) do
			burst(t, i == 4 and fin or beats[i], hitp, fw)
		end
		shock(T.Position, t, fin, 0.7)
		quake(c, t, fin, 0.45, 0.14)
	end
end

BUILD.RimeNeedle = function(c, fx)
	local PC = c.pc
	local shots = { PC + 0.18, PC + 0.40, PC + 0.62 }
	local fin = shots[3] + 0.45
	local circle = newCircle(fx)
	local posts = { V(3.0, 5.8, -0.6), V(0.2, 8.2, 0.4), V(-3.0, 5.8, -0.6) }
	local rings, needles, hits, stuck = {}, {}, {}, {}
	for i = 1, 3 do
		rings[i] = newRing(fx, 1.35, 6, 2, CYAN, WHITE)
		needles[i] = { fx:crystal(4.2, 0.28, "ice", true, true), fx:crystal(2.8, 0.1, "white", true), fx:tail(0.45, 3.0, CYAN) }
		hits[i] = newBurst(fx, 0.65)
		stuck[i] = fx:crystal(2.6, 0.22, "ice")
	end
	local flake = { fx:torus(1, 0.04, WHITE, nil, true), fx:star(1, CYAN, 6, 3, true) }
	local bloom = {}
	for i = 1, 12 do
		bloom[i] = { fx:crystal(1.8 + random() * 1.4, 0.32, "ice"), unit(V(cos(i / 12 * TAU), random() * 1.3 - 0.4, sin(i / 12 * TAU))) }
	end
	local frost = {}
	for i = 1, 8 do
		frost[i] = { fx:crystal(0.6, 0.13, "mix"), i / 8 * TAU, i / 8 }
	end
	local big = newBurst(fx, 1.4, 14)
	local dotEnd = PC + 0.34 + (Config.Skills.RimeNeedle.DotTime or 6)
	return dotEnd, function(t: number)
		local T = targetFrame(c)
		local hitp = T.Position + V(0, 2.9, 0)
		local feet = casterFeet(c)
		local C = frame(feet, T.Position - feet)
		circle(feet, staffTip(c.char), t, PC)
		for i = 1, 3 do
			local s = shots[i]
			if t <= s or not c["post" .. i] then
				c["post" .. i] = C * posts[i]
			end
			local p = c["post" .. i]
			local d = unit(hitp - p)
			local born = PC * (0.25 + 0.22 * (i - 1))
			local kick = bell(t, s, 0.045)
			rings[i](p - d * 0.5 * kick, d, ramp(t, born, born + 0.2) * (1 + 0.3 * kick) * (1 - ramp(t, s + 0.18, s + 0.34)), t * 3)
			local k = clamp((t - s) / 0.16, 0, 1)
			local tip = p:Lerp(hitp + d * 0.9, k)
			local v = ramp(t, s - 0.18, s) * (1 - ramp(t, s + 0.16, s + 0.17))
			put(needles[i][1], along(tip - d * 4.2, d, t * 14), v)
			put(needles[i][2], along(tip - d * 2.8, d), v)
			put(needles[i][3], along(tip - d * 6.4, d, -t * 20), t > s and v or 0)
			put(stuck[i], along(hitp - d * 2.2, d), t >= s + 0.16 and 1 - ramp(t, fin, fin + 0.05) or 0)
			hits[i](t, s + 0.16, hitp, d)
		end
		local k = ramp(t, fin, fin + 0.2)
		local v = window(t, fin, fin + 0.8, 0.03, 0.3)
		for i, o in ipairs(flake) do
			put(o, along(hitp, C:VectorToWorldSpace(V(0, 0.35, 1))) * CFrame.Angles(0, t * (2 - 4 * (i - 1)), 0), (0.6 + 3.4 * k) * v)
		end
		for _, b in ipairs(bloom) do
			put(b[1], along(hitp + b[2] * 0.4, b[2]), window(t, fin, fin + 0.75, 0.08, 0.25))
		end
		big(t, fin, hitp)
		if t > fin and not alive(c.target) then
			c.cut = c.cut or t + 0.2
		end
		local endAt = math.min(dotEnd, c.cut or dotEnd)
		for _, f in ipairs(frost) do -- frostbite stays on the target
			local u = (t * 0.8 + f[3]) % 1.0
			local s = window(t, fin + 0.2, endAt, 0.2, 0.3) * (1 - ramp(u, 0.8, 1.0)) * ramp(u, 0, 0.2)
			put(f[1], at(T.Position + V(cos(f[2] + t) * 1.7, 4.5 - 3.8 * u, sin(f[2] + t) * 1.7), t * 3), s)
		end
		quake(c, t, fin, 0.35, 0.12)
		return c.cut and t > c.cut
	end
end

BUILD.IceShackle = function(c, fx)
	local PC = c.pc
	local beats, fin = { PC + 0.22, PC + 0.46, PC + 0.70 }, PC + 1.05
	local circle = newCircle(fx)
	local angs = { math.rad(20), math.rad(160), math.rad(270) }
	local prisms, low, high, crown, marks, hits = {}, {}, {}, {}, {}, {}
	for i = 1, 3 do
		prisms[i] = newPrism(fx, 6.4, 0.75)
		low[i], high[i], crown[i] = fx:rod(0.11, CYAN), fx:rod(0.08, WHITE), fx:rod(0.07, CYAN)
		marks[i] = fx:torus(1, 0.06, WHITE)
		hits[i] = newBurst(fx, 0.55, 6)
	end
	local shards = {}
	for i = 1, 14 do
		shards[i] = { fx:crystal(0.9 + random(), 0.25, "ice"), random() * TAU, 0.9 + random() * 1.1 }
	end
	local big = newBurst(fx, 1.5, 14)
	local bind = { newRing(fx, 2.2, 6, 2, CYAN, WHITE, false), newRing(fx, 1.7, 6, 2, WHITE, CYAN, false) }
	local stunEnd = PC + 0.22 + (Config.Skills.IceShackle.StunDuration or 4)
	return stunEnd, function(t: number)
		local T = targetFrame(c)
		local feet = casterFeet(c)
		circle(feet, staffTip(c.char), t, PC)
		if t > fin and not alive(c.target) then
			c.cut = c.cut or t + 0.25
		end
		local endAt = math.min(stunEnd, c.cut or stunEnd)
		local close = ramp(t, fin - 0.08, fin + 0.04)
		local gone = ramp(t, endAt - 0.2, endAt)
		local foots, tops = {}, {}
		for i = 1, 3 do
			local b = beats[i]
			local out = T:VectorToWorldSpace(circ(angs[i], 1))
			local foot = T.Position + out * (4.0 - 1.2 * close)
			local d = unit(UP - out * 0.42 * close)
			local fall = ramp(t, b - 0.14, b)
			prisms[i](foot + V(0, 12 * (1 - fall) - 0.7, 0), d, t >= b - 0.14 and 1 - gone or 0, t * 6 * (1 - fall))
			foots[i] = foot + V(0, 0.15, 0)
			tops[i] = foot + V(0, -0.7, 0) + d * 6.4
			put(marks[i], at(foot + V(0, 0.2, 0)), (0.8 + 2.0 * ramp(t, b, b + 0.2)) * window(t, b, b + 0.3, 0.02, 0.15))
			hits[i](t, b, foot + V(0, 0.6, 0), UP)
		end
		for i = 1, 3 do
			local j = i % 3 + 1
			local born = math.max(beats[i], beats[j])
			link(low[i], foots[i], foots[j], ramp(t, born, born + 0.15), window(t, born + 0.03, endAt, 0.04, 0.2))
			link(high[i], tops[i], tops[j], ramp(t, fin, fin + 0.12), window(t, fin, endAt, 0.04, 0.2))
			link(crown[i], tops[i], T.Position + V(0, 8.1, 0), ramp(t, fin + 0.04, fin + 0.18), window(t, fin + 0.04, endAt, 0.04, 0.2))
		end
		for _, s in ipairs(shards) do
			local out = circ(s[2], 1)
			put(s[1], along(T.Position + out * s[3] + V(0, -0.4, 0), V(-out.X * 0.3, 1, -out.Z * 0.3)), t >= fin and ramp(t, fin, fin + 0.1) * (1 - gone) or 0)
		end
		for i, ring in ipairs(bind) do -- the stun reads on the body
			ring(T.Position + V(0, 1.5 + 2.2 * (i - 1), 0), UP, window(t, fin, endAt, 0.1, 0.2), t * (3 - 6 * (i - 1)))
		end
		big(t, fin, T.Position + V(0, 2.9, 0))
		quake(c, t, fin, 0.5, 0.14)
		return c.cut and t > c.cut
	end
end

BUILD.ArcaneComet = function(c, fx)
	local PC = c.pc
	local R = c.radius
	local S = PC + 0.30
	local b1, b2, b3, fin = S + 0.1, S + 0.45, S + 0.8, S + 1.25
	local circle = newCircle(fx)
	local area = { fx:torus(R, 0.09, CYAN, nil, true), fx:torus(R * 0.86, 0.05, BLUE, 6), fx:star(R * 0.86, BLUE, 12, 5) }
	local levels = { { 19, 7.5, b1, 6, 2 }, { 13, 6.0, b2, 8, 3 }, { 7, 4.6, b3, 5, 2 } }
	local rings, flares = {}, {}
	for i, l in ipairs(levels) do
		rings[i] = newRing(fx, l[2], l[4], l[5], CYAN, i == 2 and WHITE or CYAN)
		flares[i] = fx:torus(l[2] * 1.18, 0.06, WHITE, 4)
	end
	local body, heart = fx:crystal(4.2, 1.2, "ice", true, true), fx:crystal(2.6, 0.55, "white", true)
	local fins = {}
	for i = 1, 5 do
		fins[i] = fx:crystal(5.0, 0.6, i % 2 == 0 and "cyan" or "blue")
	end
	local tails = { fx:tail(1.5, 9, CYAN), fx:tail(1.5, 9, WHITE), fx:tail(1.5, 9, BLUE) }
	local waves = { newShock(fx, 4.5, 8, 1.8, nil, R), newShock(fx, 8, 12, 2.2, nil, R), newShock(fx, 11.5, 16, 2.6, nil, R) }
	local final = newShock(fx, R, 26, 4.2, { WHITE, CYAN, BLUE }, R)
	local glacier = newGlacier(fx, 8, R)
	local tethers = {}
	for i = 1, 6 do
		tethers[i] = fx:rod(0.07, WHITE)
	end
	local END = PC + c.len - 0.2
	local keys = { { S - 0.05, 27 }, { b1, 19 }, { b2, 13 }, { b3, 7 }, { fin - 0.18, 6.2 }, { fin, 0.5 } }
	local function height(t: number): number
		for i = 2, #keys do
			if t <= keys[i][1] then
				local a, b = keys[i - 1], keys[i]
				return a[2] + (b[2] - a[2]) * clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
			end
		end
		return 0.5
	end
	return PC + c.len, function(t: number)
		local floor = c.point
		circle(casterFeet(c), staffTip(c.char), t, PC)
		local v = ramp(t, 0.1, 0.4) * (1 - ramp(t, END - 0.35, END))
		local k = ramp(t, 0.1, PC)
		put(area[1], at(floor, t * 0.5), v * (0.35 + 0.65 * k))
		put(area[2], at(floor, -t * 0.8), v * k)
		put(area[3], at(floor, t * 0.35), v * k * (1 - ramp(t, fin, fin + 0.3)))
		local fall = ramp(t, fin, fin + 0.2)
		for i, l in ipairs(levels) do
			local born = PC * (0.25 + 0.22 * (i - 1))
			local grow = 1 + 0.22 * bell(t, l[3], 0.07) + fall * (R / l[2] * (1 - 0.22 * (i - 1)) - 1)
			local at_ = floor + V(0, l[1] * (1 - fall) + 0.2 * i * fall, 0)
			rings[i](at_, UP, ramp(t, born, born + 0.22) * (1 - ramp(t, fin + 0.25, fin + 0.6)) * grow, t * (0.7 + (i - 1) * 0.3))
			put(flares[i], at(at_), window(t, l[3], l[3] + 0.3, 0.02, 0.2) * (1 + 0.8 * ramp(t, l[3], l[3] + 0.25)))
		end
		local y = height(math.max(t, S - 0.05))
		local size = 0.55 + 0.2 * ramp(t, b1, b1 + 0.06) + 0.25 * ramp(t, b2, b2 + 0.06) + 0.35 * ramp(t, b3, b3 + 0.3)
		local cv = window(t, S - 0.1, fin + 0.06, 0.08, 0.05) * size
		local p = floor + V(0, y, 0)
		put(body, at(p + V(0, -2.1 * size, 0), t * 5), cv)
		put(heart, at(p + V(0, -1.3 * size, 0), t * 5), cv)
		for i, o in ipairs(fins) do
			local out = circ(i / 5 * TAU + t * 5, 1)
			put(o, along(p + out * 0.9 * size, V(out.X * 0.35, 1, out.Z * 0.35)), cv)
		end
		for i, o in ipairs(tails) do
			put(o, at(p, -t * 9 + i * 2.09), cv)
		end
		for i, b in ipairs({ b1, b2, b3 }) do
			waves[i](floor, t, b, fin - b + 0.1)
		end
		for i, o in ipairs(tethers) do
			local a = i / 6 * TAU
			link(o, floor + circ(a, 4.6, 7), floor + circ(a, R * 0.86, 0.1), ramp(t, b3, b3 + 0.25), window(t, b3, fin, 0.08, 0.06))
		end
		final(floor, t, fin, math.max(0.2, END - fin - 0.45))
		glacier(floor, t, fin + 0.02, END)
		for _, b in ipairs({ b1, b2, b3 }) do
			quake(c, t, b, 0.2, 0.08)
		end
		quake(c, t, fin, 0.9, 0.2)
	end
end

BUILD.Blizzard = function(c, fx)
	local PC = c.pc
	local R = c.radius
	local S = PC + 0.40
	local waves = { S, S + 0.34, S + 0.68, S + 1.02 }
	local fin = PC + 1.62
	local circle = newCircle(fx)
	local area = { fx:torus(R, 0.09, CYAN, nil, true), fx:torus(R * 0.86, 0.05, BLUE, 6) }
	local sky = { newRing(fx, 11, 6, 2, CYAN, WHITE, true, 0.8), newRing(fx, 6.5, 12, 5, WHITE, CYAN, false) }
	local prisms = {}
	for i = 1, 6 do
		prisms[i] = newPrism(fx, 4.2)
	end
	local drops = {}
	for w = 1, 4 do
		for i = 1, 13 do
			table.insert(drops, { fx:crystal(1.6 + random() * 1.2, 0.24, i % 3 == 0 and "white" or i % 3 == 1 and "cyan" or "blue", true),
				random() * TAU, math.sqrt(random()) * R * 0.9, waves[w] + random() * 0.16, fx:torus(1, 0.07, CYAN) })
		end
	end
	local gusts = {}
	for i = 1, 3 do
		gusts[i] = fx:one("Gust", ({ WHITE, CYAN, BLUE })[i], 0.35, V(13 - 2.5 * (i - 1), 13 - 2.5 * (i - 1), 13 - 2.5 * (i - 1)))
	end
	local flakes = {}
	for i = 1, 30 do
		flakes[i] = { fx:crystal(0.7, 0.16, "mix"), random() * TAU, 2 + random() * (R - 3), random() }
	end
	local edges = {}
	for i = 1, 6 do
		edges[i] = fx:rod(0.13, CYAN)
	end
	local final = newShock(fx, R, 30, 3.6, { WHITE, CYAN, BLUE }, R)
	local stand = { newShock(fx, 5, 8, 3.0, nil, R), newShock(fx, 10, 12, 2.6, nil, R) }
	local END = PC + c.len - 0.2
	return PC + c.len, function(t: number)
		local floor = c.point
		local tip = staffTip(c.char)
		circle(casterFeet(c), tip, t, PC)
		local v = ramp(t, 0.1, 0.4) * (1 - ramp(t, END - 0.35, END))
		for i, o in ipairs(area) do
			put(o, at(floor, t * (i == 1 and 0.5 or -0.8)), v * (0.35 + 0.65 * ramp(t, 0.1, PC)))
		end
		local drop = ramp(t, fin - 0.12, fin + 0.04)
		local punch = 0
		for _, w in ipairs(waves) do
			punch += bell(t, w, 0.07)
		end
		for i, ring in ipairs(sky) do
			local born = PC * (0.33 + 0.23 * (i - 1))
			local s = ramp(t, born, born + 0.35) * (1 - ramp(t, fin, fin + 0.25))
			ring(floor + V(0, 17 + 1.6 * (i - 1) - 15 * drop, 0), UP, s * (1 + 0.12 * punch), t * (i == 2 and 1.6 or -1))
		end
		for i, prism in ipairs(prisms) do
			local born = PC * (0.16 + 0.07 * (i - 1))
			local k = ramp(t, born, born + 0.5)
			local a = (i - 1) / 6 * TAU + pi / 6
			local hang = floor + circ(a, R * 0.83, 8 + 0.5 * sin(t * 3 + i))
			local foot = floor + circ(a, R * 0.83, 0.1)
			local p = tip:Lerp(hang, k):Lerp(foot + V(0, -0.9, 0), ramp(t, fin - 0.1, fin))
			prism(p, UP, t >= born and (0.25 + 0.75 * k) * (1 - ramp(t, END - 0.3, END)) or 0, t * 2)
		end
		for _, d in ipairs(drops) do
			local land = d[4] + 0.22
			local k = (t - d[4]) / 0.22
			local from = floor + circ(d[2] + 0.5, d[3] * 0.6, 16)
			local goal = floor + circ(d[2], d[3], 0)
			local dir = unit(goal - from)
			put(d[1], along(from:Lerp(goal, clamp(k, 0, 1)) - dir * 2, dir), (k >= 0 and k < 1) and 1 or 0)
			put(d[5], at(goal + V(0, 0.15, 0)), (0.3 + 1.2 * ramp(t, land, land + 0.2)) * window(t, land, land + 0.26, 0.02, 0.16))
		end
		for i, o in ipairs(gusts) do
			put(o, at(floor + V(0, 0.6 + 1.5 * (i - 1), 0), -t * (4.5 + i - 1) + i * 2.09), window(t, S - 0.1, fin + 0.1, 0.3, 0.3))
		end
		for _, f in ipairs(flakes) do
			local u = (t * 0.7 + f[4]) % 1.0
			local s = window(t, S - 0.2, END - 0.2, 0.3, 0.3) * ramp(u, 0, 0.15) * (1 - ramp(u, 0.85, 1.0))
			put(f[1], at(floor + circ(f[2] + t * 2.6, f[3], 11 * (1 - u)), t * 5) * CFrame.Angles(0.7, 0, 0), s)
		end
		for i, o in ipairs(edges) do
			local a = (i - 1) / 6 * TAU + pi / 6
			link(o, floor + circ(a, R * 0.83, 0.12), floor + circ(a + TAU / 3, R * 0.83, 0.12), ramp(t, fin, fin + 0.18), window(t, fin, END - 0.1, 0.04, 0.3))
		end
		for i, sh in ipairs(stand) do
			local when = waves[2 + (i - 1) * 2]
			sh(floor, t, when, math.max(0.2, END - when - 0.45))
		end
		final(floor, t, fin, math.max(0.2, END - fin - 0.45))
		quake(c, t, fin, 0.8, 0.2)
	end
end

BUILD.GlacialSlam = function(c, fx)
	local PC = c.pc
	local R = c.radius
	local warp, S = PC + 0.04, PC + 0.42
	local beats, fin = { S, S + 0.18, S + 0.36 }, S + 0.62
	local circle = newCircle(fx)
	local gates = { newRing(fx, 3.2, 8, 3, CYAN, WHITE), newRing(fx, 3.2, 8, 3, WHITE, CYAN) }
	local streak = {}
	for i = 1, 5 do
		streak[i] = fx:rod(0.1, WHITE)
	end
	local prisms, marks, edges, spokes = {}, {}, {}, {}
	for i = 1, 6 do
		prisms[i] = newPrism(fx, 5.2, 0.8)
		marks[i] = fx:torus(1, 0.07, WHITE)
		edges[i], spokes[i] = fx:rod(0.13, CYAN), fx:rod(0.1, WHITE)
	end
	local order = { beats[1], beats[2], beats[3], beats[1], beats[2], beats[3] }
	local first = newShock(fx, 5, 10, 2.4, { WHITE, CYAN }, R)
	local final = newShock(fx, R, 30, 4.8, { WHITE, CYAN, BLUE }, R)
	local hit = newBurst(fx, 1.8, 16)
	local END = PC + c.len - 0.2
	local stunEnd = S + (Config.Skills.GlacialSlam.StunDuration or 3.5)
	local iced = {}
	local function ice(model: Model)
		local shards = {}
		for i = 1, 4 do
			shards[i] = { fx:crystal(1.2 + random() * 1.2, 0.3, "ice"), random() * TAU }
		end
		table.insert(iced, { model = model, ring = newRing(fx, 2.1, 6, 2, CYAN, WHITE, false), shards = shards })
	end
	local sk = Config.Skills.GlacialSlam
	return math.max(PC + c.len, stunEnd), function(t: number)
		local feet = casterFeet(c)
		local C0 = c.C0
		if not c.to then
			local T = targetFrame(c)
			local rad = (c.target and c.target:GetAttribute("Radius")) or 1.5
			c.pred = T.Position - c.dir * ((sk.WarpStop or 4) + rad)
		end
		local D = frame(c.to or c.pred, c.dir)
		circle(t < warp and feet or D.Position, staffTip(c.char), t, PC)
		for i, ring in ipairs(gates) do
			local p = i == 1 and C0 * V(0, 3.2, -1.6) or D * V(0, 3.2, 1.2)
			local born = PC - 0.4 + 0.2 * (i - 1)
			ring(p, C0.LookVector, window(t, born, warp + 0.22 + 0.15 * (i - 1), 0.15, 0.15), t * (4 - 8 * (i - 1)))
		end
		for i, o in ipairs(streak) do
			local lift = V(0, 0.8 + (i - 1) * 1.1, 0)
			local side = V(((i - 1) % 3 - 1) * 0.8, 0, 0)
			link(o, C0 * (V(0, 0, -1.6) + side) + lift, D * (V(0, 0, 1.2) + side) + lift, ramp(t, warp - 0.02, warp + 0.06), window(t, warp, warp + 0.2, 0.02, 0.14))
		end
		if not c.slamAt and t >= S then
			c.slamAt = c.to or c.pred
		end
		local floor = c.slamAt or D.Position
		hit(t, S, floor + D.LookVector * 1.6 + V(0, 0.8, 0), UP)
		first(floor, t, S, math.max(0.2, END - S - 0.45))
		for i, prism in ipairs(prisms) do
			local b = order[i]
			local a = (i - 1) / 6 * TAU
			local out = circ(a, 1)
			local up = ramp(t, b - 0.02, b + 0.1)
			local s = t >= b - 0.02 and (1 - ramp(t, END - 0.35, END)) * ramp(t, b - 0.02, b + 0.04) or 0
			local foot = floor + circ(a, 8, 0.1)
			prism(foot + V(0, -5.5 + 4.7 * up, 0), V(out.X * 0.32, 1, out.Z * 0.32), s, i)
			put(marks[i], at(foot), (0.8 + 3 * ramp(t, b, b + 0.22)) * window(t, b, b + 0.34, 0.02, 0.18))
			link(spokes[i], floor + V(0, 0.2, 0), foot, ramp(t, b - 0.08, b), window(t, b - 0.08, END - 0.2, 0.03, 0.3))
			local j = (i + 1) % 6 + 1 -- two corners further on: the lines draw a star
			local born = math.max(order[i], order[j]) + 0.03
			link(edges[i], foot, floor + circ((j - 1) / 6 * TAU, 8, 0.1), ramp(t, born, born + 0.14), window(t, born, END - 0.15, 0.03, 0.3))
		end
		final(floor, t, fin, math.max(0.2, END - fin - 0.45))
		if c.hits then
			for i, m in ipairs(c.hits) do
				if i <= 8 then
					ice(m)
				end
			end
			c.hits = nil
		end
		for n, e in ipairs(iced) do -- stunned enemies are iced
			local r = alive(e.model) and rootOf(e.model)
			if r then
				e.floor = e.floor or ground(r.Position)
				e.pos = V(r.Position.X, e.floor + 0.1, r.Position.Z)
			elseif not e.cut then
				e.cut = t + 0.2
			end
			local v = window(t, fin + 0.08, math.min(stunEnd, e.cut or stunEnd), 0.12, 0.25)
			if e.pos then
				e.ring(e.pos + V(0, 2.6, 0), UP, v, t * 2 + n)
				for _, s in ipairs(e.shards) do
					local out = circ(s[2], 1)
					put(s[1], along(e.pos + out * 1.3, V(-out.X * 0.25, 1, -out.Z * 0.25)), v)
				end
			end
		end
		quake(c, t, S, 0.6, 0.14)
		quake(c, t, fin, 1.1, 0.22)
	end
end

BUILD.ArcaneIntellect = function(c, fx)
	local PC = c.pc
	local S = PC + 0.35
	local circle, emblem = newCircle(fx), newEmblem(fx, "intellect")
	local crown = newRing(fx, 1.5, 8, 3, CYAN, WHITE)
	local halo = newRing(fx, 2.2, 6, 2, WHITE, CYAN, false)
	local base = newRing(fx, 2.8, 6, 2, CYAN, BLUE, false)
	local mind = {}
	for i = 1, 5 do
		mind[i] = fx:crystal(0.75, 0.16, "mix")
	end
	local END = PC + c.len - 0.15
	return PC + c.len, function(t: number)
		local f = casterFeet(c)
		circle(f, staffTip(c.char), t, PC)
		local v = window(t, S - 0.1, END, 0.18, 0.3)
		local rise = ramp(t, S - 0.25, S + 0.1)
		crown(f + V(0, 0.3 + 5.7 * rise, 0), UP, v * (1.5 - 0.5 * rise + 0.3 * bell(t, S + 0.1, 0.08)), t * 1.4)
		halo(f + V(0, 7.1, 0), UP, window(t, S + 0.05, END, 0.2, 0.3) * 0.6, -t * 2)
		base(f + V(0, 0.05, 0), UP, window(t, S - 0.2, END, 0.15, 0.3), -t)
		for i, o in ipairs(mind) do -- small crystals circle the head
			local a = i / 5 * TAU + t * 2.4
			put(o, at(f + V(cos(a) * 1.7, 4.9 + 0.2 * sin(a * 2), sin(a) * 1.7), a), v)
		end
		emblem(f + V(0, 10.5, 0), t, S, END)
	end
end

BUILD.TemporalFlow = function(c, fx)
	local PC = c.pc
	local S = PC + 0.45
	local circle, emblem = newCircle(fx), newEmblem(fx, "flow")
	local dials = { fx:torus(2.7, 0.09, CYAN, nil, true), fx:torus(2.3, 0.07, WHITE, nil, true) }
	local ticks = { {}, {} }
	for k = 1, 2 do
		for i = 1, 12 do
			ticks[k][i] = fx:rod(i % 3 == 0 and 0.07 or 0.04, k == 1 and CYAN or WHITE)
		end
	end
	local hands = { fx:rod(0.09, WHITE), fx:rod(0.12, CYAN) }
	local face = { fx:torus(3.4, 0.07, CYAN, nil, true), fx:torus(2.9, 0.04, BLUE, 6) }
	local wheel = {}
	for i = 1, 4 do
		wheel[i] = fx:crystal(0.8, 0.17, "mix")
	end
	local END = PC + c.len - 0.15
	return PC + c.len, function(t: number)
		local f = casterFeet(c)
		circle(f, staffTip(c.char), t, PC)
		local v = window(t, S - 0.15, END, 0.2, 0.3)
		for k, o in ipairs(dials) do
			local spin = t * (k == 1 and 2.6 or -3.8)
			local M = at(f + V(0, 1.9 + 2 * (k - 1), 0)) * (k == 1 and CFrame.Angles(0.28, 0, 0) or CFrame.Angles(0, 0, -0.28)) * CFrame.Angles(0, spin, 0)
			put(o, M, v)
			local rr = k == 1 and 2.7 or 2.3
			for i, tick in ipairs(ticks[k]) do
				local out = circ(i / 12 * TAU, 1)
				local len = i % 3 == 0 and 0.55 or 0.3
				link(tick, M * (out * (rr - len) * v), M * (out * rr * v), 1, v)
			end
		end
		for i, o in ipairs(face) do
			put(o, at(f + V(0, 0.02, 0), t * (i == 1 and 1 or -1)), v)
		end
		for i, o in ipairs(hands) do
			local a = -t * (i == 1 and 9 or 3)
			link(o, f + V(0, 0.1, 0), f + circ(a, 3.2 - (i - 1), 0.1), 1, v)
		end
		for i, o in ipairs(wheel) do
			local a = i / 4 * TAU + t * 5
			put(o, at(f + V(cos(a) * 3, 2.9 + 1.2 * sin(a), sin(a) * 3), a), v)
		end
		emblem(f + V(0, 10.5, 0), t, S, END)
	end
end

BUILD.ManaSurge = function(c, fx)
	local PC = c.pc
	local S = PC + 0.35
	local circle, emblem = newCircle(fx), newEmblem(fx, "surge")
	local prisms, lines, beads, pools = {}, {}, {}, {}
	for i = 1, 3 do
		prisms[i] = newPrism(fx, 1.9, 0.35)
		lines[i] = fx:rod(0.07, CYAN)
		beads[i] = { fx:crystal(0.7, 0.2, "white", true), fx:crystal(0.7, 0.2, "cyan", true), fx:crystal(0.7, 0.2, "white", true) }
		pools[i] = fx:torus(1, 0.06, CYAN)
	end
	local END = PC + c.len - 0.15
	return PC + c.len, function(t: number)
		local f = casterFeet(c)
		circle(f, staffTip(c.char), t, PC)
		local v = window(t, S - 0.2, END, 0.2, 0.3)
		local chest = f + V(0, 2.9, 0)
		for i, prism in ipairs(prisms) do
			local a = i / 3 * TAU + t * 2
			local p = f + V(cos(a) * 3.2, 3.1 + 0.4 * sin(t * 3 + i * 2), sin(a) * 3.2)
			prism(p, UP, v, t * 3)
			local mid = p + V(0, 0.9, 0)
			link(lines[i], mid, chest, ramp(t, S - 0.1, S + 0.15), v)
			for j, o in ipairs(beads[i]) do -- mana running IN along the line
				local u = (t * 1.5 + (j - 1) / 3 + (i - 1) / 9) % 1.0
				put(o, along(mid:Lerp(chest, u), chest - mid), t > S and v * ramp(u, 0, 0.15) * (1 - ramp(u, 0.8, 1.0)) or 0)
			end
		end
		for i, o in ipairs(pools) do -- rings closing toward the feet
			local u = (t * 0.9 + i / 3) % 1.0
			put(o, at(f + V(0, 0.04, 0)), (4.2 - 3.4 * u) * v * ramp(u, 0, 0.15) * (1 - ramp(u, 0.85, 1.0)))
		end
		emblem(f + V(0, 10.5, 0), t, S, END)
	end
end

-- Frost Barrier: stays while the SHIELD is there; flies apart when it is used up or runs out
BUILD.FrostBarrier = function(c, fx)
	local PC = c.pc
	local S = PC + 0.34
	local circle = newCircle(fx)
	local prisms, rails, cross, flash = {}, { {}, {}, {} }, {}, {}
	for i = 1, 6 do
		prisms[i] = newPrism(fx, 5.0, 0.55)
		rails[1][i], rails[2][i], rails[3][i] = fx:rod(0.05, CYAN), fx:rod(0.07, CYAN), fx:rod(0.06, WHITE)
		cross[i], cross[6 + i] = fx:rod(0.035, BLUE), fx:rod(0.035, BLUE)
		flash[i] = fx:rod(0.1, WHITE)
	end
	local base = newRing(fx, 4.2, 6, 2, CYAN, WHITE, false)
	local top = newRing(fx, 1.4, 6, 2, WHITE, CYAN, false)
	local block = newBurst(fx, 0.9, 8)
	local life = S + (Config.Skills.FrostBarrier.ShieldTime or 8)
	return life + 0.5, function(t: number)
		local f = casterFeet(c)
		circle(f, staffTip(c.char), t, PC)
		local shield = c.caster:GetAttribute("Shield")
		if t > S + 0.35 and not c.brk and (not shield or shield <= 0 or t >= life) then
			c.brk = t
		end
		if shield and c.lastShield and shield < c.lastShield - 0.5 then
			c.hurt = t -- a blocked hit: the wall lights up where it was struck
			c.blockDir = unit(circ(random() * TAU, 1))
		end
		c.lastShield = shield
		local brk = c.brk or 1e9
		local up = ramp(t, S - 0.06, S + 0.2)
		local fly = ramp(t, brk, brk + 0.4)
		local lows, mids, highs = {}, {}, {}
		for i, prism in ipairs(prisms) do
			local out = circ(i / 6 * TAU + t * 0.35, 1)
			local p = f + V(0, -5.0 + 5.1 * up, 0) + out * (4 + 5 * fly) + V(0, 3 * fly, 0)
			local d = unit(UP - out * 0.22 + out * 1.2 * fly)
			prism(p, d, t >= S - 0.06 and 1 - fly or 0, t)
			lows[i], mids[i], highs[i] = p + d * 0.6, p + d * 2.8, p + d * 5.0
		end
		local apex = f + V(0, 7.5, 0)
		local v = t >= S + 0.1 and window(t, S + 0.1, brk + 0.05, 0.06, 0.08) or 0
		local hurt = c.hurt and bell(t, c.hurt + 0.04, 0.07) or 0
		for i = 1, 6 do
			local j = i % 6 + 1
			for k, row in ipairs({ lows, mids, highs }) do
				link(rails[k][i], row[i], row[j], ramp(t, S + 0.08 + 0.05 * (k - 1), S + 0.2 + 0.05 * (k - 1)), v * (1 + 1.5 * hurt))
			end
			link(cross[i], lows[i], mids[j], ramp(t, S + 0.15, S + 0.3), v)
			link(cross[6 + i], mids[i], highs[j], ramp(t, S + 0.2, S + 0.35), v)
			link(flash[i], highs[i], apex, ramp(t, S + 0.22, S + 0.34), v * 0.35)
		end
		base(f + V(0, 0.04, 0), UP, window(t, S - 0.1, brk + 0.3, 0.15, 0.25), t * 0.8)
		top(apex, UP, v, -t * 2)
		if c.hurt then
			block(t, c.hurt, f + c.blockDir * 3.9 + V(0, 3.1, 0), c.blockDir)
		end
		return c.brk and t > c.brk + 0.5
	end
end

BUILD.BlinkAway = function(c, fx)
	local PC = c.pc
	local S = PC + 0.02
	local circle = newCircle(fx, 5)
	local gates = { newRing(fx, 3.0, 8, 3, CYAN, WHITE), newRing(fx, 3.0, 8, 3, WHITE, CYAN) }
	local streak = {}
	for i = 1, 5 do
		streak[i] = fx:rod(0.09, WHITE)
	end
	local left = { newPrism(fx, 3.6, 0.5), newPrism(fx, 3.6, 0.5), newPrism(fx, 3.6, 0.5) }
	local pops = { newBurst(fx, 0.9, 10), newBurst(fx, 0.9, 10) }
	local marks = { fx:torus(1, 0.07, CYAN), fx:torus(1, 0.07, CYAN) }
	local END = PC + c.len - 0.1
	return PC + c.len, function(t: number)
		local C0 = c.C0
		local dest = c.to or C0 * V(0, 0, Config.Skills.BlinkAway.BlinkDistance or 15)
		local D = frame(dest, C0.LookVector)
		circle(t < S and casterFeet(c) or dest, staffTip(c.char), t, PC)
		for i, ring in ipairs(gates) do
			local p = i == 1 and C0 * V(0, 3.1, 1.4) or D * V(0, 3.1, -1.4)
			local born = PC - 0.15 + 0.1 * (i - 1)
			ring(p, C0.LookVector, window(t, born, S + 0.35 + 0.15 * (i - 1), 0.12, 0.2), t * (5 - 10 * (i - 1)))
		end
		for i, o in ipairs(streak) do
			local lift = V(((i - 1) % 3 - 1) * 0.8, 0.8 + (i - 1) * 1.1, 0)
			link(o, C0 * (V(0, 0, 1.4) + lift), D * (V(0, 0, -1.4) + lift), ramp(t, S - 0.03, S + 0.07), window(t, S - 0.03, S + 0.24, 0.02, 0.16))
		end
		for i, prism in ipairs(left) do -- three shards stay where you stood
			local out = circ(i / 3 * TAU + 0.5, 1)
			prism(C0.Position + out * 1.5 + V(0, -0.6, 0), V(out.X * 0.35, 1, out.Z * 0.35), t >= S and ramp(t, S, S + 0.1) * (1 - ramp(t, END - 0.3, END)) or 0, i)
		end
		pops[1](t, S, C0.Position + V(0, 2.9, 0), UP)
		pops[2](t, S + 0.04, dest + V(0, 2.9, 0), UP)
		for i, o in ipairs(marks) do
			put(o, at((i == 1 and C0.Position or dest) + V(0, 0.05, 0)), (0.8 + 3.2 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.4, 0.02, 0.2))
		end
	end
end

local PERSIST = { FrostBarrier = true }
local live: { [Player]: { [string]: any } } = {}

local function stop(c)
	if c.dead then
		return
	end
	c.dead = true
	if c.conn then
		c.conn:Disconnect()
	end
	c.fx:destroy()
	if live[c.caster] and live[c.caster][c.id] == c then
		live[c.caster][c.id] = nil
	end
end

local function startFx(caster: Player, id: string, castTime: number, extra: any)
	local plan = PLAN[id]
	local char = caster.Character
	local root = rootOf(char)
	local sk = Config.Skills[id]
	if not (plan and char and root and sk) then
		return
	end
	live[caster] = live[caster] or {}
	if live[caster][id] then
		stop(live[caster][id])
	end
	local target = extra.Target
	if not target and caster == player then
		local v = player:FindFirstChild("CurrentTarget", true)
		target = v and v:IsA("ObjectValue") and v.Value or nil
	end
	local tr = rootOf(target)
	local c = { caster = caster, id = id, char = char, own = caster == player, done = {}, pc = plan[1], len = plan[2],
		start = floorOf(root.Position), target = target, radius = extra.Radius or sk.Radius or 15, t0 = os.clock(), cast = math.max(0.05, castTime) }
	c.dir = tr and flat(tr.Position - root.Position) or flat(root.CFrame.LookVector)
	c.C0 = frame(c.start, root.CFrame.LookVector)
	if tr then
		c.C0 = frame(c.start, c.dir)
	end
	c.point = floorOf(extra.Point or (root.Position + c.dir * 15))
	c.fx = newFx()
	local ok, endT, step = pcall(BUILD[id], c, c.fx)
	if not ok then
		warn("[StaffRework] " .. tostring(endT))
		c.fx:destroy()
		return
	end
	live[caster][id] = c
	local slow = workspace:GetAttribute("StfFXSlow") or 1 -- DEV: slow motion for screenshots
	c.conn = RunService.RenderStepped:Connect(function()
		local now = os.clock()
		-- preview seconds: the cast bar is stretched onto the preview's cast, the release runs at real speed
		local t = c.rel and c.pc + (now - c.rel) / slow or math.min(c.pc, (now - c.t0) / (c.cast * slow) * c.pc)
		if t >= endT or not c.char.Parent or (c.rel == nil and now - c.t0 > c.cast + 3)
			or (PERSIST[c.id] and c.caster:GetAttribute("Weapon") ~= "Staff") then
			stop(c)
			return
		end
		local good, done = pcall(step, t)
		if not good then
			warn("[StaffRework] " .. tostring(done))
			stop(c)
		elseif done then
			stop(c)
		end
	end)
	return c
end

-- ===================================================================== basic attack: small ring at the crystal, a bolt
local pending: { [Player]: any } = {}

local function basicSwing(caster: Player, step: number, mult: number)
	local char = caster.Character
	if not rootOf(char) then
		return
	end
	local big = step == 3
	local key = Config.Weapons.Staff.Combo[step]
	local anim = key and Config.Animations[key]
	if not anim then
		return
	end
	local s = (anim.StrikeAt - (anim.StartAt or 0)) / (anim.Speed * mult)
	local fx = newFx()
	local size = big and 1.95 or 1.4
	local rings = { newRing(fx, 0.8 * size, 6, 2, CYAN, CYAN, false, 1.3) }
	if big then
		rings[2] = newRing(fx, 1.15, 6, 2, WHITE, WHITE)
	end
	local t0 = os.clock()
	local aim = { dir = flat((rootOf(char) :: BasePart).CFrame.LookVector), tip = nil }
	pending[caster] = aim
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		if t > s + 0.25 or not char.Parent then
			conn:Disconnect()
			fx:destroy()
			return
		end
		local p = aim.tip or staffTip(char)
		local d = aim.dir
		for j, ring in ipairs(rings) do
			ring(p + d * (0.5 + 1.7 * (j - 1)), d, window(t, s - 0.14, s + 0.22, 0.08, 0.12) * (1 + 0.3 * bell(t, s + 0.02 * j, 0.04)), t * 5 * (j == 1 and 1 or -1))
		end
	end)
end

local function basicBolt(caster: Player, from: Vector3, to: Vector3, travel: number, target: Model?, step: number)
	local char = caster.Character
	if not char then
		return
	end
	local big = step == 3
	local size = big and 1.95 or 1.4
	local a = staffTip(char)
	local d = unit(to - a, flat(to - from))
	if pending[caster] then
		pending[caster].dir = d
		pending[caster].tip = a
	end
	local fx = newFx()
	local bolt = { fx:crystal(1.9 * size, 0.34 * size, "ice", true, true), fx:crystal(1.1 * size, 0.15 * size, "white", true) }
	local trail = fx:tail(0.38 * size, 2.6 * size, CYAN)
	local escorts = {}
	if big then
		for i = 1, 3 do
			escorts[i] = fx:crystal(1.1, 0.2, "mix")
		end
	end
	local hit = newBurst(fx, big and 1.4 or 0.85, big and 13 or 7)
	local spikes = big and newShock(fx, 3.6, 9, 1.8, nil, 3.6) or nil
	local fly = math.max(0.05, travel)
	local goal, floor = to, nil
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		if t > fly + (big and 1.2 or 0.45) then
			conn:Disconnect()
			fx:destroy()
			return
		end
		local tr = t < fly and rootOf(target)
		if tr then
			goal = tr.Position
		end
		local k = clamp(t / fly, 0, 1)
		local dir = unit(goal - a, d)
		local p = a:Lerp(goal, k)
		local v = t < fly and 1 or 0
		for j, o in ipairs(bolt) do
			put(o, along(p - dir * (1.3 - 0.4 * (j - 1)) * size, dir, t * 12), v)
		end
		put(trail, along(p - dir * 3.2 * size, dir, -t * 22), v * ramp(t, 0, 0.06))
		for j, o in ipairs(escorts) do
			local aa = j / 3 * TAU + t * 20
			local side = unit(dir:Cross(UP), V(1, 0, 0))
			local off = CFrame.fromAxisAngle(dir, aa) * side * (sin(pi * k) + 0.2)
			put(o, along(p + off - dir * 0.8, dir), v)
		end
		hit(t, fly, goal, dir)
		if spikes then
			floor = floor or floorOf(goal)
			spikes(floor, t, fly, 0.7)
		end
		if caster == player and big and t >= fly and not bolt.shook then
			bolt.shook = true
			shake(0.35, 0.12)
		end
	end)
end

Remotes.AttackFX.OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	if weaponName == "Staff" then
		basicSwing(attacker, step or 1, speedMult or 1)
		local r = rootOf(attacker.Character)
		local tr = rootOf(target)
		if r and tr and pending[attacker] then
			pending[attacker].dir = unit(tr.Position - r.Position)
		end
	end
end)
Remotes.ArrowFX.OnClientEvent:Connect(function(shooter: Player, from: Vector3, to: Vector3, travel: number, target: Model?, kind: string?, step: number?)
	if kind == "Staff" then
		basicBolt(shooter, from, to, travel, target, step or 1)
	end
end)

-- ===================================================================== CAST BAR + CAST LOCK (own character)
local gui = Instance.new("ScreenGui")
gui.Name = "StaffCastBar"
gui.ResetOnSpawn = false
gui.DisplayOrder = 20
gui.Parent = player:WaitForChild("PlayerGui")
local barBack = Instance.new("Frame")
barBack.Size = UDim2.fromOffset(260, 18)
barBack.Position = UDim2.new(0.5, -130, 1, -190)
barBack.BackgroundColor3 = Color3.fromRGB(10, 22, 36)
barBack.BackgroundTransparency = 0.25
barBack.BorderSizePixel = 0
barBack.Visible = false
barBack.Active = true
barBack.Parent = gui
local stroke = Instance.new("UIStroke")
stroke.Color = Color3.fromRGB(70, 200, 245)
stroke.Thickness = 1.5
stroke.Parent = barBack
local barFill = Instance.new("Frame")
barFill.Size = UDim2.fromScale(0, 1)
barFill.BackgroundColor3 = Color3.fromRGB(70, 200, 245)
barFill.BorderSizePixel = 0
barFill.Parent = barBack
local barText = Instance.new("TextLabel")
barText.Size = UDim2.new(1, 0, 0, 20)
barText.Position = UDim2.new(0, 0, 0, -24)
barText.BackgroundTransparency = 1
barText.TextColor3 = Color3.fromRGB(235, 250, 255)
barText.TextStrokeTransparency = 0.5
barText.Font = Enum.Font.GothamBold
barText.TextSize = 16
barText.Parent = barBack

local own: { id: string, t0: number, dur: number }? = nil
RunService.RenderStepped:Connect(function()
	if own then
		local k = math.clamp((os.clock() - own.t0) / own.dur, 0, 1)
		barFill.Size = UDim2.fromScale(k, 1)
		barText.Text = string.format("%s  %.1fs", Config.Skills[own.id].DisplayName, math.max(0, own.dur * (1 - k)))
	end
end)
-- movement lock: WalkSpeed / jump held at 0 EVERY frame while CastLockUntil runs (many scripts set WalkSpeed themselves)
RunService.Heartbeat:Connect(function()
	local untilT = player:GetAttribute("CastLockUntil")
	local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not (untilT and hum and untilT > workspace:GetServerTimeNow() - 0.05) then
		return
	end
	hum.WalkSpeed = 0
	hum.JumpHeight = 0
	hum.JumpPower = 0
	local r = hum.RootPart
	if r and hum.FloorMaterial ~= Enum.Material.Air then
		local v = r.AssemblyLinearVelocity
		r.AssemblyLinearVelocity = Vector3.new(0, v.Y, 0)
	end
end)
player:GetAttributeChangedSignal("CastLockUntil"):Connect(function()
	if player:GetAttribute("CastLockUntil") == nil then
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if hum then
			hum.WalkSpeed = Config.Player.WalkSpeed
			hum.JumpHeight = 7.2
		end
	end
end)

-- ===================================================================== body auras while a buff is on (a few motes)
local auras: { [string]: { [Player]: Instance } } = {}
local function auraFor(attr: string, caster: Player, color: Color3, rising: boolean)
	auras[attr] = auras[attr] or {}
	local root = rootOf(caster.Character)
	local active = root and (caster:GetAttribute(attr) or 0) > workspace:GetServerTimeNow() and caster:GetAttribute("Weapon") == "Staff"
	local have = auras[attr][caster]
	if have and (not active or have.Parent ~= root) then
		have:Destroy()
		auras[attr][caster] = nil
		have = nil
	end
	if active and not have then
		local e = Instance.new("ParticleEmitter")
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Color = ColorSequence.new(color, WHITE)
		e.LightEmission = 0.7
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 0) })
		e.Lifetime = NumberRange.new(0.8, 1.2)
		e.Speed = NumberRange.new(rising and 2 or 0.5, rising and 4 or 1.5)
		e.EmissionDirection = Enum.NormalId.Top
		e.SpreadAngle = Vector2.new(35, 35)
		e.Rate = 6
		e.Parent = root
		auras[attr][caster] = e
	end
end
task.spawn(function()
	while true do
		for _, p in ipairs(Players:GetPlayers()) do
			auraFor("StfIntellectUntil", p, CYAN, true)
			auraFor("StfFlowUntil", p, WHITE, false)
			auraFor("StfSurgeUntil", p, BLUE, true)
		end
		task.wait(0.4)
	end
end)

-- ===================================================================== events
local casting: { [Player]: string } = {}

local function isStaff(id: string): boolean
	return Config.Skills[id] ~= nil and Config.Skills[id].Weapon == "Staff"
end

Remotes.SkillFX.OnClientEvent:Connect(function(caster: Player, skillId: string, origin: Vector3?, dir: Vector3?, extra: any)
	extra = extra or {}
	if skillId == "StaffWarp" then
		local id = extra.kind == "Slam" and "GlacialSlam" or "BlinkAway"
		local c = live[caster] and live[caster][id]
		if c and extra.to then
			c.to = floorOf(extra.to)
		end
		return
	end
	local base = string.match(skillId, "^(.-)CastStart$")
	if base then
		if isStaff(base) then
			local char = caster.Character
			local dur: number = extra.Time or 1
			casting[caster] = base
			if char and dur > 0.12 then
				local style = extra.Style
				local loop = style == "Buff" and "StfCastBuff" or style == "Def" and "StfCastDef" or "StfCastAtk"
				WeaponMoves.PlayLoop(char, loop, math.min(4, extra.Speed or 1))
			end
			startFx(caster, base, dur, extra)
			if caster == player then
				own = { id = base, t0 = os.clock(), dur = math.max(0.05, dur) }
				barBack.Visible = dur > 0.12
				player:SetAttribute("CastLocked", true)
			end
		end
		return
	end
	base = string.match(skillId, "^(.-)CastCancel$")
	if base then
		if isStaff(base) then
			casting[caster] = nil
			local c = live[caster] and live[caster][base]
			if c and not c.rel then
				stop(c)
			end
			if caster.Character then
				WeaponMoves.Stop(caster.Character)
			end
			if caster == player then
				own = nil
				barBack.Visible = false
				player:SetAttribute("CastLocked", nil)
				if shared.SkillReadyAt then
					shared.SkillReadyAt[base] = 0 -- a cancelled cast starts no cooldown
				end
				local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
				if hum then
					hum.WalkSpeed = Config.Player.WalkSpeed
				end
			end
		end
		return
	end
	base = string.match(skillId, "^(.-)Cast$")
	if base and isStaff(base) then
		-- the cast succeeded: the loop ends and the RELEASE move replaces it, cooldown starts
		casting[caster] = nil
		local sk = Config.Skills[base]
		if caster.Character and sk.Move then
			WeaponMoves.Play(caster.Character, sk.Move, extra.Speed or 1)
		end
		local c = live[caster] and live[caster][base]
		if not c or c.rel then
			c = startFx(caster, base, 0.05, extra) -- joined too late to see the cast
		end
		if c then
			c.rel = os.clock()
			local tr = rootOf(c.target)
			local r = rootOf(c.char)
			if tr and r then
				c.dir = flat(tr.Position - r.Position)
			end
		end
		if caster == player then
			own = nil
			barBack.Visible = false
			local cdr = math.min(0.4, (player:GetAttribute("Gear_CDR") or 0) + (player:GetAttribute("Psv_CDR") or 0)
				+ (workspace:GetServerTimeNow() < (player:GetAttribute("Buff_CDRUntil") or 0) and (player:GetAttribute("Buff_CDR") or 0) or 0))
			if shared.SkillReadyAt then
				shared.SkillReadyAt[base] = os.clock() + sk.Cooldown * (1 - cdr)
			end
			task.delay(0.5, function()
				player:SetAttribute("CastLocked", nil)
			end)
		end
		return
	end
	if isStaff(skillId) then
		local c = live[caster] and live[caster][skillId]
		if c then
			if extra.target then
				c.target = extra.target
			end
			if skillId == "GlacialSlam" then
				c.hits = extra.hits
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(p)
	for _, c in pairs(live[p] or {}) do
		stop(c)
	end
	live[p] = nil
	casting[p] = nil
	pending[p] = nil
	for _, t in pairs(auras) do
		t[p] = nil
	end
end)
