-- BridgeThemesBuild (user 2026-12-07): every bridge wears its floor's theme; only the first town's bridge keeps the old look.
-- Edit mode: require(it:Clone()).Build()  (safe to re-run). Needs ServerStorage.WorldGen.BridgeKit (imported meshes) and
-- .BridgeData (StringValue: Assets/Blender/BridgeThemes/Game/bridges.json). The invisible walk colliders and rails stay.
-- Old looks are kept in ServerStorage.Bridges_before_themes.
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")

local M = {}
local PLAN = {
	Bridge_F1_Boss = "Verdant", Bridge_Boss_F2 = "Verdant",
	Bridge_Floor2_to_Floor2Boss = "Mist", Bridge_Floor2Boss_to_Floor3 = "Mist",
	Bridge_Floor3_to_Floor3Boss = "Dune", Bridge_Floor3Boss_to_WarpA = "Dune",
	Bridge_WarpA_to_Mine = "WarpLong", Bridge_WarpA_to_WarpB = "WarpShort",
	Bridge_WarpB_to_Town = "Capital", Bridge_Town_to_Floor4 = "Capital",
	Bridge_Floor4_to_Floor4Boss = "Frost", Bridge_Floor4Boss_to_Floor5 = "Frost",
	Bridge_Floor5_to_Floor5Boss = "Cinder", Bridge_Floor5Boss_to_Floor6 = "Cinder",
	Bridge_Floor6_to_Floor6Boss = "Storm", Bridge_Floor6Boss_to_Floor7 = "Storm",
	-- Bridge_Village_F1 keeps its look; Bridge_Floor7_to_Floor7Boss is the sanctum bridge built by Floor7Build
}
local LIGHT = { Verdant = "FFE9A8", Mist = "9CFFC8", Dune = "FFB347", Frost = "A8DEFF", Cinder = "FF8A3C", Storm = "C4A2FF",
	WarpShort = "7FF2FF", WarpLong = "7FF2FF", Capital = "FFE3A0" }

function M.Build()
	local gen = game.ServerStorage.WorldGen
	local data = Http:JSONDecode(gen.BridgeData.Value)
	local templates, origin = {}, nil
	for _, d in gen.BridgeKit:GetDescendants() do
		if d:IsA("MeshPart") then
			local plain = d.Name:gsub("%.%d+$", "")
			templates[plain] = templates[plain] or d
			if plain == "KB_Origin" then
				origin = d.CFrame
			end
		end
	end
	assert(origin, "no origin mesh in BridgeKit")
	local backup = game.ServerStorage:FindFirstChild("Bridges_before_themes")
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "Bridges_before_themes"
		backup.Parent = game.ServerStorage
	end

	local bridges = workspace.Map.Bridges
	local report = {}
	for name, variant in PLAN do
		local col = assert(bridges:FindFirstChild(name), "no collider " .. name)
		local old = bridges:FindFirstChild(name .. "_Visual")
		if old then
			if old:GetAttribute("Theme") then
				old:Destroy()
			else
				for _, d in { old, table.unpack(old:GetDescendants()) } do
					for _, tag in CS:GetTags(d) do
						CS:RemoveTag(d, tag)
					end
				end
				old.Parent = backup
			end
		end
		local length = col.Size.Z
		local stretch = length / data.lengths[variant]
		local base = col.CFrame * CFrame.new(0, col.Size.Y / 2, 0) -- deck top = collider top (tilted bridges follow)
		local model = Instance.new("Model")
		model.Name = name .. "_Visual"
		model:SetAttribute("Theme", variant)
		model:SetAttribute("PlaceGroup", col:GetAttribute("PlaceGroup"))
		for _, info in data.pieces[variant] do
			local t = assert(templates[info.n], "no mesh " .. info.n)
			local p = t:Clone()
			p:ClearAllChildren()
			p.Name = info.n:sub(4)
			local rel = origin:ToObjectSpace(t.CFrame)
			assert(math.abs(rel.RightVector.X) > 0.99 and math.abs(rel.UpVector.Y) > 0.99, "unexpected mesh rotation " .. info.n)
			p.Size = Vector3.new(t.Size.X, t.Size.Y, t.Size.Z * stretch)
			p.CFrame = base * (rel.Rotation + rel.Position * Vector3.new(1, 1, stretch))
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			pcall(function()
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			end)
			if info.glow then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromHex(info.glow)
				p.CastShadow = false
				if info.k == "bfIce" then
					p.Transparency = 0.3
				end
			else
				p.Material = Enum.Material.SmoothPlastic
				p.Color = Color3.new(1, 1, 1)
				p.CastShadow = true
				pcall(function()
					p.DoubleSided = true
				end)
			end
			p.Parent = model
		end
		for _, e in { -1, 1 } do
			local lamp = Instance.new("Part")
			lamp.Name = "BridgeLight"
			lamp.Anchored, lamp.CanCollide, lamp.CanQuery, lamp.CanTouch = true, false, false, false
			lamp.Transparency = 1
			lamp.Size = Vector3.one
			lamp.CFrame = base * CFrame.new(0, 8, e * (length / 2 - 4))
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromHex(LIGHT[variant]), 24, 0.1, false
			l:SetAttribute("Day", 0.1)
			l:SetAttribute("Night", 0.9)
			CS:AddTag(l, "DNLight")
			l.Parent = lamp
			lamp.Parent = model
		end
		model.WorldPivot = base
		model.Parent = bridges
		table.insert(report, string.format("%s=%s x%.3f", name:sub(8), variant, stretch))
	end
	table.sort(report)
	return #report .. " bridges: " .. table.concat(report, ", ")
end

return M
