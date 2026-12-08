-- SnowfallClient (user 2026-12-07): light snow falling on snowy floors. Client only: one invisible plate follows the
-- player and rains soft flakes, so the cost never grows with the map. A floor is snowy when its folder under
-- Workspace.Map has the attributes SnowMin / SnowMax (set by WorldGen.Floor4Night).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")

local plate = Instance.new("Part")
plate.Name = "SnowfallPlate"
plate.Anchored, plate.CanCollide, plate.CanTouch, plate.CanQuery, plate.CastShadow = true, false, false, false, false
plate.Transparency = 1
plate.Size = Vector3.new(130, 1, 130)

local snow = Instance.new("ParticleEmitter")
snow.Texture = "rbxasset://textures/particles/smoke_main.dds"
snow.Color = ColorSequence.new(Color3.fromRGB(245, 250, 255))
snow.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28, 0.1), NumberSequenceKeypoint.new(1, 0.28, 0.1) })
snow.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0.25),
	NumberSequenceKeypoint.new(0.85, 0.3), NumberSequenceKeypoint.new(1, 1),
})
snow.Lifetime = NumberRange.new(6, 8)
snow.Speed = NumberRange.new(4.5, 7)
snow.EmissionDirection = Enum.NormalId.Bottom
snow.SpreadAngle = Vector2.new(12, 12)
snow.Acceleration = Vector3.new(0.35, 0, 0.2) -- a breath of wind
snow.Rotation, snow.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, 40)
snow.LightEmission, snow.LightInfluence = 0.25, 0.6
snow.Rate = 150
snow.Enabled = false
snow.Parent = plate

local function snowyAt(p: Vector3): boolean
	for _, floor in map:GetChildren() do
		local lo, hi = floor:GetAttribute("SnowMin"), floor:GetAttribute("SnowMax")
		if lo and p.X >= lo.X and p.X <= hi.X and p.Z >= lo.Z and p.Z <= hi.Z and p.Y >= lo.Y and p.Y <= hi.Y then
			return true
		end
	end
	return false
end

local acc = 0
RunService.Heartbeat:Connect(function(dt)
	acc += dt
	if acc < 0.2 then
		return
	end
	acc = 0
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local on = root ~= nil and snowyAt(root.Position)
	if on then
		-- lead the movement a little so running or riding never leaves the snow behind
		local lead = root.AssemblyLinearVelocity * Vector3.new(2, 0, 2)
		plate.CFrame = CFrame.new(root.Position + lead + Vector3.new(0, 30, 0))
		plate.Parent = workspace.CurrentCamera
	end
	snow.Enabled = on
end)
