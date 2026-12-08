-- CapitalBuild: puts the capital "Aurelion" (Blender kit + layout, 2026-12-07) into Workspace.Map.Town.
-- Lives in the place as ServerStorage.WorldGen.CapitalBuild; run in Edit mode: require(it:Clone()).Build()
-- Needs ServerStorage.WorldGen.CapitalKit (imported kit model) and .CapitalLayout (StringValue, capital_export.py).
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")

local M = {}
local S = 2.85
local CENTER = Vector3.new(0, 21, 3532.8)
local GROUND_TOP = 0.1 -- metres: walkable surface above the mesh ground (tiles / paving)

local TEX = {
	city = "rbxassetid://90519530393496",
	plants = "rbxassetid://76755114286311",
	Green = "rbxassetid://82218456004969",
	Lime = "rbxassetid://125452682810170",
	Pink = "rbxassetid://135152430598911",
	Yellow = "rbxassetid://137325676380083",
}
local PLANTS = { FlowersPink = true, FlowersYellow = true, GrassClump = true, Fern = true }
local COLOURED = { TreeRound = true, TreeTall = true, TreeTier = true, Bush = true }
local NO_SHADOW = { FlowersPink = true, FlowersYellow = true, GrassClump = true, Fern = true, TreeBed = true, Bush = true,
	Ground = true, Tiles = true, Underside = true }
local FOLDER_OF = {
	Wall8m = "Walls", Tower = "Walls", WaterGate = "Walls", Gate = "Walls",
	Spire = "Buildings", SpireRings = "Buildings", Bridge = "Props", Lamp = "Props", BannerBlue = "Props", BannerRed = "Props",
	Planter = "Props", TreeBed = "Props", TreeRound = "Nature", TreeTall = "Nature", TreeTier = "Nature", Bush = "Nature",
	FlowersPink = "GroundCover", FlowersYellow = "GroundCover", GrassClump = "GroundCover", Fern = "GroundCover",
	Ground = "Ground", Tiles = "Ground", Underside = "Ground",
}
local NO_FADE = { Bridge = true, Lamp = true, BannerBlue = true, BannerRed = true, Planter = true, TreeBed = true, Bush = true,
	FlowersPink = true, FlowersYellow = true, GrassClump = true, Fern = true, Ground = true, Tiles = true, Underside = true,
	SpireRings = true }

-- metres in the concept (Blender x, y, z-up) -> world studs
local function W(x, y, z)
	return CENTER + Vector3.new(-x * S, z * S, y * S)
end

local folders = {}
local function folder(name)
	local f = folders[name]
	if not f then
		local town = workspace.Map.Town
		f = town:FindFirstChild(name) or Instance.new("Folder")
		f.Name = name
		f:SetAttribute("PlaceGroup", "B")
		f.Parent = town
		folders[name] = f
	end
	return f
end

local function block(parent, name, cf, size, shape)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Transparency = 1
	p.CastShadow = false
	p.CanTouch = false
	p.Material = Enum.Material.Cobblestone
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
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

-- collider entry {kind, cx, cy, z0, z1, sx, sy, rz} in metres, inside frame `base` with scales s (all) and wx (width)
local function collider(parent, name, base, c, s, wx)
	local kind, cx, cy, z0, z1, sx, sy, rz = table.unpack(c)
	local cf = base * CFrame.new(-cx * S * s * wx, (z0 + z1) / 2 * S * s, cy * S * s) * CFrame.Angles(0, rz, 0)
	return block(parent, name, cf, Vector3.new(sx * S * s * wx, (z1 - z0) * S * s, sy * S * s), kind)
end

function M.Build()
	local town = workspace.Map.Town
	town:ClearAllChildren()
	folders = {}
	local gen = game.ServerStorage.WorldGen
	local kit = gen.CapitalKit
	local data = Http:JSONDecode(gen.CapitalLayout.Value)

	local templates, origin = {}, nil
	for _, d in kit:GetDescendants() do
		if d:IsA("MeshPart") then
			local n = d.Name:gsub("%.%d+$", "")
			templates[n] = d
			if n == "KIT_Origin" then
				origin = d.Position
			end
		end
	end

	local function piece(name, base, s, wx, colour, parentName)
		local model = Instance.new("Model")
		model.Name = name
		for _, info in data.pieces[name] do
			local key = info.name:gsub("%.%d+$", "")
			local t = assert(templates[key], "no mesh " .. key)
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = key:sub(5)
			local off = t.Position - origin
			p.Size = Vector3.new(t.Size.X * s * wx, t.Size.Y * s, t.Size.Z * s)
			p.CFrame = base * CFrame.new(off.X * s * wx, off.Y * s, off.Z * s)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			pcall(function()
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			end)
			p.CastShadow = not NO_SHADOW[name]
			if info.glow and info.glow ~= "null" then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromHex(info.color)
				p.CastShadow = false
				-- shop doors do not glow (user 2026-12-07): DOOR_PLAIN
				local plainDoor = (name == "Shop" or name == "Boutique") and info.glow == "lamp"
				if plainDoor or (name == "Vault" and info.glow == "aether") then
					p.Material = Enum.Material.SmoothPlastic
					p.Color = plainDoor and Color3.fromRGB(168, 122, 72) or Color3.fromRGB(88, 170, 196)
				end
				if info.glow == "lamp" and (name == "Lamp" or name == "Bridge") then
					CS:AddTag(p, "NightNeon")
				end
				if info.glow == "lamp" and name == "Lamp" then
					local l = Instance.new("PointLight")
					l.Color = Color3.fromRGB(255, 196, 120)
					l.Range, l.Brightness = 24, 0
					l:SetAttribute("Day", 0)
					l:SetAttribute("Night", 1.3)
					l.Parent = p
					CS:AddTag(l, "DNLight")
				end
			else
				p.Material = Enum.Material.SmoothPlastic
				p.Color = Color3.new(1, 1, 1)
				p.TextureID = COLOURED[name] and TEX[colour or "Green"] or (PLANTS[name] and TEX.plants or TEX.city)
				if COLOURED[name] or PLANTS[name] then
					pcall(function()
						p.DoubleSided = true
					end)
				end
			end
			p.Parent = model
		end
		model.WorldPivot = base
		if not NO_FADE[name] then
			CS:AddTag(model, "Occluder")
		end
		model.Parent = folder(parentName or FOLDER_OF[name] or "Buildings")
		return model
	end

	-- ground, tiles, rocks underneath
	local centre = CFrame.new(CENTER)
	for _, n in { "Ground", "Underside" } do -- the square tiles were removed (user 2026-12-07)
		piece(n, centre, 1, 1)
	end

	local colFolder = folder("Collision")
	local spireBase
	for i, e in data.layout do
		local base = CFrame.new(W(e.x, e.y, e.z)) * CFrame.Angles(0, e.rz, 0)
		piece(e.p, base, e.s, e.sx, e.c)
		if e.thick then
			piece(e.p, base * CFrame.Angles(0, 1.3, 0), e.s * 0.97, e.sx, e.c)
		end
		for _, c in data.colliders[e.p] or {} do
			collider(colFolder, e.p .. "_Col", base, c, e.s, e.sx)
		end
		if e.p == "Spire" then
			spireBase = base
		end
		if e.p == "Bridge" then -- two ramps and a flat top, plus the parapets
			local function at(x, y, z)
				return (base * CFrame.new(-x * S, z * S, y * S)).Position
			end
			local deck = { { -4.0, 0.05 }, { -1.3, 0.92 }, { 1.3, 0.92 }, { 4.0, 0.05 } }
			for j = 1, 3 do
				local a = at(deck[j][1], 0, deck[j][2])
				local b = at(deck[j + 1][1], 0, deck[j + 1][2])
				local cf = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -0.4, 0)
				block(colFolder, "BridgeDeck", cf, Vector3.new(5.3 * S, 0.8, (b - a).Magnitude + 0.1))
			end
			for _, side in { -2.8, 2.8 } do
				collider(colFolder, "BridgeRail", base, { "box", 0, side, 0, 1.7, 7.0, 0.4, 0 }, 1, 1)
			end
		end
		if i % 40 == 0 then
			task.wait()
		end
	end

	-- spire rings turn slowly round the crystal
	if spireBase then
		local rings = piece("SpireRings", spireBase, 1, 1)
		for _, p in rings:GetChildren() do
			p:SetAttribute("SpinSpeed", 6)
			p:SetAttribute("SpinPivot", Vector3.new(spireBase.X, p.Position.Y, spireBase.Z))
			p:SetAttribute("BobAmp", 0.8)
			p:SetAttribute("BobSpeed", 0.7)
			p:SetAttribute("BobSeed", 3)
			CS:AddTag(p, "Spin")
		end
	end

	-- walkable ground: invisible strips that leave the moat and canals open
	local water = data.water
	local RI, RO, CW, EDGE, CH = water.ri, water.ro, water.cw, water.edge, water.floor
	local breaks = {}
	local function addRange(a, b, step)
		local n = math.max(1, math.ceil((b - a) / step - 1e-6))
		for i = 0, n - 1 do
			table.insert(breaks, a + (b - a) * i / n)
		end
	end
	addRange(-EDGE, -58, 2)
	addRange(-58, -RO, 100)
	addRange(-RO, -RI, 0.6)
	addRange(-RI, -CW, 0.8)
	addRange(-CW, CW, 1.2)
	addRange(CW, RI, 0.8)
	addRange(RI, RO, 0.6)
	addRange(RO, 58, 100)
	addRange(58, EDGE, 2)
	table.insert(breaks, EDGE)
	local th = GROUND_TOP - CH
	for i = 1, #breaks - 1 do
		local y0, y1 = breaks[i], breaks[i + 1]
		local y = (y0 + y1) / 2
		local half = math.abs(y) <= 58 and EDGE or EDGE - (math.abs(y) - 58)
		local xi = math.abs(y) < RI and math.sqrt(RI * RI - y * y) or 0
		local xo = math.abs(y) < RO and math.sqrt(RO * RO - y * y) or 0
		local spans = {}
		local start = water.start or RO
		if math.abs(y) < CW then
			spans = { { -start, -xo }, { -xi, xi }, { xo, start } }
		elseif math.abs(y) < RI then
			spans = { { -half, -xo }, { -xi, xi }, { xo, half } }
		elseif math.abs(y) < RO then
			spans = { { -half, -xo }, { xo, half } }
		else
			spans = { { -half, half } }
		end
		for _, sp in spans do
			if sp[2] - sp[1] > 0.05 then
				collider(colFolder, "Ground", centre, { "box", (sp[1] + sp[2]) / 2, y, CH, GROUND_TOP, sp[2] - sp[1], y1 - y0, 0 }, 1, 1)
			end
		end
	end
	collider(colFolder, "ChannelFloor", centre, { "box", 0, 0, CH - 1, CH, EDGE * 2, EDGE * 2, 0 }, 1, 1)
	-- bright bed under the water, so it reads blue like the first town's stream
	for _, bed in { { 0, RO * 2, RO * 2 }, { ((water.start or RO) + EDGE) / 2, EDGE - (water.start or RO) + 1, CW * 2 },
		{ -((water.start or RO) + EDGE) / 2, EDGE - (water.start or RO) + 1, CW * 2 } } do
		local p = collider(folder("Ground"), "WaterBed", centre, { "box", bed[1], 0, CH - 0.2, CH + 0.03, bed[2] - 0.1, bed[3] - 0.05, 0 }, 1, 1)
		p.Transparency, p.Material, p.Color = 0, Enum.Material.SmoothPlastic, Color3.fromHex("3FAEE0")
		p.CanCollide, p.CanQuery = false, false
	end
	for _, c in data.ground do
		collider(colFolder, "Kerb", centre, c, 1, 1)
	end
	collider(colFolder, "WarpDais", centre, { "cyl", 0, -27, 0, 0.2, 6, 6, 0 }, 1, 1)
	collider(colFolder, "ShrineDais", centre, { "cyl", 47, 47, 0, 0.3, 13.2, 13.2, 0 }, 1, 1)

	-- REAL Roblox water in the moat and canals (surface 1 stud under the ground)
	local T = workspace.Terrain
	local x0, x1 = math.floor((CENTER.X - EDGE * S) / 4) * 4, math.ceil((CENTER.X + EDGE * S) / 4) * 4
	local z0, z1 = math.floor((CENTER.Z - EDGE * S) / 4) * 4, math.ceil((CENTER.Z + EDGE * S) / 4) * 4
	local region = Region3.new(Vector3.new(x0, 16, z0), Vector3.new(x1, 20, z1))
	local mats, occ = T:ReadVoxels(region, 4)
	local size = mats.Size
	for ix = 1, size.X do
		for iz = 1, size.Z do
			local mx = -(x0 + (ix - 0.5) * 4 - CENTER.X) / S
			local my = (z0 + (iz - 0.5) * 4 - CENTER.Z) / S
			local r = math.sqrt(mx * mx + my * my)
			local pad = 0.5
			local moat = r > RI - pad and r < RO + pad
			local canal = math.abs(my) < CW + pad and math.abs(mx) > (water.start and water.start - 0.35 or RO - 1) and math.abs(mx) < EDGE - 0.3
			if moat or canal then
				mats[ix][1][iz] = Enum.Material.Water
				occ[ix][1][iz] = 1
			end
		end
	end
	T:WriteVoxels(region, 4, mats, occ)

	-- the canals pour off both sides
	local fx = folder("FX")
	local vfx = workspace.Map.Village.FX
	for _, side in { -1, 1 } do
		for _, spec in { { "WaterfallLip", 0, -1.2, Vector3.new(0.6, 1.2, 13), 90 }, { "WaterfallMist", 3, -34, Vector3.new(8, 1, 16), 14 } } do
			local p = vfx[spec[1]]:Clone()
			p.Size = spec[4]
			p.CFrame = CFrame.new(CENTER + Vector3.new(side * (EDGE * S + spec[2]), spec[3], 0))
			for _, e in p:GetChildren() do
				if e:IsA("ParticleEmitter") then
					e.Rate = spec[5]
					if spec[1] == "WaterfallLip" then
						e.EmissionDirection = side > 0 and Enum.NormalId.Right or Enum.NormalId.Left
						e.Lifetime = NumberRange.new(1.6, 2.2)
					end
				end
			end
			p.Parent = fx
		end
	end

	-- the first town's warp pedestal and shrine
	local village = workspace.Map.Village
	local function bring(src, target, scale, parent)
		local m = src:Clone()
		local from = src:GetPivot()
		if scale ~= 1 then
			m:ScaleTo(m:GetScale() * scale)
		end
		m:PivotTo(target)
		for _, d in m:GetDescendants() do
			local sp = d:GetAttribute("SpinPivot")
			if sp then
				d:SetAttribute("SpinPivot", target * (from:PointToObjectSpace(sp) * scale))
			end
		end
		m.Parent = parent
		return m
	end
	local warpAt = CFrame.new(W(0, -27, 0.2))
	local ped = village.Buildings.WarpPedestal
	bring(ped, warpAt, 1, folder("Buildings"))
	local shrine = village.Buildings.Shrine
	local shrineAt = CFrame.new(W(47, 47, 0.3)) * CFrame.Angles(0, -math.pi / 4, 0)
	bring(shrine, shrineAt, 1.3, folder("Buildings"))
	for _, pair in { { ped, warpAt, 1 }, { shrine, shrineAt, 1.3 } } do
		local src, target, scale = pair[1], pair[2], pair[3]
		for _, c in village.Collision:GetChildren() do
			-- the village pedestal's colliders are plain "Collider" parts around it (user 2026-12-07: walked through ours)
			local near = c:IsA("BasePart") and src == ped and c.Name == "Collider"
				and Vector2.new(c.Position.X - ped:GetBoundingBox().Position.X, c.Position.Z - ped:GetBoundingBox().Position.Z).Magnitude < 6
				and math.max(c.Size.X, c.Size.Z) < 13
			if c:IsA("BasePart") and (near or c.Name:find("^" .. src.Name)) then
				local rel = src:GetPivot():ToObjectSpace(c.CFrame)
				local p = c:Clone()
				p.Size = c.Size * scale
				p.CFrame = target * (rel.Rotation + rel.Position * scale)
				p.Parent = colFolder
			end
		end
	end

	local pads = workspace.Map.WarpPads
	local old = pads:FindFirstChild("WarpPad_Aurelion")
	if old then
		old:Destroy()
	end
	local vpad = pads.WarpPad_Village
	local pad = vpad:Clone()
	pad.Name = "WarpPad_Aurelion"
	pad:SetAttribute("WarpPoint", "Aurelion")
	pad:SetAttribute("PlaceGroup", "B")
	pad.CFrame = warpAt * ped:GetPivot():ToObjectSpace(vpad.CFrame)
	pad.Parent = pads

	-- sky walls along the city wall, open at the two gates
	local bounds = workspace.Map.Bounds
	for _, c in bounds:GetChildren() do
		if c:GetAttribute("Capital") then
			c:Destroy()
		end
	end
	local function skyWall(ax, ay, bx, by)
		local a, b = W(ax, ay, 0), W(bx, by, 0)
		local mid = (a + b) / 2
		local cf = CFrame.lookAt(Vector3.new(mid.X, 507, mid.Z), Vector3.new(b.X, 507, b.Z))
		local p = block(bounds, "InvisibleWall", cf, Vector3.new(1, 986, (b - a).Magnitude + 0.6))
		p.CanQuery = false
		p:SetAttribute("PlaceGroup", "B")
		p:SetAttribute("Capital", true)
	end
	local H, C, gate = 70, 14, 11.9 / S
	skyWall(-H + C, -H, -gate, -H)
	skyWall(gate, -H, H - C, -H)
	skyWall(H - C, -H, H, -H + C)
	skyWall(H, -H + C, H, H - C)
	skyWall(H, H - C, H - C, H)
	skyWall(H - C, H, gate, H)
	skyWall(-gate, H, -H + C, H)
	skyWall(-H + C, H, -H, H - C)
	skyWall(-H, H - C, -H, -H + C)
	skyWall(-H, -H + C, -H + C, -H)
	for _, sx in { -gate, gate } do
		skyWall(sx, -EDGE, sx, -H)
		skyWall(sx, H, sx, EDGE)
	end

	require(gen.CapitalLamps:Clone()).Apply() -- extra street lamps (CapitalLamps / WarpFX / FadeBoxes live in the place)
	require(gen.CapitalWarpFX:Clone()).Apply() -- warp hologram + waystone name
	require(gen.CapitalFadeBoxes:Clone()).Apply() -- see-through shapes (WorldFXClient)
	require(gen.CapitalNPCs:Clone()).Apply() -- shopkeepers
	require(gen.CapitalShopLights:Clone()).Apply() -- night lights at the shops
	require(gen.CapitalTrainingRing:Clone()).Apply() -- arena floor + test dummies
	require(gen.CapitalTrees:Clone()).Apply() -- orderly planting (replaces the scattered trees of the layout)
	require(gen.CapitalPaving:Clone()).Apply() -- brick streets with kerbs
	require(game.ServerStorage.WorldGen.DeepWalls:Clone()).Apply()

	local count = 0
	for _, d in town:GetDescendants() do
		if d:IsA("BasePart") then
			count += 1
		end
	end
	return count
end

return M
