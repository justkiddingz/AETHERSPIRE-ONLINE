-- Floor5AirClient (user 2026-12-07): black soot and sulphur in the air of the lava floor, and small eruptions at the
-- craters. Client only: the air follows the player (cost never grows with the map). A floor has this air when its folder
-- under Workspace.Map has the attributes AshMin / AshMax; craters are tagged VolcanoCrater (set by WorldGen.Floor5Air).
local CS = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local function seq(points)
	local keys = {}
	for _, p in points do
		keys[#keys + 1] = NumberSequenceKeypoint.new(p[1], p[2])
	end
	return NumberSequence.new(keys)
end

local function volume(name, size)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	return p
end

local emitters = {}
local function emitter(part, props)
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.Enabled = false
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = part
	emitters[#emitters + 1] = e
end

local air = volume("AshAir", Vector3.new(120, 26, 120))
local low = volume("SulphurAir", Vector3.new(120, 4, 120))

emitter(air, { -- black ash flakes
	Texture = SMOKE, Rate = 150, Lifetime = NumberRange.new(5, 8), Speed = NumberRange.new(0.3, 1.2),
	Acceleration = Vector3.new(0.45, -0.12, 0.25), RotSpeed = NumberRange.new(-90, 90),
	Size = seq({ { 0, 0.32 }, { 1, 0.32 } }), Transparency = seq({ { 0, 1 }, { 0.15, 0.1 }, { 0.8, 0.2 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(16, 12, 12)), LightInfluence = 0.2,
})
emitter(air, { -- drifting black smoke
	Texture = SMOKE, Rate = 5, Lifetime = NumberRange.new(7, 10), Speed = NumberRange.new(0.4, 1),
	Acceleration = Vector3.new(0.35, 0.04, 0.2), RotSpeed = NumberRange.new(-8, 8),
	Size = seq({ { 0, 7 }, { 1, 15 } }), Transparency = seq({ { 0, 1 }, { 0.3, 0.82 }, { 0.75, 0.86 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(26, 21, 22)), LightInfluence = 0.35,
})
emitter(low, { -- sulphur haze near the ground
	Texture = SMOKE, Rate = 9, Lifetime = NumberRange.new(7, 10), Speed = NumberRange.new(0.3, 0.8),
	Acceleration = Vector3.new(0.3, 0.05, 0.18), RotSpeed = NumberRange.new(-8, 8),
	Size = seq({ { 0, 5 }, { 1, 11 } }), Transparency = seq({ { 0, 1 }, { 0.3, 0.74 }, { 0.75, 0.8 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(205, 178, 62)), LightInfluence = 0.5,
})
emitter(low, { -- sulphur specks rising
	Texture = "rbxasset://textures/particles/sparkles_main.dds", Rate = 45, Lifetime = NumberRange.new(3, 5),
	Speed = NumberRange.new(0.2, 0.8), Acceleration = Vector3.new(0.2, 0.55, 0.1),
	Size = seq({ { 0, 0.36 }, { 1, 0 } }), Transparency = seq({ { 0, 0.2 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(240, 214, 84)), LightEmission = 0.5, LightInfluence = 0.3,
})

local function inside(p: Vector3): boolean
	for _, floor in map:GetChildren() do
		local lo, hi = floor:GetAttribute("AshMin"), floor:GetAttribute("AshMax")
		if lo and p.X >= lo.X and p.X <= hi.X and p.Z >= lo.Z and p.Z <= hi.Z and p.Y >= lo.Y and p.Y <= hi.Y then
			return true
		end
	end
	return false
end

local function erupt(crater: BasePart)
	local s = crater:GetAttribute("BurstScale") or 1
	local sparks = crater:FindFirstChild("BurstSparks") :: ParticleEmitter?
	if not sparks then
		return
	end
	sparks:Emit(math.floor(34 * s))
	local flame = crater:FindFirstChild("BurstFlame") :: ParticleEmitter?
	if flame then
		flame:Emit(math.floor(14 * s))
	end
	local smoke = crater:FindFirstChild("BurstSmoke") :: ParticleEmitter?
	if smoke then
		smoke:Emit(math.floor(8 * s))
	end
	local light = crater:FindFirstChildOfClass("PointLight")
	if light and not light:GetAttribute("Flashing") then
		light:SetAttribute("Flashing", true)
		local brightness, range = light.Brightness, light.Range
		light.Brightness, light.Range = brightness + 4 * s, range * 1.7
		local back = TweenService:Create(light, TweenInfo.new(0.9), { Brightness = brightness, Range = range })
		back.Completed:Once(function()
			light:SetAttribute("Flashing", nil)
		end)
		back:Play()
	end
end

local nextAt = setmetatable({}, { __mode = "k" })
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
		air.CFrame = CFrame.new(root.Position + lead + Vector3.new(0, 10, 0))
		low.CFrame = CFrame.new(root.Position + lead + Vector3.new(0, -0.5, 0))
		air.Parent = workspace.CurrentCamera
		low.Parent = workspace.CurrentCamera
	end
	for _, e in emitters do
		e.Enabled = on
	end
	if not root then
		return
	end
	local now = os.clock()
	for _, crater in CS:GetTagged("VolcanoCrater") do
		if crater:IsDescendantOf(workspace) and (crater.Position - root.Position).Magnitude < 260 then
			local t = nextAt[crater]
			if not t then
				nextAt[crater] = now + math.random() * 4
			elseif now >= t then
				nextAt[crater] = now + 3 + math.random() * 5
				erupt(crater)
				if math.random() < 0.4 then -- sometimes a second, quick spit
					task.delay(0.35, erupt, crater)
				end
			end
		end
	end
end)
