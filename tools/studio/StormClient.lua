-- StormClient (user 2026-12-07): ambient lightning on the storm floor - forked bolts striking the ground around the
-- player and flickers high in the sky. Scenery only: client side, no damage, no collision. A floor is stormy when its
-- folder under Workspace.Map has the attributes StormMin / StormMax.
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")

local VIOLET = Color3.fromRGB(190, 150, 255)
local CYAN = Color3.fromRGB(130, 240, 255)
local WHITE = Color3.fromRGB(240, 246, 255)

local flash = Instance.new("ColorCorrectionEffect")
flash.Name = "StormFlash"
flash.Parent = Lighting

local rng = Random.new()

local function floorAt(p: Vector3)
	for _, floor in map:GetChildren() do
		local lo, hi = floor:GetAttribute("StormMin"), floor:GetAttribute("StormMax")
		if lo and p.X >= lo.X and p.X <= hi.X and p.Z >= lo.Z and p.Z <= hi.Z and p.Y >= lo.Y and p.Y <= hi.Y then
			return lo, hi
		end
	end
	return nil
end

local function neon(holder, a: Vector3, b: Vector3, width: number, color: Color3, transparency: number)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Transparency = transparency
	p.Size = Vector3.new(width, width, (b - a).Magnitude + width * 0.6)
	p.CFrame = CFrame.lookAt((a + b) / 2, b)
	p.Parent = holder
	return p
end

-- jagged line from a to b; returns the corner points
local function jagged(holder, a: Vector3, b: Vector3, steps: number, spread: number, width: number, color: Color3)
	local points = { a }
	for i = 1, steps - 1 do
		local jitter = Vector3.new(rng:NextNumber(-spread, spread), rng:NextNumber(-spread * 0.35, spread * 0.35),
			rng:NextNumber(-spread, spread))
		points[#points + 1] = a:Lerp(b, i / steps) + jitter
	end
	points[#points + 1] = b
	for i = 1, #points - 1 do
		neon(holder, points[i], points[i + 1], width, WHITE, 0)
		neon(holder, points[i], points[i + 1], width * 3, color, 0.72) -- soft glow round the core
	end
	return points
end

local function fade(holder, delayTime: number, duration: number)
	task.delay(delayTime, function()
		for _, p in holder:GetChildren() do
			if p:IsA("BasePart") then
				TweenService:Create(p, TweenInfo.new(duration), { Transparency = 1 }):Play()
			end
		end
		task.wait(duration + 0.05)
		holder:Destroy()
	end)
end

local function skyFlash(power: number)
	flash.Brightness = power
	flash.TintColor = Color3.fromRGB(225, 220, 255)
	TweenService:Create(flash, TweenInfo.new(0.35), { Brightness = 0, TintColor = Color3.new(1, 1, 1) }):Play()
end

local function strike(ground: Vector3, near: boolean)
	local holder = Instance.new("Folder")
	holder.Name = "Lightning"
	holder.Parent = workspace.CurrentCamera
	local color = rng:NextNumber() < 0.65 and VIOLET or CYAN
	local top = ground + Vector3.new(rng:NextNumber(-22, 22), rng:NextNumber(85, 120), rng:NextNumber(-22, 22))
	local points = jagged(holder, top, ground, 10, 4.5, 0.55, color)
	for _ = 1, rng:NextInteger(2, 3) do -- forks
		local from = points[rng:NextInteger(3, 7)]
		local to = from + Vector3.new(rng:NextNumber(-18, 18), -rng:NextNumber(10, 24), rng:NextNumber(-18, 18))
		jagged(holder, from, to, 4, 2.2, 0.28, color)
	end

	-- where it hits: flash of light, a ring running out over the ground and sparks
	local hit = Instance.new("Part")
	hit.Anchored, hit.CanCollide, hit.CanTouch, hit.CanQuery, hit.CastShadow = true, false, false, false, false
	hit.Transparency = 1
	hit.Size = Vector3.new(1, 1, 1)
	hit.Position = ground + Vector3.new(0, 2, 0)
	hit.Parent = holder
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = color, 50, 7, false
	light.Parent = hit
	TweenService:Create(light, TweenInfo.new(0.55), { Brightness = 0 }):Play()
	local sparks = Instance.new("ParticleEmitter")
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Rate, sparks.Enabled = 0, false
	sparks.Lifetime, sparks.Speed = NumberRange.new(0.35, 0.7), NumberRange.new(14, 26)
	sparks.SpreadAngle = Vector2.new(75, 75)
	sparks.Acceleration = Vector3.new(0, -50, 0)
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0) })
	sparks.Color = ColorSequence.new(WHITE, color)
	sparks.LightEmission, sparks.LightInfluence = 1, 0
	sparks.Parent = hit
	sparks:Emit(30)

	local ring = Instance.new("Part")
	ring.Shape = Enum.PartType.Cylinder
	ring.Anchored, ring.CanCollide, ring.CanTouch, ring.CanQuery, ring.CastShadow = true, false, false, false, false
	ring.Material, ring.Color, ring.Transparency = Enum.Material.Neon, color, 0.45
	ring.Size = Vector3.new(0.15, 3, 3)
	ring.CFrame = CFrame.new(ground + Vector3.new(0, 0.3, 0)) * CFrame.Angles(0, 0, math.rad(90))
	ring.Parent = workspace.CurrentCamera
	local grow = TweenService:Create(ring, TweenInfo.new(0.45), { Size = Vector3.new(0.15, 16, 16), Transparency = 1 })
	grow.Completed:Once(function()
		ring:Destroy()
	end)
	grow:Play()

	skyFlash(near and 0.14 or 0.07)
	-- a bolt flickers once before it is gone
	task.delay(0.08, function()
		for _, p in holder:GetChildren() do
			if p:IsA("BasePart") and p ~= hit then
				p.LocalTransparencyModifier = 1
			end
		end
		task.wait(0.05)
		for _, p in holder:GetChildren() do
			if p:IsA("BasePart") then
				p.LocalTransparencyModifier = 0
			end
		end
	end)
	fade(holder, 0.22, 0.22)
end

local function skyBolt(at: Vector3)
	local holder = Instance.new("Folder")
	holder.Name = "SkyBolt"
	holder.Parent = workspace.CurrentCamera
	local to = at + Vector3.new(rng:NextNumber(-60, 60), rng:NextNumber(-18, 8), rng:NextNumber(-60, 60))
	jagged(holder, at, to, 9, 6, 0.7, VIOLET)
	skyFlash(0.05)
	fade(holder, 0.14, 0.2)
end

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.FilterDescendantsInstances = { workspace.Terrain }

local nextStrike, nextSky = 0, 0
while true do
	task.wait(0.25)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root then
		continue
	end
	local lo, hi = floorAt(root.Position)
	if not lo then
		continue
	end
	local now = os.clock()
	local camera = workspace.CurrentCamera
	local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
	look = look.Magnitude > 0.1 and look.Unit or Vector3.zAxis
	if now >= nextStrike then
		nextStrike = now + rng:NextNumber(1.6, 4.5)
		-- mostly in front of the camera so it is seen, never right on top of the player
		for _ = 1, 6 do
			local turn = math.rad(rng:NextNumber(-70, 70))
			if rng:NextNumber() < 0.2 then
				turn += math.pi
			end
			local dir = CFrame.Angles(0, turn, 0) * look
			local distance = rng:NextNumber(28, 150)
			local at = root.Position + dir * distance
			if at.X > lo.X and at.X < hi.X and at.Z > lo.Z and at.Z < hi.Z then
				local result = workspace:Raycast(at + Vector3.new(0, 150, 0), Vector3.new(0, -320, 0), rayParams)
				if result then
					strike(result.Position, distance < 70)
					break
				end
			end
		end
	end
	if now >= nextSky then
		nextSky = now + rng:NextNumber(2.5, 6)
		local dir = CFrame.Angles(0, math.rad(rng:NextNumber(-60, 60)), 0) * look
		skyBolt(root.Position + dir * rng:NextNumber(150, 260) + Vector3.new(0, rng:NextNumber(60, 110), 0))
	end
end
