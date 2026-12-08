-- RainClient (user 2026-12-07): rainforest rain, rain only. Client only: one invisible plate follows the player, so the
-- cost never grows with the map. A floor is rainy when its folder under Workspace.Map has the attributes RainMin / RainMax.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")

local plate = Instance.new("Part")
plate.Name = "RainPlate"
plate.Anchored, plate.CanCollide, plate.CanTouch, plate.CanQuery, plate.CastShadow = true, false, false, false, false
plate.Transparency = 1
plate.Size = Vector3.new(110, 1, 110)

local rain = Instance.new("ParticleEmitter")
rain.Texture = "rbxasset://textures/particles/sparkles_main.dds"
rain.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp -- upright streaks
rain.Color = ColorSequence.new(Color3.fromRGB(200, 225, 245))
rain.Size = NumberSequence.new(1.1)
rain.Squash = NumberSequence.new(2.4) -- tall and thin
rain.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.15, 0.25), NumberSequenceKeypoint.new(1, 0.4),
})
rain.Lifetime = NumberRange.new(0.8, 1)
rain.Speed = NumberRange.new(55, 68)
rain.EmissionDirection = Enum.NormalId.Bottom
rain.SpreadAngle = Vector2.new(3, 3)
rain.Acceleration = Vector3.new(3, 0, 1.5) -- a little wind
rain.LightEmission, rain.LightInfluence = 0.35, 0.6
rain.Rate = 850
rain.Enabled = false
rain.Parent = plate

local function rainyAt(p: Vector3): boolean
	for _, floor in map:GetChildren() do
		local lo, hi = floor:GetAttribute("RainMin"), floor:GetAttribute("RainMax")
		if lo and p.X >= lo.X and p.X <= hi.X and p.Z >= lo.Z and p.Z <= hi.Z and p.Y >= lo.Y and p.Y <= hi.Y then
			return true
		end
	end
	return false
end

RunService.Heartbeat:Connect(function()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local on = root ~= nil and rainyAt(root.Position)
	if on then
		-- lead the movement a little so running or riding never leaves the rain behind
		local lead = root.AssemblyLinearVelocity * Vector3.new(0.8, 0, 0.8)
		plate.CFrame = CFrame.new(root.Position + lead + Vector3.new(0, 36, 0))
		plate.Parent = workspace.CurrentCamera
	end
	rain.Enabled = on
end)
