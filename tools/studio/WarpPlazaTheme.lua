-- WarpPlazaTheme (user 2026-12-07): the two warp-gate plazas wear the same aether theme as the warp bridges.
-- Edit mode, safe to re-run (it rebuilds Map.<plaza>.FloorInlay). Old look: ServerStorage.WarpPlaza_before_theme.
local STONE, STONE2, STONED = Color3.fromHex("AEB9CF"), Color3.fromHex("99A5BF"), Color3.fromHex("8591AE")
local TRIM, CRYS, CRYSH = Color3.fromHex("3A5AA8"), Color3.fromHex("2AA9C4"), Color3.fromHex("63C4D6")
local TOP = 3

local SS = game:GetService("ServerStorage")
local backup = SS:FindFirstChild("WarpPlaza_before_theme")
if not backup then
	backup = Instance.new("Folder")
	backup.Name = "WarpPlaza_before_theme"
	for _, n in { "WarpPlazaA", "WarpPlazaB" } do
		workspace.Map[n]:Clone().Parent = backup
	end
	local CS = game:GetService("CollectionService")
	for _, d in backup:GetDescendants() do
		for _, t in CS:GetTags(d) do
			CS:RemoveTag(d, t)
		end
	end
	backup.Parent = SS
end

local report = {}
for _, plaza in { workspace.Map.WarpPlazaA, workspace.Map.WarpPlazaB } do
	local ground = plaza.Ground
	local centre = Vector3.new(ground.Position.X, TOP, ground.Position.Z)
	ground.Material, ground.Color = Enum.Material.SmoothPlastic, STONE
	for _, p in plaza:GetChildren() do
		if p.Name == "Junction" then
			p.Material, p.Color = Enum.Material.SmoothPlastic, STONE
		elseif p.Name == "Kerb" then
			p.Color = TRIM
		end
	end

	local old = plaza:FindFirstChild("FloorInlay")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "FloorInlay"
	folder:SetAttribute("PlaceGroup", plaza:GetAttribute("PlaceGroup"))

	local function flat(cf, sx, sz, top, color, neon)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size = Vector3.new(sx, 0.2, sz)
		p.CFrame = cf + Vector3.new(0, top - 0.1 - cf.Y, 0)
		p.Color = color
		p.Material = neon and Enum.Material.Neon or Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = folder
		return p
	end
	-- a ring of straight pieces; neighbouring pieces differ by a hair in height so they never flicker
	local function ring(r, width, top, color, neon, n, skip)
		local len = 2 * math.pi * r / n * 1.02
		for i = 0, n - 1 do
			if not (skip and skip(i)) then
				local a = (i + 0.5) / n * 2 * math.pi
				local cf = CFrame.new(centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)) * CFrame.Angles(0, -a, 0)
				flat(cf, width, len, top + (i % 2) * 0.004, color, neon)
			end
		end
	end
	local function spoke(a, r0, r1, width, top, color, neon)
		local r = (r0 + r1) / 2
		local cf = CFrame.new(centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)) * CFrame.Angles(0, -a, 0)
		flat(cf, r1 - r0, width, top, color, neon)
	end

	ring(46, 11, TOP + 0.02, STONE2, false, 64) -- paler / deeper stone bands
	ring(23, 9, TOP + 0.02, STONE2, false, 48)
	ring(57.4, 2.4, TOP + 0.05, TRIM, false, 72)
	ring(54.6, 0.4, TOP + 0.08, CRYS, true, 72)
	ring(37.5, 1.6, TOP + 0.05, TRIM, false, 56)
	ring(37.5, 0.25, TOP + 0.09, CRYS, true, 56)
	ring(16, 1.4, TOP + 0.05, TRIM, false, 40)
	ring(14.2, 0.3, TOP + 0.08, CRYSH, true, 40)
	for i = 0, 15 do
		local a = i / 16 * 2 * math.pi
		if i % 4 == 0 then -- the four walks toward the bridges: wide pale aisle with two light lines
			spoke(a, 17, 56, 12, TOP + 0.035, STONED, false)
			for _, side in { -6.4, 6.4 } do
				local across = Vector3.new(-math.sin(a), 0, math.cos(a)) * side
				local cf = CFrame.new(centre + Vector3.new(math.cos(a), 0, math.sin(a)) * 36.5 + across) * CFrame.Angles(0, -a, 0)
				flat(cf, 39, 0.25, TOP + 0.1, CRYS, true)
			end
		elseif i % 2 == 0 then
			spoke(a, 17, 53, 0.25, TOP + 0.07, CRYS, true)
			local tip = centre + Vector3.new(math.cos(a) * 46, 0, math.sin(a) * 46)
			flat(CFrame.new(tip) * CFrame.Angles(0, -a + math.pi / 4, 0), 4.2, 4.2, TOP + 0.11, TRIM, false)
			flat(CFrame.new(tip) * CFrame.Angles(0, -a + math.pi / 4, 0), 2.2, 2.2, TOP + 0.14, CRYS, true)
		else
			spoke(a, 39, 53, 0.9, TOP + 0.06, TRIM, false)
		end
	end
	folder.Parent = plaza

	-- the wooden rope fence in the same white stone and blue
	local recoloured = 0
	for _, p in plaza.Fence:GetDescendants() do
		if p:IsA("BasePart") then
			local role = p:GetAttribute("FenceRole") -- kept so a re-run paints the same piece the same way
			if not role then
				local h, sat, v = p.Color:ToHSV()
				role = (h < 0.12 and sat > 0.3 and v < 0.8) and (v < 0.35 and "dark" or "wood") or "rope"
				p:SetAttribute("FenceRole", role)
			end
			p.Color = role == "dark" and TRIM or role == "wood" and STONE or CRYS
			if role == "rope" then
				p.Material = Enum.Material.Neon
			end
			recoloured += 1
		end
	end
	table.insert(report, plaza.Name .. ": inlay " .. #folder:GetChildren() .. ", fence " .. recoloured)
end
return table.concat(report, " | ")
