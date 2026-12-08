-- BOW REWORK effects (user 2026-12-08 "นำสกิลธนูเข้าเกมได้เลย"). Port of the approved Blender preview Assets/Blender/scripts/
-- bow_rework_all.py. The actor is the BOW ITSELF, magnified (never a summon); the held bow stays in the hand. Full great bow =
-- Serrated / Arrow Rain / Shockwave, half bow = Somersault / Pinning / Barbed, buffs + defence = small pieces on the body
-- (nothing leaves the archer). Character moves are still played by BowSkillClient (it skips its own effects for these skills).
-- Meshes: Assets.FX.BowReworkFX (bow_rw_kit.py). Effect times are the move's own times (seconds), divided by cast speed.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local PlayerSettings = require(Shared:WaitForChild("PlayerSettings"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local LineLight = require(Shared:WaitForChild("LineLight")) -- light running along each effect line
local KIT = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX"):WaitForChild("BowReworkFX")
local V = Vector3.new
local rad, sin, cos, pi, clamp = math.rad, math.sin, math.cos, math.pi, math.clamp
local TAU = pi * 2

local NAVY = Color3.fromRGB(14, 30, 92)
local BLUE = Color3.fromRGB(18, 55, 170)
local SKY = Color3.fromRGB(45, 120, 215)
local WHITE = Color3.fromRGB(150, 190, 235)
local RED = Color3.fromRGB(200, 35, 60)
local EMER = Color3.fromRGB(35, 150, 235) -- stun / bind accent: was emerald, off the bow's blue theme (user 2026-12-09)
local GOLD = Color3.fromRGB(200, 135, 25)
local PALEG = Color3.fromRGB(215, 185, 105)
local SILVER = Color3.fromRGB(105, 130, 170)

local FLAT = CFrame.Angles(-pi / 2, 0, 0) -- XY shape laid on the ground

local folder = Instance.new("Folder")
folder.Name = "BowReworkLive"
folder.Parent = camera

task.spawn(function()
	game:GetService("ContentProvider"):PreloadAsync(KIT:GetChildren())
end)

-- ===================================================================== helpers
local function rootOf(m: Instance?): BasePart?
	return m and m:FindFirstChild("HumanoidRootPart") :: BasePart? or nil
end
local function footY(char: Model): number
	local r = rootOf(char)
	local hum = char:FindFirstChildOfClass("Humanoid")
	if not r then
		return 0
	end
	return r.Position.Y - r.Size.Y / 2 - (hum and hum.HipHeight or 2)
end
local function gripOf(char: Model?): BasePart?
	if not char then
		return nil
	end
	local wv = char:FindFirstChild("WeaponVisual", true)
	local g = wv and wv:FindFirstChild("Grip")
	if g and g:IsA("BasePart") then
		return g
	end
	return char:FindFirstChild("LeftHand") :: BasePart?
end
local function partPos(char: Model, name: string, fallback: Vector3): Vector3
	local p = char:FindFirstChild(name)
	return (p and p:IsA("BasePart")) and p.Position or fallback
end
local function flat(v: Vector3): Vector3
	local f = V(v.X, 0, v.Z)
	return f.Magnitude > 0.01 and f.Unit or V(0, 0, -1)
end
local function unit(v: Vector3, fallback: Vector3?): Vector3
	return v.Magnitude > 0.01 and v.Unit or (fallback or V(0, 0, -1))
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
-- the archer's own frame: -Z = where they face, y 0 = the ground under them
local function frameOf(char: Model, dir: Vector3?): CFrame
	local r = rootOf(char) :: BasePart
	local at = V(r.Position.X, footY(char), r.Position.Z)
	return CFrame.lookAt(at, at + flat(dir or r.CFrame.LookVector))
end
local function aimDirOf(char: Model): (Vector3, Model?)
	local r = rootOf(char)
	local tgt = (char == player.Character) and player:FindFirstChild("CurrentTarget", true)
	local m = tgt and tgt:IsA("ObjectValue") and tgt.Value
	local mr = m and m:IsA("Model") and rootOf(m)
	if r and mr then
		local d = mr.Position - r.Position
		if V(d.X, 0, d.Z).Magnitude > 0.1 then
			return flat(d), m
		end
	end
	return r and flat(r.CFrame.LookVector) or V(0, 0, -1), nil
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
		camera.CFrame *= CFrame.new((math.random() - 0.5) * m, (math.random() - 0.5) * m, 0)
	end)
end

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
local function look(dir: Vector3, up: Vector3?): CFrame
	local u = up or V(0, 1, 0)
	local d = unit(dir)
	if math.abs(d:Dot(u)) > 0.995 then
		u = V(0, 0, 1)
	end
	return CFrame.lookAt(Vector3.zero, d, u)
end
local function at(p: Vector3, rot: CFrame?): CFrame
	return rot and (rot + p) or CFrame.new(p)
end
local function alongY(p: Vector3, v: Vector3): CFrame
	local y = unit(v, V(0, 1, 0))
	local x = y:Cross(math.abs(y.Y) < 0.9 and V(0, 1, 0) or V(1, 0, 0)).Unit
	return CFrame.fromMatrix(p, x, y)
end
local function roll(a: number): CFrame
	return CFrame.Angles(0, 0, a)
end

-- ===================================================================== an effect = parts + one step(t), removes itself
local Fx = {}
Fx.__index = Fx

local function newFx()
	return setmetatable({ parts = {}, dead = false }, Fx)
end
local function anchor(p: BasePart)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
end
function Fx:mesh(name: string, color: Color3, tr: number?)
	local t = KIT:FindFirstChild(name) :: BasePart
	local p = t:Clone()
	anchor(p)
	p.Color = color
	p.Material = color == NAVY and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = 1
	p.Parent = folder
	local rec = { p = p, size = t.Size, off = t:GetAttribute("Off") or Vector3.zero, rot = t.CFrame.Rotation, tr = tr or 0 }
	rec.light = color ~= NAVY and LineLight.new(p, name, color, "Bow") or nil
	table.insert(self.parts, p)
	return rec
end
function Fx:block(color: Color3, tr: number?, shape: Enum.PartType?)
	local p = Instance.new("Part")
	anchor(p)
	if shape then
		p.Shape = shape
	end
	p.Color = color
	p.Material = color == NAVY and Enum.Material.SmoothPlastic or Enum.Material.Neon
	p.Transparency = 1
	p.Parent = folder
	table.insert(self.parts, p)
	return { p = p, tr = tr or 0 }
end
function Fx:run(dur: number, speed: number, step: (number) -> (boolean?))
	local t0 = os.clock()
	speed /= workspace:GetAttribute("BowFXSlow") or 1 -- DEV: slow motion for screenshots
	local conn
	local function finish()
		conn:Disconnect()
		self.dead = true
		for _, p in ipairs(self.parts) do
			p:Destroy()
		end
	end
	conn = RunService.RenderStepped:Connect(function()
		local t = (os.clock() - t0) * speed
		if t >= dur then
			finish()
			return
		end
		local ok, stop = pcall(step, t)
		if not ok then
			warn("[BowRework] " .. tostring(stop))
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
-- cf = where the mesh's authored origin goes; sx, sy, sz = scale along its own axes (0 = hidden)
local function put(rec, cf: CFrame, sx: number, sy: number?, sz: number?)
	local y = sy or sx
	local z = sz or sx
	if math.min(sx, y, z) < 0.02 then
		hide(rec)
		return
	end
	local s = V(sx, y, z)
	rec.p.Size = rec.size * s
	rec.p.CFrame = cf * CFrame.new(rec.off * s) * rec.rot
	rec.p.Transparency = rec.tr
	if rec.light then
		rec.light:set(s, rec.off, rec.rot)
	end
end
local function ringPut(rec, cf: CFrame, radius: number)
	put(rec, cf, radius, radius, math.min(radius, 2.5))
end
local function diaPut(rec, cf: CFrame, rx: number, ry: number, rz: number, s: number)
	put(rec, cf, rx * 2 * s, ry * 2 * s, rz * 2 * s)
end
local function rodPut(rec, a: Vector3, b: Vector3, width: number, s: number)
	local v = b - a
	if s < 0.02 or v.Magnitude < 0.05 then
		rec.p.Transparency = 1
		return
	end
	rec.p.Size = V(width * s, v.Magnitude, width * s)
	rec.p.CFrame = alongY(a + v / 2, v)
	rec.p.Transparency = rec.tr
end

-- ===================================================================== shared pieces
local ARROW_LEN = { saw = 13.2, lance = 11.0, heavy = 10.0, mini = 4.2, barb = 4.4 }

local function newArrow(fx, style: string, head: Color3?, shaft: Color3?, fin: Color3?, s0: number?)
	local A = { s0 = s0 or 1, len = ARROW_LEN[style] }
	A.head = fx:mesh("Head_" .. style, head or WHITE)
	A.shaft = fx:block(shaft or SKY)
	A.fin = fx:mesh("Fin", fin or BLUE)
	A.big = A.len > 6
	function A.put(p: Vector3, d: Vector3, s: number, stretch: number?, spin: number?)
		local st = stretch or 1
		local total = s * A.s0
		if total < 0.02 then
			hide(A.head)
			hide(A.shaft)
			hide(A.fin)
			return
		end
		local cf = at(p, look(d) * roll(spin or 0))
		put(A.head, cf, total, total, total * st)
		local L = (A.len - (A.big and 3.5 or 0.9)) * total * st
		local w = (A.big and 0.3 or 0.13) * total
		A.shaft.p.Size = V(w, w, L)
		A.shaft.p.CFrame = cf * CFrame.new(0, 0, -L / 2)
		A.shaft.p.Transparency = 0
		local k = (A.big and 1.0 or 0.42) * total
		put(A.fin, cf, k, k, k * st)
	end
	-- the tail leaves `from` at t0, the TIP reaches `to` at t1, stays stuck `hold` seconds
	function A.fly(t: number, t0: number, t1: number, from: Vector3, to: Vector3, s: number?, hold: number?, arcH: number?, spin: number?)
		local sc = s or 1
		local d = unit(to - from)
		local endp = to - d * A.len * A.s0 * sc
		local h = arcH or 0
		if t < t0 then
			A.put(from, d, 0)
		elseif t < t1 then
			local k = (t - t0) / (t1 - t0)
			local p = from:Lerp(endp, k) + V(0, h * sin(pi * k), 0)
			local k2 = math.min(1, k + 0.04)
			local v = (from:Lerp(endp, k2) + V(0, h * sin(pi * k2), 0)) - p
			A.put(p, v.Magnitude > 0.01 and v or d, sc, 1 + 0.5 * sin(pi * k), t * (spin or 8))
		else
			local vl = h > 0 and unit(d * (to - from).Magnitude + V(0, -h * pi, 0)) or d
			A.put(to - vl * A.len * A.s0 * sc, vl, sc * (1 - ramp(t, t1 + (hold or 0.6), t1 + (hold or 0.6) + 0.15)))
		end
	end
	return A
end

local function limbTip(side: number, bend: number): Vector3
	local L = side > 0 and 6.4 or 4.3
	local y = 0.55 + L - 0.6 * bend * L / 6.4
	return V(-side * 1.5 * sin(pi * math.min(1, y / (L + 0.55))), side * y, (1.0 + 2.3 * bend) - 0.5)
end

local function newBow(fx, toothed: boolean, body: Color3?, edge: Color3?, core: Color3?, str: Color3?)
	local B = { limbs = {}, tips = {}, strings = {} }
	local v = toothed and "T" or "S"
	local cols = { body = body or NAVY, edge = edge or SKY, core = core or BLUE }
	for _, side in ipairs({ { 1, "Up" }, { -1, "Dn" } }) do
		for _, state in ipairs({ "Rest", "Drawn" }) do
			for layer, col in pairs(cols) do
				table.insert(B.limbs, { rec = fx:mesh("Limb" .. v .. side[2] .. state .. "_" .. layer, col), drawn = state == "Drawn" })
			end
		end
	end
	B.eye = fx:mesh("Dia", edge or SKY)
	B.eye2 = fx:mesh("Dia", str or WHITE)
	for i = 1, 2 do
		B.tips[i] = fx:mesh("Dia", str or WHITE)
		B.strings[i] = fx:block(str or WHITE)
	end
	function B.update(center: Vector3, rot: CFrame, bend: number, unfold: number, scale: number, nock: Vector3?, pulse: number?)
		bend = clamp(bend, 0, 1)
		local cf = at(center, rot)
		local w = scale * ramp(unfold, 0, 0.35)
		local h = scale * ramp(unfold, 0, 1)
		for _, l in ipairs(B.limbs) do
			if l.drawn == (bend >= 0.5) then
				put(l.rec, cf, w, h, w)
			else
				hide(l.rec)
			end
		end
		local s = scale * ramp(unfold, 0, 0.5)
		local pu = pulse or 1
		diaPut(B.eye, cf, 0.45, 1.15, 0.55, s * pu)
		diaPut(B.eye2, cf, 0.55, 0.55, 0.3, s * pu * (0.4 + 0.6 * bend))
		local full = scale * ramp(unfold, 0.9, 1.0)
		for i, side in ipairs({ 1, -1 }) do
			local tl = limbTip(side, bend)
			local tp = cf:PointToWorldSpace(tl * scale)
			diaPut(B.tips[i], at(tp, rot), 0.35, 0.9, 0.35, full)
			local e = nock or cf:PointToWorldSpace(V(0, 0, (tl.Z - 0.1) * scale))
			rodPut(B.strings[i], tp, e, 0.14, full)
		end
	end
	return B
end

local function newImpact(fx, m1: Color3?, m2: Color3?, size: number?)
	local sz = size or 1
	local a = fx:mesh("Burst", m1 or WHITE)
	local b = fx:mesh("Burst", m2 or SKY)
	local c = fx:mesh("Burst", m1 or WHITE)
	local r = fx:mesh("RingTeeth", m2 or SKY)
	return function(t: number, t0: number, p: Vector3, d: Vector3, floorY: number?)
		local on = t >= t0 and t < t0 + 0.4
		local k = ramp(t, t0, t0 + 0.14)
		local s = on and (0.35 + 0.65 * k) * (1 - ramp(t, t0 + 0.08, t0 + 0.22)) or 0
		local face = look(d)
		put(a, at(p - unit(d) * 0.9, face * roll(t * 2)), 4.2 * sz * s, 4.2 * sz * s, s)
		put(b, at(p - unit(d) * 1.0, face * roll(0.4 - t)), 5.6 * sz * s, 5.6 * sz * s, s)
		put(c, at(p, face * CFrame.Angles(0, pi / 2, 0) * roll(-3 * t)), 4.6 * sz * s, 4.6 * sz * s, s)
		local rs = (on and floorY) and (1 + 5 * ramp(t, t0, t0 + 0.3)) * (1 - ramp(t, t0 + 0.18, t0 + 0.34)) * sz or 0
		ringPut(r, at(V(p.X, (floorY or 0) + 0.12, p.Z), FLAT), rs)
	end
end

local function newDrips(fx, n: number, col: Color3)
	local list = {}
	for i = 1, n do
		list[i] = { rec = fx:mesh("Dia", col), off = V(math.random() * 2.2 - 1.1, math.random() * 1.6 - 0.2, math.random() * 1.4 - 0.6), delay = (i - 1) * 0.09 }
	end
	return function(t: number, t0: number, p: Vector3)
		for _, d in ipairs(list) do
			local k = (t - t0 - d.delay) / 0.5
			local s = (k >= 0 and k <= 1) and 1 - ramp(k, 0.7, 1.0) or 0
			diaPut(d.rec, CFrame.new(p + d.off - V(0, 3.2 * math.max(0, k) ^ 2, 0)), 0.13, 0.3, 0.13, s)
		end
	end
end

local function newShards(fx, n: number, m1: Color3, m2: Color3)
	local list = {}
	for i = 1, n do
		list[i] = {
			rec = fx:mesh("Dia", i % 3 ~= 0 and m1 or m2),
			along = (i % 2 == 0 and 1 or -1) * (0.1 + 0.9 * math.random()),
			jit = V(math.random() * 3.2 - 1.6, math.random() * 2.4 - 1.2, math.random() * 2.4 - 1.0),
		}
	end
	return function(t: number, t0: number, center: Vector3, rot: CFrame, bow: Vector3, scale: number?)
		local sc = scale or 1
		for _, s in ipairs(list) do
			local a = math.abs(s.along)
			local k = ramp(t, t0 + 0.05 * a, t0 + 0.36 + 0.06 * a)
			if t < t0 or k >= 1 then
				hide(s.rec)
			else
				local side = s.along > 0 and 1 or -1
				local start = at(center, rot):PointToWorldSpace(V(0, side * (0.55 + (side > 0 and 6.2 or 4.1) * a), a * a) * sc)
				local p = start:Lerp(bow, k * k) + rot:VectorToWorldSpace(s.jit) * sin(pi * k)
				diaPut(s.rec, alongY(p, bow - p), 0.12, 0.55, 0.12, (1 - 0.7 * k) * sc)
			end
		end
	end
end

local function newRecoil(fx, col: Color3?)
	local l = fx:mesh("WingL", col or SKY)
	local r = fx:mesh("WingR", col or SKY)
	local ring = fx:mesh("RingSolid", WHITE)
	return function(t: number, t0: number, center: Vector3, rot: CFrame, scale: number?)
		local sc = scale or 1
		local k = ramp(t, t0, t0 + 0.18)
		local s = t >= t0 and (0.4 + 1.0 * k) * (1 - ramp(t, t0 + 0.08, t0 + 0.24)) * sc or 0
		put(l, at(center, rot), s)
		put(r, at(center, rot), s)
		ringPut(ring, at(center, rot), t >= t0 and (1 + 7 * k) * (1 - ramp(t, t0 + 0.1, t0 + 0.2)) * sc or 0)
	end
end

local function newAimRings(fx, col: Color3?)
	local list = { { fx:mesh("RingTeeth", col or SKY), 2.0 }, { fx:mesh("RingSolid", BLUE), 1.35 }, { fx:mesh("RingTeeth4", WHITE), 0.8 } }
	return function(t: number, born: number, rel: number, center: Vector3, d: Vector3)
		for i, r in ipairs(list) do
			local b = born + (i - 1) * 0.07
			local a = ramp(t, b, b + 0.1)
			local dist, s = 3.0 + (i - 1) * 2.6, a * (1.5 - 0.5 * a)
			if t > rel then
				local k = ramp(t, rel, rel + 0.2)
				dist += 7 * k
				s = (1 + 1.4 * k) * (1 - ramp(t, rel + 0.06, rel + 0.22))
			end
			ringPut(r[1], at(center + unit(d) * dist, look(d) * roll(t * (2 + i) * (i % 2 == 0 and -1 or 1))), r[2] * s)
		end
	end
end

local function drawAmount(t: number, d0: number, d1: number, rel: number): number
	if t > rel then
		local k = t - rel
		return math.max(0, 1 - k / 0.035) + 0.28 * math.exp(-k * 9) * sin(k * 70)
	end
	return ramp(t, d0, d1)
end

-- where the great bow sits: out in front of the drawing hand along the shot, growing out of the held bow
local function greatFrame(char: Model, held: { any }, t: number, d: Vector3, rel: number, dist: number, cant: number, lift: number)
	local r = rootOf(char)
	local g = gripOf(char)
	local bow = g and g.Position or (r and r.Position or Vector3.zero)
	local hand = partPos(char, "RightHand", bow)
	if t >= rel and not held.hand then
		held.hand, held.bow = hand, bow
	end
	local nock = held.hand or hand
	local center = nock + d * dist
	if held.bow then
		center += (bow - held.bow) * 0.8
	end
	local rot = CFrame.Angles(0, rad(24), 0) * look(d) * roll(rad(-cant)) -- yawed a little: from behind the curve still reads
	local tr = (t > rel - 0.16 and t < rel) and 0.06 * sin(t * 150) or 0
	center += V(tr, lift + tr * 0.6, 0)
	center = bow:Lerp(center, ramp(t, 0.07, 0.26))
	return nock, center, rot, bow
end

-- ===================================================================== the skills
local CAST, IMPACT = {}, {}

-- ---------- 1 Serrated Arrow
CAST.SerratedArrow = function(caster: Player, char: Model, spd: number)
	local REL = 0.52
	local fx = newFx()
	local bow, rings, rec, shards = newBow(fx, true), newAimRings(fx), newRecoil(fx), newShards(fx, 34, SKY, WHITE)
	local arrow = newArrow(fx, "saw")
	local held = {}
	fx:run(1.45, spd, function(t)
		local flatDir, target = aimDirOf(char)
		local tr = target and rootOf(target)
		local g = gripOf(char)
		local d = held.d
		if not d or t < REL then
			d = (tr and g) and unit(tr.Position - g.Position) or flatDir
			held.d = d
		end
		local nock, center, rot, bowPos = greatFrame(char, held, t, d, REL, 5.2, 38, 0.7)
		bow.update(center, rot, drawAmount(t, 0.12, 0.36, REL), ramp(t, 0.08, 0.3), 1 - ramp(t, 0.98, 1.22), t <= REL and nock or nil,
			1 + 0.5 * math.exp(-((t - REL) / 0.05) ^ 2))
		rings(t, 0.22, REL, center, d)
		arrow.put(nock, d, t < REL and ramp(t, 0.16, 0.34) or 0)
		rec(t, REL, center, rot)
		shards(t, 0.98, center, rot, bowPos)
	end)
end

IMPACT.SerratedArrow = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	if not char or not rootOf(char) then
		return
	end
	local from = partPos(char, "RightHand", rootOf(char).Position)
	local target = extra.target
	local tr = target and rootOf(target)
	local to = tr and tr.Position or origin
	local d = unit(to - from, dir)
	local HIT = clamp(0.06 + (to - from).Magnitude / 240, 0.08, 0.2)
	local fx = newFx()
	local arrow = newArrow(fx, "saw")
	local hit = newImpact(fx)
	local redb = fx:mesh("Burst", RED)
	local drips = newDrips(fx, 12, RED)
	local flatD = flat(d)
	local side = flatD:Cross(V(0, 1, 0))
	local gy = ground(to)
	local start = V(from.X, footY(char) + 0.1, from.Z) + flatD * 4
	local length = (V(to.X, 0, to.Z) - V(start.X, 0, start.Z)).Magnitude
	local scar, thorns = {}, {}
	for i = 1, 14 do
		scar[i] = { fx:mesh("Dia", i % 3 ~= 0 and SKY or WHITE), math.random() * 0.9 - 0.45, (i - 1) / 14, math.random() * 0.4 + 0.3, math.random() * 0.6 + 0.9 }
	end
	local H = { 0.6, 0.9, 1.4, 2.2, 3.0 }
	for i = 1, 18 do
		thorns[i] = {
			fx:mesh("Spike", i % 2 == 0 and NAVY or BLUE),
			(i % 2 == 0 and 1 or -1) * (0.4 + math.random() * 2),
			math.min(1, (i - 1) / 18),
			rad(20 + math.random() * 45),
			H[math.random(#H)],
		}
	end
	local dot = extra.dot or Config.Skills.SerratedArrow.DotTime or 5
	if caster == player and tr then
		task.delay(HIT, shake, 0.35, 0.14)
	end
	fx:run(1.8, 1, function(t)
		arrow.fly(t, 0, HIT, from, to + d * 2.4, 1, 0.9)
		local gyNow = function(u)
			return V(0, (gy - start.Y + 0.1) * u, 0)
		end
		for _, s in ipairs(scar) do
			local born = HIT * s[3]
			diaPut(s[1], at(start + flatD * (length * s[3]) + side * s[2] + gyNow(s[3]), look(flatD)), s[4], 0.04, s[5], ramp(t, born, born + 0.05) * (1 - ramp(t, 1.1 + 0.3 * s[3], 1.7)))
		end
		for _, s in ipairs(thorns) do
			local born = HIT * s[3] + 0.02
			local v = ramp(t, born, born + 0.07) * (1 - ramp(t, 0.8 + 0.3 * s[3], 1.3 + 0.3 * s[3]))
			local lean = CFrame.fromAxisAngle(flatD, s[4] * (s[2] < 0 and 1 or -1))
			put(s[1], at(start + flatD * (length * s[3]) + side * s[2] + gyNow(s[3]), lean), v, s[5] * v, v)
		end
		if tr then
			hit(t, HIT, to, d, gy)
			local k = ramp(t, HIT, HIT + 0.14)
			local s = t >= HIT and (0.5 + 0.7 * k) * (1 - ramp(t, HIT + 0.15, HIT + 0.4)) or 0
			put(redb, at(to, look(d) * CFrame.Angles(0, pi / 2, 0) * roll(-t * 3)), 3.8 * s, 3.8 * s, s)
			drips(t, HIT, to)
		end
	end)
	if tr then -- the bleed keeps dripping for as long as it ticks
		local fx2 = newFx()
		local d2 = newDrips(fx2, 5, RED)
		fx2:run(dot, 1, function(t)
			if not (target and target.Parent and rootOf(target)) then
				return true
			end
			d2(t % 1, 0, rootOf(target).Position)
			return nil
		end)
	end
end

-- ---------- 2 Arrow Rain
CAST.ArrowRain = function(caster: Player, char: Model, spd: number)
	local REL = 0.50
	local fx = newFx()
	local bow, rings, rec, shards = newBow(fx, true), newAimRings(fx), newRecoil(fx), newShards(fx, 34, SKY, WHITE)
	local big = newArrow(fx, "lance")
	local held = {}
	fx:run(1.35, spd, function(t)
		local f = (aimDirOf(char))
		local d = unit(f * 0.6 + V(0, 0.8, 0))
		local nock, center, rot, bowPos = greatFrame(char, held, t, d, REL, 5.4, 30, 0.4)
		bow.update(center, rot, drawAmount(t, 0.1, 0.34, REL), ramp(t, 0.07, 0.3), 1 - ramp(t, 0.86, 1.1), t <= REL and nock or nil)
		rings(t, 0.2, REL, center, d)
		if t <= REL then
			big.put(nock, d, ramp(t, 0.14, 0.32))
		else
			local k = (t - REL) / 0.22
			big.put(nock + d * 20 * math.min(1, k), d, k < 1 and 1 or 0, 1.4)
		end
		rec(t, REL, center, rot)
		shards(t, 0.86, center, rot, bowPos)
	end)
end

local SKY_H = 17
IMPACT.ArrowRain = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local radius = extra.radius or 10
	local i, n = extra.hit or 1, extra.hits or 1
	local tick = extra.tick or 0.5
	local c = V(origin.X, ground(origin), origin.Z)
	local sky = c + V(0, SKY_H, 0)
	if i == 1 then -- the sky ring with its six little bows, and the circle on the ground
		local life = (n - 1) * tick + 0.8
		local fx = newFx()
		local split = fx:mesh("Burst", WHITE)
		local halo = { { fx:mesh("RingTeeth", SKY, 0.1), 0.3 }, { fx:mesh("RingSolid", BLUE, 0.2), 0.56 }, { fx:mesh("RingTeeth", NAVY, 0.1), 0.86 } }
		local gates = {}
		for k = 1, 6 do
			gates[k] = { fx:mesh("ArcWide", SKY), k / 6 * TAU }
		end
		local mark = { { fx:mesh("RingTeeth4", SKY, 0.15), 1.0 }, { fx:mesh("RingThin", BLUE, 0.3), 0.6 } }
		fx:run(life + 0.3, 1, function(t)
			local s = (0.4 + 0.8 * ramp(t, 0, 0.12)) * (1 - ramp(t, 0.12, 0.3))
			put(split, at(sky, FLAT * roll(t * 3)), 6.5 * s, 6.5 * s, s)
			for k, h in ipairs(halo) do
				local v = window(t, (k - 1) * 0.05, life, 0.14, 0.3) * (1 + 0.04 * sin(t * 20))
				ringPut(h[1], at(sky + V(0, k * 0.3, 0), FLAT * roll(t * (k == 2 and -1.4 or 1.6 - (k - 1)))), h[2] * radius * v)
			end
			for _, g in ipairs(gates) do
				local a = g[2] + t * 0.9
				local out = V(cos(a), 0, sin(a))
				local v = window(t, 0.12, life - 0.1, 0.12, 0.2) * (1 + 0.25 * math.max(0, sin(t / tick * TAU)))
				put(g[1], at(sky + out * radius * 0.72 - V(0, 0.6, 0), look(out, V(0, -1, 0))), 2.1 * v, 2.1 * v, v)
			end
			for k, m in ipairs(mark) do
				ringPut(m[1], at(c + V(0, 0.14 + k * 0.02, 0), FLAT * roll(t * (k == 2 and 0.7 or -0.5))), m[2] * radius * window(t, 0, life + 0.2, 0.2, 0.3))
			end
		end)
	end
	local last = i >= n
	local fx = newFx()
	local drops = {}
	for k = 1, (last and 16 or 9) do
		local rr, a = radius * math.sqrt(math.random()), math.random() * TAU
		local g = V(c.X + cos(a) * rr, c.Y, c.Z + sin(a) * rr)
		drops[k] = {
			a = newArrow(fx, "mini", nil, nil, nil, 1.25),
			g = g,
			top = V(c.X + (g.X - c.X) * 0.7, c.Y + SKY_H - 1, c.Z + (g.Z - c.Z) * 0.7),
			t0 = math.random() * math.min(0.3, tick * 0.6),
			ring = fx:mesh("RingSolid", SKY, 0.1),
		}
	end
	local fin = last and newImpact(fx, WHITE, SKY, 1.1) or nil
	if last and caster == player then
		task.delay(0.35, shake, 0.4, 0.14)
	end
	fx:run(1.1, 1, function(t)
		for _, d in ipairs(drops) do
			d.a.fly(t, d.t0, d.t0 + 0.16, d.top, d.g + V(0, 0.5, 0), 1, 0.35, 0, 2)
			local k = (t - d.t0 - 0.16) / 0.2
			ringPut(d.ring, at(d.g + V(0, 0.16, 0), FLAT), (k >= 0 and k <= 1) and (0.25 + 1.1 * k) * (1 - k) * 1.6 or 0)
		end
		if fin then
			fin(t, 0.35, c + V(0, 2, 0), V(0, -1, 0.01), c.Y)
		end
	end)
end

-- ---------- 3 Shockwave Arrow
CAST.ShockwaveArrow = function(caster: Player, char: Model, spd: number)
	local REL = 0.50
	local fx = newFx()
	local bow, rings = newBow(fx, false, NAVY, EMER, BLUE), newAimRings(fx, EMER)
	local rec, shards = newRecoil(fx, EMER), newShards(fx, 30, EMER, WHITE)
	local arrow = newArrow(fx, "heavy", WHITE, EMER, BLUE)
	local held = {}
	fx:run(1.35, spd, function(t)
		local f = (aimDirOf(char))
		local d = unit(f * 0.92 + V(0, -0.38, 0))
		local nock, center, rot, bowPos = greatFrame(char, held, t, d, REL, 5.4, 30, 0.4)
		bow.update(center, rot, drawAmount(t, 0.12, 0.34, REL), ramp(t, 0.07, 0.3), 1 - ramp(t, 0.9, 1.15), t <= REL and nock or nil)
		rings(t, 0.2, REL, center, d)
		arrow.put(nock, d, t < REL and ramp(t, 0.16, 0.34) or 0)
		rec(t, REL, center, rot)
		shards(t, 0.9, center, rot, bowPos)
	end)
end

IMPACT.ShockwaveArrow = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local s = Config.Skills.ShockwaveArrow
	local char = caster.Character
	if not char or not rootOf(char) then
		return
	end
	local LAND = extra.flight or s.FlightTime or 0.45
	local radius = extra.radius or s.Radius or 9.5
	local land = V(origin.X, ground(origin), origin.Z)
	local from = partPos(char, "RightHand", rootOf(char).Position)
	local tip = land + V(0, 0.2, 0)
	local fx = newFx()
	local arrow = newArrow(fx, "heavy", WHITE, EMER, BLUE)
	local trail = {}
	for k = 1, 10 do
		trail[k] = fx:mesh("Dia", EMER)
	end
	local flash = fx:mesh("Burst", WHITE)
	local waves = { fx:mesh("RingSolid", WHITE, 0.25), fx:mesh("RingTeeth", EMER, 0.1), fx:mesh("RingThin", BLUE, 0.2) }
	local cracks, slabs = {}, {}
	for k = 1, 11 do
		cracks[k] = { fx:mesh("Dia", k % 2 == 0 and EMER or NAVY), k / 11 * TAU + math.random() * 0.4 - 0.2, 1.8 + math.random() * 1.6 }
	end
	for k = 1, 14 do
		slabs[k] = { fx:mesh("Spike", k % 3 ~= 0 and NAVY or EMER), k / 14 * TAU, 1.6 + math.random() * 1.6, 1.2 + math.random() * 2 }
	end
	if caster == player then
		task.delay(LAND, shake, 0.6, 0.18)
	end
	fx:run(LAND + 1.4, 1, function(t)
		arrow.fly(t, 0, LAND, from, tip, 1, 0.9, 0, 10)
		for k, p in ipairs(trail) do
			local u = t / LAND - k * 0.07
			local v = (u >= 0 and u <= 1 and t < LAND + 0.1) and 1 - k / 11 or 0
			diaPut(p, at(from:Lerp(tip, math.max(0, u)), look(tip - from)), 0.2, 0.2, 0.8, v)
		end
		local k = ramp(t, LAND, LAND + 0.12)
		local v = t >= LAND and (0.3 + 0.8 * k) * (1 - ramp(t, LAND + 0.08, LAND + 0.24)) or 0
		put(flash, at(land + V(0, 1.2, 0), FLAT * roll(t * 2)), 7 * v, 7 * v, v)
		for i, w in ipairs(waves) do
			local u = (t - LAND - (i - 1) * 0.09) / 0.45
			local r = (u >= 0 and u <= 1.25) and radius * (1 - (1 - math.min(1, u)) ^ 3) * (1 - ramp(u, 0.85, 1.25)) or 0
			ringPut(w, at(land + V(0, 0.2 + (i - 1) * 0.4, 0), FLAT), r)
		end
		for _, c in ipairs(cracks) do
			local q = ramp(t, LAND, LAND + 0.12) * (1 - ramp(t, LAND + 0.95, LAND + 1.35))
			local out = V(cos(c[2]), 0, sin(c[2]))
			diaPut(c[1], at(land + out * 3.4 * math.max(0.2, q) + V(0, 0.12, 0), look(out)), 0.28, 0.05, c[3], q)
		end
		for _, sl in ipairs(slabs) do
			local q = ramp(t, LAND + 0.03, LAND + 0.12) * (1 - ramp(t, LAND + 0.55, LAND + 0.95))
			local out = V(cos(sl[2]), 0, sin(sl[2]))
			put(sl[1], at(land + out * sl[3], CFrame.fromAxisAngle(V(0, 1, 0):Cross(out), rad(32))), 2.7 * q, sl[4] * q, 2.7 * q)
		end
	end)
end

-- ---------- 4 Somersault Volley
CAST.SomersaultVolley = function(caster: Player, char: Model, spd: number)
	local SHOTS = Config.Skills.SomersaultVolley.HitTimes or { 0.38, 0.44, 0.50 }
	local fx = newFx()
	local bows, recs = {}, {}
	for i = 1, 3 do
		bows[i] = newBow(fx, false)
		recs[i] = newRecoil(fx)
	end
	local trail, dash = {}, {}
	for i = 1, 6 do
		trail[i] = { fx:mesh("ArcWide", i % 2 == 0 and SKY or BLUE, 0.15) }
	end
	for i = 1, 10 do
		dash[i] = fx:mesh("Dia", SKY, 0.2)
	end
	local shotAt = {}
	fx:run(1.0, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local d, target = aimDirOf(char)
		local f = CFrame.lookAt(r.Position, r.Position + d)
		for i, p in ipairs(dash) do
			local v = window(t, 0.06 + (i - 1) * 0.012, 0.34, 0.02, 0.08)
			diaPut(p, f * CFrame.new((i % 2 == 0 and 1 or -1) * (0.6 + (i % 3) * 0.4), -1.2 + (i % 4) * 0.7, 3.2), 0.12, 0.12, 2.4, v)
		end
		local chest = partPos(char, "UpperTorso", r.Position)
		for i, tr in ipairs(trail) do
			local born = 0.28 + (i - 1) * 0.05
			if t >= born and not tr.pos then
				tr.pos = chest
			end
			local v = window(t, born, born + 0.2, 0.03, 0.14)
			put(tr[1], at(tr.pos or chest, look(d) * CFrame.Angles(0, pi / 2, 0) * roll(rad(-(i - 1) * 62))), 2.6 * v, 2.6 * v, v)
		end
		local g = gripOf(char)
		local bowPos = g and g.Position or r.Position
		local tr = target and rootOf(target)
		for i = 1, 3 do
			local ts = SHOTS[i] or SHOTS[#SHOTS]
			if t < ts or not shotAt[i] then
				shotAt[i] = { pos = bowPos, d = tr and unit(tr.Position - bowPos) or unit(d - V(0, 0.35, 0)) }
			end
			local sh = shotAt[i]
			local center = sh.pos + sh.d * 1.6
			local rot = look(sh.d) * roll(rad(i < 3 and (i % 2 == 1 and 55 or -55) or 20))
			local live = window(t, ts - 0.07, ts + 0.16, 0.05, 0.12)
			bows[i].update(center, rot, drawAmount(t, ts - 0.07, ts - 0.01, ts), live, (i < 3 and 0.55 or 0.8) * (live > 0 and 1 or 0))
			recs[i](t, ts, center, rot, i < 3 and 0.45 or 0.8)
		end
		return nil
	end)
end

IMPACT.SomersaultVolley = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	local r = char and rootOf(char)
	if not char or not r then
		return
	end
	local i, n = extra.hit or 1, extra.hits or 3
	local last = i >= n
	local g = gripOf(char)
	local from = g and g.Position or r.Position
	local tr = extra.target and rootOf(extra.target)
	local to = (tr and tr.Position or origin) + V(0, (2 - i) * 0.5, 0)
	local d = unit(to - from, dir)
	local HIT = clamp(0.04 + (to - from).Magnitude / 300, 0.05, 0.14)
	local fx = newFx()
	local arrow = last and newArrow(fx, "lance", nil, nil, nil, 0.75) or newArrow(fx, "mini", nil, nil, nil, 1.2)
	local hit = newImpact(fx, WHITE, SKY, last and 1 or 0.5)
	local crosses = last and { fx:mesh("ArcThin", WHITE), fx:mesh("ArcThin", WHITE) } or {}
	if last and caster == player and tr then
		task.delay(HIT, shake, 0.4, 0.12)
	end
	fx:run(HIT + 0.65, 1, function(t)
		arrow.fly(t, 0, HIT, from, to, 1, 0.45, 0, 14)
		hit(t, HIT, to, d, last and tr and ground(to) or nil)
		for k, c in ipairs(crosses) do
			local v = window(t, HIT, HIT + 0.35, 0.04, 0.2) * (1 + ramp(t, HIT, HIT + 0.33))
			put(c, at(to, look(d) * roll(rad(k == 1 and 45 or 135)) * CFrame.new(0, -2.6 * v, 0)), 3.4 * v, 3.4 * v, v)
		end
	end)
end

-- ---------- 5 Pinning Shot
CAST.PinningShot = function(caster: Player, char: Model, spd: number)
	local SHOTS = Config.Skills.PinningShot.HitTimes or { 0.30, 0.38, 0.46, 0.54, 0.62 }
	local fx = newFx()
	local bow = newBow(fx, false)
	local recs = {}
	for i = 1, #SHOTS do
		recs[i] = newRecoil(fx)
	end
	fx:run(1.0, spd, function(t)
		local g = gripOf(char)
		local r = rootOf(char)
		if not g or not r then
			return true
		end
		local f, target = aimDirOf(char)
		local tr = target and rootOf(target)
		local d = tr and unit(tr.Position - g.Position) or unit(f - V(0, 0.3, 0))
		local live = window(t, 0.14, 0.86, 0.1, 0.14)
		local bend, near = 1.0, 1.0
		for _, s in ipairs(SHOTS) do
			if t - s >= 0 and t - s < 0.035 then
				bend = 0.1
			end
			near = math.min(near, math.abs(t - s))
		end
		bow.update(g.Position + d * 2.2, look(d) * roll(rad(-20)), bend, live, 0.62 * (live > 0 and 1 or 0), nil, 1 + 0.6 * math.exp(-(near / 0.03) ^ 2))
		for i, s in ipairs(SHOTS) do
			recs[i](t, s, g.Position + d * 2.2, look(d), 0.35)
		end
		return nil
	end)
end

local PIN_SPOTS = { { -2.8, 0.6 }, { 2.8, 0.4 }, { -1.6, -2.4 }, { 1.8, -2.2 }, { 0, 2.6 } }
IMPACT.PinningShot = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	local r = char and rootOf(char)
	if not char or not r then
		return
	end
	local i, n = extra.hit or 1, extra.hits or 5
	local stun = extra.stun or Config.Skills.PinningShot.StunDuration or 5
	local target = extra.target
	local tr = target and rootOf(target)
	local gy = ground(origin)
	local base = V(origin.X, gy, origin.Z)
	local f = CFrame.lookAt(base, base + flat(dir))
	local function spot(k: number): Vector3
		local o = PIN_SPOTS[(k - 1) % #PIN_SPOTS + 1]
		return f:PointToWorldSpace(V(o[1], 0.1, o[2]))
	end
	local g = gripOf(char)
	local from = g and g.Position or r.Position
	local to = spot(i)
	local keep = tr and (stun + (n - i) * 0.08) or 0.5
	local fx = newFx()
	local arrow = newArrow(fx, "mini", WHITE, EMER, nil, 1.35)
	local pop = fx:mesh("RingTeeth", EMER)
	fx:run(0.13 + keep + 0.2, 1, function(t)
		arrow.fly(t, 0, 0.13, from, to, 1, keep, 1.5, 12)
		local k = (t - 0.13) / 0.25
		ringPut(pop, at(to + V(0, 0.1, 0), FLAT), (k >= 0 and k <= 1) and (0.4 + 1.6 * k) * (1 - k) or 0)
	end)
	if i >= n and tr then -- the binding: strings of light from the five arrows, vines, a seal; holds while the stun does
		local fx2 = newFx()
		local chains = {}
		for k = 1, n do
			chains[k] = fx2:block(EMER, 0.15)
		end
		local vine = fx2:mesh("Vine", EMER, 0.1)
		local seal = { { fx2:mesh("RingTeeth", EMER, 0.1), 3.7 }, { fx2:mesh("RingThin", WHITE, 0.3), 2.4 } }
		local snap = newImpact(fx2, WHITE, EMER, 0.8)
		if caster == player then
			task.delay(0.25, shake, 0.35, 0.12)
		end
		local life = stun
		fx2:run(life + 0.35, 1, function(t)
			if not (target.Parent and rootOf(target)) then
				return true
			end
			local c = rootOf(target).Position
			local on = window(t, 0.13, life + 0.3, 0.08, 0.25)
			for k, ch in ipairs(chains) do
				local a = spot(k) + V(0, 1.0, 0)
				rodPut(ch, a, a:Lerp(V(c.X, gy + 2.6, c.Z), ramp(t, 0.13, 0.25)), 0.16, on)
			end
			local grow = ramp(t, 0.12, 0.34) * (1 - ramp(t, life, life + 0.3))
			put(vine, at(V(c.X, gy + 0.05, c.Z), CFrame.Angles(0, t * 0.6, 0)), grow > 0 and 1 or 0, grow, grow > 0 and 1 or 0)
			for k, sl in ipairs(seal) do
				ringPut(sl[1], at(V(c.X, gy + 0.14 + k * 0.03, c.Z), FLAT * roll(t * (k == 2 and 1.5 or -1))), sl[2] * on)
			end
			snap(t, 0.25, c, flat(dir), gy)
			return nil
		end)
	end
end

-- ---------- 6 Barbed Volley
CAST.BarbedVolley = function(caster: Player, char: Model, spd: number)
	local SWEEPS = Config.Skills.BarbedVolley.HitTimes or { 0.42, 0.76, 1.10 }
	local fx = newFx()
	local bow = newBow(fx, true)
	fx:run(1.55, spd, function(t)
		local g = gripOf(char)
		local r = rootOf(char)
		if not g or not r then
			return true
		end
		local d = unit(r.CFrame.LookVector)
		local live = window(t, 0.14, 1.46, 0.12, 0.2)
		local shooting = false
		for _, s in ipairs(SWEEPS) do
			local u = t - (s - 0.12)
			if u >= 0 and u < 0.28 and u % 0.04 < 0.02 then
				shooting = true
			end
		end
		bow.update(g.Position + d * 2.4, look(d), shooting and 0.25 or 1, live, 0.6 * (live > 0 and 1 or 0))
		return nil
	end)
end

IMPACT.BarbedVolley = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	local r = char and rootOf(char)
	if not char or not r then
		return
	end
	local k = extra.hit or 1
	local range = extra.range or 20
	local axis = flat(dir)
	local gy = footY(char)
	local base = V(origin.X, gy, origin.Z)
	local f = CFrame.lookAt(base, base + axis)
	local g = gripOf(char)
	local from = g and g.Position or r.Position
	local fx = newFx()
	local arrows = {}
	local sgn = k % 2 == 1 and 1 or -1
	local reach = math.min(range, 15 + 2 * k)
	for i = 0, 6 do
		local a = rad(sgn * (-55 + 110 * i / 6))
		local to = f:PointToWorldSpace(V(sin(a) * reach, 2.0, -cos(a) * reach))
		arrows[i + 1] = { newArrow(fx, "barb", WHITE, SKY, RED, 1.15), to, i * 0.025 }
	end
	local fan = fx:mesh("ArcWide", k == 2 and RED or SKY, 0.35)
	local fanR = math.min(range, 6.5 + k * 2.6)
	local claws = {}
	for i = 0, 6 do
		local a = rad(-55 + 110 * i / 6 + (k - 1) * 5)
		local out = f:VectorToWorldSpace(V(sin(a), 0, -cos(a)))
		claws[i + 1] = { fx:mesh("Dia", RED), base + out * math.min(range, 7 + k * 3) + V(0, 0.12, 0), out, (sgn > 0 and i or 6 - i) * 0.025, 1.1 + math.random() * 0.6 }
	end
	local hits = {}
	for _, m in ipairs(extra.targets or {}) do
		local mr = typeof(m) == "Instance" and rootOf(m)
		if mr then
			table.insert(hits, { p = mr.Position, burst = newImpact(fx, WHITE, RED, 0.42), drips = newDrips(fx, 5, RED) })
		end
	end
	if caster == player and #hits > 0 then
		task.delay(0.1, shake, 0.22, 0.1)
	end
	fx:run(1.4, 1, function(t)
		for _, a in ipairs(arrows) do
			a[1].fly(t, a[3], a[3] + 0.14, from, a[2], 1, 0.12, 0, 14)
		end
		local v = window(t, 0.02, 0.38, 0.1, 0.2)
		local gr = 0.7 + 0.3 * ramp(t, 0, 0.24)
		put(fan, at(base + V(0, 0.35 + k * 0.05, 0), (f - f.Position) * FLAT), fanR * v * gr, fanR * v * gr, v)
		for _, c in ipairs(claws) do
			local born = 0.1 + c[4]
			diaPut(c[1], at(c[2], look(c[3]) * CFrame.Angles(0, rad(18), 0)), 0.35, 0.05, c[5], ramp(t, born, born + 0.05) * (1 - ramp(t, 0.9, 1.35)))
		end
		for _, h in ipairs(hits) do
			h.burst(t, 0.1, h.p, unit(h.p - from, axis), nil)
			h.drips(t, 0.14, h.p)
		end
	end)
end

-- ---------- buffs: NOTHING leaves the archer. Emblem over the head (always flat to the screen), ring at the feet, light up the body
local function buffFrame(fx, symbols: { any })
	local back = fx:block(NAVY, 0.3, Enum.PartType.Cylinder)
	local frames = { { fx:mesh("RingTeeth", GOLD), 2.0, 0.5 }, { fx:mesh("ArcWide", PALEG), 1.75, 2.6 }, { fx:mesh("ArcThin", GOLD), 1.5, -3.4 } }
	local feet = { { fx:mesh("RingTeeth", GOLD, 0.1), 2.7 }, { fx:mesh("RingThin", PALEG, 0.25), 1.9 } }
	local rise = {}
	for i = 1, 12 do
		rise[i] = { fx:mesh("Dia", i % 2 == 0 and PALEG or GOLD, 0.15), i / 12 * TAU }
	end
	return function(t: number, char: Model, on: number)
		local r = rootOf(char)
		if not r then
			return
		end
		local gy = footY(char)
		local c = V(r.Position.X, gy + 10.6, r.Position.Z)
		local pivot = CFrame.new(c) * camera.CFrame.Rotation -- X right, Y up, Z toward the viewer
		local s = 0.68 * window(t, on - 0.04, 2.9, 0.1, 0.35) * (1 + 0.4 * math.exp(-((t - on) / 0.07) ^ 2))
		if s < 0.02 then
			hide(back)
		else
			back.p.Size = V(0.08, 3.9 * s, 3.9 * s)
			back.p.CFrame = pivot * CFrame.new(0, 0, -0.15) * CFrame.Angles(0, pi / 2, 0)
			back.p.Transparency = back.tr
		end
		for i, f in ipairs(frames) do
			put(f[1], pivot * CFrame.new(0, 0, 0.02 * i) * roll(t * f[3]), f[2] * s, f[2] * s, s)
		end
		for _, sy in ipairs(symbols) do
			put(sy.rec, pivot * CFrame.new(sy.x * s, sy.y * s, sy.z or 0.15), sy.s * s, sy.sy and sy.sy * s or sy.s * s, sy.sz and sy.sz * s or sy.s * s)
		end
		local k = ramp(t, on - 0.2, on + 0.1)
		for i, f in ipairs(feet) do
			ringPut(f[1], at(V(r.Position.X, gy + 0.12 + 0.02 * i, r.Position.Z), FLAT * roll(t * (i == 2 and 1.2 or -0.8))),
				f[2] * window(t, on - 0.2, 2.9, 0.12, 0.35) * (1.8 - 0.8 * k))
		end
		for _, m in ipairs(rise) do
			local u = (t - on - (m[2] / TAU) * 0.25) / 0.5
			local v = (u >= 0 and u <= 1) and sin(pi * u) or 0
			diaPut(m[1], CFrame.new(r.Position.X + cos(m[2] + u * 2.5) * 1.9, gy + 0.4 + u * 6, r.Position.Z + sin(m[2] + u * 2.5) * 1.9), 0.08, 0.7, 0.08, v)
		end
	end
end
local function eyeCF(char: Model): CFrame?
	local head = char:FindFirstChild("Head") :: BasePart?
	return head and head.CFrame * CFrame.new(head.Size.X * 0.2, head.Size.Y * 0.08, -head.Size.Z / 2 - 0.3) or nil
end

CAST.HawkEye = function(caster: Player, char: Model, spd: number)
	local ON = 0.50
	local fx = newFx()
	local frame = buffFrame(fx, {
		{ rec = fx:mesh("SymEye", GOLD), x = 0, y = 0, s = 1 },
		{ rec = fx:mesh("RingSolid", PALEG), x = 0, y = 0, z = 0.3, s = 0.3 },
		{ rec = fx:mesh("Dia", NAVY), x = 0, y = 0, z = 0.42, s = 0.26, sy = 1.0, sz = 0.2 },
	})
	local mono = fx:mesh("RingTeeth4", GOLD)
	local dot = fx:mesh("Dia", PALEG)
	fx:run(2.95, spd, function(t)
		frame(t, char, ON)
		local e = eyeCF(char)
		if e then
			local k = ramp(t, ON, ON + 0.25)
			local v = window(t, ON, 2.9) * (2.6 - 1.6 * k)
			ringPut(mono, e * roll(t * 1.5), 0.42 * v)
			diaPut(dot, e, 0.06, 0.16, 0.06, v)
		end
	end)
end

CAST.RapidNock = function(caster: Player, char: Model, spd: number)
	local ON = 0.52
	local fx = newFx()
	local frame = buffFrame(fx, {
		{ rec = fx:mesh("SymArrowUp", PALEG), x = -0.52, y = 0, s = 1 },
		{ rec = fx:mesh("SymArrowUp", PALEG), x = 0.52, y = 0.12, s = 1 },
	})
	local held = {}
	for i = 1, 4 do
		held[i] = newArrow(fx, "mini", PALEG, GOLD, GOLD, 0.8)
	end
	local wrist = { fx:mesh("RingTeeth4", GOLD), fx:mesh("RingTeeth4", PALEG) }
	local spiral = {}
	for i = 1, 6 do
		spiral[i] = fx:mesh("ArcWide", i % 2 == 0 and GOLD or PALEG, 0.15)
	end
	fx:run(2.95, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local hand = partPos(char, "RightHand", r.Position)
		local g = gripOf(char)
				for i, a in ipairs(held) do -- a fan of arrows between the fingers, never shot
			local right = r.CFrame.RightVector
			local d = unit(right * ((i - 2.5) * 0.45) + V(0, 1, 0) + flat(r.CFrame.LookVector) * 0.15)
			a.put(hand + right * ((i - 2.5) * 0.12) - V(0, 0.4, 0), d, window(t, 0.36, 1.2, 0.08, 0.2))
		end
		frame(t, char, ON)
		for i, w in ipairs(wrist) do
			local p = i == 1 and (g and g.Position or hand) or hand
			ringPut(w, at(p, FLAT * CFrame.Angles(0.35 * (i == 1 and 1 or -1), 0, 0) * roll(t * 13 * (i == 1 and 1 or -1))), 0.55 * window(t, ON, 2.9, 0.1, 0.3))
		end
		for i, a in ipairs(spiral) do
			local k = (t - ON - (i - 1) * 0.05) / 0.45
			local v = (k >= 0 and k <= 1) and sin(pi * k) or 0
			put(a, at(V(r.Position.X, footY(char) + 0.6 + (i - 1) * 0.35 + k * 2.4, r.Position.Z), FLAT * roll(t * 14 + i * 1.7)), 1.9 * v, 1.9 * v, v)
		end
		return nil
	end)
end

CAST.SnipersFocus = function(caster: Player, char: Model, spd: number)
	local ON = 0.56
	local fx = newFx()
	local frame = buffFrame(fx, {
		{ rec = fx:mesh("SymSights", PALEG), x = 0, y = 0, s = 1 },
		{ rec = fx:mesh("RingSolid", GOLD), x = 0, y = 0, s = 0.68 },
		{ rec = fx:mesh("Dia", GOLD), x = 0, y = 0, z = 0.25, s = 0.5, sy = 0.5, sz = 0.25 },
	})
	local calm, anchors, breath = {}, {}, {}
	for i = 1, 4 do
		calm[i] = fx:mesh("RingThin", i % 2 == 0 and GOLD or PALEG, 0.15)
		anchors[i] = fx:mesh("Spike", GOLD)
	end
	for i = 1, 2 do
		breath[i] = fx:mesh("RingThin", i == 1 and GOLD or PALEG, 0.35)
	end
	local mono = fx:mesh("RingTeeth4", PALEG)
	local dot = fx:mesh("Dia", GOLD)
	fx:run(2.95, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local gy = footY(char)
		local p = V(r.Position.X, gy, r.Position.Z)
		frame(t, char, ON)
		for i, c in ipairs(calm) do -- rings closing inward: everything goes still
			local k = (t - 0.16 - (i - 1) * 0.09) / 0.42
			ringPut(c, at(p + V(0, 0.16, 0), FLAT), (k >= 0 and k <= 1) and 7 * (1 - k) + 1.2 or 0)
		end
		local v = r.AssemblyLinearVelocity
		local still = V(v.X, 0, v.Z).Magnitude < 1.5
		for i, a in ipairs(anchors) do
			local ang = (i - 1) * pi / 2 + pi / 4
			local q = still and window(t, ON, 2.9, 0.12, 0.35) or 0
			put(a, CFrame.new(p + V(cos(ang) * 3, 0, sin(ang) * 3)), 1.1 * q, 1.1 * q, 1.1 * q)
		end
		local e = eyeCF(char)
		if e then
			local q = window(t, ON, 2.9) * (1 + 2.0 * (1 - ramp(t, ON, ON + 0.3)))
			ringPut(mono, e, 0.34 * q)
			diaPut(dot, e, 0.05, 0.12, 0.05, q)
		end
		for i, b in ipairs(breath) do -- two slow bands sinking down the body
			local k = ((t - ON) / 1.1 + (i - 1) * 0.5) % 1
			local q = sin(pi * k) * window(t, ON, 2.9, 0.2, 0.35)
			ringPut(b, at(p + V(0, 5.0 - 4.6 * k, 0), FLAT), 2.0 * q)
		end
		return nil
	end)
end

-- ---------- defence
CAST.EvasiveRoll = function(caster: Player, char: Model, spd: number)
	local fx = newFx()
	local arcs, after, feathers, dust = {}, {}, {}, {}
	for i = 1, 7 do
		arcs[i] = { fx:mesh("ArcWide", i % 2 == 0 and SILVER or WHITE, 0.15) }
	end
	for i = 1, 3 do
		after[i] = { bow = newBow(fx, false, NAVY, SILVER, SILVER, SILVER) }
	end
	for i = 1, 30 do
		feathers[i] = { fx:mesh("Dia", i % 3 ~= 0 and SILVER or WHITE), math.random() * 6 - 3, math.random() * 4 - 1.5, math.random(), math.random() }
	end
	for i = 1, 2 do
		dust[i] = { fx:mesh("RingTeeth", SILVER, 0.2) }
	end
	fx:run(1.6, spd, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local look_ = flat(r.CFrame.LookVector)
		local chest = partPos(char, "UpperTorso", r.Position)
		for i, a in ipairs(arcs) do
			local born = 0.13 + (i - 1) * 0.045
			if t >= born and not a.pos then
				a.pos = chest
			end
			local v = window(t, born, born + 0.24, 0.03, 0.16)
			put(a[1], at(a.pos or chest, look(look_) * CFrame.Angles(0, pi / 2, 0) * roll(rad((i - 1) * 55))), 2.6 * v, 2.6 * v, v)
		end
		for i, a in ipairs(after) do
			local born = 0.14 + (i - 1) * 0.1
			if t >= born and not a.pos then
				a.pos = chest + V(0, 0.6, 0)
			end
			local live = window(t, born, born + 0.5, 0.04, 0.3)
			a.bow.update(a.pos or chest, look(look_) * roll(rad((i - 2) * 25)), 0.4, live, 0.45 * (live > 0 and 1 or 0))
		end
		for _, f in ipairs(feathers) do
			local t0 = 0.12 + f[4] * 0.32
			local k = (t - t0) / (0.8 + 0.4 * f[5])
			if k >= 0 and not f.pos then
				f.pos = CFrame.lookAt(r.Position, r.Position + look_)
			end
			local v = (k >= 0 and k <= 1) and 1 - ramp(k, 0.6, 1.0) or 0
			if f.pos then
				local p = f.pos:PointToWorldSpace(V(f[2] * (0.3 + k), f[3] * 0.5 - 1.8 * math.max(0, k) ^ 2 + 0.5, k * 1.5))
				diaPut(f[1], at(p, CFrame.Angles(k * 3, k * 5 + f[2], 0)), 0.14, 0.05, 0.55, v)
			else
				hide(f[1])
			end
		end
		for i, d in ipairs(dust) do
			local t0 = i == 1 and 0.12 or 0.5
			if t >= t0 and not d.pos then
				d.pos = V(r.Position.X, ground(r.Position) + 0.14, r.Position.Z)
			end
			local k = (t - t0) / 0.35
			ringPut(d[1], at(d.pos or r.Position, FLAT), (k >= 0 and k <= 1) and (0.8 + 3.6 * k) * (1 - k) or 0)
		end
		return nil
	end)
end

IMPACT.EvasiveRoll = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	if not char then
		return
	end
	local dur = extra.iframes or Config.Skills.EvasiveRoll.IFrames or 3
	local fx = newFx()
	local guard = { fx:mesh("ArcThin", SILVER, 0.2), fx:mesh("ArcThin", SILVER, 0.2), fx:mesh("ArcThin", SILVER, 0.2) }
	fx:run(dur, 1, function(t)
		local r = rootOf(char)
		if not r then
			return true
		end
		local chest = partPos(char, "UpperTorso", r.Position)
		local s = window(t, 0.35, dur, 0.1, 0.3)
		for i, g in ipairs(guard) do
			local a = i / 3 * TAU + t * 3.2
			put(g, CFrame.new(chest - V(0, 0.6, 0)) * CFrame.Angles(0, a, 0) * FLAT, 3.2 * s, 3.2 * s, s)
		end
		return nil
	end)
end

-- Mirage Step keeps BowSkillClient's mirage body + shatter; this adds the silver great bow it holds and the burst
IMPACT.MirageStep = function(caster: Player, origin: Vector3, dir: Vector3, extra)
	local char = caster.Character
	if not char then
		return
	end
	local untilT = extra.untilT or (workspace:GetServerTimeNow() + (extra.duration or 4))
	local d = flat(dir)
	local gy = ground(origin)
	local fx = newFx()
	local big = newBow(fx, false, NAVY, SILVER, SILVER, SILVER)
	local rings = { { fx:mesh("RingTeeth", SILVER, 0.15), 2.2 }, { fx:mesh("RingThin", WHITE, 0.3), 1.4 } }
	local pop = newImpact(fx, WHITE, SILVER, 0.9)
	local bits = {}
	for i = 1, 30 do
		bits[i] = { fx:mesh("Dia", i % 3 ~= 0 and SILVER or WHITE), unit(V(math.random() * 2 - 1, math.random() * 1.6 - 0.6, math.random() * 2 - 1)), math.random() * 4.8 - 2.4 }
	end
	local brokeAt: number? = nil
	local brokenBefore = caster:GetAttribute("BwMirageBroke")
	local t0 = os.clock()
	fx:run((extra.duration or 4) + 1.2, 1, function(t)
		local here = V(origin.X, origin.Y, origin.Z)
		local b = caster:GetAttribute("BwMirageBroke")
		if not brokeAt and ((b and b ~= brokenBefore) or workspace:GetServerTimeNow() >= untilT) then
			brokeAt = os.clock() - t0
		end
		local live = brokeAt and 0 or ramp(t, 0.05, 0.25)
		big.update(here + d * 2.4 + V(0, 0.6, 0), look(d) * roll(rad(-30)), 0.7 + 0.06 * sin(t * 9), live, 0.5 * (live > 0 and 1 or 0))
		for i, rg in ipairs(rings) do
			ringPut(rg[1], at(V(origin.X, gy + 0.12 + i * 0.03, origin.Z), FLAT * roll(t * (i == 2 and 2 or -1.4))), brokeAt and 0 or rg[2] * ramp(t, 0, 0.1))
		end
		if brokeAt then
			pop(t, brokeAt, here, -d, gy)
			local k = (t - brokeAt) / 0.6
			for _, bit in ipairs(bits) do
				local v = (k >= 0 and k <= 1) and 1 - ramp(k, 0.55, 1.0) or 0
				local p = here + V(0, bit[3] * 0.7, 0) + bit[2] * (5 * math.max(0, k) ^ 0.6) - V(0, 3.5 * math.max(0, k) ^ 2, 0)
				diaPut(bit[1], alongY(p, bit[2]), 0.18, 0.5, 0.18, v)
			end
			return k > 1
		end
		return nil
	end)
end

-- ===================================================================== events
Remotes:WaitForChild("SkillFX").OnClientEvent:Connect(function(caster: Player, skillId: string, origin: Vector3?, dir: Vector3?, extra: any)
	if typeof(skillId) ~= "string" or not caster then
		return
	end
	local base = skillId:match("^(.+)Cast$")
	local s = Config.Skills[base or skillId]
	if not s or s.Weapon ~= "Bow" or not s.NewSet then
		return
	end
	local ok, err = pcall(function()
		if base then
			local char = caster.Character
			if char and rootOf(char) and CAST[base] then
				CAST[base](caster, char, type(extra) == "table" and extra.Speed or 1)
			end
		elseif IMPACT[skillId] and origin then
			IMPACT[skillId](caster, origin, dir or V(0, 0, -1), type(extra) == "table" and extra or {})
		end
	end)
	if not ok then
		warn("[BowRework] " .. skillId .. ": " .. tostring(err))
	end
end)

-- ===================================================================== BASIC SHOTS (user 2026-12-08: match the reworked skills)
-- shot 1 = one aim ring + light arrow | shot 2 = two counter-spinning rings + barbed-profile arrow | shot 3 = a HALF great bow
-- unfolds round the held bow and looses a lance. Restrained: these play every 0.9 s.
;(function()
local function dirTo(char: Model, target: Model?): Vector3
	local g = gripOf(char)
	local tr = target and rootOf(target)
	if g and tr then
		return unit(tr.Position - g.Position)
	end
	local r = rootOf(char)
	return r and flat(r.CFrame.LookVector) or V(0, 0, -1)
end

Remotes.AttackFX.OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	local char = attacker.Character
	if weaponName ~= "Bow" or not char or not rootOf(char) then
		return
	end
	local key = Config.Weapons.Bow.Combo[step or 1]
	local anim = key and Config.Animations[key]
	if not anim then
		return
	end
	local spd = anim.Speed * (speedMult or 1)
	local rel = anim.StrikeAt
	local fx = newFx()
	if step ~= 3 then
		local rings = { { fx:mesh("RingTeeth", SKY), 1.15, 2.6, 5 } }
		if step == 2 then
			table.insert(rings, { fx:mesh("RingTeeth4", WHITE), 0.7, 3.8, -7 })
		end
		fx:run(rel + 0.22, spd, function(t)
			local g = gripOf(char)
			if not g then
				return true
			end
			local d = dirTo(char, target)
			for i, r in ipairs(rings) do
				local a = ramp(t, 0.04 + 0.04 * (i - 1), 0.14 + 0.04 * (i - 1))
				local dist, s = r[3], a * (1.45 - 0.45 * a)
				if t > rel then
					local k = ramp(t, rel, rel + 0.16)
					dist += 4 * k
					s = (1 + 0.9 * k) * (1 - ramp(t, rel + 0.05, rel + 0.18))
				end
				ringPut(r[1], at(g.Position + d * dist, look(d) * roll(t * r[4])), r[2] * s)
			end
		end)
		return
	end
	local bow, rec, shards = newBow(fx, true), newRecoil(fx), newShards(fx, 16, SKY, WHITE)
	local held = {}
	local lance = newArrow(fx, "lance", nil, nil, nil, 0.62)
	fx:run(rel + 0.62, spd, function(t)
		local d = held.d
		if not d or t < rel then
			d = dirTo(char, target)
			held.d = d
		end
		local nock, center, rot, bowPos = greatFrame(char, held, t, d, rel, 3.4, 24, 0.3)
		local scale = 0.55 * (1 - ramp(t, rel + 0.24, rel + 0.44))
		bow.update(center, rot, drawAmount(t, 0.2, 0.42, rel), ramp(t, 0.12, 0.36), scale, t <= rel and nock or nil,
			1 + 0.5 * math.exp(-((t - rel) / 0.05) ^ 2))
		lance.put(nock, d, t < rel and ramp(t, 0.22, 0.4) or 0)
		rec(t, rel, center, rot, 0.55)
		shards(t, rel + 0.24, center, rot, bowPos, 0.55)
	end)
end)

Remotes.ArrowFX.OnClientEvent:Connect(function(shooter: Player, from: Vector3, to: Vector3, travel: number, target: Model?, kind: string?, step: number?)
	local char = shooter.Character
	if kind ~= "Bow" or not char then
		return
	end
	local big = step == 3
	local start = partPos(char, "RightHand", from)
	local fx = newFx()
	local arrow = newArrow(fx, big and "lance" or (step == 2 and "barb" or "mini"), WHITE, SKY, BLUE, big and 0.62 or 0.95)
	local streak, streak2 = fx:block(SKY, 0.35), fx:block(BLUE, 0.6)
	local hit = newImpact(fx, WHITE, SKY, big and 0.95 or (step == 2 and 0.52 or 0.42))
	local cross = step == 2 and newImpact(fx, SKY, WHITE, 0.36) or nil
	local T = math.max(travel, 0.06)
	local len = arrow.len * arrow.s0
	local last, dir = to, unit(to - start)
	local struck = false
	fx:run(T + 0.45, 1, function(t)
		local tr = target and target.Parent and rootOf(target)
		local dest = tr and tr.Position or to
		if t < T then
			last = dest
			dir = unit(dest - start)
		end
		local k = clamp(t / T, 0, 1)
		local tip = start:Lerp(last, k)
		local fade = 1 - ramp(t, T, T + 0.1)
		arrow.put(tip - dir * len, dir, fade, 1 + 0.35 * sin(pi * k), t * (step == 2 and 22 or 9))
		local back = math.min((tip - start).Magnitude, (big and 9 or 5.5))
		rodPut(streak, tip - dir * (len * 0.6 + back), tip - dir * len * 0.6, big and 0.34 or 0.18, fade)
		rodPut(streak2, tip - dir * (len * 0.6 + back * 1.5), tip - dir * len * 0.6, big and 0.9 or 0.45, fade * 0.8)
		if target then
			local floorY = big and (ground(last)) or nil
			hit(t, T, last, dir, floorY)
			if cross then
				cross(t, T + 0.05, last + V(0, 0.9, 0), dir)
			end
			if t >= T and not struck then
				struck = true
				if shooter == player then
					shake(big and 0.35 or 0.1, 0.1)
				end
			end
		end
	end)
end)
end)()
