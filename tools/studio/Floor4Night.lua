-- Floor4Night: night fireflies (same build as the other floors, ice blue + lilac) and the snowfall markers for Floor 4
-- (user 2026-12-07). ServerStorage.WorldGen.Floor4Night; require(it:Clone()).Apply() (also called by Floor4Build).
-- The falling snow itself is StarterPlayerScripts.SnowfallClient (reads SnowMin / SnowMax on the floor folder).
local CS = game:GetService("CollectionService")
local M = {}

function M.Apply()
	local floor = workspace.Map.Floor4
	local centre = floor.Ground.Position
	-- usable floor + the walk in from both bridges
	floor:SetAttribute("SnowMin", Vector3.new(centre.X - 200, 0, centre.Z - 362))
	floor:SetAttribute("SnowMax", Vector3.new(centre.X + 200, 200, centre.Z + 362))

	local old = floor:FindFirstChild("Fireflies")
	if old then
		old:Destroy()
	end
	local template = workspace.Map.Floor2.Fireflies:GetChildren()[1]
	local folder = Instance.new("Folder")
	folder.Name = "Fireflies"
	folder:SetAttribute("PlaceGroup", "B")
	folder.Parent = floor

	local rng = Random.new(404)
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }
	local colours = { Color3.fromRGB(158, 230, 255), Color3.fromRGB(158, 230, 255), Color3.fromRGB(204, 168, 255) }
	local n = 0
	for row = 0, 7 do
		for col = -2, 2 do
			local x = centre.X + col * 60 + rng:NextNumber(-18, 18)
			local z = centre.Z - 250 + row * 71.5 + rng:NextNumber(-20, 20)
			local hit = workspace:Raycast(Vector3.new(x, 80, z), Vector3.new(0, -100, 0), ground)
			local y = (hit and math.max(hit.Position.Y, 23) or 24) + 3
			n += 1
			local p = template:Clone()
			p.Name = "Fireflies" .. n
			p.Position = Vector3.new(x, y, z)
			local colour = colours[n % 3 + 1]
			for _, d in p:GetDescendants() do
				if d:IsA("ParticleEmitter") then
					d.Color = ColorSequence.new(colour)
				elseif d:IsA("Light") then
					d.Color = colour
				end
			end
			p.Parent = folder
		end
	end
	return n
end

return M
