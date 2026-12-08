-- Builds the Dawnhollow tailor (Pippa) + shop props into Workspace.Map.Village.NPCs (Studio, Edit mode).
-- Needs: ServerStorage.WorldGen.VillageTailorImport (village_tailor.glb, asset 95383818990996),
-- WorldGen.VillageTailorColours (from village_tailor_export.py), Shared.NpcIdles + Shared.NpcIdleTailor.
local M = {}
-- the spot and direction the user gave (DevPos: yaw = CFrame.Angles Y)
M.At = CFrame.new(-24.48, 4.68, -19.86) * CFrame.Angles(0, math.rad(-138), 0)
-- prop colliders, local to the NPC: { name, size, centre }
local COLLIDERS = {
	{ "Col_table", Vector3.new(3.0, 1.6, 1.5), Vector3.new(-3.35, -1.9, -0.35) },
	{ "Col_form", Vector3.new(1.7, 3.8, 1.5), Vector3.new(3.05, -0.8, -0.35) },
	{ "Col_shelf", Vector3.new(2.8, 3.4, 0.9), Vector3.new(2.55, -1.0, 1.85) },
	{ "Col_basket", Vector3.new(1.1, 1.1, 1.1), Vector3.new(1.75, -2.15, -1.35) },
	{ "Col_mirror", Vector3.new(1.9, 3.2, 0.8), Vector3.new(-2.25, -1.1, 1.9) },
}

function M.Apply()
	local CS = game:GetService("CollectionService")
	local WG = game.ServerStorage.WorldGen
	local shared_ = game.ReplicatedStorage.Shared
	local fresh = shared_.NpcIdles:Clone() -- parented: it requires its sibling data modules
	fresh.Name = "NpcIdlesBuild"
	fresh.Parent = shared_
	local NpcIdles = require(fresh)
	fresh:Destroy()

	local byName = {}
	for _, d in WG.VillageTailorImport:GetDescendants() do
		if d:IsA("BasePart") then
			byName[d.Name] = d
		end
	end

	local village = workspace.Map.Village
	local old = village.NPCs:FindFirstChild("NPC_Tailor")
	if old then
		old:Destroy()
	end

	local rootCF = M.At
	local anchor = byName["Anchor__Tailor"].CFrame -- full CFrame: an inserted asset can arrive turned
	local restFK = NpcIdles.FK(nil)
	local W = NpcIdles.FK(NpcIdles.PoseAt("NpcTailor", 0))

	local model = Instance.new("Model")
	model.Name = "NPC_Tailor"
	local body = Instance.new("Model")
	body.Name = "Body"
	body.Parent = model
	local props = Instance.new("Model")
	props.Name = "Props"
	props.Parent = model

	local count = 0
	for line in string.gmatch(WG.VillageTailorColours.Value, "[^\n]+") do
		local fields = string.split(line, ";")
		local c = string.split(fields[1], ",")
		local colour = Color3.fromRGB(tonumber(c[1]), tonumber(c[2]), tonumber(c[3]))
		local flags = tonumber(c[4])
		for i = 2, #fields do
			local words = string.split(fields[i], " ")
			local part = words[1]
			for w = 2, #words do
				local name = "Tailor__" .. part .. "__" .. words[w]
				local src = byName[name]
				assert(src, "missing mesh " .. name)
				local p
				if part == "Head" and bit32.band(flags, 4) ~= 0 then
					p = game.ReplicatedStorage.Assets.Character.RoundHead:Clone() -- the player's own head mesh
					for _, child in p:GetChildren() do
						child:Destroy()
					end
					p.Size = src.Size
				else
					p = src:Clone()
				end
				p.Name = name
				p.Anchored, p.CanCollide, p.CanTouch = true, false, false
				p.CastShadow = math.max(src.Size.X, src.Size.Y, src.Size.Z) > 0.5
				p.Color = colour
				p.Material = bit32.band(flags, 1) ~= 0 and Enum.Material.Neon or Enum.Material.SmoothPlastic
				p.Reflectance = bit32.band(flags, 2) ~= 0 and 0.12 or 0
				local srcCF = src.CFrame
				if part == "Static" then
					p.CFrame = rootCF * anchor:ToObjectSpace(srcCF)
					p.Parent = props
				else
					local rest = (anchor * restFK[part]):ToObjectSpace(srcCF)
					p:SetAttribute("NpcPart", part)
					p:SetAttribute("Rest", rest)
					p.CFrame = rootCF * W[part] * rest
					p.Parent = body
				end
				count += 1
			end
		end
	end

	local function box(name, size, cf)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.CFrame = cf
		p.Anchored, p.CanQuery, p.CanTouch = true, false, false
		p.Transparency = 1
		p.Parent = model
	end
	box("Collider", Vector3.new(2.2, 5.4, 1.6), rootCF)
	for _, col in COLLIDERS do
		box(col[1], col[2], rootCF * CFrame.new(col[3]))
	end

	local root = village.NPCs.NPC_Vault.Root:Clone()
	root.CFrame = rootCF
	root.Parent = model
	model.PrimaryPart = root
	root.NpcTalk.ObjectText = "Pippa"
	for _, d in root.NameHologram:GetDescendants() do
		if d:IsA("TextLabel") then
			d.Text = d.Name == "Name" and "Pippa" or "< Tailor >"
			local g = d:FindFirstChildOfClass("UIGradient")
			if g then
				local c = Color3.fromRGB(255, 140, 170)
				g.Color = ColorSequence.new(Color3.new(1, 1, 1), d.Name == "Name" and c or c:Lerp(Color3.new(1, 1, 1), 0.5))
			end
		end
	end
	model:SetAttribute("NpcName", "Pippa")
	model:SetAttribute("NpcRole", "Tailor")
	model:SetAttribute("Idle", "NpcTailor")
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = village.NPCs
	CS:AddTag(model, "TownNPC")
	return count
end

return M
