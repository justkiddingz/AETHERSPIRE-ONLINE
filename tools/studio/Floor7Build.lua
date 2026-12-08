-- Floor7Build: puts Floor 7 "Aether Sanctum" + the Boss 7 arena (user approved 2026-12-07) into Workspace.Map.
-- Lives in the place as ServerStorage.WorldGen.Floor7Build; run in Edit mode: require(it:Clone()).Build(). Safe to re-run.
-- Needs ServerStorage.WorldGen.SanctumKit (imported kit model) and .SanctumLayout (StringValue, sanctum_export.py).
-- This floor is FLAT AND ORDERLY on purpose (user 2026-12-07), so the ground is Parts, not Terrain. Base height y = 3.
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local T = workspace.Terrain

local M = {}
local S = 2.85
local TOP, HW, HL = 3, 156, 286
local C = Vector3.new(0, TOP, 7783.566) -- floor centre, walking height
local SOUTH, NORTH = C.Z - HL, C.Z + HL
local ARENA = Vector3.new(0, TOP, 8259.73)
local ARENA_S, ARENA_N = ARENA.Z - 105, ARENA.Z + 105
local BRIDGE_FROM = HL + 14 -- the exported bridge starts here (floor offsets) and ends at the arena
local BRIDGE_STRETCH = (ARENA_S - NORTH) / (ARENA_S - C.Z - BRIDGE_FROM)

local function hex(s)
	return Color3.fromHex(s)
end
local LAWN, OUTER, PAVE, MARBLE, GOLD, AQUA = hex("93B968"), hex("7FA45E"), hex("D6CFBC"), hex("E2DDD0"), hex("F0BC45"), hex("3FB4E0")
local BED_GAP = 30 -- fewer flower beds (user 2026-12-07): none closer than this to another
local FLAT_LOOK = { pave = { PAVE, Enum.Material.SmoothPlastic }, gild = { GOLD, Enum.Material.SmoothPlastic },
	marbleP = { MARBLE, Enum.Material.SmoothPlastic }, aqua = { AQUA, Enum.Material.Glass } }

local NO_SHADOW = { Grass = true, Flowers = true, BlushFlowers = true, SunLilies = true, PearlMushrooms = true, FlowerBed = true,
	RockS = true, ArenaFloor = true }
local TRUNK = { WhiteTreeX1 = 0.4, WhiteTreeX2 = 0.8, GoldTreeX1 = 0.4, GoldTreeX2 = 0.8, LilacTreeX1 = 0.4, LilacTreeX2 = 0.8,
	BlushTreeX2 = 0.8 }
local PERSIST = { GreatHalo = true, WorldTree = true, ArenaWalls = true, GateSouth = true, GateNorth = true, ["Colossus1"] = true,
	["Colossus-1"] = true, CliffS = true, CliffM = true, CliffL = true }
local NO_FADE = { Camp = true, BossBridge = true, ArenaWalls = true, ArenaFloor = true, GateSouth = true, GateNorth = true,
	GreatHalo = true, WorldTree = true, HolyWall = true, HolyWallPlain = true, CliffS = true, CliffM = true, CliffL = true,
	RockL = true, SunDial = true, MarbleBench = true, Pool = true, Fountain = true }

local function folderOf(name)
	-- big built things never go in Nature / Env / GroundCover: WalkThroughFadeClient fades whatever you stand "inside" there
	-- (that made the boss bridge see-through, user 2026-12-07)
	if NO_FADE[name] and name ~= "Camp" and not name:find("^Cliff") and not name:find("^HolyWall") or name:find("^Island")
		or name:find("^Colossus") then
		return "Structures"
	end
	if name:find("Tree") and name ~= "WorldTree" then
		return "Env"
	elseif name == "BushS" or name == "BushL" then
		return "Nature"
	elseif name == "Grass" or name == "Flowers" or name == "BlushFlowers" or name == "SunLilies" or name == "PearlMushrooms"
		or name == "RockS" then
		return "GroundCover"
	elseif name:find("^Cliff") or name:find("^HolyWall") then
		return "Mountains"
	elseif name == "FlowerBed" or name:find("^Seal") then
		return "Beds"
	elseif name == "Camp" then
		return "Camp"
	end
	return "Env"
end

local folders = {}
local function folder(parent, name)
	local key = parent.Name .. "/" .. name
	local f = folders[key]
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f:SetAttribute("PlaceGroup", "B")
		f.Parent = parent
		folders[key] = f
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

local function slab(parent, name, x0, x1, z0, z1, top, thick, color, material, collide)
	local p = solid(parent, name, CFrame.new((x0 + x1) / 2, top - thick / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, thick, z1 - z0))
	p.Transparency = 0
	p.Color, p.Material = color, material
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CanCollide = collide
	p.CanQuery = collide
	return p
end

local function box(cx, cy, sx, sy, h, yaw) return { cx, cy, sx, sy, h, yaw or 0 } end
local function cyl(cx, cy, r, h) return { cx, cy, r, h, cyl = true } end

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

-- user rule 2026-12-07: nothing up to the character's height (5.5 studs) gets an invisible wall - you jump on it
local LOW_M = 5.5 / S
local STAND = {
	Hedge = { box(0, 0, 5.15, 1.55, 0.9) },
	MarbleBench = { box(0, 0, 3.0, 1.0, 0.67), box(0, 0.42, 3.05, 0.22, 1.47) },
}
-- round low things: {radius share of the footprint, collider top in studs (nil = the model's own top)}
local ROUND = { RockS = { 0.38 }, RockL = { 0.38 }, Pool = { 0.47, 1.2 }, Fountain = { 0.47, 1.2 }, SunDial = { 0.47, 1.25 } }

-- anti-climb standard: every tall thing = straight walls 5 m (14 studs) or more, no steps
local function wallsFor(data, name, s)
	if TRUNK[name] then
		return { cyl(0, 0, TRUNK[name], 5 / s) }
	end
	if name == "BossBridge" then -- the bridge keeps the invisible rails it already has
		return {}
	end
	local w = data.walls[name]
	if STAND[name] then
		return STAND[name]
	end
	if not w or w.top * s <= LOW_M then -- low things are handled by lowSolid()
		return {}
	end
	local list = {}
	local h = math.max(5, math.min(w.top * s, 12)) / s
	for _, r in w.rects do
		table.insert(list, box(r[1], r[2], r[3], r[4], h))
	end
	return list
end

local function lowSolid(parent, name, model, ground)
	local info = ROUND[name]
	if not info then
		return
	end
	local cf, size = model:GetBoundingBox()
	local top = info[2] or (cf.Position.Y + size.Y / 2 - ground - 0.15)
	if top < 0.5 or top > 5.5 then
		return
	end
	local d = math.min(size.X, size.Z) * info[1] * 2
	solid(parent, "Col", CFrame.new(cf.Position.X, ground + top / 2 - 1.5, cf.Position.Z), Vector3.new(d, top + 3, d), "cyl")
end

local function backupOnce()
	if game.ServerStorage:FindFirstChild("Floor7_before_sanctum") then
		return
	end
	local backup = Instance.new("Folder")
	backup.Name = "Floor7_before_sanctum"
	for _, c in { workspace.Map.Floor7, workspace.Map.Floor7Boss, workspace.Map.Bounds } do
		c:Clone().Parent = backup
	end
	local region = Region3int16.new(Vector3int16.new(-256 / 4, -64 / 4, 7496 / 4), Vector3int16.new(256 / 4 - 1, 128 / 4 - 1, 8664 / 4 - 1))
	local copy = T:CopyRegion(region)
	copy.Name = "Terrain_from_7496"
	copy.Parent = backup
	for _, d in backup:GetDescendants() do
		for _, tag in CS:GetTags(d) do
			CS:RemoveTag(d, tag)
		end
	end
	backup.Parent = game.ServerStorage
end

local function buildGround(data)
	local floor, boss = workspace.Map.Floor7, workspace.Map.Floor7Boss
	for z = 7496, 8660, 200 do
		local to = math.min(z + 200, 8664)
		T:FillBlock(CFrame.new(0, 12, (z + to) / 2), Vector3.new(824, 72, to - z), Enum.Material.Air)
		task.wait()
	end

	-- the canals beside the avenue are REAL water (user 2026-12-07), so the floor is a base slab 2 studs down with the
	-- lawn laid on top of it everywhere except the canal pools. Pools sit on the 4-stud terrain grid.
	local g = floor.Ground
	g.Size, g.CFrame = Vector3.new(HW * 2, 8, HL * 2), CFrame.new(C.X, TOP - 6, C.Z)
	g.Material, g.Color, g.Transparency = Enum.Material.Slate, hex("5C7C8A"), 0

	local pools = {} -- [side] = { {z0, z1} ... }
	for _, f in data.flats do
		if f[1] == "aqua" then
			local x, z, sz = f[2], f[3], f[5]
			local z0, z1 = math.max(z - sz / 2, -HL), math.min(z + sz / 2, HL)
			if z1 - z0 > 0.1 then
				local a, b = math.ceil((C.Z + z0) / 4) * 4, math.floor((C.Z + z1) / 4) * 4
				if b - a >= 4 then
					local side = x > 0 and 1 or -1
					pools[side] = pools[side] or {}
					table.insert(pools[side], { a, b })
				end
			end
		end
	end
	local lawn = folder(floor, "Lawn")
	local function turf(x0, x1, z0, z1)
		if z1 - z0 > 0.05 then
			slab(lawn, "Lawn", x0, x1, z0, z1, TOP, 2, LAWN, Enum.Material.Grass, true)
		end
	end
	turf(-HW, -24, SOUTH, NORTH)
	turf(-16, 16, SOUTH, NORTH)
	turf(24, HW, SOUTH, NORTH)
	local canals = folder(floor, "Canals")
	for _, side in { -1, 1 } do
		local x0, x1 = side == 1 and 16 or -24, side == 1 and 24 or -16
		local list = pools[side] or {}
		table.sort(list, function(p, q) return p[1] < q[1] end)
		local from = SOUTH
		for _, pool in list do
			local a, b = pool[1], pool[2]
			turf(x0, x1, from, a)
			from = b
			local mats, occ = {}, {}
			local nz = (b - a) / 4
			for i = 1, 2 do
				mats[i], occ[i] = { {} }, { {} }
				for k = 1, nz do
					mats[i][1][k], occ[i][1][k] = Enum.Material.Water, 0.66
				end
			end
			T:WriteVoxels(Region3.new(Vector3.new(x0, 0, a), Vector3.new(x1, 4, b)), 4, mats, occ)
			-- the rim overhangs the pool by o and reaches the pool floor, so no face is shared with the lawn (flicker)
			local o = 0.15
			for _, kerb in { { x0 - 0.9, x0 + o, a - 0.9, b + 0.9 }, { x1 - o, x1 + 0.9, a - 0.9, b + 0.9 }, { x0 + o, x1 - o, a - 0.9, a + o },
				{ x0 + o, x1 - o, b - o, b + 0.9 } } do
				slab(canals, "Kerb", kerb[1], kerb[2], kerb[3], kerb[4], TOP + 0.22, 2.22, MARBLE, Enum.Material.SmoothPlastic, false)
			end
		end
		turf(x0, x1, from, NORTH)
	end

	local ground = folder(floor, "Outer")
	for _, sx in { -1, 1 } do
		slab(ground, "OuterLawn", math.min(sx * HW, sx * 412), math.max(sx * HW, sx * 412), SOUTH, NORTH, TOP - 0.05, 8, OUTER, Enum.Material.Grass, true)
		slab(ground, "OuterLawn", math.min(sx * 139, sx * 412), math.max(sx * 139, sx * 412), ARENA_S, ARENA_N, TOP - 0.05, 8, OUTER, Enum.Material.Grass, true)
	end
	slab(ground, "OuterLawn", -412, 412, ARENA_N, 8664, TOP - 0.05, 8, OUTER, Enum.Material.Grass, true)

	-- the lake the bridge crosses: terrain water over a stone bed, marble quays on both shores
	local lake = folder(floor, "Lake")
	slab(lake, "Bed", -412, 412, NORTH, ARENA_S, -8, 4, hex("5C7C8A"), Enum.Material.Slate, true)
	T:FillBlock(CFrame.new(0, -2.5, (NORTH + ARENA_S) / 2), Vector3.new(824, 9, ARENA_S - NORTH - 4), Enum.Material.Water)
	for _, edge in { { NORTH - 0.5, NORTH + 2.5 }, { ARENA_S - 2.5, ARENA_S + 0.5 } } do
		slab(lake, "Quay", -412, 412, edge[1], edge[2], TOP + 0.06, 12, MARBLE, Enum.Material.SmoothPlastic, false)
	end

	for _, p in { boss.Ground, table.unpack(boss.Apron:GetChildren()) } do
		p.Material, p.Color = Enum.Material.SmoothPlastic, hex("D9D2C2")
	end

	local flats = folder(floor, "Paving")
	for i, f in data.flats do
		local col, x, z, sx, sz, h = f[1], f[2], f[3], f[4], f[5], f[6]
		local look = FLAT_LOOK[col]
		local z0, z1 = math.max(z - sz / 2, -HL), math.min(z + sz / 2, HL)
		local overCanal = col == "marbleP" and math.abs(math.abs(x) - 19) < 1 and sx > 7 and sx < 10
		if look and col ~= "aqua" and not overCanal and z1 - z0 > 0.1 then
			slab(flats, "Flat_" .. col, x - sx / 2, x + sx / 2, C.Z + z0, C.Z + z1, TOP + h * S + (col == "gild" and 0.06 or 0) + (i % 7) * 0.002, 0.4, look[1], look[2],
				false)
		end
	end

	local patches = folder(floor, "MonsterGround")
	for _, q in data.patches do
		local p = solid(patches, "Patch", CFrame.new(C.X + q[1], TOP - 0.34, C.Z + q[2]), Vector3.new(27, 0.8, 27), "cyl")
		p.Transparency, p.Color, p.Material = 0, hex("B9A868"), Enum.Material.Ground
		p.CanCollide, p.CanQuery = false, false
	end
end

local function buildCamp(colF, base)
	local floor = workspace.Map.Floor7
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
			solid(colF, "CampFence", CFrame.lookAt(p - Vector3.new(0, 5, 0), Vector3.new(centre.X, p.Y - 5, centre.Z)),
				Vector3.new(math.pi * 2 * R * S / N + 0.2, 8, 1.4))
		end
	end
	local list = { -- heights = what you see: low things are 0.5-1.9 m (jump on them), tall things 5 m
		cyl(-5.6, -3.4, 1.5, 5), box(3.4, -6.4, 2.6, 0.6, 5, math.rad(-15)), cyl(0, 0, 1.4, 0.45), -- waystone, board, fire ring
		box(-6.2, 1.8, 3.6, 3.4, 5, math.rad(65)), cyl(0.3, 6.8, 2.2, 5.5), box(6.4, 2.0, 3.6, 3.4, 5, math.rad(-65)), -- tents
		box(4.7, -1.6, 2.0, 1.1, 0.9), cyl(-4.4, 4.6, 0.4, 5), cyl(4.2, 4.9, 0.4, 5), -- chart table, lamps
		box(-4.7, -2.4, 1.1, 1.1, 0.9), box(-5.4, -1.7, 0.8, 0.8, 0.7), cyl(-3.6, -3.2, 0.55, 1.0), cyl(3.4, 3.4, 0.55, 1.0),
		cyl(2.2, 2.3, 0.7, 0.9), box(-5.6, -0.05, 1.1, 1.3, 1.2), box(-2.2, 8.4, 1.1, 0.35, 1.2), box(3.0, 8.3, 1.1, 0.35, 1.2),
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

	local fx = folder(floor, "CampFX")
	local function copy(src, pos)
		local p = src:Clone()
		p.CFrame = CFrame.new(pos) * src.CFrame.Rotation
		p.Parent = fx
		return p
	end
	copy(f3.CampFX.Campfire, at(0, 0, 1.57))
	local ws = copy(f3.CampFX.WaystoneLight, at(-5.6, -3.4, 11.8))
	ws:SetAttribute("Waystone", "Floor7")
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
	for _, d in fx:GetDescendants() do -- the camp floor is white marble: softer fire and torches than on dark ground
		if d:IsA("PointLight") then
			local v = d.Parent.Name == "Campfire" and 1.3 or (d.Parent.Name == "Torch" and 0.5 or 0.8)
			d.Brightness = v
			if d:GetAttribute("Night") then
				d:SetAttribute("Night", v)
			end
		end
	end
	local seats = folder(floor, "CampSeats")
	local seat = f3.CampSeats:GetChildren()[1]
	for i, a in { -0.5, 0.75, 2.4, 3.65 } do
		local p = seat:Clone()
		p.Name = "LogSeat" .. i
		local pos = at(math.cos(a) * 2.7, math.sin(a) * 2.7, 1.7)
		p.CFrame = CFrame.lookAt(pos, Vector3.new(centre.X, pos.Y, centre.Z))
		p.Parent = seats
	end

	local pads = workspace.Map.WarpPads
	local old = pads:FindFirstChild("WarpPad_Floor7")
	if old then
		old:Destroy()
	end
	local pad = pads.WarpPad_Floor3:Clone()
	pad.Name = "WarpPad_Floor7"
	pad:SetAttribute("WarpPoint", "Floor7")
	pad:SetAttribute("Waystone", "Floor7")
	pad:SetAttribute("PlaceGroup", "B")
	pad.CFrame = CFrame.new(at(-5.6, -3.4, 1.42))
	pad.Parent = pads
	return pad.Position
end

-- golden fireflies and lamp light (nights must be neither too dark nor blown out), a few soft shafts of light
local GOLDL, WHITEL = Color3.fromRGB(255, 214, 120), Color3.fromRGB(220, 232, 255)

local function atmosphere(data)
	local floor, boss = workspace.Map.Floor7, workspace.Map.Floor7Boss
	local template = workspace.Map.Floor2.Fireflies:GetChildren()[1]
	local rng = Random.new(707)
	local function fireflies(parent, x, y, z)
		local p = template:Clone()
		p.CFrame = CFrame.new(x, y, z)
		local colour = rng:NextNumber() < 0.7 and GOLDL or WHITEL
		for _, d in p:GetDescendants() do
			if d:IsA("ParticleEmitter") then
				d.Color = ColorSequence.new(colour)
				d.Rate = 3
			elseif d:IsA("PointLight") then
				d.Color, d.Range = colour, 16
				d:SetAttribute("Night", 0.35)
			end
		end
		p.Parent = parent
	end
	local ff = folder(floor, "Fireflies")
	for row = 0, 12 do
		for col = -3, 3 do
			fireflies(ff, C.X + col * 44 + rng:NextNumber(-12, 12), TOP + rng:NextNumber(3.5, 7), C.Z - 264 + row * 44 + rng:NextNumber(-12, 12))
		end
	end
	local bf = folder(boss, "Fireflies")
	for _, band in { { 36, 8 }, { 66, 12 } } do
		for i = 0, band[2] - 1 do
			local a = i * 2 * math.pi / band[2] + band[1]
			fireflies(bf, ARENA.X + math.cos(a) * band[1], TOP + 4 + (i % 4), ARENA.Z + math.sin(a) * band[1])
		end
	end

	local function spot(parent, pos, colour, range, night)
		local p = solid(parent, "SanctumLight", CFrame.new(pos), Vector3.new(1, 1, 1))
		p.CanCollide, p.CanQuery = false, false
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = colour, range, 0.15, false
		l:SetAttribute("Day", 0.15)
		l:SetAttribute("Night", night)
		CS:AddTag(l, "DNLight")
		l.Parent = p
	end
	local LIGHTS = { HolyLamp = { 9, 20, 0.35 }, LightColumn = { 17, 18, 0.2 }, Rotunda = { 14, 28, 0.6 }, GateSouth = { 30, 36, 0.5 },
		GateNorth = { 30, 36, 0.5 }, Fountain = { 8, 18, 0.4 }, Colossus1 = { 28, 32, 0.4 }, ["Colossus-1"] = { 28, 32, 0.4 } }
	local lf, lb = folder(floor, "Lights"), folder(boss, "Lights")
	for _, e in data.props do
		local name = data.names[e[1] + 1]
		local info = LIGHTS[name]
		if info then
			local x, z = C.X + e[2], C.Z + e[3]
			if name:find("^Colossus") then
				x, z = C.X + (name == "Colossus1" and -46 or 46), z - 14 -- the mesh sits left / right of its anchor
			end
			spot(z > NORTH and lb or lf, Vector3.new(x, TOP + info[1] * (name:find("Gate") and 1 or e[5]), z), GOLDL, info[2], info[3])
		end
	end
	for _, o in { { -34, 8 }, { 34, 8 }, { -34, -60 }, { 34, 60 }, { 0, 0 } } do
		spot(lb, ARENA + Vector3.new(o[1], 18, o[2]), WHITEL, 48, 0.35)
	end

	local shafts = folder(floor, "LightShafts")
	for _, s in { { -52, NORTH - 30, -22 }, { 52, NORTH - 30, 22 }, { 0, ARENA_N + 150, 0 }, { -90, ARENA.Z, -30 }, { 90, ARENA.Z, 30 } } do
		local p = solid(shafts, "Shaft", CFrame.new(s[1], TOP, s[2]), Vector3.new(1, 1, 1))
		p.CanCollide, p.CanQuery = false, false
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a1.Position = Vector3.new(s[3], 260, 0)
		a0.Parent, a1.Parent = p, p
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a0, a1
		beam.Width0, beam.Width1 = 20, 6
		beam.FaceCamera = true
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Color = ColorSequence.new(Color3.fromRGB(255, 232, 170))
		beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.88), NumberSequenceKeypoint.new(0.6, 0.93),
			NumberSequenceKeypoint.new(1, 1) })
		beam.Parent = p
	end
end

local function bossWalls()
	local map = workspace.Map
	local bounds = map.Bounds
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor7Boss" then
			p:Destroy()
		end
	end
	local outer
	for _, p in bounds:GetChildren() do
		if math.abs(p.Position.Z - ARENA.Z) < 108 and math.abs(math.abs(p.Position.X) - 107) < 1 then
			outer = p
		end
	end
	local f4 = map.Floor4Boss.Ground.Position
	local walls = 0
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor4Boss" then
			local d = p.Position - f4
			local size, dz = p.Size, d.Z
			if size.Z > 20 and size.X < 10 and math.abs(d.X) < 20 then -- corridor side wall, cut at this ground's edge
				local from, to = math.abs(d.Z) - size.Z / 2, 107
				size = Vector3.new(size.X, size.Y, to - from)
				dz = math.sign(d.Z) * (from + to) / 2
			end
			local w = p:Clone()
			w.Size = Vector3.new(size.X, outer.Size.Y, size.Z)
			w.Position = Vector3.new(ARENA.X + d.X, outer.Position.Y, ARENA.Z + dz)
			w:SetAttribute("BossBox", "Floor7Boss")
			w:SetAttribute("PlaceGroup", "B")
			w.Parent = bounds
			walls += 1
		end
	end
	return walls
end

function M.Build()
	local map = workspace.Map
	local floor, boss = map.Floor7, map.Floor7Boss
	assert(math.abs(floor.Ground.Position.Z - C.Z) < 1, "Floor7 is not where this builder expects it")
	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.SanctumLayout.Value)
	local templates, origin = {}, nil
	for _, d in gen.SanctumKit:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = templates[d.Name] or d
			local plain = d.Name:gsub("%.%d+$", "")
			templates[plain] = templates[plain] or d
			if d.Name:find("^KA_Origin") then
				origin = d.CFrame
			end
		end
	end
	assert(origin, "no origin mesh in SanctumKit")

	backupOnce()
	for _, root in { floor, boss } do
		for _, c in root:GetChildren() do
			if c.Name ~= "Ground" and c.Name ~= "Apron" then
				c:Destroy()
			end
		end
	end
	folders = {}
	local oldBridge = map.Bridges:FindFirstChild("Bridge_Floor7_to_Floor7Boss_Visual")
	if oldBridge then
		for _, d in { oldBridge, table.unpack(oldBridge:GetDescendants()) } do
			for _, tag in CS:GetTags(d) do
				CS:RemoveTag(d, tag)
			end
		end
		oldBridge.Parent = game.ServerStorage.Floor7_before_sanctum
	end

	buildGround(data)

	local colF, colB = folder(floor, "Collision"), folder(boss, "Collision")
	local count, campBase = 0, nil
	local function place(name, base, s, parent)
		local model = Instance.new("Model")
		model.Name = name
		local stretch = name == "BossBridge"
		for _, info in data.pieces[name] do
			local t = assert(templates[info.n], "no mesh " .. info.n)
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = info.n:sub(4)
			local rel = origin:ToObjectSpace(t.CFrame)
			p.Size = t.Size * s
			p.CFrame = base * (rel.Rotation + rel.Position * s)
			if stretch then -- the bridge covers the whole gap from shore to shore
				local z = p.Position.Z - C.Z
				local size = p.Size
				if math.abs(p.CFrame.RightVector.X) > 0.7 then
					p.Size = Vector3.new(size.X, size.Y, size.Z * BRIDGE_STRETCH)
				end
				p.CFrame += Vector3.new(0, 0, (NORTH + (z - BRIDGE_FROM) * BRIDGE_STRETCH) - p.Position.Z)
			end
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			pcall(function()
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			end)
			if info.glow then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromHex(info.glow)
				p.CastShadow = false
				if info.k:find("^glass") then
					p.Transparency = 0.25
				end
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
		if PERSIST[name] then
			model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
		local where = folderOf(name)
		if where == "Env" and not NO_FADE[name] and not name:find("^Island") and not name:find("^Colossus") then
			CS:AddTag(model, "Occluder")
		end
		model.Parent = folder(parent, where)
		return model
	end

	local kept, dropped = {}, {}
	for _, e in data.props do
		if data.names[e[1] + 1] == "FlowerBed" then
			local free = true
			for _, k in kept do
				if (k[2] - e[2]) ^ 2 + (k[3] - e[3]) ^ 2 < BED_GAP ^ 2 then
					free = false
					break
				end
			end
			table.insert(free and kept or dropped, e)
		end
	end
	local PLANT = { Grass = true, Flowers = true, BlushFlowers = true, SunLilies = true, PearlMushrooms = true, FlowerBed = true }
	local function thinned(e, name)
		if name == "Hedge" then -- columns at 36 / 71 / 107 only (user 2026-12-07: fewer planters)
			local x = math.abs(e[2])
			return math.abs(x - 54) < 4 or math.abs(x - 89) < 4 or math.abs(x - 124) < 4
		end
		if PLANT[name] then
			for _, d in dropped do
				if math.abs(d[2] - e[2]) < 4.5 and math.abs(d[3] - e[3]) < 4.5 then
					return true
				end
			end
		end
		return false
	end

	for _, e in data.props do
		local name = data.names[e[1] + 1]
		if thinned(e, name) then
			continue
		end
		local x, z, s = C.X + e[2], C.Z + e[3], e[5]
		local y = TOP
		if name == "ArenaFloor" then
			y = TOP - 0.25
		elseif name == "BossBridge" then
			y = TOP - 0.62 -- deck top level with both shores
		elseif name:find("^Cliff") then
			y = TOP - 1
		elseif name == "FlowerBed" then
			y = TOP + 0.02
		end
		local inArena = z > NORTH + 4 and name ~= "BossBridge"
		local base = CFrame.new(x, y + e[4], z) * CFrame.Angles(0, math.rad(e[6]), 0)
		local model = place(name, base, s, inArena and boss or floor)
		lowSolid(inArena and colB or colF, name, model, TOP)
		for _, c in wallsFor(data, name, s) do
			addCollider(inArena and colB or colF, base, c, s)
		end
		if name == "Camp" then
			campBase = base
		end
		count += 1
		if count % 60 == 0 then
			task.wait()
		end
	end

	local padAt = buildCamp(colF, campBase)
	atmosphere(data)

	local spawns = folder(floor, "MonsterSpawns")
	local LEVELS = { "91-93", "94-97", "98-100" }
	for i, sp in data.spawns do
		local p = solid(spawns, "Spawn_" .. i, CFrame.new(C.X + sp[1], TOP + 0.5, C.Z + sp[2]), Vector3.new(2, 1, 2))
		p.CanCollide, p.CanQuery = false, false
		p:SetAttribute("Role", sp[3] == 0 and "Melee" or "Ranged")
		p:SetAttribute("Zone", sp[4])
		p:SetAttribute("Pack", sp[5])
		p:SetAttribute("Levels", LEVELS[sp[4]])
		CS:AddTag(p, "PlannedSpawn")
	end

	local walls = bossWalls()
	require(gen.DeepWalls:Clone()).Apply()

	-- the golden air of this floor (StarterPlayerScripts.SanctumAirClient)
	floor:SetAttribute("SanctumMin", Vector3.new(-HW, -20, SOUTH))
	floor:SetAttribute("SanctumMax", Vector3.new(HW, 220, ARENA_S))
	boss:SetAttribute("SanctumMin", Vector3.new(-139, -20, ARENA_S))
	boss:SetAttribute("SanctumMax", Vector3.new(139, 220, ARENA_N))

	local parts = 0
	for _, root in { floor, boss } do
		for _, d in root:GetDescendants() do
			if d:IsA("BasePart") then
				parts += 1
			end
		end
	end
	return string.format("props %d, spawns %d, parts %d, boss walls %d, pad %.1f, %.1f, %.1f, camp %s", count, #data.spawns, parts,
		walls, padAt.X, padAt.Y, padAt.Z, tostring(campBase.Position))
end

return M
