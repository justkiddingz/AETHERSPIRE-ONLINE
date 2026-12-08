-- LINE LIGHT (user 2026-12-08: "แสงควบคู่กันไปกับเส้นของ effect"): a thin glowing line that runs ALONG an effect mesh - a spiral
-- wind gets a light that twists with it. The paths use the same numbers as the Blender kits (spear_rw_kit.py, bow_rw_kit.py),
-- the Beams hang on the mesh part itself, so they move / spin / scale / vanish with the shape. No flashes, no glow balls.
-- Use: line = LineLight.new(part, meshName, color) ; line:set(scaleVec, meshOffset, meshRotation) ; line:hide()
local LineLight = {}
LineLight.__index = LineLight

local TAU = math.pi * 2
local V = Vector3.new
local BUDGET = 700 -- most beams alive at once (many players casting): beyond it new shapes simply get no light line
local live = 0

-- path(u in 0..1) -> point in the mesh's authored space
local function helix(r0, r1, height, turns)
	return function(u)
		local a, r = u * turns * TAU, r0 + (r1 - r0) * u
		return V(math.cos(a) * r, u * height, math.sin(a) * r)
	end
end
local function arm(r0, r1, sweep, lift)
	return function(u)
		local a, r = u * sweep, r0 + (r1 - r0) * u
		return V(math.cos(a) * r, lift * u, math.sin(a) * r)
	end
end
local function circleXZ(r)
	return function(u)
		return V(math.cos(u * TAU) * r, 0, math.sin(u * TAU) * r)
	end
end
local function circleXY(r)
	return function(u)
		return V(math.cos(u * TAU) * r, math.sin(u * TAU) * r, 0)
	end
end
local function arcXY(r, span)
	return function(u)
		local a = math.pi / 2 - span / 2 + span * u
		return V(math.cos(a) * r, math.sin(a) * r, 0)
	end
end

local function curve(f, segs)
	return { f = f, segs = segs, smooth = true }
end
local function poly(points)
	return { points = points, segs = #points - 1 }
end

local function arrowOutline(list)
	local yz, xz = {}, {}
	local all = {}
	for _, p in ipairs(list) do
		table.insert(all, p)
	end
	for i = #list, 2, -1 do
		table.insert(all, { -list[i][1], list[i][2] })
	end
	table.insert(all, list[1])
	for _, p in ipairs(all) do
		table.insert(yz, V(0, p[1], p[2]))
		table.insert(xz, V(p[1], 0, p[2]))
	end
	return { poly(yz), poly(xz) }
end

local PATHS = {
	-- spear: the wind itself
	Drill = { curve(helix(1.7, 0.05, 6.5, 1.6), 9) },
	Wrap = { curve(helix(1, 0.2, 5, 2.2), 11) },
	Funnel = { curve(helix(1.6, 3.4, 8, 2.4), 12) },
	Column = { curve(helix(2.3, 2.3, 22, 3.6), 18) },
	Jet = { curve(helix(1.8, 0.55, 4, 1.5), 8) },
	Armor = { curve(helix(2.2, 1.6, 6.6, 1.5), 8) },
	Wall = { curve(helix(3.7, 3.7, 6.4, 1.15), 7) },
	Coil = { curve(helix(1.95, 1.95, 0.55, 1.05), 6) },
	Arm = { curve(arm(1.6, 10.5, 3.4, 0.8), 8) },
	ArmThin = { curve(arm(2.4, 10.5, 3.4, 0.8), 8) },
	Swirl = { curve(arm(1, 4.2, 4.4, 0), 8) },
	Legs = { curve(arm(1.7, 1.5, 3.6, 0.5), 6) },
	Under = { curve(arm(0.5, 2.4, 3.8, -0.9), 7) },
	Cres = { curve(arcXY(1, 2.2), 5) },
	CresThin = { curve(arcXY(1, 2.2), 5) },
	Blade = { poly({ V(0, 0, 0), V(0.48, 0.72, 0), V(0.75, 1.92, 0), V(0.4, 4.08, 0), V(0, 6, 0), V(-0.4, 4.08, 0), V(-0.75, 1.92, 0), V(-0.48, 0.72, 0), V(0, 0, 0) }) },
	-- bow: rings, arcs, arrow heads, vines
	RingTeeth = { curve(circleXY(1.04), 8) },
	RingTeeth4 = { curve(circleXY(1.06), 8) },
	RingSolid = { curve(circleXY(1.07), 8) },
	ArcWide = { curve(arcXY(0.98, math.rad(150)), 5) },
	ArcThin = { curve(arcXY(0.98, math.rad(100)), 4) },
	Head_saw = arrowOutline({ { 0, -13.2 }, { 0.5, -11.4 }, { 1.7, -9.7 }, { 0.55, -10.35 }, { 1.55, -8.4 }, { 0.42, -9.3 }, { 1.25, -7.4 }, { 0.18, -8.7 } }),
	Head_lance = arrowOutline({ { 0, -11 }, { 0.45, -9.4 }, { 0.95, -8 }, { 0.5, -8.2 }, { 1.5, -6.2 }, { 0.16, -7.6 } }),
	Head_heavy = arrowOutline({ { 0, -10 }, { 1.25, -8.3 }, { 1.15, -7.2 }, { 0.5, -7.6 }, { 0.95, -6.2 }, { 0.22, -7 } }),
	Head_mini = arrowOutline({ { 0, -4.2 }, { 0.42, -3.25 }, { 0.1, -3.45 } }),
	Head_barb = arrowOutline({ { 0, -4.4 }, { 0.45, -3.3 }, { 0.16, -3.45 }, { 0.5, -2.75 }, { 0.08, -3 } }),
	Vine = {},
}
for k = 0, 2 do
	table.insert(PATHS.Vine, curve(function(u)
		local a, r = k / 3 * TAU + u * TAU * 1.3, 1.9 - 0.6 * u
		return V(math.cos(a) * r, u * 4.2, math.sin(a) * r)
	end, 9))
end
-- great bow limbs: light along the back edge of each limb
for _, side in ipairs({ { 1, "Up", 6.4 }, { -1, "Dn", 4.3 } }) do
	for bend, bname in pairs({ [0] = "Rest", [1] = "Drawn" }) do
		local sgn, L = side[1], side[3]
		local f = function(u)
			local y = 0.55 + (L - 0.6 * bend * L / 6.4) * u
			local z = (1 + 2.3 * bend) * u ^ 2 - 0.75 * math.max(0, u - 0.8) ^ 2 / 0.04 + (1.15 * (1 - u) + 0.28) * 0.5 + 0.1
			local x = sgn * 1.5 * math.sin(math.pi * math.min(1, y / (L + 0.55)))
			return V(x, sgn * y, z)
		end
		for _, t in ipairs({ "T", "S" }) do
			PATHS["Limb" .. t .. side[2] .. bname .. "_edge"] = { curve(f, 6) }
		end
	end
end
-- soul grimoire (grim_game_kit.py; Blender (x, y, z) -> (-x, z, y)): claw cuts, shadow rim, tendrils, thorns, claws, maw teeth
local function grimArc(radius, sweep)
	return function(u)
		local a = math.rad(90 - sweep / 2 + sweep * u)
		return V(-math.cos(a) * radius, math.sin(a) * radius, 0)
	end
end
PATHS.GrmCrescent = { curve(grimArc(3, 130), 6) }
PATHS.GrmRake = { curve(grimArc(2.38, 104), 5), curve(grimArc(3, 112), 5), curve(grimArc(3.62, 104), 5) }
PATHS.GrmPoolRim = { curve(circleXZ(1.05), 8) }
PATHS.GrmTendrilGlow = { curve(function(u)
	local a, r = u * TAU * 1.45, (2 - 0.45 * u) * 1.13
	return V(-math.cos(a) * r, u * 5 + 0.08, math.sin(a) * r)
end, 10) }
PATHS.GrmSpike = { poly({ V(-0.55, 0, 0), V(-0.54, 1.4, 0), V(-0.3, 2.8, 0), V(0.35, 4, 0), V(0.1, 2.8, 0), V(0.18, 1.4, 0), V(0.55, 0, 0) }) }
PATHS.GrmHandClaws, PATHS.GrmJawTeeth = {}, {}
for i = 0, 3 do
	local x = (i - 1.5) * 0.315
	local base = V(-x, 3.65, -0.32)
	local mid = base + V(-0.9 * x, 0.84, -0.2)
	table.insert(PATHS.GrmHandClaws, poly({ base, mid, mid + V(-0.2 * x, 0.29, -0.76) }))
end
for i = 1, 9 do
	local a = -1.25 + 2.5 * i / 10
	local p = V((1 - math.cos(a)) * 5, 0.4, math.sin(a) * 5.6)
	local long = ((i - 1) % 2 == 1) and 4 or 2.7
	table.insert(PATHS.GrmJawTeeth, poly({ p + V(0, 0.5, 0), p + V(0.5, long * 0.7 + 0.5, 0), p + V(1.5, long + 0.9, 0) }))
end

local SPEAR_RINGS = { RingGap = { curve(circleXZ(1.065), 8) }, RingThin = { curve(circleXZ(1.035), 8) } }
local BOW_RINGS = { RingThin = { curve(circleXY(1.02), 8) } }

-- sword + shield "fortress of light" (sws_rw_kit.py): the outlines of walls, gate, battlements, tiles, crests and cuts
local function outline(list, close)
	local pts = {}
	for _, p in ipairs(list) do
		table.insert(pts, V(p[1], p[2], p[3] or 0))
	end
	if close ~= false then
		table.insert(pts, pts[1])
	end
	return poly(pts)
end
local CREN = { { -1.7, 0 }, { 1.7, 0 }, { 1.7, 4.2 }, { 1.0, 4.2 }, { 1.0, 3.6 }, { 0.35, 3.6 }, { 0.35, 4.2 }, { -0.35, 4.2 }, { -0.35, 3.6 }, { -1.0, 3.6 }, { -1.0, 4.2 }, { -1.7, 4.2 } }
local function archHalfEllipse(r)
	return curve(function(u)
		local a = math.pi * u
		return V(math.cos(a) * r, 3.4 + math.sin(a) * r * 0.75, 0)
	end, 8)
end
local function rodEdge(x, z)
	return poly({ V(x, -0.5, z), V(x, 0.5, z) })
end
local SWS = {
	WallBody = { outline(CREN) },
	FrameWall = { outline(CREN) },
	Merlon = { outline({ { -0.9, 0 }, { 0.9, 0 }, { 0.9, 1.5 }, { 0.45, 1.5 }, { 0.45, 1.0 }, { -0.45, 1.0 }, { -0.45, 1.5 }, { -0.9, 1.5 } }) },
	GateArch = { archHalfEllipse(2.5), archHalfEllipse(1.9) },
	GatePosts = { outline({ { -2.5, 0 }, { -2.5, 3.4 } }, false), outline({ { 2.5, 0 }, { 2.5, 3.4 } }, false) },
	Tile = { outline({ { -0.9, 0 }, { 0, -0.9 }, { 0.9, 0 }, { 0, 0.9 } }) },
	CrossLong = { outline({ { -0.45, -2.2 }, { 0.45, -2.2 }, { 0.2, 4 }, { -0.2, 4 } }) },
	CrossBar = { outline({ { -2.6, 0.8 }, { 2.6, 0.8 }, { 2.6, 1.35 }, { -2.6, 1.35 } }) },
	WinArch = { outline({ { -2.4, 0 }, { -2.4, 4.2 }, { -1.9, 4.3 }, { -1.1, 5.2 }, { 0, 7.1 }, { 1.1, 5.2 }, { 1.9, 4.3 }, { 2.4, 4.2 }, { 2.4, 0 } }) },
	Crest = { outline({ { 0, -0.9 }, { 0.55, -0.4 }, { 0.7, 0.2 }, { 0.7, 0.7 }, { 0, 0.52 }, { -0.7, 0.7 }, { -0.7, 0.2 }, { -0.55, -0.4 } }) },
	SymShield = { outline({ { 0, -1.25 }, { 0.75, -0.6 }, { 0.95, 0.25 }, { 0.95, 1.0 }, { 0, 0.75 }, { -0.95, 1.0 }, { -0.95, 0.25 }, { -0.75, -0.6 } }) },
	EmRing = { curve(circleXY(2.02), 10) },
	Cres = { curve(arcXY(1, 2.0), 5) },
	CresThin = { curve(arcXY(1, 2.0), 5) },
	Rod = { rodEdge(0.5, 0.5), rodEdge(-0.5, -0.5) },
}

-- greatsword "eruption and raging fire" (gs_rw_kit.py): flames, ragged slashes, basalt edges, spirals, floor cracks
local FLAME = { { 0, 0 }, { 0.5, 0.14 }, { 0.42, 0.4 }, { 0.16, 0.62 }, { 0.34, 0.82 }, { 0.4, 1 }, { 0.02, 0.8 }, { -0.18, 0.6 }, { -0.34, 0.74 }, { -0.5, 0.4 }, { -0.38, 0.14 } }
local function flameOutline(lean)
	local pts = {}
	for i, p in ipairs(FLAME) do
		table.insert(pts, { (i == 6 and lean or p[1]) * 2, p[2] * 4 })
	end
	return outline(pts)
end
local CRACKS = {
	{ { 1.4, 0.06 }, { 2.62, -0.01 }, { 3.7, 0.07 }, { 4.98, 0.06 } },
	{ { 1.04, 0.45 }, { 2.28, 0.99 }, { 2.83, 1.85 }, { 3.21, 3.22 } },
	{ { 0, 1.07 }, { 0.69, 2.09 }, { 1.26, 3.01 }, { 1.63, 3.95 } },
	{ { -0.59, 1.23 }, { -1.24, 2.34 }, { -1.87, 3.46 }, { -2.37, 4.47 } },
	{ { -1.29, -0.46 }, { -2.42, -0.53 }, { -3.45, -0.07 }, { -4.57, 0.66 } },
	{ { -0.93, -0.71 }, { -1.91, -1.66 }, { -2.99, -1.46 }, { -3.89, -2.25 } },
	{ { -0.43, -0.94 }, { -0.7, -2.25 }, { -1.26, -3.13 }, { -1.94, -4.38 } },
	{ { -0.12, -1.1 }, { -0.24, -2.12 }, { 0.35, -3.03 }, { 0.74, -4.15 } },
	{ { 0.88, -0.59 }, { 1.7, -1.25 }, { 2.38, -2.1 }, { 3.08, -3.34 } },
}
local GS = {
	FlameA = { flameOutline(0.4) },
	FlameB = { flameOutline(-0.4) },
	JagWide = { curve(arcXY(1.02, 2.6), 6) },
	JagEdge = { curve(arcXY(1, 2.6), 6) },
	Rock = { poly({ V(0.216, 0, 0.666), V(0.117, 4.48, 0.361) }), poly({ V(0.216, 0, -0.666), V(0.117, 4, -0.361) }) },
	SeamF = { poly({ V(0, 0, 0.72), V(0, 3.6, 0.6) }) },
	Fissure = { outline({ { 0, 0 }, { 0.45, 0.2 }, { -0.3, 0.42 }, { 0.35, 0.66 }, { -0.12, 0.84 }, { 0, 1 } }, false) },
	Coil = { curve(helix(2.1, 1.5, 1.9, 1.15), 7) },
	Spiral = { curve(helix(1.3, 3, 7.5, 1.7), 10) },
	Snake = { curve(helix(1.7, 0.9, 5, 1.6), 9) },
	EmRing = { curve(circleXY(2.02), 10) },
	Cracks = {},
}
for _, path in ipairs(CRACKS) do
	local pts = { { 0, 0 } }
	for _, p in ipairs(path) do
		table.insert(pts, p)
	end
	table.insert(GS.Cracks, outline(pts, false))
end

-- staff "spell rings + prisms" (staff_rw_kit.py): the bands, star glyphs and crystal edges
local STF = {}
for _, n in ipairs({ "Ring", "RingThin", "RingHair" }) do
	STF[n] = { curve(circleXZ(1), 10) }
end
for _, s in ipairs({ { "Star62", 6, 2 }, { "Star83", 8, 3 }, { "Star102", 10, 2 }, { "Star52", 5, 2 }, { "Star63", 6, 3 } }) do
	local pts = {}
	local i = 0
	repeat
		local a = i / s[2] * TAU
		table.insert(pts, V(math.cos(a), 0, math.sin(a)))
		i = (i + s[3]) % s[2]
	until i == 0
	table.insert(pts, V(1, 0, 0))
	STF[s[1]] = { poly(pts) }
end
for _, c in ipairs({ { "Shard", 0.18 }, { "Gem", 0.45 } }) do
	local edges = {}
	for _, side in ipairs({ 1, -1 }) do
		table.insert(edges, poly({ V(0, 0, 0), V(side, c[2], 0), V(side * 0.82, 0.68, 0), V(0, 1, 0) }))
	end
	STF[c[1]] = edges
	STF[c[1] .. "A"] = edges
end

local function frameAt(p: Vector3, tangent: Vector3): CFrame
	local x = tangent.Magnitude > 1e-4 and tangent.Unit or V(1, 0, 0)
	local up = math.abs(x.Y) < 0.95 and V(0, 1, 0) or V(0, 0, 1)
	local z = x:Cross(up).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x))
end

function LineLight.new(part: BasePart, meshName: string, color: Color3, family: string?)
	local set
	if family == "Stf" then
		set = STF[meshName]
	else
		set = (family == "Sws" and SWS[meshName]) or (family == "Gs" and GS[meshName]) or PATHS[meshName] or ((family == "Bow") and BOW_RINGS or SPEAR_RINGS)[meshName]
	end
	if not set then
		return nil
	end
	local count = 0
	for _, path in ipairs(set) do
		count += path.segs
	end
	if live + count > BUDGET then
		return nil
	end
	live += count
	local self = setmetatable({ paths = {}, shown = false, sx = nil, seed = math.random() }, LineLight)
	local pale = color:Lerp(Color3.new(1, 1, 1), 0.45)
	for _, path in ipairs(set) do
		local rec = { path = path, atts = {}, beams = {} }
		for i = 0, path.segs do
			local a = Instance.new("Attachment")
			a.Parent = part
			rec.atts[i + 1] = a
		end
		for i = 1, path.segs do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = rec.atts[i], rec.atts[i + 1]
			b.Color = ColorSequence.new(pale)
			b.FaceCamera, b.LightEmission, b.LightInfluence, b.Brightness = true, 1, 0, 2.2
			b.Segments = path.smooth and 6 or 1
			b.Enabled = false
			b.Parent = part
			rec.beams[i] = b
		end
		table.insert(self.paths, rec)
	end
	part.Destroying:Connect(function()
		live -= count
	end)
	return self
end

function LineLight:hide()
	if self.shown then
		self.shown = false
		for _, rec in ipairs(self.paths) do
			for _, b in ipairs(rec.beams) do
				b.Enabled = false
			end
		end
	end
end

-- s = scale along the mesh's authored axes, off = mesh centre in authored space, rot = rotation of the mesh part
function LineLight:set(s: Vector3, off: Vector3, rot: CFrame?)
	local r = rot or CFrame.identity
	local width = math.clamp(0.07 + 0.045 * math.max(math.abs(s.X), math.abs(s.Z)), 0.05, 0.24)
	if self.sx ~= s then
		self.sx = s
		for _, rec in ipairs(self.paths) do
			local path = rec.path
			for i = 0, path.segs do
				local g, d
				if path.points then
					g, d = path.points[i + 1], V(1, 0, 0)
				else
					local u = i / path.segs
					g = path.f(u)
					d = (path.f(u + 0.001) - path.f(u - 0.001)) / 0.002
				end
				local p = r:PointToObjectSpace((g - off) * s)
				local tangent = r:VectorToObjectSpace(d * s)
				rec.atts[i + 1].CFrame = frameAt(p, tangent)
				local handle = path.smooth and tangent.Magnitude / path.segs / 3 or 0
				if i < path.segs then
					rec.beams[i + 1].CurveSize0 = handle
				end
				if i > 0 then
					rec.beams[i].CurveSize1 = handle
				end
			end
		end
	end
	-- a brighter stretch runs along the line, so the light travels with the shape
	local phase = os.clock() * 1.7 + self.seed
	for _, rec in ipairs(self.paths) do
		local n = rec.path.segs
		local function alpha(u: number): number
			local wave = 0.5 + 0.5 * math.cos((u * 1.5 - phase) * TAU)
			return 0.78 - 0.7 * wave * wave
		end
		for i, b in ipairs(rec.beams) do
			local a0, a1 = alpha((i - 1) / n), alpha(i / n)
			b.Transparency = NumberSequence.new(a0, a1)
			local w0, w1 = width, width
			if rec.path.points == nil then -- curves taper at both ends like the ribbons do
				w0 = width * (0.25 + 0.75 * math.sin(math.pi * math.clamp((i - 1) / n, 0.04, 0.96)))
				w1 = width * (0.25 + 0.75 * math.sin(math.pi * math.clamp(i / n, 0.04, 0.96)))
			end
			b.Width0, b.Width1 = w0, w1
			b.Enabled = true
		end
	end
	self.shown = true
end

-- for effects that set their part's Size / CFrame / Transparency by hand: the line follows the part every frame
function LineLight.follow(part: BasePart, template: BasePart, color: Color3)
	local line = LineLight.new(part, template.Name, color)
	if not line then
		return
	end
	local off = template:GetAttribute("Off") or Vector3.zero
	local base = template.Size
	local conn
	conn = game:GetService("RunService").RenderStepped:Connect(function()
		if not part.Parent then
			conn:Disconnect()
		elseif part.Transparency > 0.92 then
			line:hide()
		else
			line:set(part.Size / base, off)
		end
	end)
end

return LineLight
