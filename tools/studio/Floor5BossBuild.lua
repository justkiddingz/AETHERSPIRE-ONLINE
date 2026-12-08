-- Floor5BossBuild: the Boss 5 arena "throne hall of the Cinder Sovereign" (user approved 2026-12-07) in
-- Workspace.Map.Floor5Boss. Props mesh: Assets/Blender/Boss5Arena/Boss5Arena_D.glb (export_boss5_glb.py).
-- Boss-floor standard: 210 x 210, Boss-1 fight square and 22-stud gate corridors, bright floor ring at r60.
-- The bridges already end on the ground edge, so the ground is one piece from bridge to bridge. Safe to re-run.
-- Run in Edit mode: require(it:Clone()).Build(partsJson, paletteJson, assetId)
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")

local M = {}
local FLOOR = Color3.fromRGB(78, 62, 66)
local GOLD = Color3.fromRGB(255, 194, 60)
local LAVA = Color3.fromRGB(255, 96, 24)

function M.Build(partsJson, palJson, assetId)
	local parts, pal = Http:JSONDecode(partsJson), Http:JSONDecode(palJson)
	local map = workspace.Map
	local floor = map.Floor5Boss
	local ground = floor.Ground
	local C = Vector3.new(ground.Position.X, ground.Position.Y + ground.Size.Y / 2, ground.Position.Z)

	if not game.ServerStorage:FindFirstChild("Floor5Boss_before_hall") then
		local backup = floor:Clone()
		backup.Name = "Floor5Boss_before_hall"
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
			local key = d.Name:gsub("%.%d+$", ""):gsub("_E$", "")
			local info = assert(parts[key], "unknown mesh " .. d.Name)
			local c, s, col = info.center, info.size, pal[key]
			local p = d:Clone()
			p:ClearAllChildren()
			p.Name = key:gsub("Boss5_D_", "Arena_")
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

	-- floor pattern: Neon parts, ring at r60 (standard), the sovereign's blades inside
	local glow = folder("FloorGlow")
	local Y = C.Y + 0.1
	local function neon(p, color, material)
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material = material or Enum.Material.Neon
		p.Color = color
		p.Transparency = material and 0 or 0.1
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
	ring(60, 1, 120, GOLD)
	ring(52, 0.6, 72, LAVA, 3)
	ring(25.9, 1, 64, LAVA)
	ring(41.25, 0.5, 72, Color3.fromRGB(122, 100, 102), nil, Enum.Material.SmoothPlastic)
	local function wedge(size, cf)
		local w = Instance.new("WedgePart")
		w.Name = "Blade"
		w.Size, w.CFrame = size, cf
		neon(w, LAVA)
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
		local a = k * math.pi / 4 + math.pi / 8
		local d, n = Vector3.new(math.cos(a), 0, math.sin(a)), Vector3.new(-math.sin(a), 0, math.cos(a))
		local O = Vector3.new(C.X, Y, C.Z)
		local left, right = O + d * 34 + n * 2.6, O + d * 34 - n * 2.6
		triangle(O + d * 28, left, right)
		triangle(O + d * 50, left, right)
	end

	-- fight square + gate corridors: the same walls as the Floor 4 boss arena, corridors cut at this ground's edge
	local bounds = map.Bounds
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor5Boss" then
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
			w:SetAttribute("BossBox", "Floor5Boss")
			w:SetAttribute("PlaceGroup", "B")
			w.Parent = bounds
			walls += 1
		end
	end
	require(game.ServerStorage.WorldGen.DeepWalls:Clone()).Apply()

	-- light: lava falls always glow, braziers and fireflies take over at night
	local lights = folder("Lights")
	local function lamp(offset, color, range, day, night, flicker)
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
		if flicker then
			l:SetAttribute("Flicker", flicker)
		end
		CS:AddTag(l, "DNLight")
		l.Parent = p
		p.Parent = lights
	end
	local orange = Color3.fromRGB(255, 140, 55)
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			lamp(Vector3.new(sx * 35.3, 12, sz * 84), orange, 45, 1.4, 2.6, 0.15) -- lava falls
			lamp(Vector3.new(sx * 78, 14, sz * 78), orange, 50, 0, 2, 0.25) -- corners of the fight square
		end
		for _, z in { -51.3, 0, 51.3 } do
			lamp(Vector3.new(sx * 90, 44, z), orange, 55, 0.6, 2.4, 0.3) -- brazier columns
		end
		lamp(Vector3.new(0, 20, sx * 88), orange, 40, 0, 1.8) -- gates, inside
		lamp(Vector3.new(0, 18, sx * 112), orange, 36, 0, 1.8) -- gates, outside
	end
	lamp(Vector3.new(0, 24, 0), Color3.fromRGB(255, 170, 90), 60, 0, 1.2) -- over the middle

	-- orange fireflies (copied from the Floor 5 field)
	local flies = folder("Fireflies")
	local template = require(game.ServerStorage.WorldGen.Floor5Night:Clone()).Template()
	local count = 0
	for _, band in { { 32, 8 }, { 66, 14 }, { 84, 14 } } do
		for i = 0, band[2] - 1 do
			local a = i * 2 * math.pi / band[2] + band[1] * 0.05
			local p = template:Clone()
			p.Name = "Fireflies"
			p.Position = C + Vector3.new(math.cos(a) * band[1], 3 + (i % 4) * 1.5, math.sin(a) * band[1])
			p.Parent = flies
			count += 1
		end
	end
	template:Destroy()

	return string.format("meshes %d, walls %d, fireflies %d, glow %d", placed, walls, count, #glow:GetChildren())
end

return M
