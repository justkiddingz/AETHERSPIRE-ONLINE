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

-- ===== ATTACKS ===========================================================================================================
local SHOW = {}
local function targetAt(extra: any): () -> Vector3
	local last: Vector3 = extra.at or Vector3.zero
	local m = extra.target
	return function()
		if m and m.Parent and m.PrimaryPart then
			last = m.PrimaryPart.Position
		end
		return last
	end
end
local H_SCALE, G_SCALE = 2.6, 3.5
local V = Vector3.new

-- 1 SHADOW SWAP: smoke where you were and where you land; the hunter forms behind the target: claw, claw, leap, cross cut, bursts away
SHOW.ShadowSwap = function(caster, origin, dir, extra, s)
	if extra.from and extra.to then
		puff(extra.from, 3)
		puff(extra.to, 3)
		local ghost = shadow("H", H_SCALE * 0.85)
		local gcf = facing(groundOf(extra.from), extra.to)
		anim(0.5, function(t, k)
			ghost.set(gcf, { armL = V(-30, 0, 30), armR = V(-30, 0, -30) }, 0.8 * (1 - k))
		end, ghost.destroy)
	end
	local at = targetAt(extra)
	local from = extra.to or origin
	local away = unitOr(flat(at() - from), flat(dir))
	local h = shadow("H", H_SCALE)
	local t1, t2, t3 = s.HitTimes[1], s.HitTimes[2], s.HitTimes[3]
	puff(at() + away * 4.5, 3)
	pool(at() + away * 3, 4.5, 0.15, t3, 0.4)
	anim(t3 + 0.55, function(t)
		local c = at()
		local g = groundOf(c)
		local dist = keys(t, { { 0, 5.5 }, { t1 - 0.12, 4.6 }, { t1, 3.2 }, { t2, 3.0 }, { t3 - 0.2, 4.6 }, { t3, 2.6 } })
		local lift = keys(t, { { 0, 2.5 }, { t1 - 0.1, 0.2 }, { t2, 0.2 }, { t3 - 0.15, 4.2 }, { t3, 0 } })
		local pos = Vector3.new(c.X, g.Y + lift, c.Z) + away * dist
		local pose = {
			armR = keys(t, { { 0, V(0, 0, 0) }, { t1 - 0.12, V(150, 0, -50) }, { t1, V(40, 0, 45) }, { t2, V(35, 0, 40) }, { t3 - 0.18, V(150, 0, -80) }, { t3, V(35, 0, 55) } }),
			armL = keys(t, { { 0, V(0, 0, 0) }, { t1, V(0, 0, 30) }, { t2 - 0.12, V(150, 0, 50) }, { t2, V(40, 0, -45) }, { t3 - 0.18, V(150, 0, 80) }, { t3, V(35, 0, -55) } }),
			body = keys(t, { { 0, V(0, 0, 0) }, { t1 - 0.12, V(8, 15, 0) }, { t1, V(-22, -20, 0) }, { t2, V(-18, 20, 0) }, { t3 - 0.18, V(18, 0, 0) }, { t3, V(-35, 0, 0) } }),
		}
		h.set(facing(pos, Vector3.new(c.X, pos.Y, c.Z)), pose, keys(t, { { 0, 0 }, { 0.18, 1 }, { t3 + 0.2, 1 }, { t3 + 0.55, 0 } }))
	end, h.destroy)
	after(t1, function()
		slash(at() + V(0, 0.8, 0), -50, 100, 1.4, true)
		shake(0.3, 0.1)
	end)
	after(t2, function()
		slash(at() + V(0, 0.8, 0), 50, -100, 1.4, true)
		shake(0.3, 0.1)
	end)
	after(t3, function()
		local c = at() + V(0, 0.8, 0)
		slash(c, -45, 50, 2.1, false, 0.4)
		slash(c, 45, -50, 2.1, false, 0.4)
		flash(c, 4, 0.12)
		shock(at(), 1, 8, 0.45)
		burst(c, PALE, 18, 26, 0.5, 1.1)
		shake(0.9, 0.16)
	end)
	after(t3 + 0.25, function()
		puff(at() + away * 2.6 + V(0, 1, 0), 3.5)
	end)
end

-- 2 GNAWING SHADE: the hunter leaps from your side onto the target's back, cuts three times, rips away; the wounds keep bleeding shadow
SHOW.GnawingShade = function(caster, origin, dir, extra, s)
	local at = targetAt(extra)
	local from = origin + unitOr(flat(dir), Vector3.zAxis):Cross(Vector3.yAxis) * 3
	local h = shadow("H", H_SCALE * 0.85)
	local t1, t2, t3 = s.HitTimes[1], s.HitTimes[2], s.HitTimes[3]
	puff(from, 2.5)
	anim(t3 + 0.5, function(t)
		local c = at()
		local g = groundOf(c)
		local away = unitOr(flat(c - from), Vector3.zAxis)
		local back = Vector3.new(c.X, g.Y + 1.4, c.Z) + away * 2.4
		local leap = smooth(t / math.max(0.05, t1 - 0.03))
		local pos = groundOf(from):Lerp(back, leap) + V(0, math.sin(leap * math.pi) * 4, 0)
		if t > t3 then
			pos = back + away * (t - t3) * 10 + V(0, (t - t3) * 4, 0)
		end
		local pose = {
			armR = keys(t, { { 0, V(60, 0, -40) }, { t1 - 0.04, V(150, 0, -30) }, { t1 + 0.03, V(45, 0, 40) }, { t2 - 0.05, V(40, 0, 30) }, { t2 + 0.03, V(40, 0, 30) }, { t3 - 0.1, V(150, 0, -40) }, { t3, V(30, 0, 40) } }),
			armL = keys(t, { { 0, V(60, 0, 40) }, { t1 + 0.03, V(130, 0, 30) }, { t2 - 0.04, V(150, 0, 30) }, { t2 + 0.03, V(45, 0, -40) }, { t3 - 0.1, V(150, 0, 40) }, { t3, V(30, 0, -40) } }),
			body = keys(t, { { 0, V(-30, 0, 0) }, { t1, V(-28, -18, 0) }, { t2, V(-28, 18, 0) }, { t3 - 0.1, V(10, 0, 0) }, { t3, V(-30, 0, 0) } }),
		}
		h.set(facing(pos, Vector3.new(c.X, pos.Y, c.Z)), pose, keys(t, { { 0, 0 }, { 0.1, 1 }, { t3 + 0.2, 1 }, { t3 + 0.5, 0 } }))
	end, h.destroy)
	for i, ti in ipairs({ t1, t2, t3 }) do
		after(ti, function()
			slash(at() + V(0, 1.0, 0), ({ -55, 55, 0 })[i], ({ 90, -90, 120 })[i], i == 3 and 1.5 or 1.1, true)
			shake(i == 3 and 0.6 or 0.25, 0.1)
			if i == 3 then
				flash(at() + V(0, 1, 0), 3, 0.1)
				burst(at(), DEEP, 14, 10, 0.8, 2, true)
			end
		end)
	end
	after(t3, function()
		local holder = hidden(at())
		local em = emitter(holder, PURPLE, 0.55, 0.9, 2)
		em.Rate = 12
		em.Acceleration = V(0, -8, 0)
		anim(s.DotTime - t3, function()
			holder.Position = at() + V(0, 0.8, 0)
		end, function()
			em.Rate = 0
			after(1, function()
				holder:Destroy()
			end)
		end)
	end)
end

-- 3 SHADOW BIND: a pool opens under the target, two hands and tendrils seize it, the hunter rises behind and embraces; holds as long as the stun
SHOW.ShadowBind = function(caster, origin, dir, extra, s)
	local at = targetAt(extra)
	local t1, t2 = s.HitTimes[1], s.HitTimes[2]
	local hold = s.StunDuration
	local total = t1 + hold
	pool(at(), 5.5, 0.18, total - 0.4, 0.4)
	local side = unitOr(flat(at() - origin), Vector3.zAxis):Cross(Vector3.yAxis)
	local hands = {}
	for i = -1, 1, 2 do
		local a = mesh("GrmHand", VOID, 0.08, 1, Enum.Material.SmoothPlastic)
		local b = mesh("GrmHandClaws", PURPLE, 0.1, 1)
		if a and b then
			table.insert(hands, { a = a, b = b, i = i, ra = a:GetAttribute("Off"), rb = b:GetAttribute("Off") })
		end
	end
	local vines = {}
	for i = 1, 3 do
		local a = mesh("GrmTendril", VOID, 0.05, 1, Enum.Material.SmoothPlastic)
		local b = mesh("GrmTendrilGlow", PURPLE, 0.1, 1)
		if a and b then
			table.insert(vines, { a = a, b = b, a0 = i / 3 * math.pi * 2, sa = a.Size, sb = b.Size, oa = a:GetAttribute("Off"), ob = b:GetAttribute("Off") })
		end
	end
	anim(total + 0.4, function(t)
		local c = at()
		local g = groundOf(c)
		local rise = keys(t, { { 0.05, 0 }, { t1, 1 }, { total, 1 }, { total + 0.35, 0 } })
		local grab = keys(t, { { t1 - 0.1, 18 }, { t1 + 0.05, -26 }, { t2, -32 } })
		for _, h in ipairs(hands) do
			local pos = Vector3.new(c.X, g.Y - 5 * (1 - rise), c.Z) + side * h.i * 2.8
			local cf = facing(pos, Vector3.new(c.X, pos.Y, c.Z)) * CFrame.Angles(math.rad(grab), 0, 0)
			h.a.CFrame = cf * CFrame.new(h.ra)
			h.b.CFrame = cf * CFrame.new(h.rb)
			h.a.Transparency = 1 - 0.92 * math.min(1, rise * 3)
			h.b.Transparency = 1 - 0.9 * math.min(1, rise * 3)
		end
		for _, v in ipairs(vines) do
			local squeeze = keys(t, { { 0, 1.4 }, { t1 + 0.1, 0.95 }, { t2, 0.8 }, { t2 + 0.3, 0.9 } })
			local cf = CFrame.new(g.X, g.Y, g.Z) * CFrame.Angles(0, v.a0 + math.sin(t * 1.5) * 0.12, 0)
			local h = math.max(0.05, rise)
			v.a.Size = Vector3.new(v.sa.X * squeeze, v.sa.Y * h, v.sa.Z * squeeze)
			v.b.Size = Vector3.new(v.sb.X * squeeze, v.sb.Y * h, v.sb.Z * squeeze)
			v.a.CFrame = cf * CFrame.new(v.oa * Vector3.new(squeeze, h, squeeze))
			v.b.CFrame = cf * CFrame.new(v.ob * Vector3.new(squeeze, h, squeeze))
			local gone = t > total and 1 or 0
			v.a.Transparency = gone
			v.b.Transparency = gone
		end
	end, function()
		for _, h in ipairs(hands) do
			h.a:Destroy()
			h.b:Destroy()
		end
		for _, v in ipairs(vines) do
			v.a:Destroy()
			v.b:Destroy()
		end
	end)
	local h = shadow("H", H_SCALE)
	anim(total, function(t)
		local c = at()
		local g = groundOf(c)
		local away = unitOr(flat(c - origin), Vector3.zAxis)
		local up = keys(t, { { t1, -7 }, { t2, -0.4 }, { total - 0.4, -0.4 }, { total, -6 } })
		local pos = Vector3.new(c.X, g.Y + up, c.Z) + away * 2.6
		local close = keys(t, { { t1, 0 }, { t2 - 0.15, -0.4 }, { t2 + 0.05, 1 } })
		local pose = { armR = V(70 + 20 * close, 0, -55 + 95 * close), armL = V(70 + 20 * close, 0, 55 - 95 * close), head = V(-14, 0, 12), body = V(-12, 0, 0) }
		h.set(facing(pos, Vector3.new(c.X, pos.Y, c.Z)), pose, keys(t, { { t1, 0 }, { t2, 1 }, { total - 0.4, 0.8 }, { total, 0 } }))
	end, h.destroy)
	after(t1, function()
		shock(at(), 1, 7, 0.4)
		shake(0.4, 0.1)
	end)
	after(t2, function()
		slash(at() + V(0, 1, 0), -70, 40, 1.3)
		slash(at() + V(0, 1, 0), 70, -40, 1.3)
		flash(at() + V(0, 1, 0), 3.5, 0.12)
		burst(at(), PURPLE, 16, 14, 0.6, 1)
		shake(0.6, 0.12)
	end)
	after(total, function()
		puff(at(), 3)
	end)
end

-- the giant stands just beyond the spot, facing the caster, rising out of its pool
local function giantStage(origin: Vector3, centre: Vector3, back: number)
	local g = groundOf(centre)
	local away = unitOr(flat(centre - origin), Vector3.zAxis)
	local foot = g + away * back
	return g, away, foot, facing(foot, foot - away * 10)
end
local function smashFX(pos: Vector3, big: boolean)
	local g = groundOf(pos)
	shock(g, 1.5, big and 16 or 9, big and 0.6 or 0.4)
	flash(g + V(0, 1.5, 0), big and 7 or 4, 0.12)
	burst(g + V(0, 1, 0), DEEP, big and 26 or 14, big and 22 or 14, 0.9, big and 4 or 2.6, true)
	burst(g + V(0, 1, 0), PURPLE, big and 30 or 16, big and 40 or 26, 0.6, 1.2)
	local n = big and 11 or 6
	local r = big and 7 or 3.8
	for i = 1, n do
		local a = i / n * math.pi * 2 + math.random()
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		spike(g + out * r * (0.7 + math.random() * 0.6), (big and 6 or 3.6) * (0.7 + math.random() * 0.6), out, big and 1.1 or 0.8)
	end
	shake(big and 1.3 or 0.7, big and 0.24 or 0.14)
end

-- 4 GIANT'S FIST: the horned giant rises; left smash, right smash, then both fists
SHOW.GiantsFist = function(caster, origin, dir, extra, s)
	local r = extra.radius or 15
	local t1, t2, t3 = s.HitTimes[1], s.HitTimes[2], s.HitTimes[3]
	local g, away, foot, cf0 = giantStage(origin, extra.at, 6.5)
	local side = away:Cross(Vector3.yAxis)
	pool(extra.at, r, 0.2, t3 + 0.6, 0.5)
	local giant = shadow("G", G_SCALE)
	anim(t3 + 1.0, function(t)
		local y = keys(t, { { 0, -13 }, { math.max(0.12, t1 - 0.16), 0 }, { t3 + 0.45, 0 }, { t3 + 1.0, -13 } })
		local pose = {
			-- armR is on the caster's left of the screen: first smash, then armL, then both together
			armR = keys(t, { { 0, V(20, 0, -20) }, { t1 - 0.14, V(170, 0, -25) }, { t1, V(25, 0, 5) }, { t2, V(20, 0, 0) }, { t3 - 0.18, V(185, 0, -30) }, { t3, V(22, 0, 8) } }),
			armL = keys(t, { { 0, V(20, 0, 20) }, { t1, V(90, 0, 40) }, { t2 - 0.14, V(170, 0, 25) }, { t2, V(25, 0, -5) }, { t3 - 0.18, V(185, 0, 30) }, { t3, V(22, 0, -8) } }),
			body = keys(t, { { 0, V(0, 0, 0) }, { t1 - 0.14, V(10, -14, 0) }, { t1, V(-30, 12, 0) }, { t2 - 0.14, V(8, 16, 0) }, { t2, V(-30, -12, 0) }, { t3 - 0.18, V(20, 0, 0) }, { t3, V(-42, 0, 0) } }),
			head = V(-8, 0, 0),
		}
		giant.set(cf0 + V(0, y, 0), pose, keys(t, { { 0, 0.2 }, { 0.2, 1 }, { t3 + 0.45, 1 }, { t3 + 1.0, 0 } }))
	end, giant.destroy)
	after(t1, function()
		smashFX(extra.at + side * 4, false)
	end)
	after(t2, function()
		smashFX(extra.at - side * 4, false)
	end)
	after(t3, function()
		smashFX(extra.at, true)
	end)
end

-- 5 DEVOURING MIRE: a black marsh; three waves of claws climb out, then a giant maw snaps shut over it
SHOW.DevouringMire = function(caster, origin, dir, extra, s)
	local r = extra.radius or 15
	local c = groundOf(extra.at)
	local last = s.HitTimes[#s.HitTimes]
	pool(c, r * 1.05, 0.25, s.DotTime - 0.8, 0.8)
	for wave = 1, 3 do
		after(s.HitTimes[wave] - 0.08, function()
			local n = 3 + wave * 3
			for i = 1, n do
				local a = i / n * math.pi * 2 + wave * 0.7
				local rr = r * (wave - 0.35) / 3.1
				local pos = c + V(math.cos(a) * rr, 0, math.sin(a) * rr)
				local hand = mesh("GrmHand", VOID, 0.08, 0.8, Enum.Material.SmoothPlastic)
				local claws = mesh("GrmHandClaws", PURPLE, 0.1, 0.8)
				if hand and claws then
					local ha, hc = hand:GetAttribute("Off") * 0.8, claws:GetAttribute("Off") * 0.8
					local face = facing(pos, c)
					anim(0.6, function(t)
						local up = keys(t, { { 0, -4.5 }, { 0.12, 0.2 }, { 0.35, 0 }, { 0.6, -4.5 } })
						local rake = keys(t, { { 0, 30 }, { 0.12, 12 }, { 0.3, -45 } })
						local cf = (face + V(0, up, 0)) * CFrame.Angles(math.rad(rake), 0, 0)
						hand.CFrame = cf * CFrame.new(ha)
						claws.CFrame = cf * CFrame.new(hc)
					end, function()
						hand:Destroy()
						claws:Destroy()
					end)
				end
			end
			shock(c, 2, r * wave / 3, 0.35, PURPLE)
			shake(0.35, 0.1)
		end)
	end
	local side = unitOr(flat(c - origin), Vector3.zAxis):Cross(Vector3.yAxis)
	local JS = r / 11
	for i = -1, 1, 2 do
		after(last - 0.42, function()
			local jaw = mesh("GrmJaw", Color3.fromRGB(62, 28, 112), 0.05, JS, Enum.Material.SmoothPlastic)
			local teeth = mesh("GrmJawTeeth", Color3.fromRGB(222, 200, 250), 0.05, JS)
			if not (jaw and teeth) then
				return
			end
			local oj, ot = jaw:GetAttribute("Off") * JS, teeth:GetAttribute("Off") * JS
			anim(1.05, function(t)
				local dist = keys(t, { { 0, r * 0.85 }, { 0.26, r * 0.9 }, { 0.42, 2.2 }, { 1.05, 2.2 } })
				local up = keys(t, { { 0, -9 }, { 0.26, 0.4 }, { 0.7, 0.4 }, { 1.05, -10 } })
				local tip = keys(t, { { 0.26, -20 }, { 0.42, 18 } })
				local pos = c + side * i * dist + V(0, up, 0)
				-- mesh +X is the closing side
				local right = -side * i
				local cf = CFrame.fromMatrix(pos, right, Vector3.yAxis) * CFrame.Angles(0, 0, math.rad(-tip))
				jaw.CFrame = cf * CFrame.new(oj)
				teeth.CFrame = cf * CFrame.new(ot)
			end, function()
				jaw:Destroy()
				teeth:Destroy()
			end)
		end)
	end
	after(last, function()
		smashFX(c, true)
	end)
end

-- 6 NIGHT CLAP: the giant opens its arms across the whole circle, sweeps them to the centre and claps
SHOW.NightClap = function(caster, origin, dir, extra, s)
	local r = extra.radius or 15
	local t1, t2 = s.HitTimes[1], s.HitTimes[2]
	local g, away, foot, cf0 = giantStage(origin, extra.at, 7.5)
	local side = away:Cross(Vector3.yAxis)
	pool(extra.at, r, 0.2, t2 + 0.6, 0.5)
	local giant = shadow("G", G_SCALE * 1.1)
	anim(t2 + 1.0, function(t)
		local y = keys(t, { { 0, -14 }, { math.max(0.12, t1 - 0.2), 0 }, { t2 + 0.45, 0 }, { t2 + 1.0, -14 } })
		local pose = {
			armR = keys(t, { { 0, V(30, 0, -20) }, { t1 - 0.05, V(75, 0, -105) }, { t2 - 0.16, V(75, 0, -115) }, { t2, V(95, 0, 32) } }),
			armL = keys(t, { { 0, V(30, 0, 20) }, { t1 - 0.05, V(75, 0, 105) }, { t2 - 0.16, V(75, 0, 115) }, { t2, V(95, 0, -32) } }),
			body = keys(t, { { 0, V(0, 0, 0) }, { t2 - 0.16, V(18, 0, 0) }, { t2, V(-28, 0, 0) } }),
			head = keys(t, { { 0, V(0, 0, 0) }, { t2 - 0.16, V(14, 0, 0) }, { t2, V(-10, 0, 0) } }),
		}
		giant.set(cf0 + V(0, y, 0), pose, keys(t, { { 0, 0.2 }, { 0.2, 1 }, { t2 + 0.45, 1 }, { t2 + 1.0, 0 } }))
	end, giant.destroy)
	after(t1, function()
		shock(extra.at, r * 0.9, r * 0.35, t2 - t1, PURPLE)
		for i = -1, 1, 2 do
			local blade = mesh("GrmCrescent", PURPLE, 0.25, r / 5)
			if blade then
				anim(t2 - t1, function(_, k)
					local pos = groundOf(extra.at) + side * i * r * (1 - k * k) + V(0, 3, 0)
					blade.CFrame = CFrame.fromMatrix(pos, away, -side * i) -- the arc bulges toward the centre
					blade.Transparency = 0.25
				end, function()
					blade:Destroy()
				end)
			end
		end
	end)
	after(t2, function()
		local c = groundOf(extra.at) + V(0, 4, 0)
		flash(c, 10, 0.16, WHITE)
		for _, roll in ipairs({ 0, 180 }) do
			slash(c, roll, 20, 3.2, false, 0.45)
		end
		smashFX(extra.at, true)
		shock(extra.at, 2, r * 1.1, 0.7, WHITE)
	end)
end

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
local function feetSigil(root: BasePart, dia: number, dur: number)
	local g = groundOf(root.Position)
	local p = sigil(g + Vector3.new(0, 0.12, 0), dia, PURPLE, 0.35)
	if p then
		local size = p.Size
		anim(dur, function(t, k)
			p.Size = size * (0.3 + 0.7 * smooth(k * 3))
			spinSigil(p, Vector3.new(root.Position.X, g.Y + 0.12, root.Position.Z), t * 2)
			p.Transparency = 0.35 + 0.65 * k ^ 2
		end, function()
			p:Destroy()
		end)
	end
end
-- motes of shadow flying into a moving point
local function gather(target: () -> Vector3, radius: number, count: number, dur: number)
	for i = 1, count do
		local m = mesh("GrmShard", i % 3 == 0 and WHITE or PURPLE, 0.1, 1.1)
		if m then
			local a = i / count * math.pi * 2
			local from = target() + Vector3.new(math.cos(a) * radius, math.random() * 4 - 1, math.sin(a) * radius)
			anim(dur + math.random() * 0.2, function(_, k)
				local to = target()
				local p = from:Lerp(to, k * k) + Vector3.new(0, math.sin(k * math.pi) * 1.6, 0)
				m.CFrame = CFrame.lookAt(p, to) * CFrame.Angles(math.rad(-90), 0, 0)
			end, function()
				m:Destroy()
			end)
		end
	end
end

local EV = {}
EV.DarkPact = function(caster, root)
	buffEmblem(caster, "Pact", 0.9)
	feetSigil(root, 11, 0.8)
	gather(function()
		return root.Position + V(0, 0.8, 0)
	end, 7, 16, 0.35)
	after(0.38, function()
		flash(root.Position + V(0, 0.8, 0), 4, 0.14)
		shock(root.Position, 1, 6, 0.45, PURPLE)
	end)
end
EV.SoulHarvest = function(caster, root)
	buffEmblem(caster, "Harvest", 0.9)
	feetSigil(root, 14, 1.0)
	gather(function()
		return root.CFrame:PointToWorldSpace(V(-0.2, 0.7, -2.1))
	end, 16, 24, 0.6)
	shock(root.Position, 2, 15, 0.8, PURPLE)
end
-- Twin Shade: a small hunter floats at your shoulder while the buff lasts and slashes with every echo
local twins: { [Player]: { strike: (Vector3) -> () } } = {}
EV.TwinShade = function(caster, root)
	buffEmblem(caster, "Twin", 0.9)
	feetSigil(root, 11, 0.8)
	if twins[caster] then
		return
	end
	local h = shadow("H", 1.15)
	local strikeAt, strikePos = -9, Vector3.zero
	twins[caster] = { strike = function(pos: Vector3)
		strikeAt, strikePos = os.clock(), pos
	end }
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local r = rootOf(caster.Character)
		local left = (caster:GetAttribute("GrmTwinUntil") or 0) - workspace:GetServerTimeNow()
		local t = os.clock() - t0
		if not r or (left <= 0 and t > 1) or caster:GetAttribute("Weapon") ~= "Grimoire" then
			conn:Disconnect()
			twins[caster] = nil
			puff(h.cf.Position + V(0, 1.5, 0), 1.8)
			h.destroy()
			return
		end
		local pos = r.CFrame:PointToWorldSpace(V(2.8, -1.4 + math.sin(t * 2.4) * 0.25, 1.6))
		local since = os.clock() - strikeAt
		local cf = r.CFrame.Rotation + pos
		local arm = keys(since, { { 0, V(150, 0, -40) }, { 0.1, V(35, 0, 40) }, { 0.35, V(0, 0, 0) } })
		if since < 0.35 then
			cf = facing(pos, Vector3.new(strikePos.X, pos.Y, strikePos.Z))
		end
		h.set(cf, { armR = arm, armL = V(arm.X * 0.5, 0, -arm.Z), body = V(since < 0.35 and -18 or 0, 0, 0) }, math.min(0.85, t * 2))
	end)
end

-- Giant's Embrace: two giant arms rise behind you and close round; they stay faint while the shield holds
EV.GiantsEmbrace = function(caster, root, extra)
	local arms = shadow("G", 2.5, { armL = true, armR = true })
	local dur = extra.duration or 8
	pool(root.Position, 5.5, 0.2, 0.8, 0.5)
	flash(root.Position, 5, 0.12)
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		local r = rootOf(caster.Character)
		local broken = t > 0.6 and not caster:GetAttribute("Shield")
		if not r or t >= dur or broken then
			conn:Disconnect()
			if r then
				burst(r.Position, PURPLE, 20, 16, 0.6, 1)
				puff(r.Position, 2.5)
			end
			arms.destroy()
			return
		end
		local g = groundOf(r.Position)
		local back = r.CFrame:PointToWorldSpace(V(0, 0, 2.0))
		local up = keys(t, { { 0, -6 }, { 0.3, -2.0 } })
		local close = keys(t, { { 0, -1 }, { 0.15, -0.8 }, { 0.36, 1 } })
		local breathe = math.sin(t * 2) * 3
		arms.set((r.CFrame.Rotation + Vector3.new(back.X, g.Y + up, back.Z)),
			{ armR = V(55 + 10 * close + breathe, 0, -35 + 78 * close), armL = V(55 + 10 * close + breathe, 0, 35 - 78 * close) },
			keys(t, { { 0, 0.3 }, { 0.15, 1 }, { 1.0, 1 }, { 1.4, 0.65 } }))
	end)
end
-- Umbral Veil: you melt into smoke; it clings to you while the dodge lasts
EV.UmbralVeil = function(caster, root, extra)
	local dur = extra.duration or 3
	puff(root.Position, 4)
	pool(root.Position, 4.5, 0.15, 0.5, 0.4)
	local after1 = shadow("H", 1.9)
	local cf = CFrame.lookAt(groundOf(root.Position), groundOf(root.Position) + flat(root.CFrame.LookVector))
	anim(0.7, function(_, k)
		after1.set(cf, { armR = V(60, 0, 40), armL = V(60, 0, -40) }, 0.8 * (1 - k))
	end, after1.destroy)
	local holder = hidden(root.Position)
	holder.Size = V(2.5, 4, 2.5)
	local em = emitter(holder, DEEP, 1.8, 0.7, 1.5, true)
	em.Rate = 26
	local em2 = emitter(holder, PURPLE, 0.4, 0.6, 3)
	em2.Rate = 14
	anim(dur, function()
		if root.Parent then
			holder.Position = root.Position
		end
	end, function()
		em.Rate, em2.Rate = 0, 0
		after(1, function()
			holder:Destroy()
		end)
	end)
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
		local tw = twins[caster]
		if tw and origin then
			tw.strike(origin)
			slash(origin + V(0, 0.8, 0), math.random(-70, 70), 90, 0.9, true, 0.22)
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

-- ===== BASIC CASTS (user 2026-12-08: match the reworked skills) ==========================================================
-- cast 1 / 2 = a shadow's MASK flies at the target and a claw cuts where it lands | cast 3 = the hunter leaps from your side and
-- cuts a cross. The book floats over the left hand like in the skills. Restrained: these play every 0.9 s.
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
	local mine = shooter == player
	local T = math.max(travel, 0.08)
	local last = to
	local function dest(): Vector3
		if target and target.Parent and target.PrimaryPart then
			last = target.PrimaryPart.Position
		end
		return last
	end
	local hand = char:FindFirstChild("RightHand") :: BasePart?
	local start = (hand and hand.Position or from) + root.CFrame.LookVector * 1.2
	local side = unitOr(flat(to - from), root.CFrame.LookVector):Cross(Vector3.yAxis)

	if step ~= 3 then
		local s = 1.8
		local head = shadow("H", s, { head = true })
		local holder = hidden(start)
		local smoke = emitter(holder, DEEP, 1.1, 0.35, 1.2, true)
		local spark = emitter(holder, PURPLE, 0.5, 0.25, 2)
		smoke.Rate, spark.Rate = 60, 45
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position, a1.Position = Vector3.new(0, 0.55, 0), Vector3.new(0, -0.55, 0)
		a0.Parent, a1.Parent = holder, holder
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = a0, a1
		trail.Lifetime, trail.FaceCamera, trail.LightEmission, trail.LightInfluence = 0.22, true, 0.8, 0
		trail.Color = ColorSequence.new(PURPLE, DEEP)
		trail.Transparency = NumberSequence.new(0.25, 1)
		trail.WidthScale = NumberSequence.new(1, 0)
		trail.Parent = holder
		local curve = step == 2 and 3.2 or 0
		local prev = start
		anim(T, function(_, k)
			local d = dest()
			local p = start:Lerp(d, k) + side * (curve * math.sin(math.pi * k))
			local dir = unitOr(p - prev, unitOr(d - start, Vector3.zAxis))
			prev = p
			holder.CFrame = CFrame.new(p)
			head.set(CFrame.lookAt(p, p + dir) * CFrame.new(0, -2.6 * s, 0), {}, math.min(1, k * 8))
		end, function()
			head.destroy()
			smoke.Rate, spark.Rate = 0, 0
			trail.Enabled = false
			after(0.5, function()
				holder:Destroy()
			end)
			if target then
				local c = dest() + Vector3.new(0, 0.6, 0)
				slash(c, step == 2 and 55 or -45, step == 2 and -100 or 90, 0.8, true, 0.24)
				burst(c, DEEP, 7, 6, 0.4, 1.4, true)
				if mine then
					shake(0.18, 0.1)
				end
			end
		end)
		return
	end

	-- cast 3: the hunter
	local s = 1.9
	local h = shadow("H", s)
	local from3 = groundOf(root.Position + side * 2.6)
	puff(from3 + Vector3.new(0, 1.5, 0), 1.8)
	local struck = false
	anim(T + 0.34, function(t)
		local c = dest()
		local away = unitOr(flat(c - from3), Vector3.zAxis)
		local front = Vector3.new(c.X, groundOf(c).Y, c.Z) - away * 2.4
		local leap = smooth(t / T)
		local pos = from3:Lerp(front, leap) + Vector3.new(0, math.sin(leap * math.pi) * 3, 0)
		local pose = {
			armR = keys(t, { { 0, Vector3.new(60, 0, -40) }, { T * 0.7, Vector3.new(150, 0, -70) }, { T + 0.05, Vector3.new(35, 0, 55) } }),
			armL = keys(t, { { 0, Vector3.new(60, 0, 40) }, { T * 0.7, Vector3.new(150, 0, 70) }, { T + 0.05, Vector3.new(35, 0, -55) } }),
			body = keys(t, { { 0, Vector3.new(-20, 0, 0) }, { T * 0.7, Vector3.new(14, 0, 0) }, { T + 0.05, Vector3.new(-32, 0, 0) } }),
		}
		h.set(facing(pos, Vector3.new(c.X, pos.Y, c.Z)), pose, keys(t, { { 0, 0 }, { math.min(0.08, T * 0.5), 1 }, { T + 0.12, 1 }, { T + 0.34, 0 } }))
		if t >= T and not struck and target then
			struck = true
			local hitAt = c + Vector3.new(0, 0.7, 0)
			slash(hitAt, -45, 60, 1.45, false, 0.34)
			slash(hitAt, 45, -60, 1.45, false, 0.34)
			flash(hitAt, 2.4, 0.1)
			shock(c, 0.8, 4.5, 0.35)
			burst(hitAt, PALE, 10, 18, 0.4, 0.9)
			for i = 1, 3 do
				local ang = i * math.pi * 2 / 3
				local out = Vector3.new(math.cos(ang), 0, math.sin(ang))
				spike(c + out * 2.2, 2.6, out, 0.5)
			end
			if mine then
				shake(0.45, 0.12)
			end
		end
	end, function()
		h.destroy()
	end)
end)
end)()
