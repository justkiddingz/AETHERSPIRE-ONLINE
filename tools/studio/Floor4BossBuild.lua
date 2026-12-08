-- Floor4BossBuild: the Boss 4 arena "Moon Summit Altar" (user picked concept 3, 2026-12-07) in Workspace.Map.Floor4Boss.
-- Props mesh: Assets/Blender/Boss4Arena/Boss4Arena_C.glb (export_boss4_glb.py, asset id below); trees / bushes are the
-- Floor 4 FrostKit pieces. Same standard as the other boss arenas: 210 x 210, Boss-1 fight square and gate corridors.
-- Run in Edit mode: require(it:Clone()).Build(partsJson, assetId)
-- WARNING (2026-12-07): do not re-run on the live map as is. Since this build the aprons were rebuilt so the bridges end at
-- the map edge, snow walk-ins were added and the FloorGlow boss-range pattern (ring r60) was drawn; this script has none of
-- that and would stretch the north / south aprons past the bridge ends again.
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")

local M = {}
local S = 2.85

function M.Build(json, assetId)
	local data = Http:JSONDecode(json)
	local map = workspace.Map
	local floor = map.Floor4Boss
	local ground = floor.Ground
	local top = ground.Position.Y + ground.Size.Y / 2
	local C = Vector3.new(ground.Position.X, top, ground.Position.Z)

	for _, name in { "Arena", "Lights", "Fireflies", "Trees" } do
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

	ground.Material = Enum.Material.Snow
	ground.Color = Color3.fromRGB(232, 240, 250)
	for _, p in floor.Apron:GetChildren() do
		p.Material = Enum.Material.Snow
		p.Color = Color3.fromRGB(232, 240, 250)
		if p.Name == "NS" then -- as deep as the side aprons, so no mountain foot hangs over the sky
			local side = math.sign(p.Position.Z - C.Z)
			p.Size = Vector3.new(p.Size.X, p.Size.Y, 34)
			p.Position = Vector3.new(p.Position.X, p.Position.Y, C.Z + side * 122)
		end
	end

	-- the arena mesh
	local source = game:GetObjects("rbxassetid://" .. assetId)[1]
	local model = Instance.new("Model")
	model.Name = "Props"
	local placed = 0
	for _, d in source:GetDescendants() do
		if d:IsA("MeshPart") then
			local key = d.Name:gsub("%.%d+$", ""):gsub("_E$", "")
			local info = data.parts[key]
			if not info then
				error("unknown mesh " .. d.Name)
			end
			local c, s, col = info.center, info.size, data.pal[key]
			local p = d:Clone()
			p:ClearAllChildren()
			p.Name = key:gsub("Boss4_C_", "Arena_")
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

	-- trees and bushes from the Floor 4 kit
	local gen = game.ServerStorage.WorldGen
	local layout = Http:JSONDecode(gen.FrostLayout.Value)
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
	local trees = folder("Trees")
	for _, spot in data.spots do
		local name, x, y, s, yaw = table.unpack(spot)
		local base = CFrame.new(C + Vector3.new(-x * S, -0.15, y * S)) * CFrame.Angles(0, math.rad(yaw), 0)
		local m = Instance.new("Model")
		m.Name = name
		for _, info in layout.pieces[name] do
			local t = assert(templates[info.n], "no mesh " .. info.n)
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = info.n:sub(4)
			local rel = origin:ToObjectSpace(t.CFrame)
			p.Size = t.Size * s
			p.CFrame = base * (rel.Rotation + rel.Position * s)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			p.Material = info.glow and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.Color = info.glow and Color3.fromHex(info.glow) or Color3.new(1, 1, 1)
			p.CastShadow = not name:find("Bush")
			pcall(function()
				p.DoubleSided = true
			end)
			p.Parent = m
		end
		m.WorldPivot = base
		m.Parent = trees
	end

	-- fight square + gate corridors: the same walls as the Floor 3 boss arena
	local bounds = map.Bounds
	for _, p in bounds:GetChildren() do
		if p:GetAttribute("BossBox") == "Floor4Boss" then
			p:Destroy()
		end
	end
	local f3 = map.Floor3Boss.Ground.Position
	local outer
	for _, p in bounds:GetChildren() do
		if math.abs(p.Position.Z - C.Z) < 108 and math.abs(math.abs(p.Position.X) - 107) < 1 then
			outer = p
		end
	end
	local walls = 0
	for _, p in bounds:GetChildren() do
		local dx, dz = math.abs(p.Position.X - f3.X), p.Position.Z - f3.Z
		if p.Name == "InvisibleWall" and math.abs(dz) < 100 and dx < 80 then
			local w = p:Clone()
			w.Size = Vector3.new(p.Size.X, outer.Size.Y, p.Size.Z)
			w.Position = Vector3.new(p.Position.X, outer.Position.Y, C.Z + dz)
			w:SetAttribute("BossBox", "Floor4Boss")
			w:SetAttribute("PlaceGroup", "B")
			w.Parent = bounds
			walls += 1
		end
	end
	require(gen.DeepWalls:Clone()).Apply()

	-- moonlight + crystal light
	local lights = folder("Lights")
	local function lamp(pos, color, range, brightness)
		local p = Instance.new("Part")
		p.Name = "Lamp"
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Transparency = 1
		p.Size = Vector3.new(2, 2, 2)
		p.Position = pos
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = color, range, brightness
		l.Parent = p
		p.Parent = lights
	end
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			lamp(C + Vector3.new(sx * 17.8, 62, sz * 87), Color3.fromRGB(111, 235, 255), 60, 1.6)
		end
		lamp(C + Vector3.new(sx * 50, 20, 0), Color3.fromRGB(170, 200, 255), 60, 0.8)
	end

	-- fireflies (as on Floor 4) round the edge, and the snowfall markers
	local flies = folder("Fireflies")
	local template = map.Floor4.Fireflies:GetChildren()[1]
	for i = 0, 15 do
		local a = i * math.pi / 8 + 0.2
		local p = template:Clone()
		p.Name = "Fireflies" .. i
		p.Position = C + Vector3.new(math.cos(a) * 66, 3 + (i % 3), math.sin(a) * 66)
		p.Parent = flies
	end
	floor:SetAttribute("SnowMin", Vector3.new(C.X - 140, 0, C.Z - 190))
	floor:SetAttribute("SnowMax", Vector3.new(C.X + 140, 220, C.Z + 190))

	return string.format("meshes %d, trees %d, walls %d", placed, #data.spots, walls)
end

return M
