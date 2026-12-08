-- Soul GRIMOIRE skill VFX + cast bar (user 2026-12-07). The book summons SHADOWS: the hunter (A3 blade dancer) for single targets, the
-- horned giant (B2) for areas. Purple-black, glowing violet edges. Meshes: Assets.FX.GrimoireSkillFX (Blender grim_game_kit.py),
-- emblems Assets.FX.GrimoireBuffEmblems (grim_buff_emblems.py). Movement lock while casting = StaffSkillClient (attribute CastLockUntil).
-- Events (Remotes.SkillFX): "<id>CastStart" / "<id>CastCancel" / "<id>Cast"; "GrmShow" {id, target, at, radius, from, to} = the whole
-- choreography of an attack, timed by Config HitTimes; "<buff or defence id>" at its strike; "GrmEcho" = Twin Shade repeats a hit.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local WeaponMoves = require(Shared:WaitForChild("WeaponMoves"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local LineLight = require(Shared:WaitForChild("LineLight")) -- light running along each effect line
local Assets = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("FX")
local KIT = Assets:WaitForChild("GrimoireSkillFX")

local PURPLE = Color3.fromRGB(165, 85, 255)
local PALE = Color3.fromRGB(225, 190, 255)
local WHITE = Color3.fromRGB(248, 235, 255)
local DEEP = Color3.fromRGB(70, 30, 130)
local VOID = Color3.fromRGB(14, 6, 28)
local STYLE_COL = { Atk = PURPLE, Buff = PALE, Def = Color3.fromRGB(135, 110, 255) }
local SMOKE_TEX = "rbxasset://textures/particles/smoke_main.dds"
local SPARK_TEX = "rbxasset://textures/particles/sparkles_main.dds"

local folder = Instance.new("Folder")
folder.Name = "GrimSkFX"
folder.Parent = camera

task.spawn(function()
	game:GetService("ContentProvider"):PreloadAsync(KIT:GetChildren())
end)

-- ===== helpers ===========================================================================================================
local function rootOf(char: Model?): BasePart?
	return char and char:FindFirstChild("HumanoidRootPart") :: BasePart? or nil
end
local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end
local function unitOr(v: Vector3, fallback: Vector3): Vector3
	return v.Magnitude > 0.05 and v.Unit or fallback
end
local function groundOf(pos: Vector3): Vector3
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local ex = { workspace:FindFirstChild("Enemies"), folder }
	for _, p in ipairs(Players:GetPlayers()) do
		if p.Character then
			table.insert(ex, p.Character)
		end
	end
	rp.FilterDescendantsInstances = ex
	local r = workspace:Raycast(pos + Vector3.new(0, 8, 0), Vector3.new(0, -60, 0), rp)
	return r and r.Position or pos
end
local function raw(part: BasePart)
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
end
-- a mesh from the kit; size = uniform multiplier or Vector3 multipliers
local function mesh(name: string, color: Color3, transp: number, scale: any, mat: Enum.Material?): MeshPart?
	local t = KIT:FindFirstChild(name) :: MeshPart?
	if not t then
		return nil
	end
	local p = t:Clone()
	raw(p)
	p.Size = typeof(scale) == "Vector3" and Vector3.new(t.Size.X * scale.X, t.Size.Y * scale.Y, t.Size.Z * scale.Z) or t.Size * (scale or 1)
	p.Material = mat or Enum.Material.Neon
	p.Color = color
	p.Transparency = transp
	p.Parent = folder
	if p.Material == Enum.Material.Neon and color ~= WHITE then
		LineLight.follow(p, t, color)
	end
	return p
end
local function anim(dur: number, step: (number, number) -> (), done: (() -> ())?)
	local slow = workspace:GetAttribute("GrimFXSlow") or 1 -- DEV: slow motion for screenshots
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = (os.clock() - t0) / slow
		if t >= dur then
			conn:Disconnect()
			step(dur, 1)
			if done then
				done()
			end
			return
		end
		step(t, t / dur)
	end)
end
local function after(t: number, fn: () -> ())
	task.delay(t * (workspace:GetAttribute("GrimFXSlow") or 1), fn)
end
local function smooth(k: number): number
	k = math.clamp(k, 0, 1)
	return k * k * (3 - 2 * k)
end
-- keyframes {{t, value}, ...}, value = number or Vector3, smooth between
local function keys(t: number, list: { any }): any
	if t <= list[1][1] then
		return list[1][2]
	end
	for i = 2, #list do
		local a, b = list[i - 1], list[i]
		if t <= b[1] then
			local k = smooth((t - a[1]) / math.max(1e-4, b[1] - a[1]))
			if typeof(a[2]) == "Vector3" then
				return a[2]:Lerp(b[2], k)
			end
			return a[2] + (b[2] - a[2]) * k
		end
	end
	return list[#list][2]
end
local function angles(v: Vector3): CFrame
	return CFrame.Angles(math.rad(v.X), math.rad(v.Y), math.rad(v.Z))
end
local function shake(power: number, dur: number)
	local ok, PS = pcall(require, Shared:WaitForChild("PlayerSettings"))
	if ok and PS.Get then
		power *= PS.Get().ScreenShake or 1
	end
	if power <= 0.01 then
		return
	end
	anim(dur, function(_, k)
		local a = power * (1 - k)
		camera.CFrame = camera.CFrame * CFrame.Angles(math.rad((math.random() - 0.5) * a), math.rad((math.random() - 0.5) * a), 0)
	end)
end
local function hidden(pos: Vector3): Part
	local p = Instance.new("Part")
	raw(p)
	p.Transparency = 1
	p.Size = Vector3.one * 0.2
	p.Position = pos
	p.Parent = folder
	return p
end
local function emitter(parent: Instance, color: Color3, size: number, life: number, speed: number, smoke: boolean?): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = smoke and SMOKE_TEX or SPARK_TEX
	e.Color = ColorSequence.new(color)
	e.LightEmission = smoke and 0.15 or 0.8
	e.LightInfluence = 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * (smoke and 0.5 or 1)), NumberSequenceKeypoint.new(1, smoke and size * 1.5 or 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, smoke and 0.45 or 0), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(life * 0.6, life)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = smoke and 2 or 3
	e.RotSpeed = NumberRange.new(-60, 60)
	e.Rotation = NumberRange.new(0, 360)
	e.Rate = 0
	e.Parent = parent
	return e
end
local function burst(pos: Vector3, color: Color3, count: number, speed: number, life: number, size: number, smoke: boolean?)
	local a = hidden(pos)
	emitter(a, color, size, life, speed, smoke):Emit(count)
	after(life + 0.3, function()
		a:Destroy()
	end)
end
local function puff(pos: Vector3, size: number)
	burst(pos, DEEP, 14, 7, 0.7, size, true)
	burst(pos, VOID, 10, 5, 0.8, size * 1.2, true)
	burst(pos, PURPLE, 10, 14, 0.45, 0.7)
end
local function flash(pos: Vector3, size: number, dur: number, color: Color3?)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	raw(p)
	p.Material = Enum.Material.Neon
	p.Color = color or PALE
	p.CFrame = CFrame.new(pos)
	p.Parent = folder
	anim(dur, function(_, k)
		p.Size = Vector3.one * size * (0.4 + 0.6 * k)
		p.Transparency = 0.2 + 0.8 * k
	end, function()
		p:Destroy()
	end)
end
-- jagged shadow pool lying on the ground: opens, stays, closes
local function pool(pos: Vector3, radius: number, open: number, hold: number, close: number)
	local g = groundOf(pos)
	local body = mesh("GrmPool", VOID, 0.2, 1, Enum.Material.SmoothPlastic)
	local rim = mesh("GrmPoolRim", Color3.fromRGB(125, 62, 215), 0.55, 1)
	if not (body and rim) then
		return
	end
	local bx, rx = body.Size, rim.Size
	anim(open + hold + close, function(t)
		local s = radius * keys(t, { { 0, 0.05 }, { open, 1 }, { open + hold, 1 }, { open + hold + close, 0.05 } })
		body.Size = Vector3.new(bx.X * s, bx.Y, bx.Z * s)
		rim.Size = Vector3.new(rx.X * s, rx.Y, rx.Z * s)
		body.CFrame = CFrame.new(g.X, g.Y + 0.07, g.Z) * CFrame.Angles(0, t * 0.25, 0)
		rim.CFrame = CFrame.new(g.X, g.Y + 0.12, g.Z) * CFrame.Angles(0, -t * 0.4, 0)
		local fade = keys(t, { { open + hold, 0 }, { open + hold + close, 1 } })
		body.Transparency = 0.2 + 0.8 * fade
		rim.Transparency = 0.55 + 0.45 * fade + 0.1 * math.sin(t * 6)
	end, function()
		body:Destroy()
		rim:Destroy()
	end)
end
-- expanding shock ring on the ground
local function shock(pos: Vector3, from: number, to: number, dur: number, color: Color3?)
	local g = groundOf(pos)
	local p = mesh("GrmPoolRim", color or PALE, 0.15, 1)
	if not p then
		return
	end
	local b = p.Size
	anim(dur, function(_, k)
		local s = from + (to - from) * (1 - (1 - k) ^ 3)
		p.Size = Vector3.new(b.X * s, b.Y, b.Z * s)
		p.CFrame = CFrame.new(g.X, g.Y + 0.18, g.Z) * CFrame.Angles(0, k, 0)
		p.Transparency = 0.15 + 0.85 * k ^ 1.5
	end, function()
		p:Destroy()
	end)
end
-- a thorn of shadow stabbing out of the ground
local function spike(pos: Vector3, h: number, tiltOut: Vector3, life: number)
	local body = mesh("GrmSpike", VOID, 0.1, 1, Enum.Material.SmoothPlastic)
	local edge = mesh("GrmSpike", PURPLE, 0.7, 1)
	if not (body and edge) then
		return
	end
	local b = body.Size
	local g = groundOf(pos)
	local axis = unitOr(Vector3.yAxis:Cross(tiltOut), Vector3.xAxis)
	local base = CFrame.new(g) * CFrame.fromAxisAngle(axis, math.rad(22))
	local off = body:GetAttribute("Off") :: Vector3
	anim(life, function(t, k)
		local grow = keys(t, { { 0, 0.05 }, { 0.1, 1.15 }, { 0.2, 1 }, { life * 0.65, 1 }, { life, 0.05 } })
		local s = h / b.Y
		body.Size = Vector3.new(b.X * s, h * grow, b.Z * s)
		edge.Size = body.Size * Vector3.new(1.35, 0.85, 1.35)
		body.CFrame = base * CFrame.new(off.X * s, body.Size.Y / 2 - 0.2, off.Z * s)
		edge.CFrame = body.CFrame
		edge.Transparency = 0.7 + 0.3 * k
	end, function()
		body:Destroy()
		edge:Destroy()
	end)
end
-- claw cut hanging in the air: a crescent facing the camera side, sweeping through `sweep` degrees around its centre
local function slash(pos: Vector3, roll: number, sweep: number, scale: number, rake: boolean?, life: number?)
	local core = mesh(rake and "GrmRake" or "GrmCrescent", WHITE, 0.05, scale)
	local glow = mesh(rake and "GrmRake" or "GrmCrescent", PURPLE, 0.35, scale * 1.12)
	if not (core and glow) then
		return
	end
	local off = core:GetAttribute("Off") :: Vector3
	local face = flat(camera.CFrame.Position - pos)
	face = unitOr(face, Vector3.zAxis)
	local base = CFrame.lookAt(pos, pos + face)
	anim(life or 0.28, function(_, k)
		local r = math.rad(roll + sweep * (smooth(math.min(1, k * 2.2)) - 0.5))
		local cf = base * CFrame.Angles(0, 0, r)
		core.CFrame = cf * CFrame.new(0, (off.Y - 1.4) * scale, 0)
		glow.CFrame = cf * CFrame.new(0, (off.Y - 1.4) * scale * 1.12, 0.05)
		core.Transparency = 0.05 + 0.95 * math.max(0, (k - 0.4) / 0.6)
		glow.Transparency = 0.35 + 0.65 * math.max(0, (k - 0.35) / 0.65)
	end, function()
		core:Destroy()
		glow:Destroy()
	end)
	burst(pos, PURPLE, 8, 18, 0.35, 0.8)
end

-- ===== SHADOWS ===========================================================================================================
local PIV = {
	H = { body = Vector3.zero, head = Vector3.new(0, 2.32, -0.04), armL = Vector3.new(0.32, 1.92, 0), armR = Vector3.new(-0.32, 1.92, 0) },
	G = { body = Vector3.zero, head = Vector3.new(0, 3.45, -0.3), armL = Vector3.new(0.92, 2.75, -0.05), armR = Vector3.new(-0.92, 2.75, -0.05) },
}
local WAIST = { H = 1.2, G = 0.8 }
local LOOK = {
	dark = { Color3.fromRGB(20, 9, 40), Enum.Material.SmoothPlastic, 0.18, true },
	mid = { Color3.fromRGB(52, 24, 98), Enum.Material.SmoothPlastic, 0.2, true },
	veil = { Color3.fromRGB(14, 6, 28), Enum.Material.SmoothPlastic, 0.4, false },
	edge = { Color3.fromRGB(110, 55, 200), Enum.Material.Neon, 0.35, false },
	neon = { Color3.fromRGB(180, 100, 255), Enum.Material.Neon, 0.05, false },
	eye = { Color3.fromRGB(240, 215, 255), Enum.Material.Neon, 0, false },
	mask = { Color3.fromRGB(196, 184, 224), Enum.Material.SmoothPlastic, 0.05, false },
}
-- a posable shadow. only = set of part names to show (nil = all); dim = extra transparency (0..1)
local function shadow(kind: string, scale: number, only: { [string]: boolean }?, dim: number?)
	local model = Instance.new("Model")
	model.Name = "Shadow" .. kind
	model.Parent = folder
	local pieces = {}
	for _, t in ipairs(KIT:GetChildren()) do
		local k, part, role = string.match(t.Name, "^([HG])_(%a+)_(%a+)$")
		if k == kind and (not only or only[part]) then
			local look = LOOK[role] or LOOK.dark
			local p = t:Clone()
			raw(p)
			p.Size = t.Size * scale
			p.Color, p.Material = look[1], look[2]
			p.Transparency = 1
			p.Parent = model
			local rec = { p = p, part = part, off = t:GetAttribute("Off") :: Vector3, rot = t.CFrame.Rotation, tr = look[3] }
			table.insert(pieces, rec)
			if look[4] then -- a violet energy skin round the dark mass
				local f = p:Clone()
				f.Material = Enum.Material.ForceField
				f.Color = PURPLE
				f.Size = p.Size * 1.05
				f.Parent = model
				table.insert(pieces, { p = f, part = part, off = rec.off, rot = rec.rot, tr = 0 })
			end
		end
	end
	local hl = Instance.new("Highlight")
	hl.FillTransparency = 1
	hl.OutlineColor = PURPLE
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = model
	local smokePart = hidden(Vector3.zero)
	smokePart.Size = Vector3.new(1.0, 0.8, 0.8) * scale
	local smoke = emitter(smokePart, DEEP, scale * 0.8, 0.9, 1.5, true)
	smoke.EmissionDirection = Enum.NormalId.Top
	smoke.SpreadAngle = Vector2.new(30, 30)
	smoke.Acceleration = Vector3.new(0, 4, 0)
	local self = { kind = kind, scale = scale, cf = CFrame.identity, gone = false }
	-- cf = feet (facing = LookVector); pose = {armL=Vector3 deg, armR=, head=, body=}; vis 0..1
	function self.set(cf: CFrame, pose: any, vis: number)
		if self.gone then
			return
		end
		self.cf = cf
		local s = self.scale
		local w = WAIST[kind] * s
		local lean = CFrame.new(0, w, 0) * angles(pose.body or Vector3.zero) * CFrame.new(0, -w, 0)
		local base = cf * lean
		local joint = {}
		for name, piv in pairs(PIV[kind]) do
			joint[name] = base * CFrame.new(piv * s) * angles(name == "body" and Vector3.zero or pose[name] or Vector3.zero) * CFrame.new(-piv * s)
		end
		for _, pc in ipairs(pieces) do
			pc.p.CFrame = joint[pc.part] * CFrame.new(pc.off * s) * pc.rot
			local v = math.clamp(vis, 0, 1) * (1 - (dim or 0))
			pc.p.Transparency = 1 - (1 - pc.tr) * v
		end
		hl.OutlineTransparency = 1 - 0.8 * math.clamp(vis, 0, 1) * (1 - (dim or 0))
		smokePart.CFrame = base * CFrame.new(0, (kind == "G" and 0.6 or 1.0) * s, 0)
		smoke.Rate = only and 0 or (kind == "G" and 30 or 16) * math.clamp(vis, 0, 1)
	end
	function self.destroy()
		if self.gone then
			return
		end
		self.gone = true
		smoke.Rate = 0
		model:Destroy()
		after(1.2, function()
			smokePart:Destroy()
		end)
	end
	return self
end
local function facing(pos: Vector3, toward: Vector3): CFrame
	return CFrame.lookAt(pos, pos + unitOr(flat(toward - pos), Vector3.zAxis))
end

-- ===== ground sigil (shared with the basic casts) ========================================================================
local function sigil(pos: Vector3, dia: number, color: Color3, transp: number): MeshPart?
	local t = Assets:FindFirstChild("GrimSigil") :: MeshPart?
	if not t then
		return nil
	end
	local p = t:Clone()
	raw(p)
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Transparency = transp
	local big = math.max(t.Size.X, t.Size.Y, t.Size.Z)
	p.Size = t.Size * (dia / big)
	local thinY = t.Size.Y <= t.Size.Z
	p:SetAttribute("Stand", not thinY)
	p.CFrame = CFrame.new(pos) * (thinY and CFrame.identity or CFrame.Angles(math.rad(90), 0, 0))
	p.Parent = folder
	return p
end
local function spinSigil(p: MeshPart, pos: Vector3, a: number)
	p.CFrame = CFrame.new(pos) * CFrame.Angles(0, a, 0) * (p:GetAttribute("Stand") and CFrame.Angles(math.rad(90), 0, 0) or CFrame.identity)
end

-- ===== the floating book follows the LEFT hand while a skill move plays (the real book is welded to the torso) ============
local books: { [Player]: { untilT: number } } = {}
local function followBook(caster: Player, dur: number)
	local rec = books[caster]
	if rec then
		rec.untilT = math.max(rec.untilT, os.clock() + dur)
		return
	end
	local char = caster.Character
	local root = rootOf(char)
	local hand = char and char:FindFirstChild("LeftHand") :: BasePart?
	if not (char and root and hand) then
		return
	end
	local real: Instance? = nil
	for _, n in ipairs({ "WeaponVisual", "WeaponVisual2" }) do
		local v = char:FindFirstChild(n)
		if v and v:GetAttribute("ShowWhen") == "Drawn" then
			real = v
		end
	end
	if not (real and real:IsA("Model")) then
		return
	end
	local was = real.Archivable
	real.Archivable = true
	local copy = real:Clone()
	real.Archivable = was
	if not copy then
		return
	end
	for _, d in ipairs(copy:GetDescendants()) do
		if d:IsA("BasePart") then
			raw(d)
		elseif d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		end
	end
	copy.Parent = folder
	rec = { untilT = os.clock() + dur }
	books[caster] = rec
	local localRot = root.CFrame:ToObjectSpace(real:GetPivot()).Rotation
	local startOff = root.CFrame:PointToObjectSpace(real:GetPivot().Position)
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local left = rec.untilT - os.clock()
		if left <= 0 or not hand.Parent or not real.Parent or not root.Parent then
			conn:Disconnect()
			books[caster] = nil
			copy:Destroy()
			if real.Parent then
				for _, d in ipairs(real:GetDescendants()) do
					if d:IsA("BasePart") then
						d.LocalTransparencyModifier = 0
					end
				end
			end
			return
		end
		for _, d in ipairs(real:GetDescendants()) do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 1
			end
		end
		local handOff = root.CFrame:PointToObjectSpace(hand.Position) + Vector3.new(0.5, 0.15, -1.2) -- same offset as the Blender preview
		local k = math.min(1, (os.clock() - t0) / 0.15, left / 0.15)
		copy:PivotTo(root.CFrame * CFrame.new(startOff:Lerp(handOff, k)) * localRot)
	end)
end

-- ===== CAST BAR (own character) ==========================================================================================
local gui = Instance.new("ScreenGui")
gui.Name = "GrimCastBar"
gui.ResetOnSpawn = false
gui.DisplayOrder = 20
gui.Parent = player:WaitForChild("PlayerGui")
local barBack = Instance.new("Frame")
barBack.Size = UDim2.fromOffset(260, 18)
barBack.Position = UDim2.new(0.5, -130, 1, -190)
barBack.BackgroundColor3 = Color3.fromRGB(22, 10, 36)
barBack.BackgroundTransparency = 0.25
barBack.BorderSizePixel = 0
barBack.Visible = false
barBack.Active = true
barBack.Parent = gui
local stroke = Instance.new("UIStroke")
stroke.Color = PURPLE
stroke.Thickness = 1.5
stroke.Parent = barBack
local barFill = Instance.new("Frame")
barFill.Size = UDim2.fromScale(0, 1)
barFill.BackgroundColor3 = PURPLE
barFill.BorderSizePixel = 0
barFill.Parent = barBack
local barText = Instance.new("TextLabel")
barText.Size = UDim2.new(1, 0, 0, 20)
barText.Position = UDim2.new(0, 0, 0, -24)
barText.BackgroundTransparency = 1
barText.TextColor3 = WHITE
barText.TextStrokeTransparency = 0.5
barText.Font = Enum.Font.GothamBold
barText.TextSize = 16
barText.Parent = barBack
local own: { id: string, t0: number, dur: number }? = nil
RunService.RenderStepped:Connect(function()
	if own then
		local k = math.clamp((os.clock() - own.t0) / own.dur, 0, 1)
		barFill.Size = UDim2.fromScale(k, 1)
		barText.Text = string.format("%s  %.1fs", Config.Skills[own.id].DisplayName, math.max(0, own.dur * (1 - k)))
	end
end)

-- ===== cast start / stop =================================================================================================
local casts: { [Player]: { stop: () -> () } } = {}
local function stopCast(caster: Player)
	local c = casts[caster]
	if c then
		casts[caster] = nil
		c.stop()
	end
end
local function castStart(caster: Player, id: string, extra: any)
	stopCast(caster)
	local char = caster.Character
	local root = rootOf(char)
	if not (char and root and Config.Skills[id]) then
		return
	end
	local dur: number = extra.Time or 1
	local style: string = extra.Style or "Atk"
	local col = STYLE_COL[style] or PURPLE
	if dur > 0.12 then
		WeaponMoves.PlayLoop(char, "GrmCast" .. style, math.min(4, extra.Speed or 1))
	end
	followBook(caster, dur + 0.3)
	local parts: { Instance } = {}
	local g = groundOf(root.Position)
	local mine = sigil(g + Vector3.new(0, 0.12, 0), 8, col, 0.55)
	if mine then
		table.insert(parts, mine)
	end
	local pt: Vector3? = extra.Point and groundOf(extra.Point)
	local mark, ring
	if pt and extra.Radius then
		mark = sigil(pt + Vector3.new(0, 0.14, 0), extra.Radius * 2, DEEP, 0.5)
		ring = mesh("GrmPoolRim", col, 0.55, 1)
		if mark then
			table.insert(parts, mark)
		end
		if ring then
			table.insert(parts, ring)
		end
	end
	-- shadow wisps are drawn into the book while the bar fills
	local orbit = {}
	for i = 1, 5 do
		local s = mesh("GrmShard", col, 0.2, 0.9)
		if s then
			table.insert(parts, s)
			table.insert(orbit, { p = s, a = i / 5 * math.pi * 2 })
		end
	end
	local holder = hidden(root.Position)
	table.insert(parts, holder)
	local em = emitter(holder, DEEP, 1.1, 0.8, 1.5, true)
	local t0 = os.clock()
	local on = true
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local k = math.min(1, (os.clock() - t0) / dur)
		if not on or not root.Parent or os.clock() - t0 > dur + 1 then
			conn:Disconnect()
			return
		end
		local book = root.CFrame:PointToWorldSpace(Vector3.new(-0.2, 0.7, -2.1))
		holder.Position = book
		em.Rate = 6 + 20 * k
		if mine then
			spinSigil(mine, Vector3.new(root.Position.X, g.Y + 0.12, root.Position.Z), os.clock() * 0.5)
		end
		for _, o in ipairs(orbit) do
			local a = o.a + os.clock() * (2 + 3 * k)
			local r = 2.4 - 1.5 * k
			local p = book + Vector3.new(math.cos(a) * r, math.sin(a * 2) * 0.4, math.sin(a) * r)
			o.p.CFrame = CFrame.lookAt(p, book) * CFrame.Angles(math.rad(90), 0, 0)
		end
		if pt and mark then
			spinSigil(mark, pt + Vector3.new(0, 0.14, 0), -os.clock() * 0.3)
			mark.Transparency = 0.6 - 0.25 * k
			if ring then
				local s = extra.Radius * (0.4 + 0.6 * k)
				local b = KIT.GrmPoolRim.Size
				ring.Size = Vector3.new(b.X * s, b.Y, b.Z * s)
				ring.CFrame = CFrame.new(pt.X, pt.Y + 0.2, pt.Z) * CFrame.Angles(0, os.clock(), 0)
			end
		end
	end)
	casts[caster] = { stop = function()
		on = false
		for _, p in ipairs(parts) do
			p:Destroy()
		end
	end }
	if caster == player then
		own = { id = id, t0 = os.clock(), dur = dur }
		barBack.Visible = dur > 0.12
		barFill.BackgroundColor3 = col
		player:SetAttribute("CastLocked", true)
	end
end

-- ===== ATTACKS (rework 2026-12-09): the whole choreography lives in the child module Stage =================================
local V = Vector3.new
local Stage = require(script:WaitForChild("Stage"))({ folder = folder, shake = shake })
local SHOW = Stage.Show

-- ===== BUFFS + DEFENCE ===================================================================================================
local function buffEmblem(caster: Player, key: string, hold: number)
	local char = caster.Character
	local set = Assets:FindFirstChild("GrimoireBuffEmblems")
	local tp = set and set:FindFirstChild(key)
	if not (char and tp and rootOf(char)) then
		return
	end
	local main, light, deep = PURPLE, Color3.fromRGB(232, 205, 255), Color3.fromRGB(60, 20, 140)
	local function centre(): Vector3?
		local r = rootOf(char)
		return r and Vector3.new(r.Position.X, groundOf(r.Position).Y + 10.6, r.Position.Z) or nil
	end
	local specs = {
		{ "RingOuter", main, 0.25, 0.02, 1, 0.5, 0, true },
		{ "RingHalfWhite", light, 0.15, 0.03, 1, 2.6, 0, true },
		{ "RingHalfDeep", deep, 0.1, 0.04, 1, -3.4, math.pi / 2, true },
		{ "Core", VOID, 0, -0.12, 1.14, 0, 0, false },
		{ "Aura", main, 0.6, -0.06, 1, 0, 0, true },
		{ "Core", Color3.fromRGB(105, 40, 190), 0, 0, 1, 0, 0, false },
		{ "Detail", light, 0, 0.05, 1, 0, 0, true },
	}
	local pieces = {}
	for _, sp in ipairs(specs) do
		local t = tp:FindFirstChild(sp[1]) :: BasePart?
		if t then
			local p = t:Clone()
			raw(p)
			p.Material = sp[8] and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.Color = sp[2]
			p.Transparency = 1
			p.Parent = folder
			local off = t:GetAttribute("Off") or Vector3.zero
			table.insert(pieces, { p = p, size = t.Size * sp[5], tr = sp[3], z = sp[4], spin = sp[6], rot0 = sp[7], off = Vector2.new(off.X * sp[5], off.Y * sp[5]) })
		end
	end
	local c0 = centre() :: Vector3
	flash(c0, 2.4, 0.12)
	burst(c0, main, 8, 4, 0.9, 1.2)
	anim(hold + 0.3, function(t)
		local c = centre() or c0
		local fwd = -camera.CFrame.LookVector -- buff emblem lies parallel to the screen (user 2026-12-07)
		local cf = CFrame.lookAt(c, c + fwd)
		local sc = keys(t, { { 0, 0.5 }, { 0.07, 1.12 }, { 0.15, 1 }, { hold, 1 }, { hold + 0.3, 1.25 } })
		local fade = math.clamp((t - hold) / 0.3, 0, 1)
		for _, pc in ipairs(pieces) do
			pc.p.Size = Vector3.new(pc.size.X * sc, pc.size.Y * sc, pc.size.Z)
			pc.p.CFrame = cf * CFrame.Angles(0, 0, pc.rot0 + pc.spin * t) * CFrame.new(pc.off.X * sc, pc.off.Y * sc, -pc.z)
			pc.p.Transparency = pc.tr + (1 - pc.tr) * math.max(fade, 1 - math.min(1, t / 0.08))
		end
	end, function()
		for _, pc in ipairs(pieces) do
			pc.p:Destroy()
		end
	end)
end
local EV = {}
for id, fn in pairs(Stage.EV) do
	local emblem = ({ DarkPact = "Pact", TwinShade = "Twin", SoulHarvest = "Harvest" })[id]
	EV[id] = function(caster, root, extra)
		if emblem then
			buffEmblem(caster, emblem, 0.9)
		end
		fn(caster, root, extra)
	end
end

-- ===== body auras (persistent) ===========================================================================================
local auras: { [string]: { [Player]: Instance } } = {}
local function auraFor(attr: string, caster: Player, color: Color3, rising: boolean)
	auras[attr] = auras[attr] or {}
	local root = rootOf(caster.Character)
	local active = root and (caster:GetAttribute(attr) or 0) > workspace:GetServerTimeNow() and caster:GetAttribute("Weapon") == "Grimoire"
	local have = auras[attr][caster]
	if active and not have then
		local e = emitter(root :: BasePart, color, 0.35, 1.2, rising and 3 or 1)
		e.EmissionDirection = Enum.NormalId.Top
		e.SpreadAngle = Vector2.new(35, 35)
		e.Rate = 6
		auras[attr][caster] = e
	elseif have and not active then
		have:Destroy()
		auras[attr][caster] = nil
	end
end
task.spawn(function()
	while true do
		for _, p in ipairs(Players:GetPlayers()) do
			auraFor("GrmPactUntil", p, PURPLE, true)
			auraFor("GrmHarvestUntil", p, PALE, true)
		end
		task.wait(0.4)
	end
end)
Players.PlayerRemoving:Connect(function(p)
	stopCast(p)
	for _, t in pairs(auras) do
		t[p] = nil
	end
end)

-- ===== dispatcher ========================================================================================================
local function mineSkill(id: string?)
	local s = id and Config.Skills[id]
	return s and s.Weapon == "Grimoire" and s or nil
end
local function onFx(caster: Player, skillId: string, origin: Vector3?, dir: Vector3?, extra: any)
	extra = extra or {}
	if skillId == "GrmShow" then
		local s = mineSkill(extra.id)
		if s and SHOW[extra.id] then
			SHOW[extra.id](caster, origin or Vector3.zero, dir or Vector3.zAxis, extra, s)
		end
		return
	end
	if skillId == "GrmEcho" then
		if origin then
			Stage.Echo(origin + V(0, 0.2, 0))
		end
		return
	end
	local base = string.match(skillId, "^(.-)CastStart$")
	if base then
		if mineSkill(base) then
			castStart(caster, base, extra)
		end
		return
	end
	base = string.match(skillId, "^(.-)CastCancel$")
	if base then
		if mineSkill(base) then
			stopCast(caster)
			if caster.Character then
				WeaponMoves.Stop(caster.Character)
			end
			if books[caster] then
				books[caster].untilT = 0
			end
			if caster == player then
				own = nil
				barBack.Visible = false
				player:SetAttribute("CastLocked", nil)
				if shared.SkillReadyAt then
					shared.SkillReadyAt[base] = 0 -- a cancelled cast starts no cooldown
				end
				local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
				if hum then
					hum.WalkSpeed = Config.Player.WalkSpeed
				end
			end
		end
		return
	end
	base = string.match(skillId, "^(.-)Cast$")
	if base and mineSkill(base) then
		stopCast(caster)
		local sk = Config.Skills[base]
		local mv = WeaponMoves.Moves[sk.Move]
		if caster.Character and mv then
			WeaponMoves.Play(caster.Character, sk.Move, extra.Speed or 1)
			followBook(caster, mv.Keys[#mv.Keys].t)
			if books[caster] then
				books[caster].untilT = os.clock() + mv.Keys[#mv.Keys].t
			end
		end
		if caster == player then
			own = nil
			barBack.Visible = false
			local cdr = math.min(0.4, (player:GetAttribute("Gear_CDR") or 0) + (player:GetAttribute("Psv_CDR") or 0)
				+ (workspace:GetServerTimeNow() < (player:GetAttribute("Buff_CDRUntil") or 0) and (player:GetAttribute("Buff_CDR") or 0) or 0))
			if shared.SkillReadyAt then
				shared.SkillReadyAt[base] = os.clock() + sk.Cooldown * (1 - cdr)
			end
			after(0.5, function()
				player:SetAttribute("CastLocked", nil)
			end)
		end
		return
	end
	local s = mineSkill(skillId)
	local fn = s and EV[skillId]
	if fn then
		local root = rootOf(caster.Character)
		if root then
			fn(caster, root, extra)
		end
	end
end
Remotes.SkillFX.OnClientEvent:Connect(onFx)
shared.GrimFX = onFx -- DEV: fire any effect by hand

-- ===== BASIC CASTS (rework 2026-12-09: blades of shadow only, no shadow creature) ========================================
;(function()
Remotes.AttackFX.OnClientEvent:Connect(function(attacker: Player, weaponName: string, target: Model?, step: number?, speedMult: number?)
	local char = attacker.Character
	if weaponName ~= "Grimoire" or not char then
		return
	end
	local key = Config.Weapons.Grimoire.Combo[step or 1]
	local a = key and Config.Animations[key]
	local mv = a and WeaponMoves.Moves[a.Move]
	if not mv then
		return
	end
	local spd = a.Speed * (speedMult or 1)
	followBook(attacker, mv.Keys[#mv.Keys].t / spd)
	local hand = char:FindFirstChild("RightHand") :: BasePart?
	if hand then -- a small curl of shadow in the casting hand while it winds up
		local n = step == 3 and 2 or 1
		burst(hand.Position, DEEP, 4 * n, 1.5, a.StrikeAt / spd + 0.1, 0.6 * n, true)
		burst(hand.Position, PURPLE, 4 * n, 3, 0.25, 0.35)
	end
end)

Remotes.ArrowFX.OnClientEvent:Connect(function(shooter: Player, from: Vector3, to: Vector3, travel: number, target: Model?, kind: string?, step: number?)
	local char = shooter.Character
	local root = rootOf(char)
	if kind ~= "Grimoire" or not (char and root) then
		return
	end
	local last = to
	local function dest(): Vector3
		if target and target.Parent and target.PrimaryPart then
			last = target.PrimaryPart.Position
		end
		return last
	end
	local hand = char:FindFirstChild("RightHand") :: BasePart?
	local start = (hand and hand.Position or from) + root.CFrame.LookVector * 1.2
	Stage.Basic(start, dest, travel, step or 1, shooter == player, target ~= nil)
end)
end)()
