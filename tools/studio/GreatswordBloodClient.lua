-- GREATSWORD "BLOOD RAGE" effects (user 2026-12-08 loved the Blender preview "ฉันชอบมากเอาเข้าเกมเลย"). Port of
-- Assets/Blender/scripts/gs_all_fx.py: crimson-black rage ENERGY (spikes, cuts that follow the real blade, cracks), no liquid / gore.
-- Replaces GreatswordReworkClient (fire theme, disabled, backup in ServerStorage). Also plays the skill moves and the parry counter dash.
-- SECOND REWORK (user 2026-12-08): the "living blade" demon jaw, port of gs_jaw_all.py. Times below = the preview's move times
-- (Shared.GsJawMoves). The jaw appears only inside skills. Old version: ServerStorage.Backup_BeforeGsJaw_2026-12-08.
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
local BLACK = Color3.fromRGB(26, 2, 8)
local DARK = Color3.fromRGB(52, 2, 10)
local BLOOD = Color3.fromRGB(122, 0, 12)
local CRIM = Color3.fromRGB(205, 10, 26)
local HOT = Color3.fromRGB(255, 130, 120)
local UP = V(0, 1, 0)
local FLOORM = CFrame.Angles(-pi / 2, 0, 0) -- an XY shape laid on the ground, +y = forward

local folder = Instance.new("Folder")
folder.Name = "GsBloodLive"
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
	p.Material = (color == BLACK or color == DARK) and Enum.Material.SmoothPlastic or Enum.Material.Neon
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
		light = not plain and LineLight.new(p, name, (color == BLACK or color == DARK) and CRIM or color, "Gs") or nil,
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
		p:Destroy()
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
			warn("[GsBlood] " .. tostring(stop))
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
local function ring(rec, cf: CFrame, r: number)
	put(rec, cf, r, math.min(r, 1.5), r)
end
local function dia(rec, cf: CFrame, rx: number, ry: number, rz: number, s: number)
	put(rec, cf, rx * 2 * s, ry * 2 * s, rz * 2 * s)
end

-- ===================================================================== building blocks
-- a spike from `base` toward `dir` (a long diamond)
local function spike(rec, base: Vector3, dir: Vector3, len: number, w: number)
	if len < 0.05 or w < 0.02 then
		hide(rec)
		return
	end
	local d = dir.Unit
	put(rec, along(base + d * (len * 0.5), d), w, len, w)
end
local function newSpike(fx, color: Color3, tr: number?)
	return fx:mesh("Dia", color, tr or 0.05, true)
end
-- a ground thorn: black shell, blood body, crimson core
local function newThorn(fx)
	return { newSpike(fx, BLACK, 0.05), newSpike(fx, BLOOD, 0.05), newSpike(fx, CRIM, 0) }
end
local function thorn(parts, base: Vector3, dir: Vector3, h: number, s: number)
	local out = V(dir.X, 0, dir.Z)
	local side = out.Magnitude > 0.01 and out.Unit or V(0, 0, 0)
	spike(parts[1], base - V(0, h * 0.2, 0), dir, h * 1.2 * s, 1.1 * s)
	spike(parts[2], base - side * 0.3, dir, h * 0.82 * s, 0.6 * s)
	spike(parts[3], base - side * 0.55, dir, h * 0.62 * s, 0.26 * s)
end

-- dark thorns bursting out of the ground in a ring
local function newCrown(fx, count: number, radius: number, height: number)
	local list = {}
	for i = 1, count do
		list[i] = { newThorn(fx), (i - 1) / count * TAU + random() * 0.2, radius * (0.93 + 0.14 * random()), height * (0.7 + 0.45 * random()) }
	end
	return function(t: number, t0: number, hold: number, centre: Vector3)
		local q = ramp(t, t0, t0 + 0.1)
		local s = q > 0.02 and 1 - ramp(t, t0 + hold - 0.25, t0 + hold) or 0
		for _, it in ipairs(list) do
			local side = V(sin(it[2]), 0, cos(it[2]))
			thorn(it[1], centre + side * it[3], V(side.X * 0.45, 1, side.Z * 0.45), it[4] * q, s)
		end
	end
end

-- crimson cracks and a ring running outward
local function newGround(fx, length: number, wave: boolean?)
	local dark, glow = fx:mesh("Cracks", BLACK, 0.05, true), fx:mesh("Cracks", CRIM, 0.2)
	local rings = wave ~= false and { fx:mesh("RingThin", DARK, 0.1, true), fx:mesh("RingThin", CRIM, 0.2) } or {}
	return function(t: number, t0: number, hold: number, centre: Vector3, rot: CFrame)
		local v = window(t, t0, t0 + hold, 0.05, 0.3)
		local k = length / 5
		local a = v * ramp(t, t0, t0 + 0.1) * k * 1.12
		local b = v * ramp(t, t0, t0 + 0.13) * k
		put(dark, at(centre + V(0, 0.03, 0)) * rot * yaw(0.2) * FLOORM, a, a, v)
		put(glow, at(centre + V(0, 0.09, 0)) * rot * FLOORM, b, b, v)
		for i, o in ipairs(rings) do
			local j = i - 1
			ring(o, at(centre + V(0, 0.3 + 0.1 * j, 0)), (1.2 + (length - 1.5 * j) * ramp(t, t0 + 0.04 * j, t0 + 0.3)) * window(t, t0, t0 + 0.55, 0.02, 0.3))
		end
	end
end

-- star flash + ring across the blow
local function newHit(fx, size: number)
	local a, b, r = fx:mesh("Burst", HOT, 0.1, true), fx:mesh("Burst16", CRIM, 0.2, true), fx:mesh("RingGap", CRIM, 0.15)
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		local on = t >= t0 and t < t0 + 0.35
		local k = ramp(t, t0, t0 + 0.12)
		local s = on and (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) or 0
		put(a, along(p, d, t), 2.0 * size * s)
		put(b, along(p - d * 0.3, d, -t), 2.7 * size * s)
		ring(r, along(p, d), on and (0.5 + 2.3 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * size or 0)
	end
end
local function newSparks(fx, n: number, size: number?)
	local list = {}
	for i = 1, n do
		list[i] = { fx:mesh("Dia", ({ CRIM, BLOOD, HOT })[i % 3 + 1], 0, true), random() * TAU, random() * 6 + 2, random() * 6 + 2 }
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
-- needles torn out of what was hit + flash + shards
local function newSplash(fx, size: number)
	local list = {}
	for i = 1, 10 do
		local a = i / 10 * TAU
		list[i] = { newSpike(fx, ({ CRIM, BLACK, BLOOD })[i % 3 + 1]), V(cos(a), sin(a), random() - 0.5).Unit, (1.6 + 1.5 * random()) * size }
	end
	local hit, sp = newHit(fx, 0.9 * size), newSparks(fx, math.max(5, math.floor(9 * size)), 0.8)
	return function(t: number, t0: number, p: Vector3, dir: Vector3, rot: CFrame)
		local k = ramp(t, t0, t0 + 0.1)
		local s = window(t, t0, t0 + 0.28, 0.02, 0.18)
		for _, it in ipairs(list) do
			local d = rot:VectorToWorldSpace(it[2])
			spike(it[1], p + d * (0.2 + 1.4 * k * size), d, it[3] * (0.35 + 0.65 * k) * s, 0.28 * size * s)
		end
		hit(t, t0, p, dir)
		sp(t, t0, p, size)
	end
end

-- pressure rings facing the blow
local function newCircles(fx, n: number, size: number)
	local rs = {}
	for i = 1, n do
		rs[i] = fx:mesh("RingThin", ({ CRIM, DARK, BLOOD })[(i - 1) % 3 + 1], 0.1)
	end
	return function(t: number, t0: number, p: Vector3, d: Vector3)
		for i, o in ipairs(rs) do
			local s0 = t0 + 0.05 * (i - 1)
			local r = (0.4 + size * ramp(t, s0, s0 + 0.25)) * window(t, s0, s0 + 0.32, 0.02, 0.18)
			put(o, along(p + d * (0.7 * (i - 1)), d), r, math.min(r, 1.4), r)
		end
	end
end

-- the blade wrapped in rage
local function newCoat(fx, size: number)
	local a, b = newSpike(fx, BLACK, 0.45), newSpike(fx, CRIM, 0.25)
	local drips = {}
	for i = 1, 6 do
		drips[i] = { newSpike(fx, i % 2 == 0 and CRIM or BLOOD, 0.1), 1.2 + random() * 3.8, random() }
	end
	return function(t: number, char: Model, on: number)
		local grip = gripOf(char)
		if not grip or on < 0.02 then
			hide(a)
			hide(b)
			for _, d in ipairs(drips) do
				hide(d[1])
			end
			return
		end
		local axis = grip.CFrame.UpVector
		local base = (grip.CFrame * CFrame.new(0, 1.0, 0)).Position
		spike(a, base - axis * 0.2, axis, 5.2 * on, 0.85 * size * on)
		spike(b, base, axis, (4.5 + 0.35 * sin(t * 17)) * on, 0.45 * size * on)
		for _, d in ipairs(drips) do
			local u = (t * 2.4 + d[3]) % 1
			spike(d[1], base + axis * d[2] + V(0, 1.1 * u, 0), UP, 0.8 * sin(pi * u) * on, 0.16 * size)
		end
	end
end

-- streaks welling up round the body, burning eyes
local function newAura(fx, n: number, eyes: boolean?)
	local list = {}
	for i = 1, n do
		list[i] = { newSpike(fx, ({ CRIM, BLACK, BLOOD, BLACK })[i % 4 + 1], 0.1), random() * TAU, 0.9 + random(), 0.45 + 0.35 * random(), random(), 0.9 + 1.2 * random() }
	end
	local eye = eyes and { newSpike(fx, HOT, 0), newSpike(fx, HOT, 0) } or {}
	return function(t: number, char: Model, on: number, power: number)
		local p = feet(char)
		for _, it in ipairs(list) do
			local u = (t / it[4] + it[5]) % 1
			local a = it[2] + t * 1.3
			local pos = p + V(cos(a) * it[3] * (1 - 0.25 * u), 3.6 * u * power, sin(a) * it[3] * (1 - 0.25 * u))
			local s = on * sin(pi * u)
			spike(it[1], pos, V(-sin(a) * 0.18, 1, cos(a) * 0.18), it[6] * power * s, 0.24 * s)
		end
		local head = char:FindFirstChild("Head") :: BasePart?
		for i, o in ipairs(eye) do
			if head and on > 0.05 then
				local side = i == 1 and -1 or 1
				local pos = (head.CFrame * CFrame.new(side * 0.22, 0.08, -0.62)).Position
				local d = -head.CFrame.LookVector + UP * 0.5 + head.CFrame.RightVector * side * 0.6
				spike(o, pos, d, (0.85 + 0.2 * sin(t * 21 + i)) * on, 0.15 * on)
			else
				hide(o)
			end
		end
	end
end

-- the cut itself: a narrow ribbon of three bands (black, crimson, hot edge) that follows the REAL blade. Own geometry, not a Trail
-- (a Trail smeared into a big pale sheet in game). Samples are kept relative to the body, so a dash cannot stretch it.
local BANDS = { { 3.3, 4.45, BLACK, 0.35 }, { 4.45, 5.5, CRIM, 0.3 }, { 5.5, 5.85, HOT, 0.15 } }
local function wedge(): BasePart
	local w = Instance.new("WedgePart")
	w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
	w.Transparency = 1
	w.Parent = folder
	return w
end
local function tri(w1: BasePart, w2: BasePart, a: Vector3, b: Vector3, c: Vector3, tr: number)
	local ab, ac, bc = b - a, c - a, c - b
	if ac:Cross(ab).Magnitude < 0.02 then
		w1.Transparency, w2.Transparency = 1, 1
		return
	end
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then
		c, a = a, c
	elseif acd > bcd and acd > abd then
		a, b = b, a
	end
	ab, ac, bc = b - a, c - a, c - b
	local right = ac:Cross(ab).Unit
	local up = bc:Cross(right).Unit
	local back = bc.Unit
	local h = math.abs(ab:Dot(up))
	w1.Size = V(0.05, h, math.abs(ab:Dot(back)))
	w1.CFrame = CFrame.fromMatrix((a + b) / 2, right, up, back)
	w2.Size = V(0.05, h, math.abs(ac:Dot(back)))
	w2.CFrame = CFrame.fromMatrix((a + c) / 2, -right, up, -back)
	w1.Transparency, w2.Transparency = tr, tr
end
local function bladeCut(char: Model, strike: number, spd: number, big: number, lead: number?, tail: number?)
	local slow = workspace:GetAttribute("GsFXSlow") or 1
	local k = slow / spd
	task.delay(math.max(0, strike - (lead or 0.07)) * k, function()
		local root = rootOf(char)
		if not root or not gripOf(char) then
			return
		end
		local life = 0.13 * slow
		local stopAt = os.clock() + ((lead or 0.07) + (tail or 0.04)) * k
		local segs, last = {}, nil
		-- where the BODY is (a dash move carries the torso away from the root part), facing like the root part
		local torso = char:FindFirstChild("LowerTorso") :: BasePart? or root
		local function body(): CFrame
			return CFrame.new(torso.Position) * root.CFrame.Rotation
		end
		local function add(a: CFrame, b: CFrame, now: number)
			local seg = { a = a, b = b, born = now, parts = {} }
			for i = 1, #BANDS * 4 do
				local w = wedge()
				local band = BANDS[(i - 1) // 4 + 1]
				w.Color = band[3]
				w.Material = band[3] == BLACK and Enum.Material.SmoothPlastic or Enum.Material.Neon
				seg.parts[i] = w
			end
			table.insert(segs, seg)
		end
		local conn
		conn = RunService.RenderStepped:Connect(function()
			local now = os.clock()
			local grip = gripOf(char)
			if now <= stopAt and grip and root.Parent then
				local rel = body():ToObjectSpace(grip.CFrame)
				if last then
					local mid = last:Lerp(rel, 0.5)
					add(last, mid, now)
					add(mid, rel, now)
				end
				last = rel
			end
			for i = #segs, 1, -1 do
				local seg = segs[i]
				local u = (now - seg.born) / life
				if u >= 1 or not root.Parent then
					for _, w in ipairs(seg.parts) do
						w:Destroy()
					end
					table.remove(segs, i)
				else
					local here = body()
					local A, B = here * seg.a, here * seg.b
					for bi, band in ipairs(BANDS) do
						local mid = (band[1] + band[2]) / 2
						local half = (band[2] - band[1]) / 2 * big * (1 - 0.6 * u)
						local p0, p1 = A * V(0, mid - half, 0), A * V(0, mid + half, 0)
						local q0, q1 = B * V(0, mid - half, 0), B * V(0, mid + half, 0)
						local tr = band[4] + (1 - band[4]) * u
						local j = (bi - 1) * 4
						tri(seg.parts[j + 1], seg.parts[j + 2], p0, p1, q1, tr)
						tri(seg.parts[j + 3], seg.parts[j + 4], p0, q1, q0, tr)
					end
				end
			end
			if now > stopAt and #segs == 0 then
				conn:Disconnect()
			end
		end)
	end)
end

-- ===================================================================== the living jaw: two hinged halves, bone teeth, one eye
local JAWDARK, BONE, AMBER = Color3.fromRGB(46, 20, 40), Color3.fromRGB(226, 210, 182), Color3.fromRGB(255, 140, 24)
local RUN = CFrame.new(0, 0, 0, 0, 0, -1, 1, 0, 0, 0, -1, 0) -- jaw lying down: mouth ahead, gaping up and down

local function newJaw(fx)
	local function piece(name: string, color: Color3, material: Enum.Material?)
		local rec = fx:mesh(name, color, 0, true)
		if material then
			rec.p.Material = material
		end
		rec.p:SetAttribute("NoTop", true) -- it bites AROUND things, FxOnTopClient must not pull it apart
		return rec
	end
	local halves = {}
	for _, side in ipairs({ 1, -1 }) do
		local tag = side == 1 and "R" or "L"
		table.insert(halves, { side, {
			piece("JawBody" .. tag, JAWDARK, Enum.Material.SmoothPlastic),
			piece("JawRim" .. tag, CRIM),
			piece("JawTeeth" .. tag, BONE, Enum.Material.SmoothPlastic),
			piece("JawSpines" .. tag, BLOOD),
		} })
	end
	local eye = { piece("JawEyeRim", BLACK), piece("JawEye", AMBER, Enum.Material.Neon), piece("JawPupil", BLACK) }
	-- M = hinge frame (+Y along the jaw), nil = hidden; open = degrees per half
	return function(M: CFrame?, scale: number?, open: number?, show: number?, wide: number?)
		local sz = M and (scale :: number) * (show or 1) or 0
		local wd = wide or 1.5
		for _, h in ipairs(halves) do
			local side = h[1]
			local piv = CFrame.new(side * 0.05 * sz * wd, 0, 0)
			local cf = sz > 0.05 and (M :: CFrame) * piv * CFrame.Angles(0, 0, -side * math.rad(open or 0)) * piv:Inverse() or CFrame.identity
			for _, o in ipairs(h[2]) do
				if sz > 0.05 then
					put(o, cf, sz * wd, sz, sz)
				else
					hide(o)
				end
			end
		end
		for _, o in ipairs(eye) do
			if sz > 0.05 then
				put(o, M :: CFrame, sz * wd, sz, sz)
			else
				hide(o)
			end
		end
	end
end

-- the jaw wrapped round the held sword between times a and b; openC = { { time, degrees } }
local function newHeld(fx, a: number, b: number, openC, scale: number?)
	local jaw = newJaw(fx)
	local showC = { { a, 0 }, { a + 0.16, 1.12 }, { a + 0.26, 1 }, { b - 0.18, 1.1 }, { b, 0 } }
	return function(t: number, char: Model)
		local grip = gripOf(char)
		if not grip or t < a or t > b then
			jaw(nil)
			return
		end
		jaw(grip.CFrame * CFrame.new(0, 0.95, 0), scale or 2.75, curveAt(openC, t), curveAt(showC, t))
	end
end

-- two halves out of the ground: they gape, then close over whatever stands there
local function newGreat(fx, tRise: number, tSnap: number, tEnd: number, scale: number, wideOpen: number, rest: number?, after: number?)
	local jaw = newJaw(fx)
	return function(t: number, spot: Vector3, rot: CFrame)
		if t < tRise or t > tEnd then
			jaw(nil)
			return
		end
		local show = window(t, tRise, tEnd, 0.12, 0.25)
		local rise = ramp(t, tRise, tRise + 0.2)
		local opened = (12 + wideOpen * ramp(t, tRise, tSnap - 0.12)) * (1 - ramp(t, tSnap - 0.07, tSnap)) + (rest or 1.5)
		if after then
			opened += 34 * ramp(t, after, after + 0.08)
		end
		local M = CFrame.new(spot + V(0, -scale * 1.3 * (1 - rise) - 0.3, 0)) * rot
		jaw(M, scale * (1 + 0.08 * window(t, tSnap, tSnap + 0.2, 0.02, 0.14)), opened, show)
	end
end

-- a jaw torn loose from the blade, running along the ground and biting shut at the end (z = studs along the facing, negative = ahead)
local function newRunner(fx, t0: number, t1: number, z0: number, z1: number, scale: number)
	local jaw = newJaw(fx)
	return function(t: number, origin: Vector3, rot: CFrame)
		if t < t0 or t > t1 + 0.12 then
			jaw(nil)
			return
		end
		local u = ramp(t, t0, t1)
		local opened = 34 * (1 - ramp(t, t1 - 0.07, t1)) + 8 * math.abs(sin(t * 30)) * (1 - u) + 1
		local M = CFrame.new(origin + rot:VectorToWorldSpace(V(0, 0.55 * scale, z0 + (z1 - z0) * u))) * rot * RUN
		jaw(M, scale * (0.6 + 0.4 * u), opened, window(t, t0, t1 + 0.12, 0.05, 0.12), 1.4)
	end
end

local function newStars(fx)
	local stars = {}
	for i = 1, 4 do
		stars[i] = fx:mesh("Dia", i % 2 == 0 and HOT or CRIM, 0, true)
	end
	return function(t: number, p: Vector3, on: number)
		for i, o in ipairs(stars) do
			local a = t * 7 + i * TAU / 4
			dia(o, at(p + V(cos(a) * 1.2, 0, sin(a) * 1.2)), 0.22, 0.42, 0.22, on)
		end
	end
end

local TURN = yaw(pi / 2) -- great jaws open left / right of the way you face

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

-- ===================================================================== the skills
local CAST = {}

-- 1 Cinder Cleave: rush, two cuts, then the jaw wakes on the third and bites through
CAST.CinderCleave = function(c)
	local S = Config.Skills.CinderCleave.HitTimes
	local fx = newFx()
	local rush = {}
	for i = 1, 14 do
		rush[i] = { newSpike(fx, ({ CRIM, BLACK, BLOOD })[i % 3 + 1], 0.1), random() * 1.8 - 0.9, 0.3 + random() * 3.1, 0.28 + 0.18 * (i - 1) / 13 }
	end
	local splash = { newSplash(fx, 0.75), newSplash(fx, 0.75), newSplash(fx, 1.1) }
	local held = newHeld(fx, 0.86, 1.8, { { 0.86, 4 }, { 1.1, 44 }, { 1.24, 0 }, { 1.8, 6 } })
	local circles = newCircles(fx, 3, 3.2)
	local floor = newGround(fx, 5.5)
	local crown = newCrown(fx, 9, 2.4, 2.6)
	for i, s in ipairs(S) do
		bladeCut(c.char, s, c.spd, i == 3 and 1.25 or 0.95, 0.12, 0.03)
	end
	fx:run(1.9, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local p = feet(c.char)
		local T = has and c.T or c.cp(p, 0, 0, -5)
		for _, it in ipairs(rush) do
			if t >= it[4] and not it[5] then
				it[5] = c.cp(p, it[2], it[3], 0)
			end
			if it[5] then
				local s = window(t, it[4], it[4] + 0.22, 0.02, 0.15)
				spike(it[1], it[5], -c.dir, 3 * s, 0.32 * s)
			end
		end
		held(t, c.char)
		local hp = T + V(0, 2.8, 0)
		for i, s in ipairs(S) do
			splash[i](t, s, hp - c.dir * 0.6, c.dir, c.rot)
			c.shake(t, s, i == 3 and 0.65 or 0.3, 0.12)
		end
		circles(t, S[3], hp - c.dir * 0.6, c.dir)
		floor(t, S[3], 0.6, T, c.rot)
		crown(t, S[3], 0.5, T)
		return nil
	end)
end

-- 2 Molten Twist = THE BITE: wake the jaw, lunge it in, snap, shake, rip it out; the wound keeps smouldering
CAST.SearingUppercut = function(c)
	local sk = Config.Skills.SearingUppercut
	local H = sk.HitTimes
	local last = H[#H] + (sk.DotTime or 6)
	local fx = newFx()
	local coat, aura = newCoat(fx, 0.9), newAura(fx, 14, true)
	local held = newHeld(fx, 0.28, 2.95, { { 0.28, 2 }, { 0.52, 6 }, { 0.66, 26 }, { 0.92, 42 }, { 1.04, 44 }, { 1.1, 0 }, { 1.34, 5 }, { 1.45, 0 },
		{ 1.58, 5 }, { 1.7, 0 }, { 1.8, 6 }, { 1.9, 0 }, { 1.98, 6 }, { 2.08, 0 }, { 2.3, 0 }, { 2.4, 46 }, { 2.7, 30 }, { 2.95, 5 } })
	local sizes = { 0.8, 1.5, 0.65, 0.65, 0.65, 0.65, 1.5 }
	local heights = { 3, 3, 2.6, 2.95, 3.3, 3.65, 4.2 }
	local splash = {}
	for i = 1, #H do
		splash[i] = newSplash(fx, sizes[i] or 0.7)
	end
	local circles, circles2 = newCircles(fx, 3, 3.4), newCircles(fx, 3, 3.0)
	local wound = {}
	for i = 1, 10 do
		wound[i] = { newSpike(fx, i % 2 == 0 and CRIM or BLOOD, 0.15), random() * TAU, random() * 1.1, random() }
	end
	bladeCut(c.char, 0.92, c.spd, 0.7, 0.1, 0.03)
	bladeCut(c.char, 2.4, c.spd, 1.3, 0.14, 0.05)
	fx:run(last + 0.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local T = has and c.T or c.cp(c.from, 0, 0, -5)
		coat(t, c.char, window(t, 0.1, 0.55, 0.08, 0.15))
		aura(t, c.char, window(t, 0.1, 0.75, 0.12, 0.2), 0.8)
		held(t, c.char)
		for i, s in ipairs(H) do
			splash[i](t, s, T + V(0, heights[i] or 3, 0) - c.dir * 0.5, c.dir, c.rot)
			c.shake(t, s, (i == 2 or i == #H) and 0.6 or 0.22, 0.1)
		end
		circles(t, H[2], T + V(0, 3, 0) - c.dir * 0.4, c.dir)
		circles2(t, H[#H], T + V(0, 4.2, 0), c.dir)
		local on = has and rootOf(c.target) and window(t, H[#H] + 0.1, last, 0.2, 0.4) or 0
		for _, w in ipairs(wound) do
			local u = (t * 1.7 + w[4]) % 1
			local s = sin(pi * u) * on
			spike(w[1], T + V(cos(w[2]) * w[3], 0.4 + 2.6 * u, sin(w[2]) * w[3]), UP, 1.1 * s, 0.22 * s)
		end
		return (not has and t > 3.1) or nil
	end)
end

-- 3 Magma Crusher: a wide hew, then the jaw-headed blade comes down like a hammer; stars over the stunned head
CAST.MagmaCrusher = function(c)
	local sk = Config.Skills.MagmaCrusher
	local H = sk.HitTimes
	local stun = sk.StunDuration or 4
	local fx = newFx()
	local coat = newCoat(fx, 1.0)
	local first, second = newSplash(fx, 1.3), newSplash(fx, 2.0)
	local circles = newCircles(fx, 3, 3.4)
	local held = newHeld(fx, 0.94, 2.1, { { 0.94, 6 }, { 1.3, 24 }, { 1.46, 0 }, { 2.1, 4 } }, 3.5)
	local floor, crown, stars = newGround(fx, 7), newCrown(fx, 10, 2.8, 3.2), newStars(fx)
	bladeCut(c.char, H[1], c.spd, 1.2, 0.13, 0.03)
	bladeCut(c.char, H[2], c.spd, 1.4, 0.13, 0.03)
	fx:run(H[2] + stun + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local has = c.look()
		local T = has and c.T or c.cp(c.from, 0, 0, -6)
		coat(t, c.char, window(t, 0.15, H[1], 0.1, 0.1))
		held(t, c.char)
		first(t, H[1], T + V(0, 3, 0) - c.dir * 0.7, c.dir, c.rot)
		circles(t, H[1], T + V(0, 3, 0) - c.dir * 0.4, c.dir)
		second(t, H[2], T + V(0, 2.2, 0) - c.dir * 0.5, c.dir, c.rot)
		floor(t, H[2], 0.8, T, c.rot)
		crown(t, H[2], 0.6, T)
		stars(t, T + V(0, 5.6, 0), has and rootOf(c.target) and window(t, H[2] + 0.1, H[2] + stun, 0.1, 0.25) or 0)
		c.shake(t, H[1], 0.55, 0.12)
		c.shake(t, H[2], 1.0, 0.18)
		return (not has and t > 2.4) or nil
	end)
end

-- 4 Volcanic Plunge = THE FINISHER: stab, the jaw wakes, two great cuts, then a giant jaw bites up out of the ground
CAST.PowerSlash = function(c)
	local sk = Config.Skills.PowerSlash
	local k = (sk.Radius or 11) / 11
	local fx = newFx()
	local aura, coat = newAura(fx, 36, true), newCoat(fx, 1.0)
	local held = newHeld(fx, 0.62, 3.5, { { 0.62, 4 }, { 0.86, 40 }, { 1.05, 12 }, { 1.38, 34 }, { 1.52, 0 }, { 1.72, 6 }, { 1.92, 32 }, { 2.04, 0 },
		{ 2.24, 8 }, { 2.92, 38 }, { 3.14, 44 }, { 3.32, 4 }, { 3.5, 0 } })
	local stab = newGround(fx, 4)
	local splash = { newSplash(fx, 1.3), newSplash(fx, 1.15), newSplash(fx, 1.35), newSplash(fx, 2.2) }
	local at_ = { 1.52, 2.04, 3.32, 3.62 }
	local rings, rings2 = newCircles(fx, 3, 3.6), newCircles(fx, 4, 5.0)
	local waves = { newGround(fx, 4.5 * k), newGround(fx, 8 * k), newGround(fx, 11 * k) }
	local great = newGreat(fx, 3.34, 3.62, 4.35, 4.2, 30)
	local crown = newCrown(fx, 16, 5.5 * k, 3.6)
	for i, s in ipairs({ 1.52, 2.04, 3.32 }) do
		bladeCut(c.char, s, c.spd, ({ 1.3, 1.15, 1.35 })[i], 0.13, 0.04)
	end
	local pin: Vector3? = nil
	local spot: Vector3? = nil
	fx:run(4.6, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		aura(t, c.char, window(t, 0.4, 1.3, 0.15, 0.3), 1.3)
		coat(t, c.char, window(t, 0.66, 1.25, 0.1, 0.15))
		held(t, c.char)
		if t >= 0.34 and not pin then
			pin = c.cp(V(p.X, ground(p) + 0.1, p.Z), 0, 0, -1.6)
		end
		if pin then
			stab(t, 0.34, 0.6, pin, c.rot)
		end
		if t < 1.45 then
			return nil
		end
		if not spot then
			spot = c.cp(V(p.X, ground(p) + 0.12, p.Z), 0, 0, -5.5)
		end
		local o = spot :: Vector3
		for i, s in ipairs(at_) do
			splash[i](t, s, o + V(0, ({ 2.6, 2.6, 1.8, 5.0 })[i], 0), c.dir, c.rot)
			c.shake(t, s, ({ 0.55, 0.5, 0.7, 1.2 })[i], i == 4 and 0.24 or 0.14)
		end
		rings(t, 1.52, o + V(0, 3, 0), c.dir)
		waves[1](t, 1.52, 0.5, o, c.rot)
		waves[2](t, 2.04, 0.6, o, c.rot)
		waves[3](t, 3.62, 0.9, o, c.rot)
		great(t, o, c.rot * TURN)
		rings2(t, 3.62, o + V(0, 4, 0), c.dir)
		crown(t, 3.62, 0.7, o)
		return nil
	end)
end

-- 5 Flame Wave: two jaws sent running along the ground, the second bigger, a wave of thorns behind it
CAST.FlameWave = function(c)
	local sk = Config.Skills.FlameWave
	local L, W = (sk.LineLength or 16) / 16, (sk.LineWidth or 16) / 16
	local burnT = math.min(sk.DotTime or 6, 2.2)
	local fx = newFx()
	local coat = newCoat(fx, 0.9)
	local small, big = newRunner(fx, 0.55, 0.95, -5, -13 * L, 2.0), newRunner(fx, 1.0, 1.45, -5, -14 * L, 3.4)
	local floor = newGround(fx, 5)
	local wave = {}
	for i = 1, 11 do
		wave[i] = { newThorn(fx), (i - 6) / 5 }
	end
	local splash, rings = newSplash(fx, 1.8), newCircles(fx, 3, 3.6)
	local smoulder = {}
	for i = 1, 20 do
		smoulder[i] = { newSpike(fx, i % 2 == 0 and CRIM or BLOOD, 0.15), random() * 2 - 1, random(), random() }
	end
	bladeCut(c.char, 0.52, c.spd, 1.0, 0.12, 0.06)
	bladeCut(c.char, 0.98, c.spd, 1.35, 0.13, 0.04)
	local base: Vector3? = nil
	fx:run(1.45 + burnT + 0.3, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		coat(t, c.char, window(t, 0.08, 0.52, 0.08, 0.1))
		if not base then
			if t < 0.5 then
				return nil
			end
			local p = feet(c.char)
			base = V(p.X, ground(p) + 0.12, p.Z)
		end
		local o = base :: Vector3
		small(t, o, c.rot)
		big(t, o, c.rot)
		floor(t, 0.98, 0.6, c.cp(o, 0, 0, -4.5), c.rot)
		local u = ramp(t, 1.0, 1.45)
		local s = window(t, 1.0, 1.6, 0.03, 0.18)
		for _, w in ipairs(wave) do
			local x = w[2]
			local z = -4.5 - (16 * L - 4.5) * u + math.abs(x) * 2.4
			local h = (4.2 - 2 * math.abs(x)) * (0.6 + 0.4 * sin(pi * math.min(1, u + 0.15)))
			thorn(w[1], c.cp(o, x * (2.5 + 5.5 * u) * W, 0, z), c.rot:VectorToWorldSpace(V(x * 0.35, 1, -0.55)), h, s)
		end
		splash(t, 1.45, c.cp(o, 0, 2.5, -14 * L), UP, c.rot)
		rings(t, 1.45, c.cp(o, 0, 3, -14 * L), c.dir)
		local on = window(t, 1.35, 1.0 + burnT, 0.2, 0.4)
		for _, m in ipairs(smoulder) do
			local v = (t * 1.5 + m[4]) % 1
			local q = sin(pi * v) * on
			spike(m[1], c.cp(o, m[2] * 5.5 * W, 0.2 + 1.2 * v, -(3 + m[3] * 12) * L), UP, 1.0 * q, 0.2 * q)
		end
		c.shake(t, 0.55, 0.35, 0.1)
		c.shake(t, 1.0, 0.65, 0.15)
		return nil
	end)
end

-- 6 Leap Slam: spring, hang, come down; four jaws snap shut round the landing spot
CAST.LeapSlam = function(c)
	local sk = Config.Skills.LeapSlam
	local H = sk.HitTimes
	local k = (sk.Radius or 11) / 11
	local fx = newFx()
	local aura, coat = newAura(fx, 12, true), newCoat(fx, 1.1)
	local boom = newSplash(fx, 1.8)
	local floor = newGround(fx, 9 * k)
	local inner, outer = newCrown(fx, 11, 3.0 * k, 2.8), newCrown(fx, 18, 6.4 * k, 3.4)
	local jaws = {}
	for i = 0, 3 do
		local a = i * pi / 2 + pi / 4
		jaws[i + 1] = { newGreat(fx, H[1] + 0.01, H[2], 1.75, 2.0, 34), a }
	end
	local stars = newStars(fx)
	bladeCut(c.char, H[1], c.spd, 1.4, 0.15, 0.03)
	local spot: Vector3? = nil
	fx:run(2.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		aura(t, c.char, window(t, 0.1, 0.6, 0.12, 0.15), 0.8)
		coat(t, c.char, window(t, 0.3, H[1], 0.1, 0.08))
		if not spot then
			if t < H[1] - 0.05 then
				return nil
			end
			spot = c.cp(V(p.X, ground(p) + 0.12, p.Z), 0, 0, -3.2)
		end
		local o = spot :: Vector3
		boom(t, H[1], o + V(0, 1.4, 0), UP, c.rot)
		floor(t, H[1], 1.0, o, c.rot)
		inner(t, H[1], 0.5, o)
		outer(t, H[2], 0.6, o)
		for _, j in ipairs(jaws) do
			local a = j[2]
			j[1](t, o + c.rot:VectorToWorldSpace(V(cos(a) * 4.6 * k, 0, sin(a) * 4.6 * k)), c.rot * yaw(-a + pi / 2))
		end
		stars(t, o + V(0, 5.6, 0), window(t, 1.4, 2.05, 0.1, 0.2))
		c.shake(t, H[1], 1.2, 0.22)
		c.shake(t, H[2], 0.6, 0.14)
		return nil
	end)
end

-- ===================================================================== buffs: emblem flat to the screen + pieces on the body only
local function emblem(c, symbol: string, color1: Color3, symbol2: string, color2: Color3, S: number, last: number)
	local fx = newFx()
	local parts = {
		{ fx:mesh("EmDisc", BLACK, 0.2, true), -0.1, 0 },
		{ fx:mesh("EmRing", CRIM, 0.1), 0, 0.7 },
		{ fx:mesh("EmArcA", HOT, 0.2, true), 0.03, -1.8 },
		{ fx:mesh("EmArcB", BLOOD, 0.1, true), 0.04, -1.8 },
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

CAST.BlazingBlade = function(c)
	local S = Config.Skills.BlazingBlade.HitDelay
	local fx = newFx()
	local coat, aura, floor = newCoat(fx, 1.3), newAura(fx, 16, true), newGround(fx, 4)
	local held = newHeld(fx, 0.3, 1.7, { { 0.3, 4 }, { 0.56, 42 }, { 0.76, 10 }, { 0.92, 36 }, { 1.18, 0 }, { 1.7, 8 } }, 2.9)
	local rings = newCircles(fx, 3, 2.6)
	emblem(c, "SymBlade", HOT, "SymBladeFire", CRIM, S, 2.85)
	fx:run(1.8, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		coat(t, c.char, window(t, 0.1, 0.6, 0.08, 0.2))
		held(t, c.char)
		aura(t, c.char, window(t, 0.45, 1.7, 0.15, 0.25), 0.95)
		floor(t, S, 0.5, p, CFrame.identity)
		rings(t, S, c.cp(p, 0, 4.2, -1.5), c.dir)
		c.shake(t, S, 0.35, 0.14)
		return nil
	end)
end

CAST.BloodfireRage = function(c)
	local S = Config.Skills.BloodfireRage.HitDelay
	local fx = newFx()
	local aura, coat = newAura(fx, 38, true), newCoat(fx, 1.1)
	local plant, beat1, beat2 = newGround(fx, 4), newGround(fx, 3), newGround(fx, 4)
	local head = newGreat(fx, 0.95, 1.95, 2.1, 3.6, 34, 1.0) -- a great head rises behind you and roars with you
	local floor, crown = newGround(fx, 8), newCrown(fx, 12, 3.6, 2.4)
	emblem(c, "SymFang", HOT, "SymFangLow", BLOOD, S, 2.85)
	local behind: Vector3? = nil
	fx:run(2.2, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		plant(t, 0.34, 0.5, c.cp(p, 0, 0, -1.6), c.rot)
		beat1(t, 0.74, 0.28, p, c.rot)
		beat2(t, 1.0, 0.28, p, c.rot)
		aura(t, c.char, window(t, 0.1, 2.05, 0.15, 0.3), 1.35)
		coat(t, c.char, window(t, 1.2, 2.0, 0.1, 0.2))
		if t >= 0.95 and not behind then
			behind = c.cp(p, 0, 0, 3.6)
		end
		if behind then
			head(t, behind, c.rot * TURN)
		end
		floor(t, S, 0.8, p, c.rot)
		crown(t, S, 0.5, p)
		c.shake(t, S, 0.6, 0.22)
		return nil
	end)
end

CAST.EmberHeart = function(c)
	local S = Config.Skills.EmberHeart.HitDelay
	local fx = newFx()
	local aura = newAura(fx, 20)
	local chest = { { newCircles(fx, 3, 1.8), 0.4, newGround(fx, 4.3) }, { newCircles(fx, 3, 2.4), 0.74, newGround(fx, 4.9) } }
	local waves = { { newGround(fx, 7), 0 }, { newGround(fx, 10), 0.14 }, { newGround(fx, 13), 0.28 } }
	emblem(c, "SymHeart", CRIM, "SymHeartCrack", HOT, S, 2.85)
	fx:run(2.0, c.spd, function(t)
		if not rootOf(c.char) then
			return true
		end
		local p = feet(c.char)
		aura(t, c.char, window(t, 0.3, 1.9, 0.15, 0.3), 0.95)
		for _, b in ipairs(chest) do
			b[1](t, b[2], c.cp(p, 0, 3.2, -1), c.dir)
			b[3](t, b[2], 0.3, p, c.rot)
			c.shake(t, b[2], 0.2, 0.08)
		end
		for _, w in ipairs(waves) do
			w[1](t, S + w[2], 0.55, p, c.rot)
		end
		c.shake(t, S, 0.3, 0.14)
		return nil
	end)
end

-- ===================================================================== defence
-- Parry: a wheel of blades turning in front for the window; the hit that triggers the counter shatters it
CAST.GreatParry = function(c)
	local sk = Config.Skills.GreatParry
	local dur = sk.ParryWindow or 3
	local fx = newFx()
	local r1, r2 = fx:mesh("RingGap", CRIM, 0.15), fx:mesh("RingThin", DARK, 0.1, true)
	local blades = {}
	for i = 1, 11 do
		blades[i] = { newSpike(fx, BLACK), newSpike(fx, CRIM), (i - 1) / 11 * TAU }
	end
	local block = newSplash(fx, 1.2)
	local held = newHeld(fx, 0.24, dur, { { 0.24, 4 }, { 0.46, 16 }, { 1.1, 9 }, { 1.5, 18 }, { 2.2, 9 }, { dur, 14 } }, 2.4)
	local broke: number? = nil
	fx:run(dur + 1.2, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		held(broke and dur + 1 or t, c.char)
		local p = feet(c.char)
		local look = flat(r.CFrame.LookVector)
		local rot = CFrame.lookAt(Vector3.zero, look)
		if c.parryHit and not broke then
			broke = t
		end
		local on = ramp(t, 0.14, 0.3) * (broke and 1 - ramp(t, broke, broke + 0.06) or 1 - ramp(t, dur - 0.2, dur))
		local centre = p + look * 2.6 + V(0, 3, 0)
		ring(r1, along(centre, look, t * 2.2), 2.2 * on)
		ring(r2, along(centre + look * 0.12, look, -t * 1.6), 2.75 * on)
		for _, b in ipairs(blades) do
			local a = b[3] + t * 2.2
			local d = rot:VectorToWorldSpace(V(cos(a), sin(a), 0))
			spike(b[1], centre + d * 2.2 * on, d, 1.1 * on, 0.36 * on)
			spike(b[2], centre + d * 2.2 * on + look * 0.1, d, 0.75 * on, 0.18 * on)
		end
		if broke then
			c.smash = c.smash or centre
			block(t, broke, c.smash, look, rot)
			return t > broke + 0.85 or nil
		end
		return t > dur + 0.1 or nil
	end)
end

-- Sanguine Bulwark: giant jaws close round YOU like a cage, hold, then burst open when the block ends
CAST.SanguineBulwark = function(c)
	local sk = Config.Skills.SanguineBulwark
	local S = sk.HitDelay
	local BREAK = sk.BlockTime or 2.5
	local fx = newFx()
	local cage = newGreat(fx, 0.34, 0.62, BREAK + 0.3, 3.2, 26, 9, BREAK - 0.02)
	local floor, aura = newGround(fx, 5), newAura(fx, 16)
	local pulses = { { newGround(fx, 3.6), 0.9 }, { newGround(fx, 3.6), 1.5 }, { newGround(fx, 3.6), 2.1 } }
	local crown, wave, rings = newCrown(fx, 14, 4.2, 3.2), newGround(fx, 9), newCircles(fx, 4, 4.0)
	fx:run(BREAK + 0.9, c.spd, function(t)
		local r = rootOf(c.char)
		if not r then
			return true
		end
		local p = feet(c.char)
		local rot = CFrame.lookAt(Vector3.zero, flat(r.CFrame.LookVector))
		cage(t, p, rot * TURN)
		floor(t, S, 0.7, p, rot)
		aura(t, c.char, window(t, 0.5, BREAK, 0.15, 0.2), 0.8)
		for _, q in ipairs(pulses) do
			q[1](t, q[2], 0.3, p, rot)
		end
		crown(t, BREAK, 0.6, p)
		wave(t, BREAK, 0.75, p, rot)
		rings(t, BREAK, p + V(0, 3, 0) + rot.LookVector, rot.LookVector)
		c.shake(t, S, 0.45, 0.14)
		c.shake(t, BREAK, 0.7, 0.18)
		return nil
	end)
end

-- the stored rage pours back into the body = the heal
local function healBack(char: Model)
	local fx = newFx()
	local back = {}
	for i = 1, 12 do
		back[i] = { newSpike(fx, i % 2 == 0 and CRIM or BLOOD, 0.1), (i - 1) / 12 * TAU }
	end
	local rr = fx:mesh("RingGap", CRIM, 0.2)
	fx:run(0.65, 1, function(t)
		if not rootOf(char) then
			return true
		end
		local p = feet(char)
		for _, b in ipairs(back) do
			local k = ramp(t, 0.05, 0.5)
			local q = window(t, 0.02, 0.58, 0.06, 0.15)
			local out = V(sin(b[2]), 0, cos(b[2]))
			spike(b[1], p + V(0, 2.8, 0) + out * (4.6 - 3.9 * k), -out, 1.6 * q, 0.3 * q)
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
	do
		local fx = newFx()
		local held = newHeld(fx, 0.32, 1.25, { { 0.32, 8 }, { 0.52, 46 }, { 0.68, 0 }, { 1.25, 6 } }, 3.0)
		fx:run(1.3, 1, function(t)
			held(t, char)
			return nil
		end)
	end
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
	local splash = newSplash(fx, n == 1 and 0.95 or 1.25)
	local floor = n ~= 1 and newGround(fx, 4.5) or nil
	local d = flat(dir)
	local rot = CFrame.lookAt(Vector3.zero, d)
	local shaken = false
	local char = caster.Character
	local low = char and footY(char) + 0.12 or pos.Y - 3
	fx:run(0.65, 1, function(t)
		splash(t, 0, pos - d * 0.7, d, rot)
		if floor then
			floor(t, 0, 0.55, V(pos.X, low, pos.Z), rot)
		end
		if caster == player and not shaken then
			shaken = true
			shake(n == 1 and 0.35 or 0.6, 0.12)
		end
		return nil
	end)
end
-- the counter's two cuts follow the blade
local function counterCuts(char: Model)
	for i, s in ipairs(Config.Skills.GreatParry.CounterTimes) do
		bladeCut(char, s, 1, i == 1 and 0.95 or 1.2)
	end
end

-- ===================================================================== signs that live as long as the buff does
local AURA = {
	{ attr = "BlazingUntil", build = function(fx) -- the blade stays wrapped
		local coat = newCoat(fx, 0.55)
		return function(t, char)
			coat(t, char, 1)
		end
	end },
	{ attr = "GsRageUntil", build = function(fx) -- rage welling up and burning eyes, stronger the lower your HP
		local aura = newAura(fx, 12, true)
		return function(t, char)
			local hum = char:FindFirstChildOfClass("Humanoid")
			local rise = 1 + (hum and 1 - hum.Health / math.max(1, hum.MaxHealth) or 0) * 0.8
			aura(t, char, 0.75, 0.55 * rise)
		end
	end },
	{ attr = "LifestealUntil", build = function(fx) -- shards orbiting the waist
		local list = {}
		for i = 1, 5 do
			list[i] = fx:mesh("Dia", ({ CRIM, HOT, BLOOD })[i % 3 + 1], 0.15, true)
		end
		return function(t, char)
			local p = feet(char)
			for i, o in ipairs(list) do
				local a = i / 5 * TAU + t * 1.8
				dia(o, at(p + V(cos(a) * 1.9, 2.4 + 0.35 * sin(a * 2), sin(a) * 1.9)), 0.14, 0.3, 0.14, 1)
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
			if caster.Character then
				counterCuts(caster.Character)
			end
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
		warn("[GsBlood] " .. id .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC 3-hit: a cut that follows the blade, a burst on the target,
-- broken ground and thorns on the third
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
	local splash = newSplash(fx, n == 3 and 1.15 or 0.7)
	local floorFx = n == 3 and newGround(fx, 7) or newGround(fx, 3.2)
	local crown = n == 3 and newCrown(fx, 11, 3.0, 3.2) or nil
	bladeCut(char, S, spd, n == 3 and 1.2 or 0.85, 0.12, 0.03)
	local own = attacker == player
	local contact: Vector3? = nil
	local floor: Vector3? = nil
	local contact_shaken = false
	fx:run(S + 0.75, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local f = flat(r.CFrame.LookVector)
		local rot = CFrame.lookAt(Vector3.zero, f)
		local tr = rootOf(target)
		local near = tr and (tr.Position - r.Position).Magnitude < 12
		if t >= S - 0.05 and not contact then
			contact = near and (tr :: BasePart).Position - f * 0.6 or r.Position + f * 5
			floor = feet(char) + f * 5
		end
		if contact and floor then
			if near then
				splash(t, S, contact, f, rot)
			end
			if n == 3 then
				floorFx(t, S, 0.8, floor, rot)
				;(crown :: any)(t, S, 0.65, floor)
			elseif n == 1 then
				floorFx(t, S, 0.5, floor, rot)
			end
			if own and t >= S and not contact_shaken then
				contact_shaken = true
				shake(n == 3 and 0.6 or 0.2, 0.12)
			end
		end
		return nil
	end)
end)

-- SkillFXClient still hangs its old pale streak on the blade of every dash skill: switch it off on the greatsword (the cuts above replace it)
workspace.DescendantAdded:Connect(function(d)
	if not d:IsA("Trail") then
		return
	end
	local visual = d.Parent and d.Parent.Parent
	if visual and visual.Name == "WeaponVisual" and visual.Parent then
		local owner = Players:GetPlayerFromCharacter(visual.Parent)
		if owner and owner:GetAttribute("Weapon") == "Greatsword" then
			d.Enabled = false
		end
	end
end)
