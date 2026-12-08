-- Builds the five capital shopkeepers into Workspace.Map.Town.NPCs (run in Studio, Edit mode).
-- Needs: ServerStorage.WorldGen.CapitalNPCImport (the uploaded capital_people.glb, asset 96937477110475),
-- ServerStorage.WorldGen.CapitalNPCParts (JSON from capital_people_export.py), Shared.NpcIdles(+Capital).
local CS = game:GetService("CollectionService")
local H = game:GetService("HttpService")
local WG = game.ServerStorage.WorldGen
local fresh = game.ReplicatedStorage.Shared.NpcIdles:Clone() -- parented: it requires its sibling data module
fresh.Name = "NpcIdlesBuild"
fresh.Parent = game.ReplicatedStorage.Shared
local NpcIdles = require(fresh)
fresh:Destroy()
local capital = require(game.ReplicatedStorage.Shared.NpcIdlesCapital:Clone())
local data = H:JSONDecode(WG.CapitalNPCParts.Value)
local source = WG.CapitalNPCImport
local town = workspace.Map.Town
local template = workspace.Map.Village.NPCs.NPC_Vault.Root

local byName = {}
for _, d in source:GetDescendants() do
	if d:IsA("BasePart") then
		byName[d.Name] = d
	end
end

-- where each one stands: local to their own building (front = -Z), y found from the floor
local NPCS = {
	Smith = { Name = "Garrick", Title = "Blacksmith", Role = "Blacksmith", Building = "Smithy", At = Vector3.new(2, 0, -8.5),
		Colour = Color3.fromRGB(255, 160, 90) },
	Shop = { Name = "Maribel", Title = "Merchant", Role = "Shop", Building = "Shop", At = Vector3.new(-5, 0, -16),
		Colour = Color3.fromRGB(150, 240, 130) },
	Vault = { Name = "Cedric", Title = "Vault Keeper", Role = "Storage", Building = "Vault", At = Vector3.new(0, 0, -18),
		Colour = Color3.fromRGB(110, 232, 255) },
	Boutique = { Name = "Vivienne", Title = "Clothier", Role = "Boutique", Building = "Boutique", At = Vector3.new(0, 0, -15),
		Colour = Color3.fromRGB(255, 140, 220) },
	Market = { Name = "Rashid", Title = "World Market", Role = "Market", Building = "WorldMarket", At = Vector3.new(-4, 0, -14.5),
		Colour = Color3.fromRGB(255, 214, 90) },
}

local old = town:FindFirstChild("NPCs")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "NPCs"
folder:SetAttribute("PlaceGroup", "B")

local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Include
ray.FilterDescendantsInstances = { town.Collision, town.Ground }

-- idle pose at time 0 (for the edit-mode look)
local function pose0(kind)
	return NpcIdles.PoseAt(kind, 0)
end

local report = {}
for tag, spec in NPCS do
	local building = town.Buildings[spec.Building]
	local pivot = building:GetPivot()
	local spot = pivot:PointToWorldSpace(spec.At)
	local hit = workspace:Raycast(Vector3.new(spot.X, pivot.Y + 8, spot.Z), Vector3.new(0, -14, 0), ray)
	local floor = hit and hit.Position.Y or pivot.Y
	local pos = Vector3.new(spot.X, floor + 2.7, spot.Z)
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z).Unit
	local rootCF = CFrame.lookAlong(pos, look)
	local kind = "NpcCap" .. tag
	assert(capital[kind], "no idle " .. kind)

	local anchor = CFrame.new(byName["Anchor__" .. tag].Position)
	local restFK = NpcIdles.FK(nil)
	local W = NpcIdles.FK(pose0(kind))

	local model = Instance.new("Model")
	model.Name = "NPC_Cap_" .. tag
	local body = Instance.new("Model")
	body.Name = "Body"
	body.Parent = model
	local count = 0
	for name, info in data do
		if info.npc == tag and info.part ~= "Anchor" then
			local src = byName[name]
			assert(src, "missing mesh " .. name)
			local p
			if info.part == "Head" and info.src:find(tag .. "skin") then
				p = game.ReplicatedStorage.Assets.Character.RoundHead:Clone() -- the player's own head mesh
				for _, c in p:GetChildren() do
					c:Destroy()
				end
				p.Size = src.Size
			else
				p = src:Clone()
			end
			p.Name = name
			p.Anchored, p.CanCollide, p.CanTouch = true, false, false
			p.CastShadow = math.max(src.Size.X, src.Size.Y, src.Size.Z) > 0.5
			p.Color = Color3.new(info.rgb[1], info.rgb[2], info.rgb[3])
			p.Material = info.glow >= 0.8 and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.Reflectance = info.metal > 0.5 and 0.12 or 0
			local rest = (anchor * restFK[info.part]):ToObjectSpace(CFrame.new(src.Position) * src.CFrame.Rotation)
			p:SetAttribute("NpcPart", info.part)
			p:SetAttribute("Rest", rest)
			p.CFrame = rootCF * W[info.part] * rest
			p.Parent = body
			count += 1
		end
	end

	local collider = Instance.new("Part")
	collider.Name = "Collider"
	collider.Size = Vector3.new(2.2, 5.4, 1.6)
	collider.CFrame = rootCF
	collider.Anchored, collider.CanQuery, collider.CanTouch = true, false, false
	collider.Transparency = 1
	collider.Parent = model

	local root = template:Clone()
	root.CFrame = rootCF
	root.Parent = model
	model.PrimaryPart = root
	root.NpcTalk.ObjectText = spec.Name
	local holo = root.NameHologram
	for _, d in holo:GetDescendants() do
		if d:IsA("TextLabel") then
			d.Text = d.Name == "Name" and spec.Name or ("< " .. spec.Title .. " >")
			local g = d:FindFirstChildOfClass("UIGradient")
			if g then
				local soft = d.Name == "Name" and spec.Colour or spec.Colour:Lerp(Color3.new(1, 1, 1), 0.5)
				g.Color = ColorSequence.new(Color3.new(1, 1, 1), soft)
			end
		end
	end

	model:SetAttribute("NpcName", spec.Name)
	model:SetAttribute("NpcRole", spec.Role)
	model:SetAttribute("Idle", kind)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = folder
	CS:AddTag(model, "TownNPC")
	table.insert(report, string.format("%s %d parts at %.1f, %.1f, %.1f (floor %.2f on %s)", tag, count, pos.X, pos.Y, pos.Z,
		floor, hit and hit.Instance.Name or "none"))
end
folder.Parent = town
return table.concat(report, "\n")
