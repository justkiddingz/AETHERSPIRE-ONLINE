-- CapitalTrees: orderly planting for Aurelion (user 2026-12-07: the scattered trees looked random; arrange them sensibly).
-- Avenues beside the streets, a ring round the plaza, a framed shrine park, a row inside the city walls.
-- Replaces the random trees / beds / loose bushes / flowers of the first build; planters keep their bushes.
-- ServerStorage.WorldGen.CapitalTrees; require(it:Clone()).Apply() (also called by CapitalBuild).
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local M = {}
local S = 2.85
local CENTER = Vector3.new(0, 21, 3532.8)
local TEX = {
	city = "rbxassetid://90519530393496", plants = "rbxassetid://76755114286311", Green = "rbxassetid://82218456004969",
	Lime = "rbxassetid://125452682810170", Pink = "rbxassetid://135152430598911", Yellow = "rbxassetid://137325676380083",
}

local function toM(pos) -- world -> concept metres
	local p = pos - CENTER
	return -p.X / S, p.Z / S
end

function M.Apply()
	local town = workspace.Map.Town
	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.CapitalLayout.Value)
	local templates, origin = {}, nil
	for _, d in gen.CapitalKit:GetDescendants() do
		if d:IsA("MeshPart") then
			local n = d.Name:gsub("%.%d+$", "")
			templates[n] = d
			if n == "KIT_Origin" then
				origin = d.Position
			end
		end
	end

	-- clear the old planting
	local planters = {}
	for _, c in town.Props:GetChildren() do
		if c.Name == "Planter" then
			table.insert(planters, c:GetPivot().Position)
		elseif c.Name == "TreeBed" then
			c:Destroy()
		end
	end
	for _, c in town.Nature:GetChildren() do
		local keep = false
		if c.Name == "Bush" then
			local p = c:GetPivot().Position
			for _, q in planters do
				if (Vector2.new(p.X - q.X, p.Z - q.Z)).Magnitude < 4.5 then
					keep = true
				end
			end
		end
		if not keep then
			c:Destroy()
		end
	end
	town.GroundCover:ClearAllChildren()
	for _, c in town.Collision:GetChildren() do
		if c.Name:find("^Tree") then
			c:Destroy() -- colliders of the old trees would stay as invisible posts
		end
	end

	-- keep-clear shapes (metres): circles {x, y, r} and rectangles {x0, x1, y0, y1}
	local circles, rects = {}, {}
	for _, c in town.Collision:GetChildren() do
		local n = c.Name
		if n ~= "Ground" and n ~= "Kerb" and n ~= "ChannelFloor" and not n:find("^Spire") and not n:find("Dais") then
			local x, y = toM(c.Position)
			local cf, s = c.CFrame, c.Size
			local ex = math.abs(cf.RightVector.X) * s.X + math.abs(cf.UpVector.X) * s.Y + math.abs(cf.LookVector.X) * s.Z
			local ez = math.abs(cf.RightVector.Z) * s.X + math.abs(cf.UpVector.Z) * s.Y + math.abs(cf.LookVector.Z) * s.Z
			table.insert(rects, { x - ex / S / 2, x + ex / S / 2, y - ez / S / 2, y + ez / S / 2 })
		end
	end
	for _, folder in { town.Props, town.NPCs, town.ShopLights } do
		for _, c in folder:GetChildren() do
			local pos = c:IsA("Model") and c:GetPivot().Position or c.Position
			local x, y = toM(pos)
			table.insert(circles, { x, y, folder == town.NPCs and 4.5 or 1.4 })
		end
	end
	-- shop fronts stay open (the southern district faces north)
	for _, f in { { -45.5, -39.5 }, { -23, -39.5 }, { 8, -40 }, { 23, -39.5 }, { 45, -40 } } do
		table.insert(rects, { f[1] - 7, f[1] + 7, f[2] - 4, f[2] + 3 })
	end
	table.insert(rects, { -9.4, 9.4, -67, -25 }) -- royal road, narrowed below for its own row
	table.insert(circles, { -48, 50, 15.5 }) -- training ring
	table.insert(circles, { 47, 47, 6.8 }) -- shrine
	table.insert(circles, { 0, -27, 4.5 }) -- warp pedestal

	local function free(x, y, r, ownRoad)
		if math.abs(x) > 70 or math.abs(y) > 70 or math.abs(x) + math.abs(y) > 124 then
			return false
		end
		if math.sqrt(x * x + y * y) < 27.0 then -- plaza, moat, spire
			return false
		end
		if math.abs(y) < 4.5 and math.abs(x) > 33 then -- canals
			return false
		end
		if math.abs(x) < (y < 0 and 7.4 or 6.6) then -- royal road
			return false
		end
		if math.abs(math.abs(x) - 33) < 3.9 and math.abs(y) < 45 then -- side streets
			return false
		end
		if math.abs(math.abs(y) - 34) < 3.4 and math.abs(x) < 57 then -- cross streets
			return false
		end
		for _, c in circles do
			if (x - c[1]) ^ 2 + (y - c[2]) ^ 2 < (c[3] + r) ^ 2 then
				return false
			end
		end
		for i, q in rects do
			if not (ownRoad and q[1] == -9.4) and x > q[1] - r and x < q[2] + r and y > q[3] - r and y < q[4] + r then
				return false
			end
		end
		return true
	end

	local function piece(name, base, s, colour, parent)
		local model = Instance.new("Model")
		model.Name = name
		for _, info in data.pieces[name] do
			local key = info.name:gsub("%.%d+$", "")
			local t = templates[key]
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = key:sub(5)
			local off = t.Position - origin
			p.Size = t.Size * s
			p.CFrame = base * CFrame.new(off * s)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.new(1, 1, 1)
			local plant = colour or name:find("Flowers")
			p.TextureID = colour and TEX[colour] or (name:find("Flowers") and TEX.plants or TEX.city)
			p.CastShadow = colour ~= nil and name ~= "Bush"
			if plant then
				pcall(function()
					p.DoubleSided = true
				end)
			end
			p.Parent = model
		end
		model.WorldPivot = base
		if name:find("^Tree") and name ~= "TreeBed" then
			CS:AddTag(model, "Occluder")
		end
		model.Parent = parent
		return model
	end

	local planted, spots = 0, {}
	local function tree(x, y, kind, colour, s, thick, ownRoad)
		if not free(x, y, 1.3, ownRoad) then
			return
		end
		for _, q in spots do
			if (x - q[1]) ^ 2 + (y - q[2]) ^ 2 < 4.8 ^ 2 then
				return
			end
		end
		table.insert(spots, { x, y })
		local pos = CENTER + Vector3.new(-x * S, 0.16 * S, y * S)
		local post = Instance.new("Part")
		post.Name = "Tree" .. kind .. "_Col"
		post.Shape = Enum.PartType.Cylinder
		post.Anchored, post.CanTouch, post.CastShadow, post.Transparency = true, false, false, 1
		post.Size = Vector3.new(3 * S * s, 0.56 * S * s, 0.56 * S * s)
		post.CFrame = CFrame.new(pos + Vector3.new(0, 1.5 * S * s, 0)) * CFrame.Angles(0, 0, math.pi / 2)
		post.Parent = town.Collision
		if not (x > 36 and x < 62.5 and y > 35.6 and y < 62.5) then -- the lawn is soil already: no stone bed there
			piece("TreeBed", CFrame.new(pos), 1, nil, town.Props)
		end
		piece("Tree" .. kind, CFrame.new(pos) * CFrame.Angles(0, planted * 1.7, 0), s, colour, town.Nature)
		if thick then
			piece("Tree" .. kind, CFrame.new(pos) * CFrame.Angles(0, planted * 1.7 + 1.3, 0), s * 0.96, colour, town.Nature)
		end
		planted += 1
	end

	-- 1. royal road: pink avenue, even steps, mirrored
	for _, y in { -66, -58, -50, -42, -34, -26 } do
		for _, sx in { -1, 1 } do
			tree(sx * 8.4, y + (y == -34 and 5 or 0), "Round", "Pink", 0.9, true, true)
		end
	end
	for _, y in { 40, 48, 56, 64 } do
		for _, sx in { -1, 1 } do
			tree(sx * 7.8, y, "Round", "Pink", 0.9, true, true)
		end
	end
	-- 2. ring round the plaza walk, open where the four roads leave
	for deg = 0, 345, 15 do
		local off = math.min(deg % 90, 90 - deg % 90)
		if off >= 20 then
			local a = math.rad(deg)
			tree(math.cos(a) * 29, math.sin(a) * 29, "Tier", "Lime", 0.85, false)
		end
	end
	-- 3. shrine park (north-east): a frame of alternating blossom and gold trees
	for k, v in { 39.6, 44.7, 49.8, 54.9, 60 } do
		for _, p in { { v, 60 }, { v, 39.6 }, { 60, v }, { 39.6, v } } do
			tree(p[1], p[2], "Round", k % 2 == 0 and "Yellow" or "Pink", 0.95, true)
		end
	end
	-- 4. side streets and cross streets: tall green trees at a steady rhythm
	for _, sx in { -1, 1 } do
		for _, sy in { -1, 1 } do
			for _, v in { 10, 18, 26 } do
				tree(sx * 38, sy * v, "Tall", "Green", 0.9, false)
				tree(sx * 28.2, sy * v, "Tall", "Green", 0.9, false)
			end
			for _, v in { 14, 26, 38, 50 } do
				tree(sx * v, sy * 38.4, "Tall", "Green", 0.9, false)
			end
		end
	end
	-- 5. a calm row just inside the city walls
	for v = -58, 58, 9.6 do
		for _, side in { -1, 1 } do
			tree(side * 66, v, "Tier", "Green", 1.0, false)
			tree(v, side * 66, "Tier", "Green", 1.0, false)
		end
	end
	-- a few small bushes between the park trees
	for i, b in {
		{ 42.2, 60.6, 0.7, "Green" }, { 43.6, 61.0, 0.5, "Lime" }, { 52.4, 60.8, 0.65, "Pink" },
		{ 60.7, 42.2, 0.7, "Lime" }, { 61.0, 43.7, 0.5, "Green" }, { 60.8, 52.4, 0.65, "Green" },
		{ 38.6, 42.2, 0.6, "Green" }, { 38.4, 52.3, 0.7, "Pink" }, { 42.2, 38.3, 0.7, "Lime" }, { 52.4, 38.4, 0.6, "Green" },
		{ 57.3, 57.4, 0.8, "Green" }, { 55.9, 58.3, 0.55, "Lime" }, { 57.4, 38.6, 0.5, "Pink" },
	} do
		local pos = CENTER + Vector3.new(-b[1] * S, 0.18 * S, b[2] * S)
		piece("Bush", CFrame.new(pos) * CFrame.Angles(0, i * 1.9, 0), b[3] * 1.5, b[4], town.Nature)
	end
	-- flower circle round the shrine
	for k = 0, 11 do
		local a = (k + 0.5) / 12 * math.pi * 2
		local pos = CENTER + Vector3.new(-(47 + math.cos(a) * 9.4) * S, 0.18 * S, (47 + math.sin(a) * 9.4) * S)
		piece(k % 2 == 0 and "FlowersPink" or "FlowersYellow", CFrame.new(pos) * CFrame.Angles(0, a, 0), 1.0, nil, town.GroundCover)
	end

	if gen:FindFirstChild("CapitalFadeBoxes") then
		require(gen.CapitalFadeBoxes:Clone()).Apply()
	end
	return planted
end

return M
