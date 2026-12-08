-- DAGGER REWORK effects: cuts that hang in the air + ghost Nightfang blades, black and poison green
-- (user 2026-12-08 "ดำ + เขียวพิษ", A + C ... "เอาเข้าเกมได้เลย").
-- Port of the approved Blender preview Assets/Blender/scripts/dagger_rework_all.py (same times, in "preview seconds" = move seconds).
-- Replaces DaggerSkillClient (disabled, backup in ServerStorage) and SkillFXClient's old dagger basic effects.
-- Meshes: Assets.FX.DaggerReworkFX (dagger_rw_kit.py).
-- Events (Remotes.SkillFX): "<id>Cast" {Speed, Target} = the move starts; "<id>" = every strike
-- (single: {hit, hits, target}; area: {radius, hits = models}).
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
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("DaggerReworkFX")
local V = Vector3.new
local sin, cos, pi, clamp, random, exp, rad = math.sin, math.cos, math.pi, math.clamp, math.random, math.exp, math.rad
local TAU = pi * 2

-- Neon blooms in game: darker than the Blender preview
local BLACK = Color3.fromRGB(5, 10, 6)
local SHADE = Color3.fromRGB(10, 38, 18)
local MOSS = Color3.fromRGB(24, 88, 16)
local VENOM = Color3.fromRGB(58, 155, 14)
local ACID = Color3.fromRGB(112, 192, 36)
local PALE = Color3.fromRGB(188, 228, 148)
local UP = V(0, 1, 0)
local FW = V(0, 0, -1)

local folder = Instance.new("Folder")
folder.Name = "DaggerReworkLive"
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
local function arcDir(deg: number): Vector3 -- in the plane facing the caster
	return V(cos(rad(deg)), sin(rad(deg)), 0)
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
local function frame(p: Vector3, d: Vector3): CFrame -- ground frame: -Z = forward
	return CFrame.lookAt(p, p + flat(d))
end
local function alive(m: Model?): boolean
	if not (m and m.Parent and rootOf(m)) then
		return false
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	return not (m:GetAttribute("Dead") == true or (hum and hum.Health <= 0))
end
local function grips(char: Model): { BasePart }
	local out = {}
	for _, n in ipairs({ "WeaponVisual", "WeaponVisual2" }) do
		local w = char:FindFirstChild(n)
		local g = w and w:FindFirstChild("Grip")
		if g and g:IsA("BasePart") then
			table.insert(out, g)
		end
	end
	return out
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
local Fx = {}
Fx.__index = Fx
local function newFx()
	return setmetatable({ parts = {} }, Fx)
end
local function dress(p: BasePart, color: Color3, transp: number)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color = color
	p.Material = (color == BLACK or color == SHADE) and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = transp
	p.Parent = folder
end
function Fx:rec(name: string, color: Color3, tr: number)
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	dress(p, color, 1)
	table.insert(self.parts, p)
	return { p = p, size = t.Size, off = t:GetAttribute("Off") or Vector3.zero, tr = tr, hidden = true }
end
function Fx:one(name: string, color: Color3, tr: number?, base: Vector3?)
	return { items = { self:rec(name, color, tr or 0.05) }, base = base or V(1, 1, 1) }
end
function Fx:torus(r: number, tube: number, color: Color3, gaps: number?)
	local k = tube / r
	local name
	if gaps == 6 or gaps == 5 then
		name = "RingGap"
	elseif gaps then
		name = "RingGap4"
	else
		name = k < 0.025 and "RingThin" or k < 0.055 and "Ring" or "RingFat"
	end
	return self:one(name, color, 0.1, V(r, r, r))
end
function Fx:crystal(h: number, r: number, color: Color3, drop: boolean?)
	return self:one(drop and "Drop" or "Shard", color, 0.12, V(r, h, r))
end
function Fx:needle(width: number, depth: number, color: Color3, tr: number?)
	return self:one("Needle", color, tr or 0.03, V(width, 1, depth))
end
function Fx:destroy()
	for _, p in ipairs(self.parts) do
		p:Destroy()
	end
	table.clear(self.parts)
end

local function put(shape, cf: CFrame, sx: number?, sy: number?, sz: number?)
	local x = sx or 1
	local y, z = sy or x, sz or x
	if math.min(x, y, z) < 0.02 then
		for _, rec in ipairs(shape.items) do
			if not rec.hidden then
				rec.hidden = true
				rec.p.Transparency = 1
			end
		end
		return
	end
	local s = V(shape.base.X * x, shape.base.Y * y, shape.base.Z * z)
	for _, rec in ipairs(shape.items) do
		rec.hidden = false
		rec.p.Size = rec.size * s
		rec.p.CFrame = cf * CFrame.new(rec.off * s)
		rec.p.Transparency = rec.tr
	end
end

-- ----- A: a cut that hangs in the air. black body + venom edge + pale core. born -> hangs thin -> rips -> gone
local function newCut(fx, length: number, width: number?)
	local w = width or 0.3
	local body = fx:needle(w * 2.1, w * 0.25, BLACK)
	local edge = fx:needle(w, w * 0.45, VENOM)
	local core = fx:needle(w * 0.34, w * 0.6, PALE)
	local bits = {}
	for i = 1, 4 do
		bits[i] = { fx:crystal(0.35 + random() * 0.45, 0.1, i == 1 and BLACK or i % 2 == 0 and ACID or VENOM), random() * 0.9 - 0.45, random() * 2 - 1 }
	end
	local cut = { len = length }
	function cut.play(t: number, born: number, rip: number?, p: Vector3, d: Vector3, size: number?)
		local s = size or 1
		d = unit(d)
		local grow = ramp(t, born - 0.05, born + 0.03)
		local hot = bell(t, born + 0.03, 0.05)
		local tear = rip and bell(t, rip + 0.03, 0.05) or 0
		local finish = rip and rip + 0.14 or born + 0.3
		local on = t >= born - 0.05 and t < finish
		local wide = on and (0.55 + 0.9 * hot + 1.9 * tear) * (1 - ramp(t, finish - 0.1, finish)) or 0
		local cf = along(p, d)
		local len = cut.len * s * grow
		put(body, cf, wide * s, on and len or 0, wide * s)
		put(edge, cf, wide * s, on and len * 1.06 or 0, wide * s)
		local c = wide * s * (0.8 + 0.6 * math.max(hot, tear))
		put(core, cf, c, on and len * 0.92 or 0, c)
		local side = unit(d:Cross(math.abs(d.Y) < 0.9 and UP or V(1, 0, 0)))
		local from = rip or born
		local k = ramp(t, from, from + 0.28)
		local v = (t >= from and t < from + 0.3) and s * (1 - ramp(t, from + 0.15, from + 0.3)) or 0
		for _, b in ipairs(bits) do
			local q = p + d * (b[2] * cut.len * s) + side * b[3] * (0.2 + 1.5 * k) + V(0, -0.6 * k * k, 0)
			put(b[1], along(q, side * b[3] + UP * 0.3), v)
		end
	end
	return cut
end
-- ----- C: ghost Nightfang blade. p = middle of the blade, d = where the tip points
local function newBlade(fx, length: number)
	local shape = { base = V(1, 1, 1) * length, items = {
		fx:rec("BladeBody", BLACK, 0.02), fx:rec("BladeEdge", ACID, 0.05), fx:rec("BladeSpine", VENOM, 0.1),
		fx:rec("BladeGuard", MOSS, 0), fx:rec("BladeGrip", SHADE, 0) } }
	return function(p: Vector3, d: Vector3, s: number, roll: number?)
		d = unit(d)
		put(shape, along(p - d * length * 0.6 * s, d, roll), s)
	end
end
-- ----- impact: a flat venom ring across the hit + drops thrown off
local function newSplash(fx, size: number, n: number?)
	local a, b = fx:torus(1, 0.07, ACID), fx:torus(1, 0.1, BLACK, 4)
	local bits = {}
	for i = 1, n or 7 do
		local u = unit(V(random() * 2 - 1, random() * 1.2 - 0.2, random() * 2 - 1))
		bits[i] = { fx:crystal((0.4 + random() * 0.5) * size, 0.13 * size, i % 3 == 0 and BLACK or i % 3 == 1 and VENOM or ACID), u }
	end
	return function(t: number, t0: number, p: Vector3, d: Vector3?)
		local on = t >= t0 and t < t0 + 0.45
		local k = ramp(t, t0, t0 + 0.2)
		local r = on and (0.25 + 1.6 * size * k) * (1 - ramp(t, t0 + 0.12, t0 + 0.28)) or 0
		local dir = unit(d or FW)
		put(a, along(p, dir), r)
		put(b, along(p, dir, t * 4), r * 1.25)
		local f = ramp(t, t0, t0 + 0.4)
		local v = on and 1 - ramp(t, t0 + 0.2, t0 + 0.44) or 0
		for _, bit in ipairs(bits) do
			put(bit[1], along(p + bit[2] * (0.2 + 2.0 * size * f) + V(0, -1.6 * f * f, 0), bit[2]), v)
		end
	end
end

-- ----- own-lifetime effects
local function loop(dur: number, step: (number) -> boolean?, done: (() -> ())?)
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		local ok, stop = pcall(step, t)
		if t >= dur or not ok or stop then
			conn:Disconnect()
			if done then
				done()
			end
			if not ok then
				warn("[DaggerFX]", stop)
			end
		end
	end)
end
local function pop(p: Vector3, size: number, d: Vector3?, n: number?)
	local fx = newFx()
	local splash = newSplash(fx, size, n)
	loop(0.5, function(t)
		splash(t, 0, p, d)
	end, function()
		fx:destroy()
	end)
end
-- stunned: a broken ring turning over the head. poisoned / bleeding: drops falling off the body + a slow ring at the feet
local statuses: { [Model]: { [string]: boolean } } = {}
local function status(m: Model, kind: string, dur: number, attr: string?)
	statuses[m] = statuses[m] or {}
	if statuses[m][kind] then
		return
	end
	statuses[m][kind] = true
	local fx = newFx()
	local ring = kind == "stun" and fx:torus(1.5, 0.08, ACID, 5) or fx:torus(1.7, 0.07, MOSS, 4)
	local drops = {}
	if kind == "drip" then
		for i = 1, 8 do
			drops[i] = { fx:crystal(0.55, 0.14, i % 2 == 0 and ACID or VENOM, true), i / 8 * TAU, i / 8 }
		end
	end
	local floorY
	loop(dur, function(t)
		local r = alive(m) and rootOf(m)
		if not r or (attr and t > 0.4 and not m:GetAttribute(attr)) then
			return true
		end
		floorY = floorY or ground(r.Position)
		local foot = V(r.Position.X, floorY, r.Position.Z)
		local v = window(t, 0, dur, 0.15, 0.25)
		if kind == "stun" then
			put(ring, at(foot + V(0, 5.6, 0), t * 3), v)
		else
			put(ring, at(foot + V(0, 0.2, 0), t * 2), v)
			for _, d in ipairs(drops) do
				local u = (t * 1.1 + d[3]) % 1.0
				put(d[1], along(foot + V(cos(d[2]) * 1.2, 4.2 - 3.8 * u * u, sin(d[2]) * 1.2), -UP), v * ramp(u, 0, 0.2) * (1 - ramp(u, 0.8, 1.0)))
			end
		end
	end, function()
		if statuses[m] then
			statuses[m][kind] = nil
			if not next(statuses[m]) then
				statuses[m] = nil
			end
		end
		fx:destroy()
	end)
end
-- frozen copy of the body, fading
local function ghost(char: Model, life: number, startTr: number, color: Color3?)
	local list = {}
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 and not d:FindFirstAncestorOfClass("Folder") then
			local c = d:Clone()
			c:ClearAllChildren()
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Massless = true, false, false, false, false, true
			c.Material = Enum.Material.Neon
			c.Color = color or SHADE
			c.Transparency = startTr
			c.Parent = folder
			table.insert(list, c)
		end
	end
	loop(life, function(t)
		for _, c in ipairs(list) do
			c.Transparency = startTr + (1 - startTr) * (t / life) ^ 1.5
		end
	end, function()
		for _, c in ipairs(list) do
			c:Destroy()
		end
	end)
end
local function smoke(pos: Vector3, count: number, size: number, life: number, speed: number, up: number)
	local a = Instance.new("Part")
	a.Anchored, a.CanCollide, a.CanQuery, a.CanTouch, a.Transparency = true, false, false, false, 1
	a.Size = V(0.2, 0.2, 0.2)
	a.CFrame = CFrame.new(pos)
	a.Parent = folder
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(BLACK, SHADE)
	e.LightEmission, e.LightInfluence = 0, 0.15
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.45), NumberSequenceKeypoint.new(0.5, size), NumberSequenceKeypoint.new(1, size * 1.7) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.5, 0.45), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(life * 0.6, life)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-60, 60)
	e.Drag = 2.5
	e.Acceleration = V(0, up, 0)
	e.Rate = 0
	e.Parent = a
	e:Emit(count)
	task.delay(life + 0.3, function()
		a:Destroy()
	end)
end

-- the body turns see-through for a moment (Fade Step). The real transparency is saved once per character and only the latest fade restores it
local fadeState = setmetatable({}, { __mode = "k" })
local function fadeBody(char: Model, to: number, hold: number, back: number)
	local st = fadeState[char]
	if not st then
		st = { orig = {}, token = 0 }
		fadeState[char] = st
	end
	st.token += 1
	local my = st.token
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and st.orig[d] == nil and d.Transparency < 0.95 then
			st.orig[d] = d.Transparency
		end
	end
	local total = 0.08 + hold + back
	loop(total, function(t)
		if st.token ~= my then
			return true
		end
		local k = t < 0.08 and t / 0.08 or t < 0.08 + hold and 1 or 1 - (t - 0.08 - hold) / back
		for p, orig in pairs(st.orig) do
			if p.Parent then
				p.Transparency = orig + (to - orig) * clamp(k, 0, 1)
			end
		end
	end, function()
		if st.token == my then
			for p, orig in pairs(st.orig) do
				if p.Parent then
					p.Transparency = orig
				end
				st.orig[p] = nil
			end
		end
	end)
end

-- ----- buff emblem: flat to the screen over the head
local EMBLEM = {
	edge = { { "SymEdgeDag", VENOM }, { "SymEdgeCut", PALE }, { "SymGlint", PALE } },
	tempo = { { "SymChev", VENOM }, { "SymLine", PALE } },
	dance = { { "SymDagL", VENOM }, { "SymDagR", ACID }, { "SymCres", PALE } },
}
local function newEmblem(fx, symbol: string)
	local list = { { "EmDisc", BLACK, 0, 0.1 }, { "EmRing", VENOM, 0 }, { "EmArcA", ACID, -2.2 }, { "EmArcB", ACID, -2.2 } }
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
-- ----- lit line along each real blade
local function newEdges(fx)
	local o = {}
	for i = 1, 2 do
		o[i] = { fx:needle(0.15, 0.06, ACID, 0.15), fx:needle(0.06, 0.09, PALE, 0.05) }
	end
	return function(char: Model, v: number)
		local g = grips(char)
		for i = 1, 2 do
			local grip = g[i]
			for _, n in ipairs(o[i]) do
				if grip and v > 0.02 then
					local a, b = grip.CFrame * V(0, 0.3, 0), grip.CFrame * V(0, 1.6, 0)
					put(n, along((a + b) / 2, b - a), v, (b - a).Magnitude * 1.1, v)
				else
					put(n, CFrame.identity, 0)
				end
			end
		end
	end
end
-- ----- the thin line each real dagger leaves while it cuts
local function newTrail(fx, n: number?)
	local count = n or 6
	local segs = { {}, {} }
	for s = 1, 2 do
		for i = 1, count do
			segs[s][i] = fx:needle(0.11, 0.06, ACID, 0.1)
		end
	end
	local hist = { {}, {} }
	return function(char: Model, on: boolean, hands: string?)
		local g = grips(char)
		for s = 1, 2 do
			local h = hist[s]
			local use = on and g[s] and (hands == nil or hands == (s == 1 and "R" or "L"))
			if use then
				table.insert(h, 1, g[s].CFrame * V(0, 1.4, 0))
				h[count + 2] = nil
			elseif h[1] then
				table.remove(h)
			end
			for i, seg in ipairs(segs[s]) do
				local p, q = h[i], h[i + 1]
				local v = 1 - (i - 1) / count
				if p and q and (p - q).Magnitude > 0.12 and (p - q).Magnitude < 9 then
					put(seg, along((p + q) / 2, q - p), v, (q - p).Magnitude * 1.5, v)
				else
					put(seg, CFrame.identity, 0)
				end
			end
		end
	end
end
local function newFeet(fx)
	local a, b = fx:torus(2.8, 0.09, VENOM, 6), fx:torus(2.2, 0.06, ACID, 4)
	return function(p: Vector3, t: number, v: number)
		put(a, at(p, t * 2), v)
		put(b, at(p, -t * 2.5), v)
	end
end

-- ===================================================================== one cast = one effect controller
local function targetPoint(c): CFrame -- ground frame at the target (follows it while it lives, keeps the last spot afterwards)
	local tr = alive(c.target) and rootOf(c.target)
	if tr then
		if not c.tpos or flat(tr.Position - c.tpos).Magnitude > 1.5 or math.abs(tr.Position.Y - c.tpos.Y) > 1.5 then
			c.tfloor = ground(tr.Position)
		end
		c.tpos = tr.Position
	elseif not c.tpos then
		c.tpos = c.start + c.dir * (c.reach or 15)
		c.tfloor = ground(c.tpos)
	end
	return frame(V(c.tpos.X, c.tfloor + 0.1, c.tpos.Z), c.dir)
end
local function feetOf(c): Vector3
	local r = rootOf(c.char)
	if r then
		if not c.cpos or flat(r.Position - c.cpos).Magnitude > 1.5 then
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
local function ghostsAt(c, t: number, times: { number }, life: number)
	for _, w in ipairs(times) do
		if t >= w and t < w + 0.2 and once(c, "g" .. w) then
			ghost(c.char, life / c.spd, 0.45)
		end
	end
end

local BUILD = {}

BUILD.ShadowStab = function(c, fx)
	local beats, fin = { 0.28, 0.40, 0.58 }, 0.86
	local runs = { newCut(fx, 12, 0.16), newCut(fx, 12, 0.16), newCut(fx, 12, 0.16) }
	local stabs = { newCut(fx, 5.5, 0.22), newCut(fx, 5.5, 0.22) }
	local cross = { newCut(fx, 7, 0.26), newCut(fx, 7, 0.26) }
	local late = { newCut(fx, 8, 0.3), newCut(fx, 8, 0.3) }
	local blades = {}
	for i = 1, 5 do
		blades[i] = newBlade(fx, 3.2)
	end
	local hits = { newSplash(fx, 0.55), newSplash(fx, 0.55), newSplash(fx, 0.8), newSplash(fx, 1.7, 14) }
	local trail = newTrail(fx)
	return 1.6, function(t: number)
		local T = targetPoint(c)
		local C = frame(c.start, c.dir)
		local R = T.Rotation
		local mid = T.Position + V(0, 2.9, 0)
		ghostsAt(c, t, { 0.14, 0.19, 0.23 }, 0.28)
		trail(c.char, t > 0.2 and t < fin + 0.1)
		local dist = flat(T.Position - C.Position).Magnitude
		local len = math.max(3, (V(T.X, C.Y, T.Z) - C.Position).Magnitude - 2)
		for i = 1, 3 do
			runs[i].len = len
			local side = C:VectorToWorldSpace(V((i - 2) * 1.1, 0, 0))
			local p = c.start:Lerp(V(T.X, c.start.Y, T.Z), 0.45) + side + V(0, 1.2 + 1.3 * (i % 2), 0)
			runs[i].play(t, 0.20 + 0.02 * (i - 1), i == 2 and fin or nil, p, unit(T.Position - c.start, c.dir), dist > 1 and 1 or 0)
		end
		stabs[1].play(t, beats[1], fin, mid + R:VectorToWorldSpace(V(0.35, 0.2, 0)), R:VectorToWorldSpace(V(0.25, 0.05, -1)))
		stabs[2].play(t, beats[2], fin, mid + R:VectorToWorldSpace(V(-0.35, -0.4, 0)), R:VectorToWorldSpace(V(-0.25, -0.05, -1)))
		for i = 1, 2 do
			cross[i].play(t, beats[3] + 0.01 * (i - 1), fin, mid + R:VectorToWorldSpace(V(0, 0.2, 1.2)), R:VectorToWorldSpace(arcDir(i == 1 and 8 or -22)))
			late[i].play(t, fin, nil, mid + R:VectorToWorldSpace(V(0, 0.2, 1.4 - 0.2 * (i - 1))), R:VectorToWorldSpace(arcDir(i == 1 and 55 or 125)), 1.1)
		end
		for i = 1, 5 do -- blades gather behind the target, then drive in on the finisher
			local a = rad(-10 + (i - 1) * 50)
			local off = R:VectorToWorldSpace(V(cos(a) * 4.2, sin(a) * 4.2 + 0.4, -1.6))
			local k = ramp(t, fin - 0.09, fin)
			blades[i](mid + off * (1 - 0.7 * k), -off, window(t, 0.40 + 0.07 * (i - 1), fin + 0.45, 0.08, 0.15), 0.4)
		end
		for i = 1, 4 do
			hits[i](t, i == 4 and fin or beats[i], mid, R.LookVector)
		end
		for i = 1, 3 do
			quake(c, t, beats[i], 0.25, 0.08)
		end
		quake(c, t, fin, 0.6, 0.12)
	end
end

BUILD.DancingBlades = function(c, fx)
	local beats, fin = { 0.52, 0.72, 0.92 }, 1.18
	local R_ = Config.Skills.DancingBlades.Radius
	local k_ = R_ / 11
	local area = fx:torus(R_, 0.1, MOSS, 6)
	local rings = {}
	for i, d in ipairs({ { 5.0, 2.2 }, { 8.0, 3.4 }, { 10.5, 2.8 } }) do
		local cuts = {}
		for j = 1, 6 do
			cuts[j] = newCut(fx, d[1] * 0.9 * k_, 0.17)
		end
		rings[i] = { d[1] * k_, d[2], beats[i], cuts }
	end
	local blades, spokes = {}, {}
	for i = 1, 8 do
		blades[i] = newBlade(fx, 4.2)
		spokes[i] = newCut(fx, 9 * k_, 0.2)
	end
	local g1, g2 = fx:torus(1, 0.03, ACID), fx:torus(1, 0.045, BLACK)
	local END = 2.3
	return 2.35, function(t: number)
		if t < beats[1] or not c.center then
			c.center = feetOf(c)
		end
		local centre = c.center
		put(area, at(centre + V(0, 0.1, 0), t), window(t, 0.15, END, 0.2, 0.3))
		for _, ring in ipairs(rings) do
			local r, y, b = ring[1], ring[2], ring[3]
			for j, cut in ipairs(ring[4]) do
				local a = j / 6 * TAU + r
				local p = centre + V(cos(a) * r, y + 0.5 * sin(a * 2), sin(a) * r)
				cut.play(t, b - 0.08 + 0.025 * (j - 1), fin + 0.02, p, V(-sin(a), 0.14, cos(a)))
			end
		end
		for i = 1, 8 do
			local grow = ramp(t, 0.4, fin - 0.1)
			local stop = ramp(t, fin - 0.1, fin)
			local a = i / 8 * TAU + t * 9 * (1 - stop) + stop * (fin * 9)
			local r = (2.2 + 8.8 * grow) * k_
			local out, tan = circ(a, 1), V(-sin(a), 0, cos(a))
			local down = ramp(t, fin - 0.08, fin + 0.02)
			local p = centre + out * r + V(0, 3 * (1 - down) + 1.1 * down, 0)
			blades[i](p, tan:Lerp(V(out.X * 0.25, -1, out.Z * 0.25), down), window(t, 0.32, END, 0.1, 0.25), 1.57 * (1 - down))
			spokes[i].play(t, fin + 0.03, fin + 0.3, centre + out * 6 * k_ + V(0, 0.2, 0), out)
		end
		local r = 1 + (R_ - 0.5) * ramp(t, fin, fin + 0.22)
		local v = window(t, fin, fin + 0.5, 0.02, 0.2)
		put(g1, at(centre + V(0, 0.2, 0)), r * v)
		put(g2, at(centre + V(0, 0.25, 0)), r * v * 0.92)
		for i = 1, 3 do
			quake(c, t, beats[i], 0.2, 0.08)
		end
		quake(c, t, fin, 0.7, 0.14)
	end
end

BUILD.NerveStrike = function(c, fx)
	local beats, fin = { 0.30, 0.45, 0.60 }, 1.00
	local stunEnd = beats[1] + Config.Skills.NerveStrike.StunDuration * c.spd
	local pins, jabs, marks, net = {}, {}, {}, {}
	local dirs = { unit(V(-0.85, 0.45, -0.2)), unit(V(0.85, -0.15, -0.2)), unit(V(-0.2, 0.95, 0.25)) }
	for i = 1, 3 do
		pins[i] = newBlade(fx, 3.4)
		jabs[i] = newCut(fx, 4.2, 0.2)
		marks[i] = newSplash(fx, 0.5)
		net[i] = newCut(fx, 1, 0.34)
	end
	local neck1, neck2 = newCut(fx, 7, 0.34), newCut(fx, 5, 0.24)
	local big = newSplash(fx, 1.6, 14)
	local bind1, bind2 = fx:torus(2.0, 0.08, ACID, 5), fx:torus(1.6, 0.12, BLACK, 4)
	local trail = newTrail(fx)
	local hung = false
	return stunEnd, function(t: number)
		local T = targetPoint(c)
		local R = T.Rotation
		local mid = T.Position + V(0, 2.9, 0)
		trail(c.char, t > 0.22 and t < fin + 0.08)
		if t > beats[1] + 0.2 and not alive(c.target) then
			c.cut = c.cut or t + 0.25
		end
		local finish = math.min(stunEnd, c.cut or stunEnd)
		local ends = {}
		for i = 1, 3 do
			local b = beats[i]
			local d = R:VectorToWorldSpace(dirs[i])
			local fly = ramp(t, b - 0.1, b)
			pins[i](mid + d * (2.5 + 7 * (1 - fly)), -d, window(t, b - 0.1, finish, 0.03, 0.25), 0.3)
			ends[i] = mid + d * 4
			jabs[i].play(t, b, nil, mid + R:VectorToWorldSpace(V(0.5 - 0.5 * (i - 1), 0.9 - 0.8 * (i - 1), 0.9)), R:VectorToWorldSpace(V(0.15 * (2 - i), 0.05, -1)))
			marks[i](t, b, mid + d * 0.8, d)
		end
		-- the pins are joined into a triangle = the stun; the lines stay as long as the stun does
		if t >= fin - 0.1 then
			hung = true
		end
		for i = 1, 3 do
			local p, q = ends[i], ends[i % 3 + 1]
			net[i].len = (q - p).Magnitude
			local born = fin + 0.04 * (i - 1)
			-- held: freeze the cut's own clock while it hangs, release it for the last 0.14 s
			local clock = t < born + 0.1 and t or math.min(born + 0.12, t)
			if t > finish - 0.14 then
				clock = born + 0.12 + (t - (finish - 0.14))
			end
			net[i].play(clock, born, born + 0.14, (p + q) / 2, q - p, hung and 1 or 0)
		end
		neck1.play(t, fin, nil, mid + R:VectorToWorldSpace(V(0, 1.2, 1.0)), R:VectorToWorldSpace(arcDir(-28)))
		neck2.play(t, fin + 0.03, nil, mid + R:VectorToWorldSpace(V(0, 1.2, 0.9)), R:VectorToWorldSpace(arcDir(40)))
		big(t, fin, mid + R:VectorToWorldSpace(V(0, 1.2, 0.6)), R.LookVector)
		local v = window(t, fin + 0.1, finish, 0.15, 0.25)
		put(bind1, at(T.Position + V(0, 1.4, 0), t * 3), v)
		put(bind2, at(T.Position + V(0, 5.2, 0), -t * 3), v)
		quake(c, t, fin, 0.6, 0.12)
		return c.cut ~= nil and t > c.cut
	end
end

BUILD.VenomCyclone = function(c, fx)
	local beats, fin = { 0.58, 0.81, 1.04 }, 1.38
	local R_ = Config.Skills.VenomCyclone.Radius
	local k_ = R_ / 11
	local area = fx:torus(R_, 0.1, MOSS, 6)
	local fans = {}
	for k, d in ipairs({ { 4.0, 5 }, { 7.5, 7 }, { 11.0, 9 } }) do
		local group = {}
		for i = 1, d[2] do
			group[i] = { newBlade(fx, 2.8), (i - 1) / d[2] * TAU + (k - 1) * 0.45, fx:torus(1, 0.08, ACID), newSplash(fx, 0.45, 3) }
		end
		fans[k] = { d[1] * k_, beats[k], group }
	end
	local web, spokes = {}, {}
	for i = 1, 9 do
		web[i] = newCut(fx, 1, 0.18)
		spokes[i] = newCut(fx, 1, 0.14)
	end
	local spikes = {}
	for i = 1, 22 do
		spikes[i] = { fx:crystal(2.0 + random() * 2.2, 0.45, i % 3 == 0 and BLACK or i % 3 == 1 and MOSS or VENOM), random() * TAU, math.sqrt(random()) * R_ * 0.95 }
	end
	local END = 2.8
	return 2.85, function(t: number)
		if t < beats[1] or not c.center then
			c.center = feetOf(c)
		end
		local centre = c.center
		local C = frame(centre, c.dir)
		put(area, at(centre + V(0, 0.1, 0), -t), window(t, 0.2, END, 0.25, 0.3))
		for _, fan in ipairs(fans) do
			local r, b = fan[1], fan[2]
			for _, it in ipairs(fan[3]) do
				local out = C:VectorToWorldSpace(circ(it[2], 1))
				local goal = centre + out * r + V(0, 1, 0)
				local k = clamp((t - b) / 0.17, 0, 1)
				local p = (centre + V(0, 4, 0)):Lerp(goal, k) + V(0, 1.6 * sin(pi * k), 0)
				local d = out + V(0, -0.2 - 2.4 * ramp(t, b + 0.08, b + 0.17), 0)
				it[1](p, d, t >= b and 1 - ramp(t, END - 0.25, END) or 0, t < b + 0.17 and t * 18 or 0)
				put(it[3], at(centre + out * r + V(0, 0.2, 0)), (0.4 + 1.4 * ramp(t, b + 0.17, b + 0.4)) * window(t, b + 0.17, b + 0.5, 0.02, 0.2))
				it[4](t, b + 0.17, centre + out * r + V(0, 0.5, 0), UP)
			end
		end
		local outer = fans[3][3]
		for i = 1, 9 do
			local p = centre + C:VectorToWorldSpace(circ(outer[i][2], R_, 0.45))
			local q = centre + C:VectorToWorldSpace(circ(outer[(i + 3) % 9 + 1][2], R_, 0.45))
			web[i].len = (q - p).Magnitude
			web[i].play(t, fin - 0.14 + 0.012 * (i - 1), fin + 0.42, (p + q) / 2, q - p)
			spokes[i].len = (p - centre).Magnitude
			spokes[i].play(t, fin - 0.12 + 0.012 * (i - 1), fin + 0.42, (p + centre + V(0, 0.5, 0)) / 2, p - centre)
		end
		for _, s in ipairs(spikes) do
			local born = fin + 0.10 * s[3] / R_
			local up = ramp(t, born, born + 0.1)
			local v = (t >= born and t < fin + 0.95) and up * (1 - 0.7 * ramp(t, fin + 0.55, fin + 0.95)) or 0
			local out = circ(s[2], 1)
			put(s[1], along(centre + out * s[3] + V(0, -0.4, 0), V(out.X * 0.35, 1, out.Z * 0.35)), v)
		end
		for i = 1, 3 do
			quake(c, t, beats[i] + 0.17, 0.2, 0.08)
		end
		quake(c, t, fin, 0.65, 0.14)
	end
end

BUILD.Hemorrhage = function(c, fx)
	local beats, fin = { 0.60, 0.80, 1.00 }, 1.32
	local arcs = { newCut(fx, 5.5, 0.2), newCut(fx, 5.5, 0.2), newCut(fx, 5.5, 0.2) }
	local marks = {}
	for i, d in ipairs({ { { 58, 122 }, -0.2 }, { { 45, 135 }, 0.7 }, { { -8, 18 }, 0.1 } }) do
		for j, deg in ipairs(d[1]) do
			table.insert(marks, { newCut(fx, 6.2 + 0.6 * (i - 1), 0.27), beats[i] + 0.02 * (j - 1), deg, V(0, d[2], 1.1 - 0.12 * (2 * (i - 1) + j - 1)) })
		end
	end
	local stuck = {}
	for i, a in ipairs({ 0.5, 2.5, -0.35, 3.6 }) do
		stuck[i] = { newBlade(fx, 2.8), unit(V(cos(a), sin(a), 0.55)) }
	end
	local hits = { newSplash(fx, 0.7), newSplash(fx, 0.7), newSplash(fx, 0.7), newSplash(fx, 1.9, 16) }
	local land = fx:torus(1, 0.05, ACID)
	local trail = newTrail(fx)
	local END = 2.7
	return 2.75, function(t: number)
		local T = targetPoint(c)
		local R = T.Rotation
		local mid = T.Position + V(0, 2.9, 0)
		ghostsAt(c, t, { 0.28, 0.38, 0.48 }, 0.24)
		trail(c.char, t > 0.4 and t < fin + 0.1)
		local function path(u: number): Vector3
			return c.start:Lerp(V(T.X, c.start.Y, T.Z), u * 0.85) + V(0, 3 + 3.4 * sin(pi * u), 0)
		end
		for i = 1, 3 do -- the leap path
			local p, q = path((i - 0.8) / 3), path(i / 3)
			arcs[i].len = (q - p).Magnitude
			arcs[i].play(t, 0.24 + 0.1 * (i - 1), nil, (p + q) / 2, q - p, 0.8)
		end
		for _, m in ipairs(marks) do
			m[1].play(t, m[2], fin, mid + R:VectorToWorldSpace(m[4]), R:VectorToWorldSpace(arcDir(m[3])))
		end
		for _, s in ipairs(stuck) do
			local d = R:VectorToWorldSpace(s[2])
			local k = ramp(t, fin - 0.12, fin)
			s[1](mid + d * (2.3 + 6 * (1 - k)), -d, window(t, fin - 0.12, END, 0.03, 0.25), 0.6)
		end
		for i = 1, 4 do
			hits[i](t, i == 4 and fin or beats[i], mid + R:VectorToWorldSpace(V(0, 0, 0.8)), R.LookVector)
		end
		put(land, at(T.Position + R:VectorToWorldSpace(V(0, 0.2, 1.8))), (1 + 3.5 * ramp(t, beats[1], beats[1] + 0.2)) * window(t, beats[1], beats[1] + 0.4, 0.02, 0.2))
		for i = 1, 3 do
			quake(c, t, beats[i], 0.3, 0.09)
		end
		quake(c, t, fin, 0.7, 0.14)
	end
end

BUILD.UmbralFlash = function(c, fx)
	local beats, fin = { 0.80, 0.94, 1.06 }, 1.34
	local R_ = Config.Skills.UmbralFlash.Radius
	local k_ = R_ / 11
	local area = fx:torus(R_, 0.1, MOSS, 6)
	local air, waves, lines = {}, {}, {}
	for i = 1, 6 do
		air[i] = newCut(fx, 7, 0.26)
	end
	for k, d in ipairs({ { 10.5, 10, beats[2] }, { 7.0, 8, beats[3] } }) do
		local group = {}
		for i = 1, d[2] do
			group[i] = { newBlade(fx, 3.2), (i - 1) / d[2] * TAU + (k - 1) * 0.3 }
		end
		waves[k] = { d[1] * k_, d[3], group }
	end
	for i = 1, 5 do
		lines[i] = newCut(fx, 21 * k_, 0.3)
	end
	local r1, r2 = fx:torus(1, 0.025, ACID), fx:torus(1, 0.05, BLACK)
	local END = 2.9
	return 2.95, function(t: number)
		if t < beats[1] or not c.center then
			c.center = feetOf(c)
		end
		local centre = c.center
		put(area, at(centre + V(0, 0.1, 0), t * 0.7), window(t, 0.2, END, 0.25, 0.3))
		for i, cut in ipairs(air) do -- the fling at the apex
			local a = i / 6 * TAU
			local out = circ(a, 1)
			cut.play(t, beats[1] + 0.008 * (i - 1), fin, centre + out * 4.2 + V(0, 6.4, 0), V(-sin(a), 0.35 * (i % 2 == 0 and 1 or -1), cos(a)))
		end
		for _, w in ipairs(waves) do
			local r, b = w[1], w[2]
			for _, it in ipairs(w[3]) do
				local out = circ(it[2], 1)
				local hang = centre + out * r * 0.6 + V(0, 9.5, 0)
				local p = (centre + V(0, 7, 0)):Lerp(hang, ramp(t, beats[1] - 0.04, beats[1] + 0.1))
				p = p:Lerp(centre + out * r + V(0, 0.9, 0), ramp(t, b - 0.1, b + 0.02))
				local d = out:Lerp(V(out.X * 0.2, -1, out.Z * 0.2), ramp(t, b - 0.18, b - 0.06))
				it[1](p, d, window(t, beats[1] - 0.05, END, 0.05, 0.25))
			end
		end
		for i, cut in ipairs(lines) do -- cuts across the whole circle, laid down by the landing, ripped by the rise
			local a = (i - 1) / 5 * pi
			cut.play(t, beats[3] + 0.025 * (i - 1), fin, centre + V(0, 0.35 + 0.03 * i, 0), V(cos(a), 0, sin(a)))
		end
		local r = 1 + (R_ - 0.2) * ramp(t, fin, fin + 0.22)
		local v = window(t, fin, fin + 0.55, 0.02, 0.22)
		put(r1, at(centre + V(0, 0.25, 0)), r * v)
		put(r2, at(centre + V(0, 0.3, 0)), r * v * 0.9)
		quake(c, t, beats[1], 0.45, 0.12)
		quake(c, t, fin, 0.9, 0.18)
	end
end

BUILD.ShadowEdge = function(c, fx)
	local fin, END = 0.48, 2.25
	local emblem, feet, edges = newEmblem(fx, "edge"), newFeet(fx), newEdges(fx)
	local pair = { newBlade(fx, 2.8), newBlade(fx, 2.8) }
	local spark = { newCut(fx, 3.6, 0.2), newCut(fx, 3.6, 0.2) }
	return END + 0.05, function(t: number)
		local f = feetOf(c)
		local C = frame(f, c.dir)
		for i = 1, 2 do -- two ghost blades slide along each other over the head, once = whetting
			local sgn = i == 1 and 1 or -1
			local k = ramp(t, 0.12, fin)
			pair[i](C * V(sgn * (2.8 - 3.9 * k), 6.4 + 1.1 * k, -0.3), C:VectorToWorldSpace(V(-sgn * 0.8, 0.6, 0)), window(t, 0.1, fin + 0.18, 0.08, 0.1))
			spark[i].play(t, fin, nil, C * V(0, 7.2, -0.3), C:VectorToWorldSpace(arcDir(40 + 100 * (i - 1))))
		end
		edges(c.char, window(t, fin, END, 0.1, 0.3))
		feet(f, t, window(t, 0.2, END, 0.2, 0.3))
		emblem(f + V(0, 10.5, 0), t, fin, END)
	end
end

BUILD.PhantomTempo = function(c, fx)
	local fin, END = 0.50, 2.25
	local emblem, feet = newEmblem(fx, "tempo"), newFeet(fx)
	local wheel = {}
	for i = 1, 4 do
		wheel[i] = newBlade(fx, 2.6)
	end
	local bands = { fx:torus(2.6, 0.055, ACID, 5), fx:torus(2.2, 0.05, VENOM, 6) }
	local pulse = { fx:torus(1, 0.06, ACID), fx:torus(1, 0.06, ACID) }
	return END + 0.05, function(t: number)
		local f = feetOf(c)
		local v = window(t, fin - 0.2, END, 0.2, 0.3)
		local spin = t * 6 + 5 * ramp(t, fin, fin + 0.5)
		for i = 1, 4 do
			local a = i / 4 * TAU + spin
			wheel[i](f + V(cos(a) * 3, 2.4 + 0.5 * sin(a * 2), sin(a) * 3), V(-sin(a), 0, cos(a)), v, 1.57)
		end
		for i, o in ipairs(bands) do
			put(o, at(f + V(0, 1.5 + 1.9 * (i - 1), 0), -t * (9 + 4 * (i - 1))), v)
		end
		for i, o in ipairs(pulse) do
			local b = i == 1 and 0.40 or fin
			put(o, at(f + V(0, 0.16, 0)), (0.8 + 3.4 * ramp(t, b, b + 0.25)) * window(t, b, b + 0.35, 0.02, 0.2))
		end
		feet(f, t, v)
		emblem(f + V(0, 10.5, 0), t, fin, END)
	end
end

BUILD.ShadowDance = function(c, fx)
	local fin, END = 0.60, 2.65
	local emblem, feet = newEmblem(fx, "dance"), newFeet(fx)
	local ring, arcs = {}, {}
	for i = 1, 6 do
		ring[i] = newBlade(fx, 2.4)
		arcs[i] = newCut(fx, 4.6, 0.2)
	end
	local trail = newTrail(fx, 8)
	return END + 0.05, function(t: number)
		local f = feetOf(c)
		local v = window(t, fin - 0.3, END, 0.25, 0.3)
		ghostsAt(c, t, { 0.66, 0.98, 1.34, 1.70 }, 0.3)
		for i = 1, 6 do -- a crown of blades hanging tip-down round the dancer
			local a = i / 6 * TAU + t * 1.8
			local rise = ramp(t, fin - 0.3, fin)
			ring[i](f + V(cos(a) * 3.2, 1.2 + 3.6 * rise + 0.25 * sin(t * 5 + i), sin(a) * 3.2), -UP, v, -a)
			arcs[i].play(t, fin + 0.07 * (i - 1), nil, f + V(cos(a) * 3, 3.2, sin(a) * 3), V(-sin(a), 0.5, cos(a)))
		end
		trail(c.char, t > fin - 0.1 and t < END - 0.3)
		feet(f, t, v)
		emblem(f + V(0, 10.5, 0), t, fin, END)
	end
end

BUILD.FadeStep = function(c, fx)
	local prot = Config.Skills.FadeStep.IFrames
	local END = math.max(1.2, prot)
	local streaks = {}
	for i = 1, 4 do
		streaks[i] = newCut(fx, 8.6, 0.17)
	end
	local guard = { newBlade(fx, 2.2), newBlade(fx, 2.2), newBlade(fx, 2.2) }
	local left = fx:torus(2.0, 0.09, VENOM, 5)
	return END, function(t: number)
		local C = frame(c.start, c.dir)
		ghostsAt(c, t, { 0.13, 0.18, 0.22, 0.27 }, 0.55)
		if t >= 0.19 and once(c, "fade") then
			fadeBody(c.char, 0.8, math.max(0.3, prot - 0.4), 0.3)
			smoke(c.start + V(0, 2.5, 0), 12, 3.0, 1.1, 8, 1.5)
		end
		for i = 1, 4 do
			streaks[i].play(t, 0.17 + 0.015 * (i - 1), 0.55, C * V((i - 2.5) * 0.8, 0.9 + 1.4 * ((i - 1) % 3), -4.5), C.LookVector)
		end
		local f = feetOf(c)
		for i = 1, 3 do -- three blades circle you for as long as you are fading
			local a = i / 3 * TAU + t * 7
			guard[i](f + V(cos(a) * 2.7, 3 + sin(a), sin(a) * 2.7), V(-sin(a), 0.2, cos(a)), window(t, 0.15, END, 0.12, 0.25), 1.2)
		end
		put(left, at(c.start + V(0, 0.15, 0), t * 3), window(t, 0.1, 1.2, 0.05, 0.4))
	end
end

-- the smoke of the Blender preview (dagger_rework_all.fx_smoke): 64 separate see-through faceted puffs, black and deep
-- green, thrown out from the feet into a ring-shaped cloud that slowly turns, then shrinking away. Colours = the preview's, as sRGB.
local SMOKE_BLACK, SMOKE_GREEN = Color3.fromRGB(16, 26, 20), Color3.fromRGB(36, 86, 48)
local function newPuffs(fx, count: number)
	local list = {}
	for i = 1, count do
		local green = i % 3 == 2
		local shape = fx:one("SmokeBlob" .. (i % 3 + 1), green and SMOKE_GREEN or SMOKE_BLACK, green and 0.6 or 0.45)
		local part = shape.items[1].p
		part.Material = Enum.Material.SmoothPlastic -- (dark Neon is almost invisible when see-through)
		part:SetAttribute("NoTop", true) -- smoke surrounds a body; FxOnTopClient must not pull it in front
		list[i] = {
			shape = shape,
			a = random() * TAU,
			r = math.sqrt(random()) * 8,
			size = 0.6 + random() * 0.9,
			h = 0.6 + random() * 2.8,
			ph = random(),
		}
	end
	return list
end

BUILD.SmokeVeil = function(c, fx)
	local S, END = Config.Skills.SmokeVeil.HitDelay, 2.35
	local R_ = Config.Skills.SmokeVeil.Radius
	local rim1, rim2 = fx:torus(R_, 0.11, MOSS, 5), fx:torus(R_ * 0.85, 0.07, VENOM, 4)
	local glints = {}
	for i = 1, 5 do
		glints[i] = newCut(fx, 5, 0.2)
	end
	local bomb = newSplash(fx, 1.4, 14)
	local streaks = { newCut(fx, 8, 0.15), newCut(fx, 8, 0.15), newCut(fx, 8, 0.15) }
	local puffs = newPuffs(fx, 64)
	return END + 0.05, function(t: number)
		local C = frame(c.start, c.dir)
		bomb(t, S, C * V(0.5, 0.5, -1.2), UP)
		if t >= S and once(c, "cloud") then
			ghost(c.char, 1.9 / c.spd, 0.12)
			if c.own then
				shake(0.45, 0.12)
			end
		end
		local spread = R_ / 9
		for _, q in ipairs(puffs) do
			local born = S + 0.05 * q.ph
			local k = ramp(t, born, S + 0.35 + 0.1 * q.ph)
			local size = window(t, born, END, 0.12, 0.7) * (0.4 + 0.6 * k) * q.size
			local aa = q.a + t * 0.5
			local pos = c.start + V(cos(aa) * q.r * k * spread, q.h * k + 0.2 * sin(t * 2 + q.ph * 6), sin(aa) * q.r * k * spread)
			put(q.shape, CFrame.new(pos) * CFrame.Angles(0, t * q.ph, 0), size)
		end
		local v = ramp(t, S, S + 0.3) * (1 - ramp(t, END - 0.3, END))
		put(rim1, at(c.start + V(0, 0.15, 0), t * 1.5), v)
		put(rim2, at(c.start + V(0, 0.25, 0), -t * 1.5), v)
		for i, cut in ipairs(glints) do -- blades moving inside the smoke
			local a = i / 5 * TAU + 0.4
			cut.play(t, S + 0.25 + 0.22 * (i - 1), nil, c.start + V(cos(a) * 5, 3.6 + 0.6 * (i % 2), sin(a) * 5), C:VectorToWorldSpace(arcDir(math.deg(a * 2.3))), 0.8)
		end
		for i, cut in ipairs(streaks) do -- behind the dash
			local r = rootOf(c.char)
			if r and t >= 0.4 then
				c.dash = c.dash or flat(r.Position - c.start)
				cut.play(t, 0.52 + 0.02 * (i - 1), nil, c.start + c.dash * 6 + V(0, 1.6 + 1.1 * (i - 1), 0), c.dash)
			end
		end
	end
end

-- ===================================================================== running controllers
local running: { [Player]: { [string]: any } } = {}

local function stop(c)
	if not c.dead then
		c.dead = true
		c.conn:Disconnect()
		c.fx:destroy()
	end
end
local function startFx(caster: Player, id: string, spd: number, target: Model?)
	local build = BUILD[id]
	local char = caster.Character
	local root = rootOf(char)
	if not (build and char and root) then
		return
	end
	running[caster] = running[caster] or {}
	if running[caster][id] then
		stop(running[caster][id])
	end
	local fl = ground(root.Position)
	local c = {
		char = char, own = caster == player, spd = spd, target = target, done = {}, n = 0,
		start = V(root.Position.X, fl + 0.1, root.Position.Z), dir = flat(root.CFrame.LookVector), reach = 15,
	}
	local tr = target and rootOf(target)
	if tr then
		c.dir = flat(tr.Position - root.Position)
	end
	c.fx = newFx()
	local endT, step = build(c, c.fx)
	local t0 = os.clock()
	c.conn = RunService.RenderStepped:Connect(function()
		local t = (os.clock() - t0) * spd
		if t >= endT or not char.Parent or caster:GetAttribute("Weapon") ~= "Daggers" then
			stop(c)
			return
		end
		local ok, finished = pcall(step, t)
		if not ok then
			warn("[DaggerFX]", id, finished)
			stop(c)
		elseif finished then
			stop(c)
		end
	end)
	running[caster][id] = c
end

-- ===================================================================== basic attack: one cut each, the third is an X + 2 blades
local function basic(attacker: Player, target: Model?, step: number, mult: number)
	local char = attacker.Character
	local root = rootOf(char)
	local w = Config.Weapons.Daggers
	local key = w.Combo[step] or w.Combo[1]
	local anim = Config.Animations[key]
	if not (char and root and anim) then
		return
	end
	local strike = (anim.StrikeAt - (anim.StartAt or 0)) / anim.Speed
	local fx = newFx()
	local own = attacker == player
	local cuts, blades = {}, {}
	local hit = newSplash(fx, step == 3 and 1.0 or 0.45, step == 3 and 9 or 4)
	if step == 3 then
		cuts = { newCut(fx, 6.4, 0.27), newCut(fx, 6.4, 0.27) }
		blades = { newBlade(fx, 2.0), newBlade(fx, 2.0) }
	else
		cuts = { newCut(fx, 4.6, 0.2) }
	end
	local trail = newTrail(fx, 5)
	local rip = strike + 0.22
	local mid, rot
	local t0 = os.clock()
	loop(1.1 / mult, function()
		local t = (os.clock() - t0) * mult
		local r = rootOf(char)
		if not r then
			return true
		end
		if t <= strike or not mid then
			local tr = alive(target) and rootOf(target)
			local d = tr and flat(tr.Position - r.Position) or flat(r.CFrame.LookVector)
			local near = tr and tr.Position or r.Position + d * 3.4
			mid = near + V(0, 0.2, 0)
			rot = CFrame.lookAt(Vector3.zero, d)
		end
		trail(char, t > strike - 0.1 and t < strike + (step == 3 and 0.2 or 0.04), step == 1 and "R" or step == 2 and "L" or nil)
		if step == 3 then
			for i, cut in ipairs(cuts) do
				cut.play(t, strike + 0.02 * (i - 1), rip, mid + rot:VectorToWorldSpace(V(0, 0.2, 0.8 - 0.1 * (i - 1))), rot:VectorToWorldSpace(arcDir(i == 1 and 48 or 132)))
			end
			for i, blade in ipairs(blades) do
				local sgn = i == 1 and 1 or -1
				local from = mid + rot:VectorToWorldSpace(V(sgn * 3.2, 1.6, 4.4))
				local to = mid + rot:VectorToWorldSpace(V(-sgn * 2.4, -1.2, -1.4))
				blade(from:Lerp(to, ramp(t, strike - 0.02, rip)), to - from, window(t, strike - 0.05, rip + 0.06, 0.03, 0.08), t * 20)
			end
			hit(t, rip, mid, rot.LookVector)
			if own and t >= strike then
				shake(0.3, 0.09)
				own = false -- shake once
			end
		else
			cuts[1].play(t, strike, nil, mid + rot:VectorToWorldSpace(V(0, 0.1, 0.9)), rot:VectorToWorldSpace(arcDir(step == 1 and 142 or 38)))
			hit(t, strike, mid, rot.LookVector)
		end
	end, function()
		fx:destroy()
	end)
end

Remotes:WaitForChild("AttackFX").OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	if weaponName == "Daggers" and attacker then
		basic(attacker, target, step or 1, speedMult or 1)
	end
end)

-- ===================================================================== persistent buff visuals (server attributes, server time)
local active: { [Player]: { [string]: () -> () } } = {}

local function startLit(char: Model): () -> () -- lit venom edge on both blades while any dagger buff runs
	local fx = newFx()
	local edges = newEdges(fx)
	local conn = RunService.RenderStepped:Connect(function()
		edges(char, 0.9 + 0.1 * sin(os.clock() * 6))
	end)
	return function()
		conn:Disconnect()
		fx:destroy()
	end
end
local function startTempo(char: Model): () -> () -- shadow ribbons behind the torso and feet
	local made = {}
	local function ribbon(part: BasePart, a: Vector3, b: Vector3, c0: Color3, c1: Color3, lit: boolean, life: number)
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position, a1.Position = a, b
		a0.Parent, a1.Parent = part, part
		local tr = Instance.new("Trail")
		tr.Attachment0, tr.Attachment1 = a0, a1
		tr.Lifetime = life
		tr.LightEmission = lit and 0.8 or 0
		tr.MinLength = 0
		tr.FaceCamera = true
		tr.Color = ColorSequence.new(c0, c1)
		tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, lit and 0.35 or 0.1), NumberSequenceKeypoint.new(1, 1) })
		tr.WidthScale = NumberSequence.new(1, 0.2)
		tr.Parent = part
		table.insert(made, tr)
		table.insert(made, a0)
		table.insert(made, a1)
	end
	local root = rootOf(char)
	if root then
		ribbon(root, V(0, 1.4, 0.4), V(0, -1.4, 0.4), BLACK, SHADE, false, 0.45)
		ribbon(root, V(0.3, 0.9, 0.5), V(0.3, -0.9, 0.5), VENOM, SHADE, true, 0.25)
	end
	for _, n in ipairs({ "LeftFoot", "RightFoot" }) do
		local f = char:FindFirstChild(n) :: BasePart?
		if f then
			ribbon(f, V(0, 0, -0.5), V(0, 0, 0.5), BLACK, SHADE, false, 0.3)
		end
	end
	return function()
		for _, x in ipairs(made) do
			if x:IsA("Trail") then
				x.Enabled = false
			end
		end
		task.delay(0.6, function()
			for _, x in ipairs(made) do
				x:Destroy()
			end
		end)
	end
end
local function startDance(char: Model): () -> () -- the shadow clone: copies the body's pose ~0.15 s late, 2.6 studs to the right
	local parts, clones = {}, {}
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 and not d:FindFirstAncestorOfClass("Folder") then
			local c = d:Clone()
			c:ClearAllChildren()
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Massless = true, false, false, false, false, true
			c.Material = Enum.Material.Neon
			c.Color = Color3.fromRGB(24, 74, 34) -- lighter than SHADE: near-black read as a solid body double
			c.Transparency = 1
			c.Parent = folder
			table.insert(parts, d)
			table.insert(clones, c)
		end
	end
	local hist = {}
	local alpha = 0
	local ending = false
	local conn
	local function clear()
		conn:Disconnect()
		for _, c in ipairs(clones) do
			c:Destroy()
		end
	end
	conn = RunService.RenderStepped:Connect(function(dt)
		local root = rootOf(char)
		if not root or not char.Parent then
			clear()
			return
		end
		alpha = clamp(alpha + (ending and -dt / 0.5 or dt / 0.4), 0, 1)
		local snap = { t = os.clock(), cf = {} }
		for i, p in ipairs(parts) do
			snap.cf[i] = p.CFrame
		end
		table.insert(hist, snap)
		while #hist > 2 and os.clock() - hist[2].t > 0.15 do
			table.remove(hist, 1)
		end
		local use = hist[1]
		local off = root.CFrame.RightVector * 2.6
		for i, c in ipairs(clones) do
			c.CFrame = use.cf[i] + off
			c.Transparency = 1 - 0.4 * alpha
		end
		if ending and alpha <= 0 then
			clear()
		end
	end)
	return function()
		ending = true
	end
end

task.spawn(function()
	while true do
		local now = workspace:GetServerTimeNow()
		for _, plr in ipairs(Players:GetPlayers()) do
			local st = active[plr] or {}
			active[plr] = st
			local char = plr.Character
			local ok = char ~= nil and char.Parent ~= nil and plr:GetAttribute("Weapon") == "Daggers"
			local function has(attr: string): boolean
				return ok and (plr:GetAttribute(attr) or 0) > now
			end
			local want = {
				lit = has("DgEdgeUntil") or has("DgTempoUntil") or has("DgDanceUntil"),
				tempo = has("DgTempoUntil"),
				dance = has("DgDanceUntil"),
			}
			for key, start in pairs({ lit = startLit, tempo = startTempo, dance = startDance }) do
				if want[key] and not st[key] then
					st[key] = start(char)
				elseif not want[key] and st[key] then
					st[key]()
					st[key] = nil
				end
			end
		end
		task.wait(0.25)
	end
end)
Players.PlayerRemoving:Connect(function(p)
	active[p] = nil
	running[p] = nil
end)
player.CharacterAdded:Connect(function()
	local st = active[player]
	if st then
		for key, off in pairs(st) do
			off()
			st[key] = nil
		end
	end
end)

-- ===================================================================== events
local AREA = { DancingBlades = true, VenomCyclone = true, UmbralFlash = true }

Remotes:WaitForChild("SkillFX").OnClientEvent:Connect(function(caster: Player, skillId: string, origin: Vector3?, dir: Vector3?, extra: any)
	if typeof(skillId) ~= "string" or not caster then
		return
	end
	local base = skillId:match("^(.+)Cast$")
	local s = Config.Skills[base or skillId]
	if not s or s.Weapon ~= "Daggers" then
		return
	end
	local info = type(extra) == "table" and extra or {}
	if base then
		local char = caster.Character
		if char then
			local spd = info.Speed or 1
			WeaponMoves.Play(char, s.Move, spd)
			startFx(caster, base, spd, info.Target)
		end
		return
	end
	local c = running[caster] and running[caster][skillId]
	if c then
		c.n += 1
		if not c.target and info.target then
			c.target = info.target
		end
	end
	if AREA[skillId] and type(info.hits) == "table" then
		local finisher = not c or c.n >= #(s.HitTimes or { 0 })
		for _, m in ipairs(info.hits) do
			local r = rootOf(m)
			if r then
				pop(r.Position + V(0, 0.5, 0), finisher and 1.0 or 0.5, UP, finisher and 8 or 4)
				if skillId == "VenomCyclone" and finisher then
					status(m, "drip", s.DotTime, "Poisoned")
				elseif skillId == "UmbralFlash" and c and c.n == 1 then
					status(m, "stun", s.StunDuration)
				end
			end
		end
	elseif skillId == "Hemorrhage" and info.target and info.hit == info.hits then
		status(info.target, "drip", s.DotTime, "Bleeding")
	end
end)
