-- EFFECTS ON TOP OF THE TARGET (user 2026-12-08: "effect ต่างๆ ไม่ให้จมตัวละครของ monster หรือเป้าหมาย" - every skill, every weapon).
-- Roblox has no draw-order for 3D parts, so after all effect scripts have placed their parts this frame, an effect part that is
-- INSIDE a target's body is slid TOWARD THE CAMERA along its own line of sight until it is in front of the body, and shrunk by the
-- same ratio. On screen it keeps the same place and size; it is only no longer hidden by the target.
-- Kept sensible (user: "ดูความสมเหตุสมผลด้วย"), these stay where they are: anything outside the body (so things orbiting or
-- passing BEHIND stay hidden), ground effects, flat rings round a body, shells / cages that wrap a body, very big shapes.
-- Layers keep their order (the nearer layer of a cut stays nearer). Targets = monsters and OTHER players.
-- Smoke and other volume things opt out with the part attribute NoTop.
-- Particles / beams get ZOffset instead. A new weapon only needs its effect folder's name in FOLDERS.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer

local FOLDERS = {
	"LocalFX", "BowSkFX", "GrimSkFX", "BowReworkLive", "SpearReworkLive", "SwsReworkLive", "GsBloodLive", "StaffReworkLive",
	"DaggerReworkLive", "Effects", "StatusMarksFX",
}
local FRONT = 0.35 -- studs in front of the body surface
local CORE = 1 -- share of the hitbox's half width / depth that counts as "inside the body"
local LAYER = 0.3 -- how much of the depth between layers is kept after moving them in front
local BIG = 20 -- parts larger than this are area effects: leave them alone
local ZOFFSET = 1.5 -- for particles and beams

local state = setmetatable({}, { __mode = "k" }) -- part -> { base pos / size, the values we wrote }
local watched = setmetatable({}, { __mode = "k" })

local function onTop(d: Instance)
	if d:IsA("ParticleEmitter") or d:IsA("Beam") then
		(d :: any).ZOffset = math.max((d :: any).ZOffset, ZOFFSET)
	end
end
local function watch(folder: Instance)
	if watched[folder] then
		return
	end
	watched[folder] = true
	for _, d in folder:GetDescendants() do
		onTop(d)
	end
	folder.DescendantAdded:Connect(onTop)
end

-- the bodies near the camera this frame: an upright oval cylinder per target
local function bodies(camPos: Vector3)
	local out = {}
	local function add(model: Instance, fixed: Vector3?)
		if not model:IsA("Model") then
			return
		end
		local root = model.PrimaryPart or model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or (root.Position - camPos).Magnitude > 160 then
			return
		end
		-- the HITBOX is the body. (A bounding box of the whole model also counts spread arms / horns as solid, which pulled
		-- effects that were really behind the target to the front.)
		local size = fixed or (root :: BasePart).Size
		local p = root.Position
		local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
		look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
		table.insert(out, {
			pos = p,
			look = look,
			right = Vector3.new(-look.Z, 0, look.X),
			hx = math.max(0.8, size.X / 2) * CORE,
			hz = math.max(0.8, size.Z / 2) * CORE,
			foot = p.Y - size.Y / 2,
			top = p.Y + size.Y / 2 + 0.5,
		})
	end
	local enemies = workspace:FindFirstChild("Enemies")
	if enemies then
		for _, m in enemies:GetChildren() do
			add(m)
		end
	end
	for _, pl in Players:GetPlayers() do
		if pl ~= player and pl.Character then
			add(pl.Character, Vector3.new(3, 6, 2))
		end
	end
	return out
end

-- where the sight line (camera -> point, dir is unit) enters and leaves the oval, as distances from the camera
local function through(b, camPos: Vector3, dir: Vector3): (number?, number?)
	local o = camPos - b.pos
	local ox, oz = o:Dot(b.right) / b.hx, o:Dot(b.look) / b.hz
	local dx, dz = dir:Dot(b.right) / b.hx, dir:Dot(b.look) / b.hz
	local A = dx * dx + dz * dz
	if A < 1e-6 then
		return nil, nil
	end
	local B = ox * dx + oz * dz
	local D = B * B - A * (ox * ox + oz * oz - 1)
	if D <= 0 then
		return nil, nil
	end
	local root = math.sqrt(D)
	return (-B - root) / A, (-B + root) / A
end

local function place(part: BasePart, camPos: Vector3, list)
	local cur, size = part.Position, part.Size
	local st = state[part]
	-- if the effect script did not touch the part since we moved it, work from what IT asked for, not from our result
	local base = cur
	local baseSize = size
	if st then
		if (cur - st.out).Magnitude < 0.002 then
			base = st.base
		end
		if (size - st.outSize).Magnitude < 0.002 then
			baseSize = st.baseSize
		end
	end
	local sight = base - camPos
	local dist = sight.Magnitude
	local newDist = dist
	local big = math.max(baseSize.X, baseSize.Y, baseSize.Z)
	if dist > 1 and big <= BIG then
		local dir = sight / dist
		local across = math.max(baseSize.X, baseSize.Z)
		local flat = math.abs(part.CFrame.UpVector.Y) > 0.85 and baseSize.Y < 0.25 * across
		for _, b in list do
			if base.Y > b.foot + 0.7 and base.Y < b.top then
				local rel = base - b.pos
				local x, z = rel:Dot(b.right) / b.hx, rel:Dot(b.look) / b.hz
				local wide = math.max(b.hx, b.hz)
				local wraps = (flat and across > 1.8 * wide) or (math.min(baseSize.X, baseSize.Z) > 1.8 * wide and baseSize.Y > wide)
				if x * x + z * z < 1 and not wraps then
					local enter, leave = through(b, camPos, dir)
					if enter and leave then
						local front = enter - FRONT - math.max(0, leave - dist) * LAYER
						if front > 2.5 and front < newDist then
							newDist = front
						end
					end
				end
			end
		end
	end
	local out, outSize = base, baseSize
	if newDist < dist then
		local k = newDist / dist
		out = camPos + sight * k
		outSize = baseSize * k
	end
	if (out - cur).Magnitude > 0.001 then
		part.CFrame = part.CFrame.Rotation + out
	end
	if (outSize - size).Magnitude > 0.001 then
		part.Size = outSize
	end
	if out ~= base then
		st = st or {}
		st.base, st.baseSize = base, baseSize
		st.out, st.outSize = part.Position, part.Size
		state[part] = st
	elseif st then
		state[part] = nil
	end
end

local function process()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local camPos = camera.CFrame.Position
	local list = nil
	for _, name in FOLDERS do
		local folder = camera:FindFirstChild(name) or workspace:FindFirstChild(name)
		if folder then
			watch(folder)
			for _, d in folder:GetDescendants() do
				if d:IsA("BasePart") and d.Anchored and d.Transparency < 0.98 and not d:GetAttribute("NoTop") then
					list = list or bodies(camPos)
					place(d, camPos, list)
				end
			end
		end
	end
end

-- deferred = after every other RenderStepped handler of this frame has placed its effects, still before the frame is drawn
RunService.RenderStepped:Connect(function()
	task.defer(process)
end)
