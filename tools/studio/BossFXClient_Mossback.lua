--!nonstrict
-- BOSS FX (user 2026-12-11): the effects of the ANCIENT MOSSBACK (Floor 1 boss, replaces the Grovewarden stag), designed in Blender
-- (Assets/Blender/scripts/boss1_beetle_fx.py) and rebuilt here from parts. Same remote + data as before (skill ids kept: they are the damage
-- patterns), only the look is new. The red telegraphs are made by the server (BossService); this script draws what happens when a move lands.
--   RootSwipe   {origin, dir}                      Antler Swipe: a moss-green crescent sweeps across with the head, leaf / petal chips fly off
--   SporeInhale {mouth, dur}                       pollen gathers round the head while the wings lift
--   SporeBreath {mouth, dir, length, half}         Spore Gust: 3 light arcs (one per wing beat), spore pods, petals and light streaks ride the cone
--   BloomBurst  {center, radius, y}                Antler Slam: 3 rings of antler tines erupt, double shockwave, flowers bloom along the rim
--   ThornLines  {origin, dirs, length, width, y}   Charge Lines: edge lines draw along each lane, antler thorns erupt outward, petals fly
--   Overgrowth  {center, radius, safe, safeR, y}   Bloom Storm: spore pods rain over the arena except the safe circles, giant flowers bloom in them
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Remote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("BossFX")
local V3 = Vector3.new
local PI, TAU = math.pi, math.pi * 2
local rad, sin, cos = math.rad, math.sin, math.cos

local folder = Instance.new("Folder")
folder.Name = "BossFX"
folder.Parent = workspace

local C_BARK = Color3.fromRGB(106, 69, 40)
local C_BARK2 = Color3.fromRGB(63, 42, 24)
local C_GLOW = Color3.fromRGB(125, 240, 74) -- moss light: the glowing lines
local C_MOSS = Color3.fromRGB(95, 200, 60)
local C_POLLEN = Color3.fromRGB(255, 212, 90)
local C_PINK = Color3.fromRGB(255, 122, 184)
local C_CREAM = Color3.fromRGB(255, 233, 192)
local C_LILAC = Color3.fromRGB(185, 140, 255)
local C_WHITE = Color3.fromRGB(255, 255, 255)
local PETALS = { C_PINK, C_CREAM, C_LILAC }
local GROUND_BELOW_MOUTH = 9.3 -- BossService.mouthPos is the root + 12 ahead + 2.5 up; root = floor + 6.8

local function smooth(x: number, a: number, b: number): number
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function lightFlash(at: Vector3, color: Color3, brightness: number, range: number, dur: number, delay: number?)
	task.delay(delay or 0, function()
		local a = Instance.new("Part")
		a.Anchored, a.CanCollide, a.CanQuery, a.CanTouch, a.CastShadow = true, false, false, false, false
		a.Transparency, a.Size, a.CFrame = 1, V3(0.2, 0.2, 0.2), CFrame.new(at)
		local l = Instance.new("PointLight")
		l.Color, l.Brightness, l.Range, l.Shadows = color, brightness, range, false
		l.Parent = a
		a.Parent = folder
		local t0 = os.clock()
		task.spawn(function()
			while os.clock() - t0 < dur do
				l.Brightness = brightness * (1 - (os.clock() - t0) / dur)
				RunService.Heartbeat:Wait()
			end
			a:Destroy()
		end)
	end)
end

local function newPart(size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, transparency: number?)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Transparency = transparency or 0
	return p
end

-- flat triangle from three points (two wedges)
local function triangle(parent: Instance, a: Vector3, b: Vector3, c: Vector3, color: Color3, material: Enum.Material?, thick: number)
	local ab, ac, bc = b - a, c - a, c - b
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
	local height = math.abs(ab:Dot(up))
	local function wedge(size: Vector3, cf: CFrame)
		local w = Instance.new("WedgePart")
		w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
		w.Material = material or Enum.Material.SmoothPlastic
		w.Color = color
		w.Size = size
		w.CFrame = cf
		w.Parent = parent
	end
	wedge(V3(thick, height, math.abs(ab:Dot(back))), CFrame.fromMatrix((a + b) / 2, right, up, back))
	wedge(V3(thick, height, math.abs(ac:Dot(back))), CFrame.fromMatrix((a + c) / 2, -right, up, -back))
end

-- ===== growing models (thorns, flowers): scaled round their base pivot
local growing = {} -- { m, t0, grow, life, s }
local function addGrowing(m: Model, delay: number, grow: number, life: number)
	m:ScaleTo(0.05)
	m.Parent = folder
	table.insert(growing, { m = m, t0 = os.clock() + delay, grow = grow, life = life, s = 0.05 })
end

local function pivotModel(base: Vector3)
	local m = Instance.new("Model")
	local pivot = newPart(V3(0.2, 0.2, 0.2), CFrame.new(base), C_BARK, nil, 1)
	pivot.Name = "Pivot"
	pivot.Parent = m
	m.PrimaryPart = pivot
	return m
end

-- an antler tine: bark body (two crossing triangles), a glowing moss vein up the middle, a glowing tip, a moss ring at the foot
local function thorn(base: Vector3, upDir: Vector3, h: number, w: number, tip: boolean, cross: boolean, delay: number, life: number)
	local m = pivotModel(base)
	local up = upDir.Unit
	local ref = math.abs(up.Y) > 0.9 and V3(1, 0, 0) or V3(0, 1, 0)
	local right = up:Cross(ref).Unit
	local fwd = right:Cross(up)
	local apex = base + up * h
	triangle(m, base - right * w / 2, base + right * w / 2, apex, C_BARK, Enum.Material.Slate, 0.3)
	if cross then
		triangle(m, base - fwd * w / 2, base + fwd * w / 2, apex, C_BARK2, Enum.Material.Slate, 0.3)
	end
	-- two small side tines (the antler look)
	for k, t in ipairs({ 0.38, 0.62 }) do
		local o = base + up * (h * t)
		local sgn = k == 1 and 1 or -1
		triangle(m, o - up * (h * 0.06), o + up * (h * 0.04), o + right * (sgn * w * 1.1) + up * (h * 0.22), C_BARK, Enum.Material.Slate, 0.22)
	end
	triangle(m, base - right * w * 0.12 + fwd * 0.05, base + right * w * 0.12 + fwd * 0.05, base + up * h * 0.92 + fwd * 0.05, C_GLOW, Enum.Material.Neon, 0.35)
	if cross then
		triangle(m, base - fwd * w * 0.12 + right * 0.05, base + fwd * w * 0.12 + right * 0.05, base + up * h * 0.92 + right * 0.05, C_GLOW, Enum.Material.Neon, 0.35)
	end
	local foot = newPart(V3(0.15, w * 2.0, w * 2.0), CFrame.new(base + V3(0, 0.12, 0)) * CFrame.Angles(0, 0, rad(90)), C_GLOW, Enum.Material.Neon, 0.4)
	foot.Shape = Enum.PartType.Cylinder
	foot.Parent = m
	if tip then
		local t = newPart(V3(0.9, 0.9, 0.9), CFrame.new(apex), C_GLOW, Enum.Material.Neon)
		t.Shape = Enum.PartType.Ball
		t.Parent = m
	end
	addGrowing(m, delay, 0.16, life)
	return m
end

-- a flower: gold centre + petals that open from upright to flat (grown by ScaleTo like the thorns)
local function flower(base: Vector3, size: number, petals: number, delay: number, life: number, seed: number)
	local m = pivotModel(base)
	local c = newPart(V3(1, 1, 1) * size * 0.55, CFrame.new(base + V3(0, size * 0.5, 0)), C_POLLEN, Enum.Material.Neon)
	c.Shape = Enum.PartType.Ball
	c.Parent = m
	for k = 1, petals do
		local a = TAU * k / petals + seed
		local out = V3(cos(a), 0, sin(a))
		local p = newPart(V3(size * 1.5, size * 0.28, size * 0.75), CFrame.lookAt(base + out * size * 0.95 + V3(0, size * 0.55, 0), base + out * size * 2 + V3(0, size * 1.0, 0)), PETALS[(k + seed) % 3 + 1], Enum.Material.Neon)
		p.Shape = Enum.PartType.Ball
		p.Parent = m
	end
	addGrowing(m, delay, 0.3, life)
	return m
end

-- ===== tracks: one Heartbeat loop moves every short-lived part of every effect
local tracks = {} -- { t0, dur, step(u), done }
local function addTrack(delay: number, dur: number, step, done)
	table.insert(tracks, { t0 = os.clock() + delay, dur = dur, step = step, done = done, started = false })
end

RunService.Heartbeat:Connect(function()
	local now = os.clock()
	for i = #growing, 1, -1 do
		local g = growing[i]
		local age = now - g.t0
		local s
		if age < 0 then
			s = 0.05
		elseif age < g.grow then
			local k = age / g.grow
			s = 0.05 + 0.95 * (1 - (1 - k) ^ 2)
		elseif age < g.life then
			s = 1
		elseif age < g.life + 0.4 then
			s = math.max(0.05, 1 - (age - g.life) / 0.4)
		else
			g.m:Destroy()
			table.remove(growing, i)
			continue
		end
		if math.abs(s - g.s) > 0.02 then
			g.m:ScaleTo(s)
			g.s = s
		end
	end
	for i = #tracks, 1, -1 do
		local t = tracks[i]
		local age = now - t.t0
		if age >= 0 then
			local u = math.min(1, age / t.dur)
			local ok, err = pcall(t.step, u)
			if not ok then
				warn("[BossFX] track: " .. tostring(err))
				u = 1
			end
			if u >= 1 then
				if t.done then
					t.done()
				end
				table.remove(tracks, i)
			end
		end
	end
end)

-- a small part that flies on a ballistic path and shrinks away
local function fly(part: BasePart, delay: number, p0: Vector3, vel: Vector3, grav: number, spin: Vector3, life: number)
	local size0 = part.Size
	addTrack(delay, life, function(u)
		local t = u * life
		if part.Parent == nil then
			part.Parent = folder
		end
		local s = smooth(u, 0, 0.12) * (1 - smooth(u, 0.65, 1))
		part.Size = size0 * math.max(s, 0.001)
		part.CFrame = CFrame.new(p0 + vel * t + V3(0, -0.5 * grav * t * t, 0)) * CFrame.Angles(spin.X * t, spin.Y * t, spin.Z * t)
	end, function()
		part:Destroy()
	end)
end

local function petal(color: Color3, scale: number)
	local p = newPart(V3(1.4, 0.7, 0.25) * scale, CFrame.new(), color, Enum.Material.Neon)
	p.Shape = Enum.PartType.Ball
	return p
end

local function pod(color: Color3, d: number)
	local p = newPart(V3(1, 1, 1) * d, CFrame.new(), color, Enum.Material.Neon)
	p.Shape = Enum.PartType.Ball
	return p
end

local function fadeAway(list: { BasePart }, t: number, grow: number?)
	local t0 = os.clock()
	task.spawn(function()
		while os.clock() - t0 < t do
			local k = (os.clock() - t0) / t
			for _, p in ipairs(list) do
				if p.Parent then
					p.Transparency = k
					if grow then
						p.Size = p:GetAttribute("S0") * (1 + grow * k)
					end
				end
			end
			RunService.Heartbeat:Wait()
		end
		for _, p in ipairs(list) do
			p:Destroy()
		end
	end)
end

local function disc(center: Vector3, y: number, radius: number, color: Color3, transparency: number, thick: number?)
	local p = newPart(V3(thick or 0.3, radius * 2, radius * 2), CFrame.new(center.X, y, center.Z) * CFrame.Angles(0, 0, rad(90)), color, Enum.Material.Neon, transparency)
	p.Shape = Enum.PartType.Cylinder
	p:SetAttribute("S0", p.Size)
	p.Parent = folder
	return p
end

local function expandingDisc(center: Vector3, y: number, r0: number, r1: number, dur: number, color: Color3, tr0: number, delay: number?)
	task.delay(delay or 0, function()
		local r = disc(center, y, r0, color, tr0, 0.3)
		local t0 = os.clock()
		task.spawn(function()
			while os.clock() - t0 < dur do
				local q = (os.clock() - t0) / dur
				local rr = r0 + (r1 - r0) * q
				r.Size = V3(0.3, rr * 2, rr * 2)
				r.Transparency = tr0 + (1 - tr0) * q
				RunService.Heartbeat:Wait()
			end
			r:Destroy()
		end)
	end)
end

local function burstEmitter(at: Vector3, color: Color3, n: number, speed: number, size: number)
	local a = newPart(V3(0.2, 0.2, 0.2), CFrame.new(at), color, nil, 1)
	local pe = Instance.new("ParticleEmitter")
	pe.Color = ColorSequence.new(color)
	pe.LightEmission = 1
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, 0) })
	pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) })
	pe.Lifetime = NumberRange.new(0.5, 0.9)
	pe.Speed = NumberRange.new(speed * 0.6, speed)
	pe.SpreadAngle = Vector2.new(180, 180)
	pe.Drag = 3
	pe.Rate = 0
	pe.Parent = a
	a.Parent = folder
	pe:Emit(n)
	task.delay(1.2, function()
		a:Destroy()
	end)
end

-- ===================================================================== Antler Swipe: a crescent sweeps across in front of the head
local FX = {}
FX.RootSwipe = function(d)
	local dir = V3(d.dir.X, 0, d.dir.Z).Unit
	local left = V3(0, 1, 0):Cross(dir).Unit -- the head winds up to its left, then sweeps right
	local pivot = d.origin + dir * 5.0 + V3(0, 3.2, 0)
	local R, N = 10.0, 16
	local function at(a: number)
		return pivot + dir * (cos(a) * R) + left * (sin(a) * R)
	end
	local parts = {}
	for i = 0, N - 1 do
		local a0 = rad(48 - 100 * i / N)
		local a1 = rad(48 - 100 * (i + 1) / N)
		local p0, p1 = at(a0), at(a1)
		local w = 0.25 + 1.5 * (i / N) ^ 0.8 -- thin tail, thick leading edge
		local len = (p1 - p0).Magnitude + 0.25
		local cf = CFrame.lookAt((p0 + p1) / 2, p1)
		local glow = newPart(V3(w, 0.35, len), cf, C_GLOW, Enum.Material.Neon, 0.05)
		local bark = newPart(V3(w * 1.5, 0.4, len), cf * CFrame.new(0, -0.22, 0), C_BARK, Enum.Material.Slate, 0)
		for _, p in ipairs({ glow, bark }) do
			p:SetAttribute("S0", p.Size)
			p.Transparency = 1
			p.Parent = folder
			table.insert(parts, p)
		end
		local t1 = os.clock()
		task.delay(i * 0.011, function()
			glow.Transparency, bark.Transparency = 0.05, 0
			task.delay(0.22, function()
				fadeAway({ glow, bark }, 0.2, 0.1)
			end)
		end)
	end
	for i = 1, 12 do
		local a = rad(48 - 100 * i / 12)
		local out = (at(a) - pivot).Unit
		local side = out:Cross(V3(0, 1, 0)) * (math.random() * 3 - 1.5)
		local pt = petal(PETALS[i % 3 + 1], 1.1)
		fly(pt, i * 0.011, at(a), out * (4 + math.random() * 6) + side + V3(0, 2, 0), 9, V3(math.random() * 8 - 4, math.random() * 8 - 4, math.random() * 8 - 4), 0.55)
	end
	burstEmitter(at(rad(-20)), C_POLLEN, 14, 16, 0.4)
end

-- ===================================================================== Spore Gust
FX.SporeInhale = function(d)
	local a = newPart(V3(14, 14, 14), CFrame.new(d.mouth), C_POLLEN, nil, 1)
	local pe = Instance.new("ParticleEmitter")
	pe.Shape = Enum.ParticleEmitterShape.Sphere
	pe.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	pe.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	pe.Color = ColorSequence.new(C_POLLEN, C_GLOW)
	pe.LightEmission = 1
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0.1) })
	pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.3, 0), NumberSequenceKeypoint.new(1, 1) })
	pe.Lifetime = NumberRange.new(1.2, 1.8)
	pe.Speed = NumberRange.new(5, 8)
	pe.Rate = 18
	pe.Parent = a
	a.Parent = folder
	task.delay(math.max(0.5, d.dur - 0.2), function()
		pe.Enabled = false
		task.delay(2, function()
			a:Destroy()
		end)
	end)
end

FX.SporeBreath = function(d)
	local dir = V3(d.dir.X, 0, d.dir.Z).Unit
	local L, half = d.length, rad(d.half)
	local gy = d.mouth.Y - GROUND_BELOW_MOUTH
	local o = V3(d.mouth.X, gy, d.mouth.Z)
	local function rot(a: number) -- the direction `a` radians left of the cone axis
		return CFrame.Angles(0, a, 0):VectorToWorldSpace(dir)
	end
	local rng = Random.new(os.clock() * 1000)
	local backStart = V3(o.X, gy + 9.4, o.Z) - dir * 15 -- the spores leave from above the beetle's back
	for b = 0, 2 do
		local t0 = b * 0.42
		-- two glowing light arcs per wing beat, sweeping out over the cone
		for _, cfg in ipairs({ { C_GLOW, 1.0, 0.0 }, { C_POLLEN, 0.6, 0.08 } }) do
			local segs = {}
			local N = 16
			for k = 1, N do
				segs[k] = newPart(V3(0.9, 0.9, 1), CFrame.new(), cfg[1], Enum.Material.Neon)
			end
			local dur = 0.72
			addTrack(t0 + cfg[3], dur, function(u)
				local r = 3 + (L - 3) * u ^ 0.75
				local g = smooth(u, 0, 0.08) * (1 - smooth(u, 0.6, 1)) * cfg[2]
				local zH = gy + 3.4 + (0.9 - 3.4) * u
				for k = 1, N do
					local a = -half + 2 * half * (k - 0.5) / N
					local p = segs[k]
					if p.Parent == nil then
						p.Parent = folder
					end
					local pos = V3(o.X, zH, o.Z) + rot(a) * r
					local tang = CFrame.Angles(0, a, 0):VectorToWorldSpace(dir):Cross(V3(0, 1, 0))
					local chord = 2 * r * math.sin(half / N) + 0.5
					p.Size = V3(math.max(0.01, 1.1 * g), math.max(0.01, 1.1 * g), chord)
					p.CFrame = CFrame.lookAt(pos, pos + tang)
				end
			end, function()
				for _, p in ipairs(segs) do
					p:Destroy()
				end
			end)
		end
		-- spore pods ride the cone
		for j = 1, 15 do
			local th = (rng:NextNumber() * 2 - 1) * half * (0.4 + 0.6 * math.sqrt(rng:NextNumber()))
			local dist = 0.2 * L + rng:NextNumber() * 0.77 * L
			local dur = 0.75 + dist / L * 0.6
			local ph = rng:NextNumber() * TAU
			local pd = pod(j % 3 == 0 and C_POLLEN or C_GLOW, 1.5 + rng:NextNumber() * 1.3)
			local d0 = rot(th)
			local size0 = pd.Size
			addTrack(t0 + rng:NextNumber() * 0.12, dur, function(u)
				if pd.Parent == nil then
					pd.Parent = folder
				end
				local e = 1 - (1 - u) ^ 1.6
				local pos = backStart + (V3(o.X, 0, o.Z) - V3(backStart.X, 0, backStart.Z)) * math.min(1, e * 1.2) * 0 + d0 * (dist * e) + V3(0, (gy + 9.4 + (gy + 1.8 - (gy + 9.4)) * u ^ 0.7) - backStart.Y, 0)
				pos = V3(o.X, 0, o.Z) + d0 * (dist * e) + V3(0, gy + 9.4 + (1.8 - 9.4) * u ^ 0.7 + 1.4 * sin(u * 7 + ph), 0)
				local s = smooth(u, 0, 0.12) * (1 - smooth(u, 0.78, 1))
				pd.Size = size0 * math.max(s, 0.001)
				pd.CFrame = CFrame.new(pos) * CFrame.Angles(u * 3, u * 2, 0)
			end, function()
				pd:Destroy()
			end)
		end
		for j = 1, 8 do -- petals tumbling on the wind
			local th = (rng:NextNumber() * 2 - 1) * half * 0.9
			local dist = 0.15 * L + rng:NextNumber() * 0.7 * L
			local dur = 1.0 + dist / L * 0.9
			local pt = petal(PETALS[j % 3 + 1], 1.4)
			local d0 = rot(th)
			local size0 = pt.Size
			local sp = V3(rng:NextNumber() * 10 - 5, rng:NextNumber() * 10 - 5, rng:NextNumber() * 10 - 5)
			local ph = rng:NextNumber() * TAU
			addTrack(t0 + 0.05 + rng:NextNumber() * 0.15, dur, function(u)
				if pt.Parent == nil then
					pt.Parent = folder
				end
				local pos = V3(o.X, 0, o.Z) + d0 * (dist * (1 - (1 - u) ^ 1.4)) + V3(0, gy + 9.0 + (1.6 - 9.0) * u + 1.5 * sin(u * 9 + ph), 0)
				local s = smooth(u, 0, 0.1) * (1 - smooth(u, 0.8, 1))
				pt.Size = size0 * math.max(s, 0.001)
				pt.CFrame = CFrame.new(pos) * CFrame.Angles(sp.X * u, sp.Y * u, sp.Z * u)
			end, function()
				pt:Destroy()
			end)
		end
		for j = 1, 6 do -- light streaks that follow the flow lines
			local th = -half * 0.85 + 2 * half * 0.85 * (j - 1 + rng:NextNumber() * 0.5) / 6
			local d0 = rot(th)
			local hz = 2.5 + rng:NextNumber() * 3.5
			local st = newPart(V3(0.5, 0.5, 7), CFrame.new(), j % 2 == 0 and C_POLLEN or C_GLOW, Enum.Material.Neon)
			addTrack(t0 + rng:NextNumber() * 0.1, 0.65, function(u)
				if st.Parent == nil then
					st.Parent = folder
				end
				local dd = 5 + (L * 0.95 - 5) * u ^ 0.8
				local s = smooth(u, 0, 0.12) * (1 - smooth(u, 0.6, 1))
				st.Size = V3(0.5, 0.5, 8 * math.max(s, 0.001))
				local pos = V3(o.X, gy + hz, o.Z) + d0 * dd
				st.CFrame = CFrame.lookAt(pos, pos + d0)
			end, function()
				st:Destroy()
			end)
		end
	end
	lightFlash(d.mouth + dir * 8, C_GLOW, 3, 40, 1.4)
end

-- ===================================================================== Antler Slam
FX.BloomBurst = function(d)
	local c, y, R = d.center, d.y, d.radius
	local base = V3(c.X, y, c.Z)
	local rng = Random.new(os.clock() * 1000)
	for ri, ring in ipairs({ { 0.33, 7 }, { 0.67, 11 }, { 0.96, 16 } }) do -- three rings of antler tines erupt outward
		for k = 0, ring[2] - 1 do
			local a = TAU * (k + rng:NextNumber() * 0.5 - 0.25) / ring[2] + ri * 0.3
			local out = V3(cos(a), 0, sin(a))
			thorn(base + out * (R * ring[1]), out * 0.3 + V3(0, 1, 0), 6.5 + rng:NextNumber() * 3.5 + ri * 0.6, 2.4 + rng:NextNumber() * 0.9, true, true, 0.02 + (ri - 1) * 0.06 + rng:NextNumber() * 0.05, 1.2 + ri * 0.12)
		end
	end
	-- double shockwave
	expandingDisc(base, y + 0.25, 2, R * 1.05, 0.55, C_GLOW, 0.2)
	expandingDisc(base, y + 0.3, 2, R * 0.85, 0.5, C_POLLEN, 0.25, 0.1)
	local ring = disc(base, y + 0.2, R * 0.35, C_CREAM, 0.4, 0.25)
	fadeAway({ ring }, 0.7, 2.0)
	burstEmitter(base + V3(0, 2, 0), C_POLLEN, 36, 38, 0.8)
	lightFlash(base + V3(0, 4, 0), C_GLOW, 6, 70, 1.1)
	-- pollen lifts off the broken ground
	for k = 1, 18 do
		local a, rr = rng:NextNumber() * TAU, 3 + rng:NextNumber() * (R - 3)
		task.delay(rng:NextNumber() * 0.2, burstEmitter, base + V3(cos(a) * rr, 0.8, sin(a) * rr), k % 2 == 0 and C_POLLEN or C_GLOW, 5, 14, 0.5)
	end
	-- flowers bloom along the rim afterwards
	for k = 0, 11 do
		local a = TAU * k / 12 + 0.2
		flower(base + V3(cos(a), 0, sin(a)) * (R * 0.98), 2.1, 6, 0.55 + (k % 3) * 0.05, 1.6, k)
	end
end

-- ===================================================================== Charge Lines
FX.ThornLines = function(d)
	local rows = math.floor(d.length / 4)
	local rng = Random.new(os.clock() * 1000)
	for li, dir in ipairs(d.dirs) do
		local side = V3(dir.Z, 0, -dir.X)
		local o = V3(d.origin.X, d.y + 0.15, d.origin.Z)
		local delay0 = (li - 1) % 3 * 0.04
		-- glowing edge lines + a faint inner strip along the whole lane
		for _, sgn in ipairs({ -1, 1 }) do
			local e = newPart(V3(0.5, 0.35, d.length), CFrame.lookAt(o + side * (sgn * d.width / 2) + dir * d.length / 2, o + side * (sgn * d.width / 2) + dir * d.length), C_GLOW, Enum.Material.Neon, 0.1)
			e:SetAttribute("S0", e.Size)
			e.Parent = folder
			fadeAway({ e }, 1.8)
		end
		local inner = newPart(V3(d.width * 0.5, 0.2, d.length), CFrame.lookAt(o + dir * d.length / 2, o + dir * d.length), C_POLLEN, Enum.Material.Neon, 0.6)
		inner:SetAttribute("S0", inner.Size)
		inner.Parent = folder
		fadeAway({ inner }, 1.8)
		for k = 0, 5 do
			lightFlash(o + dir * (d.length * (k + 0.5) / 6) + V3(0, 5, 0), k % 2 == 0 and C_GLOW or C_POLLEN, 3, 24, 1.6, delay0 + (k / 6) * 0.3)
		end
		for j = 0, rows - 1 do
			local along = d.length * (j + 0.5) / rows
			local lateral = d.width * 0.3 * ((j % 2 == 0) and 1 or -1) * (0.5 + rng:NextNumber() * 0.5)
			thorn(V3(d.origin.X, d.y, d.origin.Z) + dir * along + side * lateral, dir * 0.3 + V3(0, 1, 0), 8 + (j % 3) * 1.2, 3.0 + rng:NextNumber() * 0.8, true, true, delay0 + j * 0.05, 1.6)
			if j % 3 == 0 then
				task.delay(delay0 + j * 0.05, burstEmitter, o + dir * along, C_POLLEN, 8, 18, 0.5)
			end
		end
		-- petals fling out of the lane
		for j = 1, 10 do
			local along = d.length * rng:NextNumber()
			local pt = petal(PETALS[j % 3 + 1], 1.3)
			local sgn = j % 2 == 0 and 1 or -1
			fly(pt, delay0 + along / d.length * 0.6, o + dir * along + V3(0, 1, 0), side * (sgn * (3 + rng:NextNumber() * 4)) + V3(0, 7, 0), 14, V3(rng:NextNumber() * 8 - 4, rng:NextNumber() * 8 - 4, rng:NextNumber() * 8 - 4), 0.9)
		end
	end
end

-- ===================================================================== Bloom Storm
FX.Overgrowth = function(d)
	local c = V3(d.center.X, d.y, d.center.Z)
	local rng = Random.new(os.clock() * 1000)
	-- the safe circles: a giant flower blooms in each one and a white wave runs out of it
	for _, s2 in ipairs(d.safe) do
		local at = V3(s2.X, d.y, s2.Z)
		flower(at, d.safeR * 0.42, 9, 0.0, 2.6, math.floor(s2.X) % 7)
		local ringW = disc(at, d.y + 0.3, d.safeR, C_WHITE, 0.2, 0.3)
		fadeAway({ ringW }, 1.8)
		expandingDisc(at, d.y + 0.35, d.safeR, d.safeR * 1.6, 0.6, C_WHITE, 0.3, 0.1)
		lightFlash(V3(s2.X, d.y + 3, s2.Z), C_WHITE, 3, 24, 1.6)
		for k = 1, 8 do
			local a = rng:NextNumber() * TAU
			local pt = petal(PETALS[k % 3 + 1], 1.5)
			fly(pt, 0.1 + (k % 3) * 0.05, at + V3(0, 1.5, 0), V3(cos(a) * 6, 14, sin(a) * 6), 22, V3(rng:NextNumber() * 8 - 4, rng:NextNumber() * 8 - 4, rng:NextNumber() * 8 - 4), 1.2)
		end
	end
	-- spore pods rain over everything else
	local n, tries = 0, 0
	while n < 90 and tries < 1000 do
		tries += 1
		local a = rng:NextNumber() * TAU
		local r = math.sqrt(rng:NextNumber()) * (d.radius - 2)
		local p = c + V3(cos(a) * r, 0, sin(a) * r)
		local ok = r > 6
		for _, s in ipairs(d.safe) do
			if (V3(p.X, 0, p.Z) - V3(s.X, 0, s.Z)).Magnitude < d.safeR + 2.5 then
				ok = false
				break
			end
		end
		if ok then
			n += 1
			local t0 = rng:NextNumber() * 0.9
			local fall = 0.28 + rng:NextNumber() * 0.12
			local pd = pod(n % 3 == 0 and C_POLLEN or C_GLOW, 1.8 + rng:NextNumber() * 1.4)
			local trail = newPart(V3(0.4, 0.4, 9), CFrame.new(), C_GLOW, Enum.Material.Neon, 0.2)
			local size0 = pd.Size
			addTrack(t0, fall, function(u)
				if pd.Parent == nil then
					pd.Parent = folder
					trail.Parent = folder
				end
				local z = 46 * (1 - u ^ 1.8) + 1
				pd.CFrame = CFrame.new(p + V3(0, z, 0)) * CFrame.Angles(u * 4, u * 2, 0)
				trail.CFrame = CFrame.lookAt(p + V3(0, z + 4.5, 0), p + V3(0, z + 9, 0))
				trail.Transparency = 0.2 + 0.8 * smooth(u, 0.85, 1)
			end, function()
				pd:Destroy()
				trail:Destroy()
				-- landing: a small ring and a puff of pollen
				expandingDisc(p, d.y + 0.2, 0.6, 5.5, 0.3, C_POLLEN, 0.2)
				if n % 4 == 0 then
					burstEmitter(p + V3(0, 0.8, 0), C_GLOW, 5, 12, 0.5)
				end
			end)
		end
	end
	lightFlash(c + V3(0, 14, 0), C_GLOW, 5, 140, 1.4, 0.3)
	-- the arena-wide pulse
	expandingDisc(c, d.y + 0.25, 6, d.radius, 0.7, C_GLOW, 0.35, 0.95)
	expandingDisc(c, d.y + 0.35, 6, d.radius * 0.9, 0.6, C_POLLEN, 0.4, 1.1)
end

Remote.OnClientEvent:Connect(function(kind: string, data)
	local f = FX[kind]
	if f and type(data) == "table" then
		local ok, err = pcall(f, data)
		if not ok then
			warn("[BossFX] " .. kind .. ": " .. tostring(err))
		end
	end
end)
