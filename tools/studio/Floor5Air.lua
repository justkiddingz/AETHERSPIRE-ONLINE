-- Floor5Air (user 2026-12-07): black soot + sulphur in Floor 5's air and small eruptions at the volcano craters.
-- Edit mode: require(it:Clone()).Build()  (safe to re-run). The moving part is StarterPlayerScripts.Floor5AirClient.
local CS = game:GetService("CollectionService")

local M = {}
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"

local function seq(points)
	local keys = {}
	for _, p in points do
		keys[#keys + 1] = NumberSequenceKeypoint.new(p[1], p[2])
	end
	return NumberSequence.new(keys)
end

local function emitter(part, name, props)
	local old = part:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	e.EmissionDirection = Enum.NormalId.Top
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = part
	return e
end

-- the fire that is thrown out now and then (Rate 0, the client calls Emit)
local function burst(part, s)
	emitter(part, "BurstSparks", {
		Texture = SPARK, Rate = 0, Enabled = false, Lifetime = NumberRange.new(1, 1.9),
		Speed = NumberRange.new(16 * s, 30 * s), Acceleration = Vector3.new(0, -30, 0), SpreadAngle = Vector2.new(26, 26),
		Size = seq({ { 0, 1.5 * s }, { 1, 0.2 } }), LightEmission = 1, LightInfluence = 0,
		Color = ColorSequence.new(Color3.fromRGB(255, 214, 90), Color3.fromRGB(255, 62, 12)),
	})
	emitter(part, "BurstFlame", {
		Texture = FIRE, Rate = 0, Enabled = false, Lifetime = NumberRange.new(0.5, 1),
		Speed = NumberRange.new(5 * s, 12 * s), SpreadAngle = Vector2.new(18, 18), Rotation = NumberRange.new(0, 360),
		Size = seq({ { 0, 3.4 * s }, { 1, 0.4 } }), Transparency = seq({ { 0, 0.15 }, { 1, 1 } }),
		LightEmission = 0.8, LightInfluence = 0,
		Color = ColorSequence.new(Color3.fromRGB(255, 170, 50), Color3.fromRGB(200, 40, 10)),
	})
	emitter(part, "BurstSmoke", {
		Texture = SMOKE, Rate = 0, Enabled = false, Lifetime = NumberRange.new(2.6, 4),
		Speed = NumberRange.new(6 * s, 11 * s), Drag = 1.2, SpreadAngle = Vector2.new(20, 20),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-25, 25),
		Size = seq({ { 0, 3 * s }, { 1, 11 * s } }), Transparency = seq({ { 0, 0.4 }, { 1, 1 } }),
		Color = ColorSequence.new(Color3.fromRGB(34, 28, 30)), LightInfluence = 0.5,
	})
end

function M.Build()
	local floor = workspace.Map.Floor5
	local g = floor.Ground
	local half = g.Size / 2
	floor:SetAttribute("AshMin", Vector3.new(g.Position.X - half.X - 20, -30, g.Position.Z - half.Z))
	floor:SetAttribute("AshMax", Vector3.new(g.Position.X + half.X + 20, 220, g.Position.Z + half.Z))

	local craters, vents = 0, 0
	local fx = floor.LavaFX
	for _, p in fx:GetChildren() do
		if p.Name == "Crater" then
			craters += 1
			CS:AddTag(p, "VolcanoCrater")
			p:SetAttribute("BurstScale", 1)
			emitter(p, "Column", {
				Texture = SMOKE, Rate = 2.4, Lifetime = NumberRange.new(7, 10), Speed = NumberRange.new(3, 5),
				SpreadAngle = Vector2.new(9, 9), Acceleration = Vector3.new(0.7, 0.15, 0.35),
				Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-14, 14),
				Size = seq({ { 0, 3 }, { 1, 14 } }), Transparency = seq({ { 0, 0.5 }, { 0.2, 0.42 }, { 1, 1 } }),
				Color = ColorSequence.new(Color3.fromRGB(30, 25, 28), Color3.fromRGB(72, 62, 58)), LightInfluence = 0.5,
			})
			burst(p, 1)
		elseif p.Name == "VentTop" then
			p:Destroy()
		end
	end
	-- the small lava vents: yellow sulphur steam and a smaller spit of fire
	for _, model in floor.Env:GetChildren() do
		if model.Name == "LavaVent" and model:IsA("Model") then
			local cf, size = model:GetBoundingBox()
			local p = Instance.new("Part")
			p.Name = "VentTop"
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.Transparency = 1
			p.Size = Vector3.new(2, 0.4, 2)
			p.Position = Vector3.new(cf.X, cf.Y + size.Y / 2 - 0.6, cf.Z)
			p:SetAttribute("BurstScale", 0.55)
			emitter(p, "Sulphur", {
				Texture = SMOKE, Rate = 3, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(2, 4),
				SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(0.5, 0.1, 0.25),
				Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-20, 20),
				Size = seq({ { 0, 1.5 }, { 1, 8 } }), Transparency = seq({ { 0, 0.62 }, { 1, 1 } }),
				Color = ColorSequence.new(Color3.fromRGB(214, 190, 70), Color3.fromRGB(150, 136, 70)), LightInfluence = 0.6,
			})
			burst(p, 0.55)
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 120, 40), 14, 0.8, false
			l.Parent = p
			CS:AddTag(p, "VolcanoCrater")
			p.Parent = fx
			vents += 1
		end
	end
	return string.format("craters %d, vents %d", craters, vents)
end

return M
