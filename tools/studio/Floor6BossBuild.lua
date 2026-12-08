-- Floor6BossBuild: the Boss 6 arena (Thunder Cathedral + Engine, no walls; user approved 2026-12-07) in
-- Workspace.Map.Floor6Boss. Props mesh: Assets/Blender/Boss6Arena/Boss6Arena_D.glb (export_boss6_glb.py).
-- Boss-floor standard: 210 x 210, Boss-1 fight square and 22-stud gate corridors, bright floor ring at r60.
-- The bridges already end on the ground edge, so the ground is one piece from bridge to bridge. Safe to re-run.
-- Run in Edit mode: require(it:Clone()).Build(partsJson, paletteJson, assetId)
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")

local M = {}
local FLOOR = Color3.fromRGB(74, 79, 112)
local CYAN = Color3.fromRGB(95, 242, 255)
local VIOLET = Color3.fromRGB(154, 99, 255)
local INLAY = Color3.fromRGB(154, 160, 200)
local COPPER = Color3.fromRGB(180, 105, 58)

function M.Build(partsJson, palJson, assetId)
	local parts, pal = Http:JSONDecode(partsJson), Http:JSONDecode(palJson)
	local map = workspace.Map
	local floor = map.Floor6Boss
	local ground = floor.Ground
	local C = Vector3.new(ground.Position.X, ground.Position.Y + ground.Size.Y / 2, ground.Position.Z)

	if not game.ServerStorage:FindFirstChild("Floor6Boss_before_arena") then
		local backup = floor:Clone()
		backup.Name = "Floor6Boss_before_arena"
		for _, d in { backup, table.unpack(backup:GetDescendants()) } do
			for _, tag in d:GetTags() do
				CS:RemoveTag(d, tag)
			end
		end
		backup.Parent = game.ServerStorage
	end

	for _, name in { "Arena", "Lights", "Fireflies", "FloorGlow" } do
		local old = floor:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local function folder(name)
		local f = Instance.new("Folder")
		f.Name = name
		f:SetAttribute("PlaceGroup", "B")
		f.Parent = floor
		return f
	end

	for _, p in { ground, table.unpack(floor.Apron:GetChildren()) } do
		p.Material = Enum.Material.Slate
		p.Color = FLOOR
	end

	-- the arena mesh (Blender x, y, z -> Roblox -x, z, y)
	local source = game:GetObjects("rbxassetid://" .. assetId)[1]
	local model = Instance.new("Model")
	model.Name = "Props"
	local placed = 0
	for _, d in source:GetDescendants() do
		if d:IsA("MeshPart") then
			local key = d.Name:gsub("_E$", ""):gsub("%.%d+", ""):gsub("_E$", "")
			local info = assert(parts[key], "unknown mesh " .. d.Name)
			local c, s, col = info.center, info.size, pal[key]
			local p = d:Clone()
			p:ClearAllChildren()
			p.Name = key:gsub("B6AD_", "Arena_")
			p.Size = Vector3.new(s[1], s[3], s[2])
			p.CFrame = CFrame.new(C + Vector3.new(-c[1], c[3], c[2]))
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			p.TextureID = ""
			p.Color = Color3.fromRGB(col[1], col[2], col[3])
			p.Material = col[4] == 1 and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.CastShadow = col[4] ~= 1
			pcall(function()
				p.DoubleSided = true
			end)
			p.Parent = model
			placed += 1
		end
	end
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	model.Parent = folder("Arena")

	-- floor pattern: Neon parts, ring at r60 (standard), the storm star inside the engine's gear teeth
	local glow = folder("FloorGlow")
	local Y = C.Y + 0.1
	local function neon(p, color, material)
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material = material or Enum.Material.Neon
		p.Color = color
		p.Transparency = material and 0 or 0.15
		p.Parent = glow
	end
	local function ring(r, width, n, color, skip, material)
		for i = 0, n - 1 do
			if not (skip and i % skip == 0) then
				local a = (i + 0.5) * 2 * math.pi / n
				local p = Instance.new("Part")
				p.Name = "Ring" .. math.floor(r)
				p.Size = Vector3.new(width, 0.1, 2 * r * math.sin(math.pi / n) + 0.1)
				p.CFrame = CFrame.new(C.X + math.cos(a) * r, Y, C.Z + math.sin(a) * r) * CFrame.Angles(0, -a, 0)
				neon(p, color, material)
			end
		end
	end
	ring(60, 1, 120, CYAN)
	ring(52, 0.6, 72, VIOLET, 3)
	ring(25.9, 1, 64, CYAN)
	ring(41.25, 0.5, 72, Color3.fromRGB(108, 114, 154), nil, Enum.Material.SmoothPlastic)
	for k = 0, 23 do
		local a = (k + 0.5) * 2 * math.pi / 24
		local p = Instance.new("Part")
		p.Name = "Tooth"
		p.Size = Vector3.new(4, 0.1, 3.4)
		p.CFrame = CFrame.new(C.X + math.cos(a) * 55.5, Y, C.Z + math.sin(a) * 55.5) * CFrame.Angles(0, -a, 0)
		neon(p, COPPER, Enum.Material.Metal)
	end
	local starColor, starMaterial = VIOLET, nil
	local function wedge(size, cf)
		local w = Instance.new("WedgePart")
		w.Name = "Star"
		w.Size, w.CFrame = size, cf
		neon(w, starColor, starMaterial)
	end
	local function triangle(a, b, c)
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
		wedge(Vector3.new(0.1, height, math.abs(ab:Dot(back))), CFrame.fromMatrix((a + b) / 2, right, up, back))
		wedge(Vector3.new(0.1, height, math.abs(ac:Dot(back))), CFrame.fromMatrix((a + c) / 2, -right, up, -back))
	end
	for k = 0, 7 do
		local a = k * math.pi / 4
		local d, n = Vector3.new(math.cos(a), 0, math.sin(a)), Vector3.new(-math.sin(a), 0, math.cos(a))
		local O = Vector3.new(C.X, Y, C.Z)
		starColor, starMaterial = VIOLET, nil
		if k % 2 == 1 then
			starColor, starMaterial = INLAY, Enum.Material.SmoothPlastic
		end
		triangle(O + d * (k % 2 == 0 and 50 or 38), O + d * 28 + n * 3.4, O + d * 28 - n * 3.4)
	end

	-- fight square + gate corridors: the same walls as the Floor 4 boss arena, corridors cut at this ground's edge
	local bounds = map.Bounds
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor6Boss" then
			p:Destroy()
		end
	end
	local outer
	for _, p in bounds:GetChildren() do
		if math.abs(p.Position.Z - C.Z) < 108 and math.abs(math.abs(p.Position.X) - 107) < 1 then
			outer = p
		end
	end
	local f4 = map.Floor4Boss.Ground.Position
	local walls = 0
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor4Boss" then
			local d = p.Position - f4
			local size, dz = p.Size, d.Z
			if size.Z > 20 and size.X < 10 and math.abs(d.X) < 20 then -- corridor side wall
				local from, to = math.abs(d.Z) - size.Z / 2, 107
				size = Vector3.new(size.X, size.Y, to - from)
				dz = math.sign(d.Z) * (from + to) / 2
			end
			local w = p:Clone()
			w.Size = Vector3.new(size.X, outer.Size.Y, size.Z)
			w.Position = Vector3.new(C.X + d.X, outer.Position.Y, C.Z + dz)
			w:SetAttribute("BossBox", "Floor6Boss")
			w:SetAttribute("PlaceGroup", "B")
			w.Parent = bounds
			walls += 1
		end
	end
	require(game.ServerStorage.WorldGen.DeepWalls:Clone()).Apply()

	-- light (kept soft: the first Floor 6 night lights were blown out)
	local lights = folder("Lights")
	local function lamp(offset, color, range, day, night)
		local p = Instance.new("Part")
		p.Name = "Lamp"
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Transparency = 1
		p.Size = Vector3.new(2, 2, 2)
		p.Position = C + offset
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = color, range, day
		l:SetAttribute("Day", day)
		l:SetAttribute("Night", night)
		CS:AddTag(l, "DNLight")
		l.Parent = p
		p.Parent = lights
	end
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			lamp(Vector3.new(sx * 88, 30, sz * 88), CYAN, 45, 0.3, 1.2) -- corner towers
			lamp(Vector3.new(sx * 80, 14, sz * 38.5), VIOLET, 36, 0.4, 1.4) -- window bays
		end
		lamp(Vector3.new(sx * 84, 18, 0), CYAN, 40, 0.3, 1.2) -- great gears
		lamp(Vector3.new(0, 60, sx * 90), CYAN, 45, 0.4, 1.4) -- storm cores over the gates
		lamp(Vector3.new(0, 14, sx * 82), VIOLET, 34, 0, 1) -- gates, inside
		lamp(Vector3.new(0, 14, sx * 110), VIOLET, 34, 0, 1) -- gates, outside
	end
	lamp(Vector3.new(0, 26, 0), Color3.fromRGB(170, 170, 255), 60, 0, 0.8) -- over the middle

	-- storm fireflies (copied from the Floor 6 field)
	local flies = folder("Fireflies")
	local template = map.Floor6.Fireflies:GetChildren()[1]
	local count = 0
	for _, band in { { 34, 8 }, { 66, 14 }, { 80, 12 } } do
		for i = 0, band[2] - 1 do
			local a = i * 2 * math.pi / band[2] + band[1] * 0.05
			local p = template:Clone()
			p.Position = C + Vector3.new(math.cos(a) * band[1], 3 + (i % 4) * 1.5, math.sin(a) * band[1])
			p.Parent = flies
			count += 1
		end
	end

	return string.format("meshes %d, walls %d, fireflies %d, glow %d", placed, walls, count, #glow:GetChildren())
end

return M
