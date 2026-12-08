-- Floor4Build: puts Floor 4 "Frostveil Peaks" (approved Blender simulation, 2026-12-07) into Workspace.Map.Floor4.
-- Lives in the place as ServerStorage.WorldGen.Floor4Build; run in Edit mode: require(it:Clone()).Build()
-- Needs ServerStorage.WorldGen.FrostKit (imported kit model) and .FrostLayout (StringValue, frost_export.py).
-- Ground = smooth Terrain with gentle snow hills; stream + pond = REAL Roblox water (user 2026-12-07).
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local T = workspace.Terrain

local M = {}
local S = 2.85
local EDGE = 76 -- the map runs this far past each end of the usable floor; the sky bridges start at the map edge
local C = Vector3.new(0, 24, 4422.5546875 + EDGE) -- floor centre, walking height (+308 when the capital was added)
local HW, HL = 156, 286
local CAMP = Vector3.new(0, 24, C.Z - 189.1)
local STREAM_Y = -HL / S / 3 - 3 -- metres, same formula as frost_floor.py
local POND = { x = 31 * S, z = (-HL / S + 56) * S, rx = 13 * S, rz = 9 * S } -- offsets from C
local WATER_Y, BED_Y = 23.0, 19.4

local FLAT_R = { -- keep the ground level under these (studs, x scale)
	LodgeBig = 18, LodgeSmall = 15, RuinGate = 30, RuinWall = 16, RuinWallBroken = 16, BrokenTower = 15, FrozenKing = 18,
	FallenColumn = 13, BeastRibs = 28, BeastSkull = 18, IceArch = 18, CrystalCluster = 10, PrayerFlags = 12, RopeBridge = 14,
}
local FOLDER = {
	PineX1 = "Env", FrostTreeX1 = "Env", LilacTreeX1 = "Env", DeadTree = "Env",
	BushS = "Nature", BushL = "Nature", IceMushrooms = "Nature", IceShards = "Nature",
	DryGrass = "GroundCover", FrostFlowers = "GroundCover", SnowDrift = "GroundCover", RockS = "GroundCover",
	MountainS = "Mountains", MountainM = "Mountains", MountainL = "Mountains", Camp = "Camp",
}
local NO_FADE = { Camp = true, RopeBridge = true, MountainS = true, MountainM = true, MountainL = true, AetherLamp = true,
	Banner = true, Cairn = true, Woodpile = true, Sled = true, SnowLog = true, SnowStump = true, RockL = true, FloatingShard = true }
local NO_SHADOW = { DryGrass = true, FrostFlowers = true, SnowDrift = true, RockS = true, IceShards = true, IceMushrooms = true,
	BushS = true, BushL = true }

-- colliders in piece space, metres: box {cx, cy, sx, sy, height, yaw} / cyl {cx, cy, r, height, cyl = true}
local function box(cx, cy, sx, sy, h, yaw) return { cx, cy, sx, sy, h, yaw or 0 } end
local function cyl(cx, cy, r, h) return { cx, cy, r, h, cyl = true } end
local COL = {
	PineX1 = { cyl(0, 0, 0.35, 4) }, FrostTreeX1 = { cyl(0, 0, 0.35, 3.5) }, LilacTreeX1 = { cyl(0, 0, 0.35, 3.5) },
	DeadTree = { cyl(0, 0, 0.35, 4) },
	LodgeBig = { box(0, 0, 7.4, 5.0, 5) }, LodgeSmall = { box(0, 0, 5.6, 4.4, 4.5) },
	RuinGate = { box(-6.2, 0, 4.2, 4.2, 10), box(6.2, 0, 4.2, 4.2, 10), box(-3.7, 0, 2, 2.4, 8), box(3.7, 0, 2, 2.4, 8) },
	RuinWall = { box(0, 0, 9.6, 1.6, 6) }, RuinWallBroken = { box(0, 0, 9.6, 1.6, 6) }, BrokenTower = { cyl(0, 0, 2.2, 8) },
	FrozenKing = { cyl(0, 0, 3.9, 13) }, FallenColumn = { box(-2.6, 0, 1.6, 1.6, 4), box(0.8, 0, 4.8, 1.8, 4) },
	AetherLamp = { cyl(0, 0, 0.3, 4) }, Banner = { cyl(0, 0, 0.2, 5) }, Cairn = { cyl(0, 0, 0.6, 4) },
	Woodpile = { box(0, 0, 2.2, 1.7, 4) }, Sled = { box(0, 0, 1.4, 2.6, 1.2) }, SnowLog = { box(0, 0, 2.6, 0.7, 0.65) },
	SnowStump = { cyl(0, 0, 0.5, 0.7) }, RockL = { cyl(0, 0, 1.3, 4) }, CrystalCluster = { cyl(0, 0, 1.3, 7) },
	IceArch = { cyl(-4.2, 0, 1.1, 6), cyl(4.2, 0, 1.1, 6) }, BeastSkull = { box(0, 0.2, 3.8, 6.2, 5) },
	PrayerFlags = { cyl(-3.6, 0, 0.2, 5), cyl(3.6, 0, 0.2, 5) }, BeastRibs = {},
}
for i = 0, 3 do
	for _, sx in { -1, 1 } do
		table.insert(COL.BeastRibs, cyl(sx * 6, -5 + i * 3.4, 0.7, 5))
	end
end

local function sstep(a, b, x)
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function streamZ(x)
	return C.Z + (STREAM_Y + math.sin((-x / S) / 9) * 2) * S
end

-- signed distance to open water (negative = inside the stream or pond)
local function waterDist(x, z)
	local d = math.abs(z - streamZ(x)) - 6.5
	local dx, dz = x - POND.x, z - (C.Z + POND.z)
	local k = math.sqrt((dx / POND.rx) ^ 2 + (dz / POND.rz) ^ 2)
	return math.min(d, (k - 1) * math.min(POND.rx, POND.rz))
end

-- the rope bridge lines up with the ruin gate and the brick path runs straight between them (user 2026-12-07)
local function alignBridge(data)
	local gx, gz
	for _, e in data.props do
		if data.names[e[1] + 1] == "RuinGate" then
			gx, gz = e[2], e[3]
		end
	end
	local bz
	for _, e in data.props do
		if data.names[e[1] + 1] == "RopeBridge" then
			bz = streamZ(C.X + gx) - C.Z
			e[2], e[3] = gx, bz
		end
	end
	for _, p in data.trail do
		if p[2] > bz - 38 and p[2] < gz then
			p[1] += (gx - p[1]) * sstep(bz - 38, bz - 12, p[2])
		end
	end
end

local function makeField(data)
	local fixed, plateaus = { { CAMP.X, CAMP.Z, 40 } }, {}
	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local r = FLAT_R[name]
		if r then
			local list = (name == "RopeBridge" or name == "RuinGate") and fixed or plateaus
			table.insert(list, { C.X + e[2], C.Z + e[3], r * e[5] })
		end
	end
	for _, p in data.patches do
		table.insert(plateaus, { C.X + p[1], C.Z + p[2], 17 })
	end
	local trail = {}
	for _, p in data.trail do
		table.insert(trail, { C.X + p[1], C.Z + p[2] })
	end
	local function trailDist(x, z)
		local best = 1e9
		for i = 1, #trail - 1 do
			local a, b = trail[i], trail[i + 1]
			if math.abs(a[2] - z) < 40 then
				local dx, dz = b[1] - a[1], b[2] - a[2]
				local t = math.clamp(((x - a[1]) * dx + (z - a[2]) * dz) / (dx * dx + dz * dz), 0, 1)
				best = math.min(best, math.sqrt((x - a[1] - dx * t) ^ 2 + (z - a[2] - dz * t) ^ 2))
			end
		end
		return best
	end
	local relief = require(game.ServerStorage.WorldGen.Relief:Clone())({
		base = 24, amp = 9, sx = 2.3, sz = 7.7, fixed = fixed, plateaus = plateaus,
		soft = function(x, z)
			return math.min(sstep(9, 24, trailDist(x, z)), sstep(14, 40, HL - math.abs(z - C.Z)), sstep(5, 18, waterDist(x, z)))
		end,
		hard = function(x, z)
			return math.min(sstep(9, 17, trailDist(x, z)), sstep(10, 30, HL - math.abs(z - C.Z)), sstep(5, 13, waterDist(x, z)))
		end,
	})
	local function height(x, z)
		local wd = waterDist(x, z)
		if wd < 5 then -- banks slope into the water
			return BED_Y + (24 - BED_Y) * sstep(-3, 5, wd)
		end
		return relief(x, z)
	end
	return height, trailDist
end

local function buildTerrain(data, height, trailDist, fromZ, toZ)
	local OUT = 100 -- snow shelf under the mountain wall at the sides
	local X0, X1 = -256, 256
	local Z0 = fromZ or math.floor((C.Z - HL - EDGE) / 4) * 4
	local Z1 = toZ or math.ceil((C.Z + HL + EDGE) / 4) * 4
	T:FillBlock(CFrame.new(0, 20, (Z0 + Z1) / 2), Vector3.new(X1 - X0, 24, Z1 - Z0), Enum.Material.Air)
	local Y0, NY = 8, 7
	local CH = 64
	for z0 = Z0, Z1 - 1, CH do
		local z1 = math.min(z0 + CH, Z1)
		local region = Region3.new(Vector3.new(X0, Y0, z0), Vector3.new(X1, Y0 + NY * 4, z1))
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
				local inside = math.abs(x) <= HW + 2 and dzEnd <= 2
				local shelf = math.abs(x) <= HW + OUT and dzEnd <= EDGE
				if inside or shelf then
					local h = 0
					for a = -1, 1, 2 do
						for b = -1, 1, 2 do
							h += height(x + a, z + b)
						end
					end
					h /= 4
					local top = Enum.Material.Snow
					if trailDist(x, z) < 8.5 or (dzEnd > 0 and math.abs(x) < 10) then
						top = Enum.Material.Pavement
					elseif (z - C.Z) > HL / 3 and math.noise(x / 22, z / 22, 5.5) > 0.12 then
						top = Enum.Material.Glacier
					end
					for _, p in data.patches do
						local dx, dz = x - C.X - p[1], z - C.Z - p[2]
						if dx * dx + dz * dz < (13.5 + 2.5 * math.noise(x / 7, z / 7, 1.7)) ^ 2 then
							top = Enum.Material.Slate
							break
						end
					end
					local wet = inside and waterDist(x, z) < 1.5
					if wet then
						top = Enum.Material.Slate
					end
					local N = h - 2
					for j = 1, NY do
						local base = Y0 + (j - 1) * 4
						local o = math.clamp((N - base) / 4, 0, 1)
						if o > 0.03 then
							mats[i][j][k] = (base + 4 >= N - 2) and top or Enum.Material.Snow
							occ[i][j][k] = o
						end
						if wet and base == 20 and h < 22.6 then
							mats[i][j][k], occ[i][j][k] = Enum.Material.Water, (WATER_Y - 20) / 4
						end
					end
				end
			end
		end
		T:WriteVoxels(region, 4, mats, occ)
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
		f.Parent = workspace.Map.Floor4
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
	local sink = 2
	if c.cyl then
		local h = c[4] * S * s + sink
		local d = c[3] * 2 * S * s
		return solid(parent, "Col", base * CFrame.new(-c[1] * S * s, h / 2 - sink, c[2] * S * s), Vector3.new(d, h, d), "cyl")
	end
	local h = c[5] * S * s + sink
	return solid(parent, "Col", base * CFrame.new(-c[1] * S * s, h / 2 - sink, c[2] * S * s) * CFrame.Angles(0, c[6], 0),
		Vector3.new(c[3] * S * s, h, c[4] * S * s))
end

local function chimneySmoke(model, base, at, s)
	local cf, size = model:GetBoundingBox()
	local top = cf.Position.Y + size.Y / 2
	local p = solid(model, "ChimneySmoke", base * CFrame.new(-at.X * S * s, top - base.Y + 0.3, at.Y * S * s), Vector3.new(1, 0.4, 1))
	p.CanCollide, p.CanQuery = false, false
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Rate, e.Lifetime, e.Speed = 3, NumberRange.new(4, 6), NumberRange.new(1.5, 2.5)
	e.Acceleration = Vector3.new(0.5, 0.2, 0)
	e.SpreadAngle = Vector2.new(8, 8)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 5) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
	e.Color = ColorSequence.new(Color3.fromRGB(226, 232, 240))
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-15, 15)
	e.Parent = p
end

local function buildCamp(colF)
	local base = CFrame.new(CAMP)
	local f3 = workspace.Map.Floor3
	local function at(u, v, h) -- camp_v2 metres -> world
		return CAMP + Vector3.new(-u * S, h or 0, v * S)
	end
	-- palisade ring (gates north + south)
	local R, N = 10.5, 56
	for i = 0, N - 1 do
		local a = (i + 0.5) * math.pi * 2 / N
		local u, v = math.cos(a) * R, math.sin(a) * R
		if math.abs(u) > 1.9 then
			local p = at(u, v, 4)
			solid(colF, "CampFence", CFrame.lookAt(p, Vector3.new(CAMP.X, p.Y, CAMP.Z)),
				Vector3.new(math.pi * 2 * R * S / N + 0.2, 10, 1.4))
		end
	end
	for _, c in { cyl(-5.6, -3.4, 1.5, 4), box(3.4, -6.4, 2.6, 0.5, 3.5, math.rad(-15)), cyl(0, 0, 1.3, 0.6),
		box(-6.2, 1.6, 3.2, 3.0, 4, math.rad(65)), box(0.4, 6.6, 3.2, 3.0, 4), box(6.4, 1.8, 3.2, 3.0, 4, math.rad(-65)),
		box(4.3, 4.6, 2.0, 1.0, 1.0), box(-3.9, 4.9, 0.8, 0.8, 0.8), box(-3.0, 5.6, 1.7, 1.4, 1.1) } do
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
	ws:SetAttribute("Waystone", "Floor4")
	copy(f3.CampFX.SafeZone, CAMP)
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
		p.CFrame = CFrame.lookAt(pos, Vector3.new(CAMP.X, pos.Y, CAMP.Z))
		p.Parent = seats
	end

	local pads = workspace.Map.WarpPads
	local old = pads:FindFirstChild("WarpPad_Floor4")
	if old then
		old:Destroy()
	end
	local pad = pads.WarpPad_Floor3:Clone()
	pad.Name = "WarpPad_Floor4"
	pad:SetAttribute("WarpPoint", "Floor4")
	pad:SetAttribute("Waystone", "Floor4")
	pad:SetAttribute("PlaceGroup", "B")
	pad.CFrame = CFrame.new(at(-5.6, -3.4, 1.42))
	pad.Parent = pads
end

function M.Build()
	local floor = workspace.Map.Floor4
	-- never build somewhere the floor no longer is (2026-12-07: a stale centre built Floor 4 over the capital)
	assert(math.abs(floor.Ground.Position.Z - C.Z) < 1, "Floor4Build: centre Z is stale, check Map.Floor4.Ground")
	assert(math.abs(floor.Ground.Position.Y - 14) < 1, "Floor4Build.Build was written for floor height 24; the floor is now at 3")
	local backup = game.ServerStorage:FindFirstChild("Floor4_before_frost")
	if not backup then
		backup = floor:Clone()
		backup.Name = "Floor4_before_frost"
		for _, d in backup:GetDescendants() do
			for _, tag in CS:GetTags(d) do
				CS:RemoveTag(d, tag)
			end
		end
		backup.Parent = game.ServerStorage
	end
	for _, c in floor:GetChildren() do
		if c.Name ~= "Ground" then
			c:Destroy()
		end
	end
	folders = {}

	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.FrostLayout.Value)
	alignBridge(data)
	local templates, origin = {}, nil
	for _, d in gen.FrostKit:GetDescendants() do
		if d:IsA("MeshPart") then
			local n = d.Name:gsub("%.%d+$", "")
			templates[n] = d
			if n == "KF_Origin" then
				origin = d.CFrame
			end
		end
	end

	local height, trailDist = makeField(data)
	-- the old grass slab sinks under the terrain (safety floor below the stream bed)
	floor.Ground.CFrame = CFrame.new(C.X, 14, C.Z)
	floor.Ground.Material = Enum.Material.Slate
	buildTerrain(data, height, trailDist)
	-- the north bridge sits 1.5 above the floor: keep the ground flat right under its end, or the smooth terrain edge
	-- leaves a pit too deep to step out of
	do
		local n = math.floor((C.Z + HL + EDGE) / 4) * 4
		local mats, occ = {}, {}
		for i = 1, 6 do -- x -12..12, y 16..24, z n-8..n+4; half-full top voxel = surface exactly at 24
			mats[i], occ[i] = {}, {}
			for j = 1, 2 do
				mats[i][j] = table.create(3, Enum.Material.Pavement)
				occ[i][j] = table.create(3, j == 1 and 1 or 0.5)
			end
		end
		workspace.Terrain:WriteVoxels(Region3.new(Vector3.new(-12, 16, n - 8), Vector3.new(12, 24, n + 4)), 4, mats, occ)
	end

	local colF = folder("Collision")
	-- the walk from each bridge through the mountain notch: closed on both sides like the bridge itself
	for _, sz in { -1, 1 } do
		for _, sx in { -1, 1 } do
			local p = solid(colF, "PassWall", CFrame.new(C.X + sx * 11.9, 512, C.Z + sz * (HL + EDGE / 2)), Vector3.new(1, 976, EDGE))
			p.CanQuery = false
		end
	end
	local count = 0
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
				if info.k == "winWarm" and name:find("Lodge") then
					CS:AddTag(p, "NightNeon")
				end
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
		if name:find("Mountain") then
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
		local y = 24
		if name:find("Mountain") then
			y = 22
		elseif name ~= "Camp" and name ~= "RopeBridge" then
			-- on a slope, sit on the lowest ground under the foot so nothing hangs in the air
			local r = 1.6 * s
			y = math.min(height(x, z), height(x + r, z), height(x - r, z), height(x, z + r), height(x, z - r)) - 0.15
		end
		local base = CFrame.new(x, y + e[4], z) * CFrame.Angles(0, math.rad(e[6]), 0)
		local model = place(name, base, s)
		if name == "LodgeBig" or name == "LodgeSmall" then
			chimneySmoke(model, base, name == "LodgeBig" and Vector2.new(2.1, 0.92) or Vector2.new(1.56, 0.8), s)
		end
		for _, c in COL[name] or {} do
			addCollider(colF, base, c, s)
		end
		if name == "RopeBridge" then -- flat walkway just above the banks + side rails
			solid(colF, "BridgeDeck", CFrame.new(x, 23.65, z), Vector3.new(3.3 * S * s, 1, 8 * S * s))
			for _, side in { -1, 1 } do
				solid(colF, "BridgeRail", CFrame.new(x + side * 1.75 * S * s, 26, z), Vector3.new(0.6, 5, 7 * S * s))
			end
		end
		count += 1
		if count % 60 == 0 then
			task.wait()
		end
	end

	buildCamp(colF)

	local spawns = folder("MonsterSpawns")
	local LEVELS = { "46-50", "51-55", "56-60" }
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

	require(gen.Floor4Night:Clone()).Apply() -- fireflies + snowfall bounds
	require(game.ServerStorage.WorldGen.DeepWalls:Clone()).Apply() -- boundary walls reach below the stream bed

	local parts = 0
	for _, d in floor:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return string.format("props %d, spawns %d, parts %d", count, #data.spawns, parts)
end

-- one-time patch of the built floor: move the bridge to the gate, redo the ground strip, clear the new path
function M.PatchBridge()
	local gen = game.ServerStorage.WorldGen
	local before = Http:JSONDecode(gen.FrostLayout.Value)
	local data = Http:JSONDecode(gen.FrostLayout.Value)
	alignBridge(data)
	local oldHeight = makeField(before)
	local height, trailDist = makeField(data)
	local floor = workspace.Map.Floor4
	local Z0, Z1 = 4332, 4440
	buildTerrain(data, height, trailDist, Z0, Z1)

	local bridge = floor.Env.RopeBridge
	local from = bridge:GetPivot()
	local to
	for _, e in data.props do
		if data.names[e[1] + 1] == "RopeBridge" then
			to = Vector3.new(C.X + e[2], from.Y, C.Z + e[3])
		end
	end
	local delta = to - from.Position
	bridge:PivotTo(from + delta)
	for _, c in floor.Collision:GetChildren() do
		if c.Name == "BridgeDeck" or c.Name == "BridgeRail" then
			c.CFrame += delta
		end
	end

	local function colliders(pos)
		local list = {}
		for _, c in floor.Collision:GetChildren() do
			if c.Name == "Col" and Vector2.new(c.Position.X - pos.X, c.Position.Z - pos.Z).Magnitude < 0.6 then
				table.insert(list, c)
			end
		end
		return list
	end
	local removed, moved = 0, 0
	local KEEP = { RopeBridge = true, RuinGate = true, RuinWall = true, RuinWallBroken = true, AetherLamp = true, PrayerFlags = true }
	for _, f in { floor.Env, floor.Nature, floor.GroundCover } do
		for _, m in f:GetChildren() do
			local pos = m:GetPivot().Position
			if pos.Z > Z0 and pos.Z < Z1 and not KEEP[m.Name] then
				local onBridge = math.abs(pos.X - to.X) < 9 and math.abs(pos.Z - to.Z) < 16
				if trailDist(pos.X, pos.Z) < 8.5 or onBridge then
					for _, c in colliders(pos) do
						c:Destroy()
					end
					m:Destroy()
					removed += 1
				else
					local dy = height(pos.X, pos.Z) - oldHeight(pos.X, pos.Z)
					if math.abs(dy) > 0.05 then
						for _, c in colliders(pos) do
							c.CFrame += Vector3.new(0, dy, 0)
						end
						m:PivotTo(m:GetPivot() + Vector3.new(0, dy, 0))
						moved += 1
					end
				end
			end
		end
	end
	return string.format("bridge moved %.1f, %.1f; cleared %d, reseated %d", delta.X, delta.Z, removed, moved)
end

-- Ground relief on the LEVELLED floor (2026-12-07: every floor's base is y = 3). Nothing is deleted: the terrain surface
-- is raised column by column and every prop, its colliders and the monster spawn points go up with it.
-- Build() above still assumes the old height (y = 24) and refuses to run.
function M.Relief(terrainOnly)
	local floor = workspace.Map.Floor4
	assert(terrainOnly or not floor:GetAttribute("Relief"), "relief already applied")
	local data = Http:JSONDecode(game.ServerStorage.WorldGen.FrostLayout.Value)
	alignBridge(data)
	local height = makeField(data)
	local function delta(x, z)
		if math.abs(x) > HW + 100 or math.abs(z - C.Z) > HL then
			return 0
		end
		return math.max(0, height(x, z) - 24)
	end
	local BASE = 3
	local function footing(x, z, r)
		return math.min(delta(x, z), delta(x + r, z), delta(x - r, z), delta(x, z + r), delta(x, z - r))
	end

	local cols, taken = {}, {}
	for _, c in floor.Collision:GetChildren() do
		if c.Name == "Col" then
			table.insert(cols, c)
		end
	end
	local moved = 0
	for _, folderName in terrainOnly and {} or { "Env", "Nature", "GroundCover" } do
		for _, m in floor[folderName]:GetChildren() do
			local name = m.Name
			if name ~= "RopeBridge" and not name:find("Mountain") then
				local pivot = m:GetPivot()
				local _, size = m:GetBoundingBox()
				local dy = footing(pivot.X, pivot.Z, math.clamp(math.min(size.X, size.Z) / 3, 0.5, 4))
				local s = 1
				for _, e in data.props do
					if data.names[e[1] + 1] == name and math.abs(C.X + e[2] - pivot.X) < 0.5 and math.abs(C.Z + e[3] - pivot.Z) < 0.5 then
						s = e[5]
						break
					end
				end
				for _, spec in COL[name] or {} do
					local want = pivot:PointToWorldSpace(Vector3.new(-spec[1] * S * s, 0, spec[2] * S * s))
					for _, c in cols do
						if not taken[c] and math.abs(c.Position.X - want.X) < 0.7 and math.abs(c.Position.Z - want.Z) < 0.7 then
							taken[c] = true
							c.CFrame += Vector3.new(0, dy, 0)
							break
						end
					end
				end
				if dy > 0.05 then
					m:PivotTo(pivot + Vector3.new(0, dy, 0))
					moved += 1
				end
			end
		end
	end
	local loose = 0
	for _, c in terrainOnly and {} or cols do
		if not taken[c] then
			c.CFrame += Vector3.new(0, delta(c.Position.X, c.Position.Z), 0)
			loose += 1
		end
	end
	for _, p in terrainOnly and {} or floor.MonsterSpawns:GetChildren() do
		p.CFrame += Vector3.new(0, delta(p.Position.X, p.Position.Z), 0)
	end
	for _, p in terrainOnly and {} or floor.Fireflies:GetChildren() do
		p.CFrame += Vector3.new(0, delta(p.Position.X, p.Position.Z), 0)
	end

	-- terrain: stretch the top of every ground column
	local Y0, Y1 = -48, 32
	local Z0 = math.floor((C.Z - HL) / 4) * 4
	local Z1 = math.ceil((C.Z + HL) / 4) * 4
	local raised = 0
	for zc = Z0, Z1 - 1, 64 do
		local ze = math.min(zc + 64, Z1)
		local region = Region3.new(Vector3.new(-256, Y0, zc), Vector3.new(256, Y1, ze))
		local ch = T:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		local mat, sol = ch.SolidMaterial, ch.SolidOccupancy
		for i = 1, 128 do
			for k = 1, (ze - zc) / 4 do
				local x, z = -256 + (i - 0.5) * 4, zc + (k - 0.5) * 4
				local d = 0
				for a = -1, 1, 2 do
					for b = -1, 1, 2 do
						d += delta(x + a, z + b) / 4
					end
				end
				if d > 0.1 then
					local top
					for j = (Y1 - Y0) / 4, 1, -1 do
						if sol[i][j][k] > 0.001 then
							top = j
							break
						end
					end
					local surface = top and Y0 + (top - 1) * 4 + sol[i][top][k] * 4
					-- only the walking ground (written 2 studs under the surface level), never a deeper rock or the stream bed
					if top and surface > BASE - 5.5 and surface < BASE - 2 + d then
						local new = BASE - 2 + d
						local m = mat[i][top][k]
						for j = top, (Y1 - Y0) / 4 do
							local base = Y0 + (j - 1) * 4
							local o = math.clamp((new - base) / 4, 0, 1)
							if o > 0.03 then
								sol[i][j][k] = o
								mat[i][j][k] = m
							end
						end
						raised += 1
					end
				end
			end
		end
		T:WriteVoxelChannels(region, 4, { SolidMaterial = mat, SolidOccupancy = sol, LiquidOccupancy = ch.LiquidOccupancy })
		task.wait()
	end
	floor:SetAttribute("Relief", true)
	return string.format("columns raised %d, models moved %d, colliders matched %d, loose %d", raised, moved, #cols - loose, loose)
end

return M
