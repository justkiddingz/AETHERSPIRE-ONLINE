-- Floor5Night (user 2026-12-07: "add orange fireflies on the lava map, it is very dark at night"):
-- Workspace.Map.Floor5.NightGlow = extra orange fireflies over the whole floor + soft light along the lava stream.
-- Run in Edit mode after Floor5Build: require(it:Clone()).Apply()
local CS = game:GetService("CollectionService")

local M = {}
local ORANGE = Color3.fromRGB(255, 150, 60)

-- an orange firefly swarm (unparented), made from one of the floor's own
function M.Template()
	local source
	for _, p in workspace.Map.Floor5.Fireflies:GetChildren() do
		source = p
		break
	end
	local t = assert(source, "no firefly to copy"):Clone()
	for _, c in t:GetChildren() do
		if c:IsA("PointLight") then
			c.Color = ORANGE
			c.Range = 30
			c:SetAttribute("Night", 2.2)
		elseif c:IsA("ParticleEmitter") then
			c.Color = ColorSequence.new(ORANGE)
			c.Rate = 7
		end
	end
	return t
end

function M.Apply()
	local floor = workspace.Map.Floor5
	local old = floor:FindFirstChild("NightGlow")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "NightGlow"
	folder:SetAttribute("PlaceGroup", "B")

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local taken = {}
	for _, p in floor.Fireflies:GetChildren() do
		table.insert(taken, p.Position)
	end
	local template = M.Template()
	local rng = Random.new(55)
	local flies = 0
	for z = 5310, 5995, 48 do
		for x = -138, 138, 46 do
			local px, pz = x + rng:NextNumber(-14, 14), z + rng:NextNumber(-14, 14)
			local hit = workspace:Raycast(Vector3.new(px, 70, pz), Vector3.new(0, -60, 0), params)
			if hit and hit.Position.Y < 44 then
				local pos = hit.Position + Vector3.new(0, rng:NextNumber(3.5, 7), 0)
				local free = true
				for _, other in taken do
					if (other - pos).Magnitude < 22 then
						free = false
						break
					end
				end
				if free then
					local p = template:Clone()
					p.Name = "Fireflies"
					p.Position = pos
					p.Parent = folder
					table.insert(taken, pos)
					flies += 1
				end
			end
		end
	end
	template:Destroy()

	-- soft light over the lava stream, one every ~34 studs
	local lit = {}
	for _, d in floor:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "LavaGlow" or d.Name == "LavaHot") then
			local free = true
			for _, other in lit do
				if (other - d.Position).Magnitude < 34 then
					free = false
					break
				end
			end
			if free then
				table.insert(lit, d.Position)
				local p = Instance.new("Part")
				p.Name = "LavaLight"
				p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
				p.Transparency = 1
				p.Size = Vector3.new(1, 1, 1)
				p.Position = d.Position + Vector3.new(0, 4, 0)
				local l = Instance.new("PointLight")
				l.Color, l.Range, l.Brightness = Color3.fromRGB(255, 112, 36), 30, 0.5
				l:SetAttribute("Day", 0.5)
				l:SetAttribute("Night", 2.4)
				l:SetAttribute("Flicker", 0.15)
				CS:AddTag(l, "DNLight")
				l.Parent = p
				p.Parent = folder
			end
		end
	end
	folder.Parent = floor
	return string.format("fireflies +%d, lava lights %d", flies, #lit)
end

return M
