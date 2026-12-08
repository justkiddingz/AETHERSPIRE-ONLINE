-- SanctumAirClient (user 2026-12-07): golden feathers drifting down and motes of light on Floor 7. Client only: the air
-- follows the player. A place has this air when its folder under Workspace.Map has the attributes SanctumMin / SanctumMax.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")

local function volume(name, size)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	return p
end

local function seq(points)
	local keys = {}
	for _, q in points do
		keys[#keys + 1] = NumberSequenceKeypoint.new(q[1], q[2])
	end
	return NumberSequence.new(keys)
end

local air = volume("SanctumAir", Vector3.new(110, 24, 110))
local emitters = {}
local function emitter(props)
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.Enabled = false
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = air
	emitters[#emitters + 1] = e
end

emitter({ -- feathers
	Rate = 14, Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(0.2, 0.8), Acceleration = Vector3.new(0.25, -0.35, 0.1),
	RotSpeed = NumberRange.new(-60, 60), Size = seq({ { 0, 0.55 }, { 1, 0.55 } }), Squash = seq({ { 0, -1.4 }, { 1, -1.4 } }),
	Transparency = seq({ { 0, 1 }, { 0.15, 0.1 }, { 0.8, 0.2 }, { 1, 1 } }), Color = ColorSequence.new(Color3.fromRGB(255, 214, 110)),
	LightEmission = 0.6, LightInfluence = 0.3,
})
emitter({ -- motes of light
	Rate = 22, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.2, 0.6), Acceleration = Vector3.new(0, 0.12, 0),
	Size = seq({ { 0, 0 }, { 0.3, 0.24 }, { 1, 0 } }), Transparency = seq({ { 0, 0.15 }, { 1, 0.6 } }),
	Color = ColorSequence.new(Color3.fromRGB(255, 240, 190)), LightEmission = 1, LightInfluence = 0,
})

local function inside(p: Vector3): boolean
	for _, floor in map:GetChildren() do
		local lo, hi = floor:GetAttribute("SanctumMin"), floor:GetAttribute("SanctumMax")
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
	local on = root ~= nil and inside(root.Position)
	if on then
		local lead = root.AssemblyLinearVelocity * Vector3.new(2, 0, 2)
		air.CFrame = CFrame.new(root.Position + lead + Vector3.new(0, 9, 0))
		air.Parent = workspace.CurrentCamera
	end
	for _, e in emitters do
		e.Enabled = on
	end
end)
