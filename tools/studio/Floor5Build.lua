-- Floor5Build: puts Floor 5 "Cinder Depths" (A+B mix, 2026-12-07) into Workspace.Map.Floor5.
-- Lives in the place as ServerStorage.WorldGen.Floor5Build; run in Edit mode: require(it:Clone()).Shift() once, then .Build()
-- Needs ServerStorage.WorldGen.CinderKit (imported kit model) and .CinderLayout (StringValue, cinder_export.py).
-- Ground = Terrain ash; the small lava pools = Terrain CrackedLava (LavaService burns whoever stands in it).
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local T = workspace.Terrain

local M = {}
local S = 2.85
local EDGE, HW, HL = 76, 156, 286
local TOP = 30
local OLD_NORTH = 5860.9 -- north end of the flat placeholder
local C = Vector3.new(0, TOP, 5288.9 + EDGE + HL) -- floor centre, walking height
local SHIFT = 152
local RIVER_HALF = 6 -- studs; one winding stream, centre line = layout.river (user 2026-12-07)
local LAVA_Y, POOL_Y = 28.4, 29.4

local FOLDER = {
	BushS = "Nature", BushL = "Nature", FireMushrooms = "Nature", ObsidianShards = "Nature",
	DryGrass = "GroundCover", FireFlowers = "GroundCover", RockS = "GroundCover",
	PeaksS = "Mountains", PeaksM = "Mountains", PeaksL = "Mountains", Camp = "Camp",
}
local NO_FADE = { Camp = true, StoneBridge = true, PeaksS = true, PeaksM = true, PeaksL = true, Volcano = true, LavaChannel = true,
	LavaPoolS = true, LavaPoolL = true, LavaVent = true, RockL = true, BasaltColumns = true, CharredLog = true, OreCart = true,
	CratesBarrel = true, IngotStack = true, Brazier = true, LanternPost = true, RuneStone = true }
local NO_SHADOW = { DryGrass = true, FireFlowers = true, FireMushrooms = true, BushS = true, BushL = true, RockS = true }
local TRUNK = { EmberTreeX1 = 0.4, EmberTreeX2 = 0.8, FlameTreeX1 = 0.4, PlumTreeX1 = 0.4, PlumTreeX2 = 0.8, AshTreeX1 = 0.4,
	CharredTree = 0.4 }
local STONY = { RockL = true, BasaltColumns = true, ObsidianShards = true } -- block these from knee-and-a-half height
local FLAT_R = { MineEntrance = 24, MineHoist = 16, ForgeGate = 44, ForgeWall = 22, ForgeWallBroken = 22, GiantAnvil = 28,
	Crucible = 22, Furnace = 13, BrokenPillar = 11, LavaFall = 20, LavaVent = 7, ChainPosts = 16, OreCart = 8, StoneBridge = 20,
	Brazier = 5, ForgeBanner = 4, LanternPost = 4, RuneStone = 5, CratesBarrel = 7, IngotStack = 6, LavaChannel = 14 }
local POOL_R = { LavaPoolS = 2.0, LavaPoolL = 3.8 }

local function box(cx, cy, sx, sy, h, yaw) return { cx, cy, sx, sy, h, yaw or 0 } end
local function cyl(cx, cy, r, h) return { cx, cy, r, h, cyl = true } end

local function sstep(a, b, x)
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- every lava pool / fall basin / forge channel, from the layout
local function lavaSpots(data)
	local pools, channels = {}, {}
	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local x, z, s = C.X + e[2], C.Z + e[3], e[5]
		if POOL_R[name] then
			table.insert(pools, { x, z, POOL_R[name] * S * s })
		elseif name == "LavaFall" then
			local p = (CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(e[6]), 0)):PointToWorldSpace(Vector3.new(0, 0, -5.4 * S * s))
			table.insert(pools, { p.X, p.Z, 2.6 * S * s })
		elseif name == "LavaChannel" then
			table.insert(channels, { x, z })
		end
	end
	return pools, channels
end

local function makeField(data)
	local pools, channels = lavaSpots(data)
	local fixed, plateaus = {}, {}
	local LEVEL = { StoneBridge = true, ForgeGate = true, ForgeWall = true, ForgeWallBroken = true, LavaFall = true,
		LavaChannel = true, LavaPoolS = true, LavaPoolL = true }
	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local r = FLAT_R[name] or (POOL_R[name] and POOL_R[name] * S + 5)
		if r then
			table.insert(LEVEL[name] and fixed or plateaus, { C.X + e[2], C.Z + e[3], r * e[5] })
		end
		if name == "Camp" then
			table.insert(fixed, { C.X + e[2], C.Z + e[3], 40 })
		end
	end
	for _, p in data.patches do
		table.insert(plateaus, { C.X + p[1], C.Z + p[2], 17 })
	end
	local roads = {}
	for _, list in { data.trail, data.side } do
		for i = 1, #list - 1 do
			local a, b = list[i], list[i + 1]
			table.insert(roads, { C.X + a[1], C.Z + a[2], C.X + b[1], C.Z + b[2] })
		end
	end
	local function trailDist(x, z)
		local best = 1e9
		for _, r in roads do
			if math.abs(r[2] - z) < 60 then
				local dx, dz = r[3] - r[1], r[4] - r[2]
				local t = math.clamp(((x - r[1]) * dx + (z - r[2]) * dz) / math.max(1e-6, dx * dx + dz * dz), 0, 1)
				best = math.min(best, math.sqrt((x - r[1] - dx * t) ^ 2 + (z - r[2] - dz * t) ^ 2))
			end
		end
		return best
	end
	local stream = {}
	for i = 1, #data.river - 1 do
		local a, b = data.river[i], data.river[i + 1]
		table.insert(stream, { C.X + a[1], C.Z + a[2], C.X + b[1], C.Z + b[2] })
	end
	local function riverDist(x, z)
		local best = 1e9
		if math.abs(x) <= HW + 2 then
			for _, r in stream do
				if math.abs(r[2] - z) < 60 then
					local dx, dz = r[3] - r[1], r[4] - r[2]
					local t = math.clamp(((x - r[1]) * dx + (z - r[2]) * dz) / math.max(1e-6, dx * dx + dz * dz), 0, 1)
					best = math.min(best, math.sqrt((x - r[1] - dx * t) ^ 2 + (z - r[2] - dz * t) ^ 2))
				end
			end
		end
		return best
	end
	-- surface height of the lava at (x, z), or nil when it is solid ground
	local function lavaAt(x, z)
		if riverDist(x, z) < RIVER_HALF then
			return LAVA_Y
		end
		for _, p in pools do
			if (x - p[1]) ^ 2 + (z - p[2]) ^ 2 < p[3] ^ 2 then
				return POOL_Y
			end
		end
		for _, c in channels do
			if math.abs(x - c[1]) < 1.5 and math.abs(z - c[2]) < 11 then
				return POOL_Y
			end
		end
		return nil
	end
	local relief = require(game.ServerStorage.WorldGen.Relief:Clone())({
		base = TOP, amp = 9, sx = 9.3, sz = 1.7, fixed = fixed, plateaus = plateaus,
		soft = function(x, z)
			return math.min(sstep(9, 24, trailDist(x, z)), sstep(14, 40, HL - math.abs(z - C.Z)), sstep(10, 24, riverDist(x, z)))
		end,
		hard = function(x, z)
			return math.min(sstep(9, 17, trailDist(x, z)), sstep(10, 30, HL - math.abs(z - C.Z)), sstep(10, 18, riverDist(x, z)))
		end,
	})
	local function height(x, z)
		local rd = riverDist(x, z)
		if rd < 10 then -- river banks
			return LAVA_Y + (TOP - LAVA_Y) * sstep(RIVER_HALF, 10, rd)
		end
		return relief(x, z)
	end
	return height, trailDist, lavaAt, riverDist, pools, channels
end

local function setColours()
	T:SetMaterialColor(Enum.Material.Asphalt, Color3.fromRGB(94, 74, 74)) -- ash
	T:SetMaterialColor(Enum.Material.Limestone, Color3.fromRGB(138, 114, 104)) -- trail
	T:SetMaterialColor(Enum.Material.Basalt, Color3.fromRGB(58, 42, 48)) -- scorched camp patches + banks
	T:SetMaterialColor(Enum.Material.CrackedLava, Color3.fromRGB(255, 104, 20))
end

local function buildTerrain(data, height, trailDist, lavaAt, riverDist)
	local X0, X1 = -256, 256
	local Z0 = math.floor((C.Z - HL - EDGE) / 4) * 4
	local Z1 = math.ceil((C.Z + HL + EDGE) / 4) * 4
	T:FillBlock(CFrame.new(0, 28, (Z0 + Z1) / 2), Vector3.new(X1 - X0, 24, Z1 - Z0), Enum.Material.Air)
	local Y0, NY = 16, 7
	for z0 = Z0, Z1 - 1, 64 do
		local z1 = math.min(z0 + 64, Z1)
		local nx, nz = (X1 - X0) / 4, (z1 - z0) / 4
		local mats, occ = {}, {}
		for i = 1, nx do
			mats[i], occ[i] = {}, {}
			for j = 1, NY do
				mats[i][j], occ[i][j] = table.create(nz, Enum.Material.Air), table.create(nz, 0)
			end
			for k = 1, nz do
				local x, z = X0 + (i - 0.5) * 4, z0 + (k - 0.5) * 4
				local dzEnd = math.abs(z - C.Z) - HL
				if dzEnd <= EDGE + 2 then -- + 2: the last voxel row must reach the bridge
					local lava = dzEnd <= 0 and lavaAt(x, z)
					local h = lava
					if not h then
						h = 0
						for a = -1, 1, 2 do
							for b = -1, 1, 2 do
								h += height(x + a, z + b)
							end
						end
						h /= 4
					end
					local top = Enum.Material.Asphalt
					if lava then
						top = Enum.Material.CrackedLava
					elseif riverDist(x, z) < 10 then
						top = Enum.Material.Basalt
					elseif trailDist(x, z) < 8.5 or (dzEnd > 0 and math.abs(x) < 10) then
						top = Enum.Material.Limestone
					else
						for _, p in data.patches do
							local dx, dz = x - C.X - p[1], z - C.Z - p[2]
							if dx * dx + dz * dz < (13.5 + 2.5 * math.noise(x / 7, z / 7, 1.7)) ^ 2 then
								top = Enum.Material.Basalt
								break
							end
						end
					end
					local N = h - 2
					for j = 1, NY do
						local base = Y0 + (j - 1) * 4
						local o = math.clamp((N - base) / 4, 0, 1)
						if o > 0.03 then
							mats[i][j][k] = (base + 4 >= N - 2) and top or Enum.Material.Asphalt
							occ[i][j][k] = o
						end
					end
				end
			end
		end
		T:WriteVoxels(Region3.new(Vector3.new(X0, Y0, z0), Vector3.new(X1, Y0 + NY * 4, z1)), 4, mats, occ)
		task.wait()
	end
end

local folders = {}
local function folder(name)
	local f = folders[name]
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f:SetAttribute("PlaceGroup", "B")
		f.Parent = workspace.Map.Floor5
		folders[name] = f
	end
	return f
end

local function solid(parent, name, cf, size, shape)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Transparency = 1
	p.CastShadow = false
	p.CanTouch = false
	if shape == "cyl" then
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(size.Y, size.X, size.Z)
		p.CFrame = cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		p.Size = size
		p.CFrame = cf
	end
	p.Parent = parent
	return p
end

local function addCollider(parent, base, c, s)
	local sink = 3
	if c.cyl then
		local h = c[4] * S * s + sink
		local d = c[3] * 2 * S * s
		return solid(parent, "Col", base * CFrame.new(-c[1] * S * s, h / 2 - sink, c[2] * S * s), Vector3.new(d, h, d), "cyl")
	end
	local h = c[5] * S * s + sink
	return solid(parent, "Col", base * CFrame.new(-c[1] * S * s, h / 2 - sink, c[2] * S * s) * CFrame.Angles(0, c[6], 0),
		Vector3.new(c[3] * S * s, h, c[4] * S * s))
end

-- anti-climb standard (user 2026-12-07): every tall thing = straight walls 5 m (14 studs) or more, no steps
local function wallsFor(data, name, s)
	if name == "Volcano" then -- small volcano: one round wall about as wide as its foot
		return { cyl(0, 0, 28, math.max(5, 30 * s) / s) }
	end
	if TRUNK[name] then
		return { cyl(0, 0, TRUNK[name], 5 / s) }
	end
	local w = data.walls[name]
	if not w or w.top * s <= (STONY[name] and 1.1 or 1.8) then
		return {}
	end
	local list = {}
	local h = math.max(5, w.top * s) / s
	for _, r in w.rects do
		table.insert(list, box(r[1], r[2], r[3], r[4], h))
	end
	return list
end

local function buildCamp(colF, base)
	local f3 = workspace.Map.Floor3
	local centre = base.Position
	local function at(u, v, h) -- camp metres -> world
		return base:PointToWorldSpace(Vector3.new(-u * S, h or 0, v * S))
	end
	local R, N = 10.5, 56
	for i = 0, N - 1 do
		local a = (i + 0.5) * math.pi * 2 / N
		local u, v = math.cos(a) * R, math.sin(a) * R
		if math.abs(u) > 1.9 then
			local p = at(u, v, 6)
			solid(colF, "CampFence", CFrame.lookAt(p, Vector3.new(centre.X, p.Y, centre.Z)),
				Vector3.new(math.pi * 2 * R * S / N + 0.2, 16, 1.4))
		end
	end
	local list = {
		cyl(-5.6, -3.4, 1.5, 5), box(3.4, -6.4, 2.6, 0.6, 5, math.rad(-15)), cyl(0, 0, 1.4, 5), -- waystone, board, fire + pot
		box(-6.2, 1.6, 3.6, 3.4, 5, math.rad(65)), cyl(0.4, 6.6, 2.15, 5.5), box(6.4, 1.8, 3.6, 3.4, 5, math.rad(-65)), -- tents
		box(4.8, 4.8, 2.2, 1.4, 5), box(7.3, -2.4, 3.0, 3.0, 5), box(-8.1, -0.55, 1.0, 2.6, 5), box(-8.0, 3.7, 1.1, 1.1, 5),
		box(2.9, 3.0, 2.0, 1.1, 5), cyl(-2.3, -4.7, 0.9, 5), box(-3.0, 5.65, 1.9, 1.7, 5),
		cyl(-3.6, -7.4, 0.25, 5), cyl(-4.4, 6.4, 0.25, 5), cyl(4.6, 6.2, 0.25, 5), box(-2.2, 8.4, 1.1, 0.35, 5),
		box(3.0, 8.3, 1.1, 0.35, 5),
	}
	for _, sx in { -1, 1 } do
		for _, sy in { -1, 1 } do
			table.insert(list, cyl(sx * 2.65, sy * 9.8, 0.3, 5))
		end
		table.insert(list, cyl(sx * 3.5, -11.1, 0.3, 6))
	end
	for _, c in list do
		addCollider(colF, base, c, 1)
	end

	local fx = folder("CampFX")
	local function copy(src, pos)
		local p = src:Clone()
		p.CFrame = CFrame.new(pos) * src.CFrame.Rotation
		p.Parent = fx
		return p
	end
	copy(f3.CampFX.Campfire, at(0, 0, 1.57))
	local ws = copy(f3.CampFX.WaystoneLight, at(-5.6, -3.4, 11.8))
	ws:SetAttribute("Waystone", "Floor5")
	copy(f3.CampFX.SafeZone, centre)
	local gateTorch
	for _, p in f3.CampFX:GetChildren() do
		if p.Name == "Torch" and math.abs(p.Position.Y - 18.4) < 0.2 then
			gateTorch = p
		end
	end
	for _, sx in { -1, 1 } do
		for _, sy in { -1, 1 } do
			copy(gateTorch, at(sx * 2.35, sy * 9.8, 3.4))
		end
	end
	local seats = folder("CampSeats")
	local seat = f3.CampSeats:GetChildren()[1]
	for i, a in { -0.5, 0.75, 2.4, 3.65 } do
		local p = seat:Clone()
		p.Name = "LogSeat" .. i
		local pos = at(math.cos(a) * 2.7, math.sin(a) * 2.7, 1.7)
		p.CFrame = CFrame.lookAt(pos, Vector3.new(centre.X, pos.Y, centre.Z))
		p.Parent = seats
	end

	local pads = workspace.Map.WarpPads
	local old = pads:FindFirstChild("WarpPad_Floor5")
	if old then
		old:Destroy()
	end
	local pad = pads.WarpPad_Floor3:Clone()
	pad.Name = "WarpPad_Floor5"
	pad:SetAttribute("WarpPoint", "Floor5")
	pad:SetAttribute("Waystone", "Floor5")
	pad:SetAttribute("PlaceGroup", "B")
	pad.CFrame = CFrame.new(at(-5.6, -3.4, 1.42))
	pad.Parent = pads
	return pad.Position
end

-- ember fireflies at night, rising sparks + warm light over the lava
local function atmosphere(data, pools, channels, height)
	local floor = workspace.Map.Floor5
	local fire = folder("Fireflies")
	local template = workspace.Map.Floor2.Fireflies:GetChildren()[1]
	local rng = Random.new(505)
	local colours = { Color3.fromRGB(255, 150, 60), Color3.fromRGB(255, 196, 80), Color3.fromRGB(214, 140, 255) }
	for row = 0, 7 do
		for col = -2, 2 do
			local x = C.X + col * 60 + rng:NextNumber(-18, 18)
			local z = C.Z - 250 + row * 71.5 + rng:NextNumber(-20, 20)
			local p = template:Clone()
			p.CFrame = CFrame.new(x, height(x, z) + 5, z)
			local colour = colours[rng:NextInteger(1, 3)]
			for _, d in p:GetDescendants() do
				if d:IsA("ParticleEmitter") then
					d.Color = ColorSequence.new(colour)
				elseif d:IsA("Light") then
					d.Color = colour
				end
			end
			p.Parent = fire
		end
	end

	local lava = folder("LavaFX")
	local function spot(pos, size, rate, range)
		local p = solid(lava, "Embers", CFrame.new(pos), size)
		p.CanCollide, p.CanQuery = false, false
		local e = Instance.new("ParticleEmitter")
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Rate, e.Lifetime, e.Speed = rate, NumberRange.new(2, 3.5), NumberRange.new(2, 5)
		e.Acceleration = Vector3.new(0.4, 1.2, 0)
		e.SpreadAngle = Vector2.new(14, 14)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 0) })
		e.Color = ColorSequence.new(Color3.fromRGB(255, 190, 70), Color3.fromRGB(255, 70, 20))
		e.LightEmission, e.LightInfluence = 1, 0
		e.Parent = p
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 120, 40), range, 1.4, false
		l.Parent = p
	end
	for i = 4, #data.river, 6 do
		local p = data.river[i]
		if math.abs(p[1]) < HW - 6 then
			spot(Vector3.new(C.X + p[1], LAVA_Y + 0.6, C.Z + p[2]), Vector3.new(11, 0.4, 11), 5, 20)
		end
	end
	-- the glowing skin of the stream (Terrain CrackedLava below does the burning; Neon gives the bright look)
	local rng2 = Random.new(77)
	local function glow(name, cf, size, colour, shape)
		local p = solid(lava, name, cf, size, shape)
		p.CanCollide, p.CanQuery, p.Transparency = false, false, 0
		p.Material, p.Color = Enum.Material.Neon, colour
	end
	for i = 1, #data.river - 1 do
		local a = Vector3.new(C.X + data.river[i][1], LAVA_Y + 0.4, C.Z + data.river[i][2])
		local b = Vector3.new(C.X + data.river[i + 1][1], LAVA_Y + 0.4, C.Z + data.river[i + 1][2])
		if math.abs((a.X + b.X) / 2) < HW - 3 and (b - a).Magnitude > 0.1 then
			local lift = Vector3.new(0, (i % 3) * 0.015, 0)
			local cf = CFrame.lookAt((a + b) / 2 + lift, b + lift)
			glow("LavaGlow", cf, Vector3.new(11, 0.2, (b - a).Magnitude + 1.6), Color3.fromRGB(255, 112, 22))
			if i % 2 == 0 then
				local d = rng2:NextNumber(2, 4.6)
				glow("LavaHot", CFrame.new((a + b) / 2 + cf.RightVector * rng2:NextNumber(-2.5, 2.5) + Vector3.new(0, 0.16, 0)),
					Vector3.new(d, 0.1, d), Color3.fromRGB(255, 190, 52), "cyl")
			end
		end
	end
	for _, p in pools do
		spot(Vector3.new(p[1], POOL_Y + 0.5, p[2]), Vector3.new(p[3] * 1.4, 0.4, p[3] * 1.4), 4, p[3] + 10)
	end
	for i, c in channels do
		if i % 2 == 0 then
			spot(Vector3.new(c[1], POOL_Y + 0.5, c[2]), Vector3.new(3, 0.4, 20), 3, 14)
		end
	end
end

local function volcanoSparks(tops)
	for _, at in tops do
		local p = solid(folder("LavaFX"), "Crater", CFrame.new(at), Vector3.new(3, 0.4, 3))
		p.CanCollide, p.CanQuery = false, false
		local e = Instance.new("ParticleEmitter")
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Rate, e.Lifetime, e.Speed = 9, NumberRange.new(1.2, 2.2), NumberRange.new(5, 10)
		e.Acceleration = Vector3.new(0, -5, 0)
		e.SpreadAngle = Vector2.new(22, 22)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) })
		e.Color = ColorSequence.new(Color3.fromRGB(255, 200, 70), Color3.fromRGB(255, 60, 20))
		e.LightEmission, e.LightInfluence = 1, 0
		e.Parent = p
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 120, 40), 24, 1.6, false
		l.Parent = p
	end
end

-- one time: the placeholder floor grows by EDGE at both ends; everything north of it moves SHIFT studs
function M.Shift()
	local map = workspace.Map
	if map:GetAttribute("F5Shift") then
		return "already shifted"
	end
	local backup = Instance.new("Folder")
	backup.Name = "Floor5_before_cinder"
	for _, c in { map.Floor5, map.Bounds } do
		c:Clone().Parent = backup
	end
	for _, d in backup:GetDescendants() do
		for _, tag in CS:GetTags(d) do
			CS:RemoveTag(d, tag)
		end
	end
	backup.Parent = game.ServerStorage

	local offset = Vector3.new(0, 0, SHIFT)
	local endWalls, moved, models = {}, 0, {}
	for _, d in map:GetDescendants() do
		if d:IsA("BasePart") and not d:IsDescendantOf(map.Floor5) and d.Position.Z > OLD_NORTH - 6 then
			if d.Parent == map.Bounds and d.Size.Z <= 1.1 and math.abs(d.Position.Z - (OLD_NORTH + 0.49)) < 1 then
				table.insert(endWalls, d)
			else
				d.CFrame += offset
				moved += 1
				local m = d:FindFirstAncestorWhichIsA("Model")
				while m and m ~= map and m:IsDescendantOf(map) do
					models[m] = true
					m = m:FindFirstAncestorWhichIsA("Model")
				end
			end
		end
	end
	for m in models do
		if not m.PrimaryPart then
			m.WorldPivot += offset
		end
	end
	-- floor 5: side walls and both end walls follow the usable floor
	for _, w in endWalls do
		w.CFrame += Vector3.new(0, 0, EDGE)
	end
	for _, w in map.Bounds:GetChildren() do
		if w:IsA("BasePart") then
			if w.Size.Z <= 1.1 and math.abs(w.Position.Z - 5288.39) < 1 then
				w.CFrame += Vector3.new(0, 0, EDGE)
			elseif math.abs(math.abs(w.Position.X) - 156.5) < 0.2 and math.abs(w.Position.Z - 5574.89) < 1 then
				w.CFrame += Vector3.new(0, 0, EDGE)
			end
		end
	end

	-- the islands' underside (terrain) moves with them
	local function voxels(x0, y0, z0, x1, y1, z1)
		return Region3int16.new(Vector3int16.new(x0 / 4, y0 / 4, z0 / 4), Vector3int16.new(x1 / 4 - 1, y1 / 4 - 1, z1 / 4 - 1))
	end
	local north = T:CopyRegion(voxels(-256, -64, 5900, 256, 128, 8100))
	for z = 5900, 8099, 200 do
		T:FillBlock(CFrame.new(0, 32, z + 100), Vector3.new(512, 192, 200), Enum.Material.Air)
		task.wait()
	end
	T:PasteRegion(north, Vector3int16.new(-256 / 4, -64 / 4, (5900 + SHIFT) / 4), true)
	local half = T:CopyRegion(voxels(-256, -64, 5576, 256, 64, 5868))
	T:PasteRegion(half, Vector3int16.new(-256 / 4, -64 / 4, (5576 + SHIFT) / 4), true)

	map:SetAttribute("F5Shift", SHIFT)
	return string.format("moved %d parts, end walls %d", moved, #endWalls)
end

function M.Build()
	local floor = workspace.Map.Floor5
	assert(workspace.Map:GetAttribute("F5Shift"), "run Shift() first")
	assert(math.abs(floor.Ground.Position.Y - 18) < 1, "Floor5Build was written for floor height 30; the floor is now at 3")
	for _, c in floor:GetChildren() do
		if c.Name ~= "Ground" then
			c:Destroy()
		end
	end
	folders = {}

	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.CinderLayout.Value)
	local templates, origin = {}, nil
	for _, d in gen.CinderKit:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = templates[d.Name] or d
			templates[(d.Name:gsub("%.%d+$", ""))] = templates[(d.Name:gsub("%.%d+$", ""))] or d
			if d.Name:find("^KC_Origin") then
				origin = d.CFrame
			end
		end
	end

	local height, trailDist, lavaAt, riverDist, pools, channels = makeField(data)
	setColours()
	-- the old grass slab sinks under the terrain (safety floor)
	floor.Ground.Size = Vector3.new(312, 4, HL * 2 + EDGE * 2)
	floor.Ground.CFrame = CFrame.new(C.X, 18, C.Z)
	floor.Ground.Material = Enum.Material.Slate
	floor.Ground.Color = Color3.fromRGB(58, 44, 48)
	buildTerrain(data, height, trailDist, lavaAt, riverDist)

	local colF = folder("Collision")
	for _, sz in { -1, 1 } do
		for _, sx in { -1, 1 } do
			local p = solid(colF, "PassWall", CFrame.new(C.X + sx * 11.9, 518, C.Z + sz * (HL + EDGE / 2)), Vector3.new(1, 976, EDGE))
			p.CanQuery = false
		end
	end

	local count, campBase, volcanoTops = 0, nil, {}
	local function place(name, base, s)
		local model = Instance.new("Model")
		model.Name = name
		for _, info in data.pieces[name] do
			local t = assert(templates[info.n], "no mesh " .. info.n)
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = info.n:sub(4)
			local rel = origin:ToObjectSpace(t.CFrame)
			p.Size = t.Size * s
			p.CFrame = base * (rel.Rotation + rel.Position * s)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			pcall(function()
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			end)
			if info.glow then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromHex(info.glow)
				p.CastShadow = false
			else
				p.Material = Enum.Material.SmoothPlastic
				p.Color = Color3.new(1, 1, 1)
				p.CastShadow = not NO_SHADOW[name]
				pcall(function()
					p.DoubleSided = true
				end)
			end
			p.Parent = model
		end
		model.WorldPivot = base
		if name:find("^Peaks") then
			model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
		local where = FOLDER[name] or "Env"
		if where == "Env" and not NO_FADE[name] then
			CS:AddTag(model, "Occluder")
		end
		model.Parent = folder(where)
		return model
	end

	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local x, z, s = C.X + e[2], C.Z + e[3], e[5]
		local y
		if name:find("^Peaks") then
			y = TOP - 2
		elseif name == "Camp" or name == "StoneBridge" or name == "LavaChannel" or POOL_R[name] then
			y = TOP
		elseif name == "LavaFall" then
			y = riverDist(x, z) < 12 and LAVA_Y or TOP
		else
			-- on a slope, sit on the lowest ground under the foot so nothing hangs in the air
			local r = 1.6 * s
			y = math.min(height(x, z), height(x + r, z), height(x - r, z), height(x, z + r), height(x, z - r)) - 0.15
		end
		local base = CFrame.new(x, y + e[4], z) * CFrame.Angles(0, math.rad(e[6]), 0)
		local model = place(name, base, s)
		for _, c in wallsFor(data, name, s) do
			addCollider(colF, base, c, s)
		end
		if name == "StoneBridge" then -- flat walkway level with the banks, side rails and tall corner pillars
			solid(colF, "BridgeDeck", CFrame.new(x, TOP - 0.1, z), Vector3.new(8.2 * S, 1, 10.8 * S))
			for _, side in { -1, 1 } do
				solid(colF, "BridgeRail", CFrame.new(x + side * 4.3 * S, TOP + 2.5, z), Vector3.new(0.7 * S, 5, 10.6 * S))
				for _, end_ in { -1, 1 } do
					solid(colF, "BridgePillar", CFrame.new(x + side * 4.3 * S, TOP + 6, z + end_ * 5.8 * S), Vector3.new(3, 14, 3))
				end
			end
		elseif name == "Camp" then
			campBase = base
		elseif name == "Volcano" then -- embers out of the crater
			local cf, size = model:GetBoundingBox()
			volcanoTops[#volcanoTops + 1] = Vector3.new(cf.X, cf.Y + size.Y / 2 - 0.5, cf.Z)
		end
		count += 1
		if count % 60 == 0 then
			task.wait()
		end
	end

	local padAt = buildCamp(colF, campBase)
	atmosphere(data, pools, channels, height)
	volcanoSparks(volcanoTops)

	local spawns = folder("MonsterSpawns")
	local LEVELS = { "61-65", "66-70", "71-75" }
	for i, sp in data.spawns do
		local x, z = C.X + sp[1], C.Z + sp[2]
		local p = solid(spawns, "Spawn_" .. i, CFrame.new(x, height(x, z) + 0.5, z), Vector3.new(2, 1, 2))
		p.CanCollide, p.CanQuery = false, false
		p:SetAttribute("Role", sp[3] == 0 and "Melee" or "Ranged")
		p:SetAttribute("Zone", sp[4])
		p:SetAttribute("Pack", sp[5])
		p:SetAttribute("Levels", LEVELS[sp[4]])
		CS:AddTag(p, "PlannedSpawn")
	end

	require(gen.DeepWalls:Clone()).Apply()

	local parts = 0
	for _, d in floor:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return string.format("props %d, spawns %d, parts %d, pad %.1f, %.1f, %.1f, camp %s", count, #data.spawns, parts,
		padAt.X, padAt.Y, padAt.Z, tostring(campBase.Position))
end

return M
