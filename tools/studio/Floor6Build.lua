-- Floor6Build: puts Floor 6 "Stormreach Ruins" (violet citadel + storm engine, 2026-12-07) into Workspace.Map.Floor6.
-- Lives in the place as ServerStorage.WorldGen.Floor6Build; run in Edit mode: require(it:Clone()).Shift() once, then .Build()
-- Needs ServerStorage.WorldGen.StormKit (imported kit model) and .StormLayout (StringValue, storm_export.py).
-- Written for the levelled world: base walking height y = 3. Ground = Terrain, the rain stream = Terrain Water.
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local T = workspace.Terrain

local M = {}
local S = 2.85
local EDGE, HW, HL = 76, 156, 286
local TOP = 3
local OLD_NORTH = 6965.2 -- north end of the flat placeholder
local C = Vector3.new(0, TOP, 6393.2 + EDGE + HL) -- floor centre, walking height
local SHIFT = 152
local RIVER_HALF = 6 -- studs; one winding stream, centre line = layout.river
local WATER_TOP, BED = 2.0, -1.6

local FOLDER = {
	BushS = "Nature", BushL = "Nature",
	Grass = "GroundCover", StormFlowers = "GroundCover", RockS = "GroundCover", RainReeds = "GroundCover",
	CragsS = "Mountains", CragsM = "Mountains", CragsL = "Mountains", Camp = "Camp",
}
local NO_FADE = { Camp = true, StoneBridge = true, CragsS = true, CragsM = true, CragsL = true, RockL = true, MossLog = true,
	FallenColumn = true, CoilStation = true, RuneStones = true, StormLantern = true, LightningRodL = true, RainPool = true,
	ConduitPipe = true, PipeBroken = true, GearSmall = true, Rubble = true }
local NO_SHADOW = { Grass = true, StormFlowers = true, RainReeds = true, BushS = true, BushL = true, RockS = true }
local TRUNK = { IndigoTreeX1 = 0.4, IndigoTreeX2 = 0.8, TealTreeX1 = 0.4, TealTreeX2 = 0.8, LilacTreeX1 = 0.4,
	LilacTreeX2 = 0.8, StruckTree = 0.4 }
local STONY = { RockL = true } -- block these from knee-and-a-half height
local FLAT_R = { StormCore = 28, DryFountain = 16, StarGlobe = 11, RuneMonolith = 12, GothicArch = 11, ArchSmall = 7,
	RainPool = 11, RuinWall = 18, RuinWallBroken = 18, CoilStation = 9, RodPair = 12, LightningRodL = 5, ConduitPipe = 13,
	PipeBroken = 13, GiantGear = 14, GearSmall = 8, RuneStones = 6, KeepGate = 40, Rampart = 32, RampartBroken = 32,
	StormBanner = 4, BrokenColumns = 11, FallenColumn = 15, RuinTower = 18, RuinTowerBroken = 18, FallenBell = 17,
	StormLantern = 3, StoneBridge = 20 }

local function box(cx, cy, sx, sy, h, yaw) return { cx, cy, sx, sy, h, yaw or 0 } end
local function cyl(cx, cy, r, h) return { cx, cy, r, h, cyl = true } end

local function sstep(a, b, x)
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function makeField(data)
	local fixed, plateaus = {}, {}
	local LEVEL = { StoneBridge = true, KeepGate = true, Rampart = true, RampartBroken = true }
	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local r = FLAT_R[name]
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
	local relief = require(game.ServerStorage.WorldGen.Relief:Clone())({
		base = TOP, amp = 9, sx = 4.1, sz = 7.9, fixed = fixed, plateaus = plateaus,
		soft = function(x, z)
			return math.min(sstep(9, 24, trailDist(x, z)), sstep(14, 40, HL - math.abs(z - C.Z)), sstep(10, 24, riverDist(x, z)))
		end,
		hard = function(x, z)
			return math.min(sstep(9, 17, trailDist(x, z)), sstep(10, 30, HL - math.abs(z - C.Z)), sstep(10, 18, riverDist(x, z)))
		end,
	})
	local function height(x, z)
		local rd = riverDist(x, z)
		if rd < 11 then -- stream bed and banks
			return BED + (TOP - BED) * sstep(RIVER_HALF - 2, 11, rd)
		end
		return relief(x, z)
	end
	return height, trailDist, riverDist
end

local function setColours() -- materials no other floor uses
	T:SetMaterialColor(Enum.Material.Sand, Color3.fromRGB(88, 94, 132)) -- storm ground
	T:SetMaterialColor(Enum.Material.Sandstone, Color3.fromRGB(134, 138, 170)) -- trail
	T:SetMaterialColor(Enum.Material.Brick, Color3.fromRGB(146, 148, 178)) -- paved road in the keep
	T:SetMaterialColor(Enum.Material.Concrete, Color3.fromRGB(56, 58, 90)) -- monster camp patches + stream bed
end

local function buildTerrain(data, height, trailDist, riverDist)
	local X0, X1 = -256, 256
	local Z0 = math.floor((C.Z - HL - EDGE) / 4) * 4
	local Z1 = math.ceil((C.Z + HL + EDGE) / 4) * 4
	local Y0, NY = -12, 7
	T:FillBlock(CFrame.new(0, 8, (Z0 + Z1) / 2), Vector3.new(X1 - X0, 40, Z1 - Z0), Enum.Material.Air)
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
					local h = 0
					for a = -1, 1, 2 do
						for b = -1, 1, 2 do
							h += height(x + a, z + b)
						end
					end
					h /= 4
					local wet = dzEnd <= 0 and riverDist(x, z) < 9
					local top = Enum.Material.Sand
					if wet then
						top = Enum.Material.Concrete
					elseif trailDist(x, z) < 8.5 or (dzEnd > 0 and math.abs(x) < 10) then
						top = (z - C.Z > HL / 3) and Enum.Material.Brick or Enum.Material.Sandstone
					else
						for _, p in data.patches do
							local dx, dz = x - C.X - p[1], z - C.Z - p[2]
							if dx * dx + dz * dz < (13.5 + 2.5 * math.noise(x / 7, z / 7, 1.7)) ^ 2 then
								top = Enum.Material.Concrete
								break
							end
						end
					end
					local N = h - 2
					for j = 1, NY do
						local base = Y0 + (j - 1) * 4
						local o = math.clamp((N - base) / 4, 0, 1)
						if o > 0.03 then
							mats[i][j][k] = (base + 4 >= N - 2) and top or Enum.Material.Sand
							occ[i][j][k] = o
						end
						if base == 0 and h < 1.6 and dzEnd <= 0 and riverDist(x, z) < 8 then
							mats[i][j][k], occ[i][j][k] = Enum.Material.Water, WATER_TOP / 4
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
		f.Parent = workspace.Map.Floor6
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
		cyl(-5.6, -3.4, 1.5, 5), box(3.4, -6.4, 2.6, 0.6, 5, math.rad(-15)), cyl(0, 0, 1.4, 5), -- waystone, board, fire
		box(-6.2, 1.8, 3.6, 3.4, 5, math.rad(65)), cyl(0.3, 6.8, 2.2, 5.5), box(6.4, 2.0, 3.6, 3.4, 5, math.rad(-65)), -- tents
		box(4.7, -1.6, 2.0, 1.1, 5), cyl(-4.4, 4.6, 0.4, 5), cyl(4.2, 4.9, 0.4, 5), -- chart table, coil lamps
		box(-4.7, -2.4, 1.1, 1.1, 5), box(-5.4, -1.7, 0.8, 0.8, 5), cyl(-3.6, -3.2, 0.55, 5), cyl(3.4, 3.4, 0.55, 5),
		cyl(2.2, 2.3, 0.7, 5), box(-5.6, -0.05, 1.1, 1.3, 5), box(-2.2, 8.4, 1.1, 0.35, 5), box(3.0, 8.3, 1.1, 0.35, 5),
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
	ws:SetAttribute("Waystone", "Floor6")
	copy(f3.CampFX.SafeZone, centre)
	local gateTorch
	for _, p in f3.CampFX:GetChildren() do
		if p.Name == "Torch" and math.abs(p.Position.Y - 6.4) < 0.2 then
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
	local old = pads:FindFirstChild("WarpPad_Floor6")
	if old then
		old:Destroy()
	end
	local pad = pads.WarpPad_Floor3:Clone()
	pad.Name = "WarpPad_Floor6"
	pad:SetAttribute("WarpPoint", "Floor6")
	pad:SetAttribute("Waystone", "Floor6")
	pad:SetAttribute("PlaceGroup", "B")
	pad.CFrame = CFrame.new(at(-5.6, -3.4, 1.42))
	pad.Parent = pads
	return pad.Position
end

-- storm fireflies over the whole floor + lights on the engine (user 2026-12-07: nights must not be too dark),
-- sparks on the lightning rods and storm cores
local CYAN, VIOLET = Color3.fromRGB(110, 224, 255), Color3.fromRGB(182, 140, 255)

local function atmosphere(data, height, riverDist)
	local fire = folder("Fireflies")
	local template = workspace.Map.Floor2.Fireflies:GetChildren()[1]
	local rng = Random.new(606)
	for row = 0, 13 do
		for col = -3, 3 do
			local x = C.X + col * 44 + rng:NextNumber(-14, 14)
			local z = C.Z - 270 + row * 41.5 + rng:NextNumber(-14, 14)
			local p = template:Clone()
			p.CFrame = CFrame.new(x, math.max(height(x, z), TOP) + rng:NextNumber(3.5, 7), z)
			local colour = rng:NextNumber() < 0.65 and CYAN or VIOLET
			for _, d in p:GetDescendants() do
				if d:IsA("ParticleEmitter") then
					d.Color = ColorSequence.new(colour)
					d.Rate = 5
				elseif d:IsA("PointLight") then
					d.Color, d.Range = colour, 24
					d:SetAttribute("Night", 1.1)
				end
			end
			p.Parent = fire
		end
	end

	local fx = folder("StormFX")
	local function spot(pos, colour, range, night, sparks)
		local p = solid(fx, "StormLight", CFrame.new(pos), Vector3.new(1, 1, 1))
		p.CanCollide, p.CanQuery = false, false
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = colour, range * 0.8, 0.25, false
		l:SetAttribute("Day", 0.25)
		l:SetAttribute("Night", night * 0.45)
		CS:AddTag(l, "DNLight")
		l.Parent = p
		if sparks then
			local e = Instance.new("ParticleEmitter")
			e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			e.Rate, e.Lifetime, e.Speed = sparks, NumberRange.new(0.25, 0.6), NumberRange.new(6, 14)
			e.SpreadAngle = Vector2.new(180, 180)
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0) })
			e.Color = ColorSequence.new(colour)
			e.LightEmission, e.LightInfluence = 1, 0
			e.Parent = p
		end
	end
	local LIGHTS = { StormCore = { 16, 44, 2.6, 12 }, LightningRodL = { 15, 24, 2.0, 5 }, RodPair = { 9, 22, 2.0, 4 },
		StormLantern = { 7, 28, 2.4 }, CoilStation = { 9, 22, 2.0, 3 }, KeepGate = { 20, 40, 2.0 }, StarGlobe = { 8, 20, 1.8 },
		StoneBridge = { 6, 26, 2.0 }, DryFountain = { 6, 22, 1.8 } }
	for _, e in data.props do
		local info = LIGHTS[data.names[e[1] + 1]]
		if info then
			local x, z, s = C.X + e[2], C.Z + e[3], e[5]
			spot(Vector3.new(x, math.max(height(x, z), TOP) + info[1] * s, z), CYAN, info[2], info[3], info[4])
		end
	end
	local rainy = 0
	for i = 3, #data.river, 5 do
		local p = data.river[i]
		if math.abs(p[1]) < HW - 6 then
			spot(Vector3.new(C.X + p[1], WATER_TOP + 4, C.Z + p[2]), VIOLET, 26, 1.8)
			rainy += 1
		end
	end
end

-- one time: the placeholder floor grows by EDGE at both ends; everything north of it moves SHIFT studs
function M.Shift()
	local map = workspace.Map
	if map:GetAttribute("F6Shift") then
		return "already shifted"
	end
	local backup = Instance.new("Folder")
	backup.Name = "Floor6_before_storm"
	for _, c in { map.Floor6, map.Bounds } do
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
		if d:IsA("BasePart") and not d:IsDescendantOf(map.Floor6) and d.Position.Z > OLD_NORTH - 6 then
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
			if w.Size.Z <= 1.1 and math.abs(w.Position.Z - 6392.7) < 1 then
				w.CFrame += Vector3.new(0, 0, EDGE)
			elseif math.abs(math.abs(w.Position.X) - 156.5) < 0.2 and math.abs(w.Position.Z - 6679.2) < 1 then
				w.CFrame += Vector3.new(0, 0, EDGE)
			end
		end
	end

	-- the islands' underside (terrain) moves with them
	local function voxels(x0, y0, z0, x1, y1, z1)
		return Region3int16.new(Vector3int16.new(x0 / 4, y0 / 4, z0 / 4), Vector3int16.new(x1 / 4 - 1, y1 / 4 - 1, z1 / 4 - 1))
	end
	-- keep a terrain backup of everything that moves
	local keep = T:CopyRegion(voxels(-256, -64, 6676, 256, 128, 8700))
	keep.Name = "Terrain_from_6676"
	keep.Parent = backup
	local north = T:CopyRegion(voxels(-256, -64, 7004, 256, 128, 8548))
	for z = 7004, 8547, 200 do
		local to = math.min(z + 200, 8548)
		T:FillBlock(CFrame.new(0, 32, (z + to) / 2), Vector3.new(512, 192, to - z), Enum.Material.Air)
		task.wait()
	end
	T:PasteRegion(north, Vector3int16.new(-256 / 4, -64 / 4, (7004 + SHIFT) / 4), true)
	local half = T:CopyRegion(voxels(-256, -64, 6680, 256, 64, 6972))
	T:PasteRegion(half, Vector3int16.new(-256 / 4, -64 / 4, (6680 + SHIFT) / 4), true)

	map:SetAttribute("F6Shift", SHIFT)
	return string.format("moved %d parts, end walls %d", moved, #endWalls)
end

function M.Build()
	local floor = workspace.Map.Floor6
	assert(workspace.Map:GetAttribute("F6Shift"), "run Shift() first")
	local atZ = floor.Ground.Position.Z
	assert(math.abs(atZ - 6679.2) < 1 or math.abs(atZ - C.Z) < 1, "Floor6 is not where this builder expects it")
	for _, c in floor:GetChildren() do
		if c.Name ~= "Ground" then
			c:Destroy()
		end
	end
	folders = {}

	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.StormLayout.Value)
	local templates, origin = {}, nil
	for _, d in gen.StormKit:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = templates[d.Name] or d
			templates[(d.Name:gsub("%.%d+$", ""))] = templates[(d.Name:gsub("%.%d+$", ""))] or d
			if d.Name:find("^KS_Origin") then
				origin = d.CFrame
			end
		end
	end

	local height, trailDist, riverDist = makeField(data)
	setColours()
	-- the old grass slab sinks under the terrain (safety floor)
	floor.Ground.Size = Vector3.new(312, 4, HL * 2 + EDGE * 2)
	floor.Ground.CFrame = CFrame.new(C.X, -9, C.Z)
	floor.Ground.Material = Enum.Material.Slate
	floor.Ground.Color = Color3.fromRGB(56, 58, 90)
	buildTerrain(data, height, trailDist, riverDist)

	local colF = folder("Collision")
	for _, sz in { -1, 1 } do
		for _, sx in { -1, 1 } do
			local p = solid(colF, "PassWall", CFrame.new(C.X + sx * 11.9, 518, C.Z + sz * (HL + EDGE / 2)), Vector3.new(1, 976, EDGE))
			p.CanQuery = false
		end
	end

	local count, campBase = 0, nil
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
		if name:find("^Crags") then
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
		if name:find("^Crags") then
			y = TOP - 2
		elseif name == "Camp" then
			y = TOP
		elseif name == "StoneBridge" then
			y = TOP - 0.55 -- humped deck: its ends meet the road
		elseif name == "RainReeds" then
			y = math.max(height(x, z), BED) - 0.1
		else
			-- on a slope, sit on the lowest ground under the foot so nothing hangs in the air
			local r = 1.6 * s
			y = math.min(height(x, z), height(x + r, z), height(x - r, z), height(x, z + r), height(x, z - r)) - 0.15
		end
		local base = CFrame.new(x, y + e[4], z) * CFrame.Angles(0, math.rad(e[6]), 0)
		place(name, base, s)
		for _, c in wallsFor(data, name, s) do
			addCollider(colF, base, c, s)
		end
		if name == "StoneBridge" then -- walkway follows the hump, side rails and tall corner pillars
			for i = 0, 9 do
				local arch = 0.55 * math.sin((i + 0.5) / 10 * math.pi)
				local top = TOP - 0.55 + (arch + 0.24) * S
				solid(colF, "BridgeDeck", CFrame.new(x, top - 1, z + (-4.5 + i) * S), Vector3.new(4.6 * S, 2, 1.02 * S))
			end
			for _, side in { -1, 1 } do
				solid(colF, "BridgeRail", CFrame.new(x + side * 2.45 * S, TOP + 2.5, z), Vector3.new(0.5 * S, 5, 10 * S))
				for _, end_ in { -1, 1 } do
					solid(colF, "BridgePillar", CFrame.new(x + side * 2.45 * S, TOP + 6, z + end_ * 4.9 * S), Vector3.new(2.2, 14, 2.2))
				end
			end
		elseif name == "Camp" then
			campBase = base
		end
		count += 1
		if count % 60 == 0 then
			task.wait()
		end
	end

	local padAt = buildCamp(colF, campBase)
	atmosphere(data, height, riverDist)

	local spawns = folder("MonsterSpawns")
	local LEVELS = { "76-80", "81-85", "86-90" }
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
