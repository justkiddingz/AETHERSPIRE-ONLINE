-- CapitalPaving: the whole floor of Aurelion in brick paving, warm brick streets with pale borders, rounded junctions,
-- borders that meet the plaza circle with a curve, and the stepped shrine lawn (user 2026-12-07).
-- Thin visual slabs only (no collision; the walk colliders of CapitalBuild stay as they are).
-- ServerStorage.WorldGen.CapitalPaving; require(it:Clone()).Apply() (also called by CapitalBuild).
local M = {}
local S = 2.85
local CENTER = Vector3.new(0, 21, 3532.8)
local FLOOR = Color3.fromRGB(200, 194, 186) -- pale brick everywhere
local ROAD = Color3.fromRGB(170, 136, 106) -- warm brick streets
local PLAZA = Color3.fromRGB(190, 166, 136)
local KERB = Color3.fromRGB(246, 240, 226)
local LAWN = Color3.fromRGB(104, 160, 88)
local BRICK, FLAT = Enum.Material.Pavement, Enum.Material.SmoothPlastic
local W = 0.4 -- border width (metres)
local EDGE = 74
local RING_IN, RING_OUT = 25.1, 25.5 -- the plaza circle border
local WARP = Vector2.new(0, -27)

local folder
local lines -- straight border strips {x0, x1, y0, y1}: nothing may stand on one

local function part(name, cf, size, colour, material, shape)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Material, p.Color = material, colour
	if shape then
		p.Shape = shape
	end
	p.Size, p.CFrame = size, cf
	p.Parent = folder
	return p
end

local function at(x, y, top)
	return CENTER + Vector3.new(-x * S, top * S - 0.1, y * S)
end

local function slab(x0, x1, y0, y1, top, colour, material, name)
	if x1 - x0 < 0.02 or y1 - y0 < 0.02 then
		return
	end
	part(name or "Slab", CFrame.new(at((x0 + x1) / 2, (y0 + y1) / 2, top)), Vector3.new((x1 - x0) * S, 0.2, (y1 - y0) * S),
		colour, material)
end

local function border(x0, x1, y0, y1, top)
	table.insert(lines, { x0, x1, y0, y1 })
	slab(x0, x1, y0, y1, top, KERB, FLAT, "Border")
end

local function disc(cx, cy, r, top, colour, material, name)
	part(name or "Disc", CFrame.new(at(cx, cy, top)) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.2, r * 2 * S, r * 2 * S),
		colour, material, Enum.PartType.Cylinder)
end

-- a straight piece of line between two points (used for the curves)
local function stroke(ax, ay, bx, by, top)
	local a, b = at(ax, ay, top), at(bx, by, top)
	if (b - a).Magnitude < 0.01 then
		return
	end
	part("Curve", CFrame.lookAt((a + b) / 2, b), Vector3.new(W * S, 0.2, (b - a).Magnitude + 0.12), KERB, FLAT)
end

local function arc(cx, cy, r, a0, a1, top, n)
	for i = 0, n - 1 do
		local t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
		stroke(cx + math.cos(t0) * r, cy + math.sin(t0) * r, cx + math.cos(t1) * r, cy + math.sin(t1) * r, top)
	end
end

-- band between radius r0 and r1 around the spire
local function ring(r0, r1, top, colour, material, n, keep, name)
	for i = 0, n - 1 do
		local a = (i + 0.5) / n * math.pi * 2
		local r = (r0 + r1) / 2
		local x, y = math.cos(a) * r, math.sin(a) * r
		if not keep or keep(x, y) then
			local pos = at(x, y, top + (i % 2) * 0.0006)
			part(name or "Ring", CFrame.lookAt(pos, Vector3.new(CENTER.X, pos.Y, CENTER.Z)),
				Vector3.new((math.pi * 2 * r1 / n + 0.05) * S, 0.2, (r1 - r0) * S), colour, material)
		end
	end
end

-- the pale brick floor: everything inside the walls except the moat and the canals
local function floorLayer()
	local top = 0.170
	disc(0, 0, 14.3, 0.022, PLAZA, BRICK, "Plaza")
	ring(20.3, 29.2, 0.1712, FLOOR, BRICK, 96)
	local R = 28.6
	local ys = {}
	local function range(a, b, step)
		local n = math.max(1, math.ceil((b - a) / step - 1e-6))
		for i = 0, n - 1 do
			table.insert(ys, a + (b - a) * i / n)
		end
	end
	range(-EDGE, -58, 2)
	range(-58, -R, 40)
	range(-R, -2.9, 1.1)
	range(-2.9, 2.9, 5.8)
	range(2.9, R, 1.1)
	range(R, 58, 40)
	range(58, EDGE, 2)
	table.insert(ys, EDGE)
	for i = 1, #ys - 1 do
		local y0, y1 = ys[i], ys[i + 1]
		local y = (y0 + y1) / 2
		local half = math.abs(y) <= 58 and EDGE or EDGE - (math.abs(y) - 58)
		local hole = math.abs(y) < R and math.sqrt(R * R - y * y) or 0
		local far = math.abs(y) < 2.9 and 35.8 or half -- canals
		if hole > 0 then
			slab(-far, -hole, y0, y1, top, FLOOR, BRICK, "Floor")
			slab(hole, far, y0, y1, top, FLOOR, BRICK, "Floor")
		else
			slab(-far, far, y0, y1, top, FLOOR, BRICK, "Floor")
		end
	end
end

local function streets()
	-- {x0, x1, y0, y1}; the royal road starts under the plaza ring so the circle cuts its end cleanly
	local roads = {
		{ -6.0, 6.0, -67, -24.0 }, { -5.2, 5.2, 24.0, 67 },
		{ -35.2, -30.4, -43, 43 }, { 30.4, 35.2, -43, 43 },
		{ -55, 55, -35.2, -31.4 }, { -55, 55, 31.4, 35.2 },
	}
	for i, r in roads do
		slab(r[1], r[2], r[3], r[4], 0.1750 + i * 0.0002, ROAD, BRICK, "Road")
	end

	-- borders = the outline of all streets together, so nothing crosses a junction
	local xs, ys = {}, {}
	local function uniq(list, v)
		for _, q in list do
			if math.abs(q - v) < 1e-4 then
				return
			end
		end
		table.insert(list, v)
	end
	for _, r in roads do
		uniq(xs, r[1])
		uniq(xs, r[2])
		uniq(ys, r[3])
		uniq(ys, r[4])
	end
	table.sort(xs)
	table.sort(ys)
	local function inside(i, j) -- grid cell
		if i < 1 or j < 1 or i >= #xs or j >= #ys then
			return false
		end
		local x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
		for _, r in roads do
			if x > r[1] and x < r[2] and y > r[3] and y < r[4] then
				return true
			end
		end
		return false
	end
	local RF = 1.3 -- junction corner radius
	local corner = {} -- grid vertex "i,j" -> direction into the block
	for i = 1, #xs do
		for j = 1, #ys do
			local cells = { { inside(i - 1, j - 1), -1, -1 }, { inside(i, j - 1), 1, -1 }, { inside(i - 1, j), -1, 1 }, { inside(i, j), 1, 1 } }
			local n, out = 0, nil
			for _, c in cells do
				if c[1] then
					n += 1
				else
					out = c
				end
			end
			-- ignore corners hidden under the plaza ring
			if n == 3 and math.sqrt(xs[i] ^ 2 + ys[j] ^ 2) > RING_OUT + 3 then
				corner[i .. "," .. j] = { out[2], out[3] }
			end
		end
	end
	for key, q in corner do
		local parts = string.split(key, ",")
		local x, y = xs[tonumber(parts[1])], ys[tonumber(parts[2])]
		local cx, cy = x + q[1] * RF, y + q[2] * RF
		slab(math.min(x, cx), math.max(x, cx), math.min(y, cy), math.max(y, cy), 0.1725, ROAD, BRICK, "Corner")
		disc(cx, cy, RF - W / 2, 0.1735, FLOOR, BRICK, "Corner")
		local a0 = math.atan2(0, -q[1])
		local a1 = math.atan2(-q[2], 0)
		local d = math.atan2(math.sin(a1 - a0), math.cos(a1 - a0))
		arc(cx, cy, RF - W / 2, a0, a0 + d, 0.1905, 6)
	end

	-- where the royal road meets the circle its borders bend round into the circle line
	local LR = (RING_IN + RING_OUT) / 2
	local RC = 1.6
	local tangentY = {}
	for _, r in { { 6.0, -1 }, { 5.2, 1 } } do
		local w, sy = r[1], r[2]
		local cx = w + W / 2 + RC
		local cy = math.sqrt((LR + RC) ^ 2 - cx ^ 2)
		tangentY[sy] = cy
		for _, sx in { -1, 1 } do
			local px, py = sx * cx, sy * cy
			local qx, qy = sx * w, sy * LR
			slab(math.min(qx, px), math.max(qx, px), math.min(qy, py), math.max(qy, py), 0.1726, ROAD, BRICK, "Corner")
			disc(px, py, RC, 0.1736, FLOOR, BRICK, "Corner")
			local a0 = math.atan2(0, -sx)
			local a1 = math.atan2(-py, -px)
			local d = math.atan2(math.sin(a1 - a0), math.cos(a1 - a0))
			arc(px, py, RC, a0, a0 + d, 0.1906, 7)
		end
	end

	local function vertexCorner(i, j)
		return corner[i .. "," .. j] ~= nil
	end
	-- horizontal border pieces
	for j = 1, #ys do
		for i = 1, #xs - 1 do
			local below, above = inside(i, j - 1), inside(i, j)
			if below ~= above then
				local side = above and -1 or 1
				local a, b = xs[i], xs[i + 1]
				if vertexCorner(i, j) then
					a += RF
				end
				if vertexCorner(i + 1, j) then
					b -= RF
				end
				local mx, y = (a + b) / 2, ys[j]
				if math.sqrt(mx ^ 2 + y ^ 2) > RING_OUT + 0.6 and b > a then
					border(a, b, math.min(y, y + side * W), math.max(y, y + side * W), 0.1900)
				end
			end
		end
	end
	-- vertical border pieces
	for i = 1, #xs do
		for j = 1, #ys - 1 do
			local left, right = inside(i - 1, j), inside(i, j)
			if left ~= right then
				local side = right and -1 or 1
				local a, b = ys[j], ys[j + 1]
				if vertexCorner(i, j) then
					a += RF
				end
				if vertexCorner(i, j + 1) then
					b -= RF
				end
				local x = xs[i]
				-- royal road borders end where the curve into the circle begins
				if math.abs(x) < 8 then
					if a < 0 and b > -tangentY[-1] then
						b = -tangentY[-1]
					elseif b > 0 and a < tangentY[1] then
						a = tangentY[1]
					end
				end
				if b > a then
					border(math.min(x, x + side * W), math.max(x, x + side * W), a, b, 0.1902)
				end
			end
		end
	end
end

local function plazaRing()
	ring(20.4, RING_IN, 0.1780, ROAD, BRICK, 96)
	local function clearWarp(x, y)
		return (Vector2.new(x, y) - WARP).Magnitude > 3.7
	end
	ring(RING_IN, RING_OUT, 0.1910, KERB, FLAT, 160, clearWarp, "Border")
	ring(20.4, 20.8, 0.1908, KERB, FLAT, 128, nil, "Border")
	-- the warp stone gets its own round border; the circle line stops against it
	disc(WARP.X, WARP.Y, 3.7, 0.1815, ROAD, BRICK)
	arc(WARP.X, WARP.Y, 3.5, 0, math.pi * 2, 0.1915, 32)
end

local function lawn()
	slab(36.0, 62.5, 35.6, 57.7, 0.1815, LAWN, Enum.Material.Grass, "Lawn")
	slab(37.5, 62.5, 57.7, 62.5, 0.1815, LAWN, Enum.Material.Grass, "Lawn")
	border(35.6, 62.9, 35.2, 35.6, 0.1920)
	border(35.6, 36.0, 35.6, 57.7, 0.1921)
	border(35.6, 37.5, 57.7, 58.1, 0.1922)
	border(37.1, 37.5, 58.1, 62.9, 0.1923)
	border(37.5, 62.9, 62.5, 62.9, 0.1924)
	border(62.5, 62.9, 35.6, 62.5, 0.1925)
end

-- lamps / banners / planters that stand on a line move just off it (with their colliders and bushes)
local HALF = { Lamp = { 0.45, 0.45 }, BannerBlue = { 0.5, 0.5 }, BannerRed = { 0.5, 0.5 }, Planter = { 1.75, 0.65 } }
local function clearLines(town)
	local moved = 0
	for _, m in town.Props:GetChildren() do
		local h = HALF[m.Name]
		if h then
			local pivot = m:GetPivot()
			local x, y = -(pivot.X - CENTER.X) / S, (pivot.Z - CENTER.Z) / S
			local hx, hy = h[1], h[2]
			if m.Name == "Planter" and math.abs(pivot.RightVector.X) < 0.7 then
				hx, hy = hy, hx
			end
			local nx, ny = x, y
			for _ = 1, 6 do
				local hit = false
				for _, l in lines do
					if nx + hx > l[1] and nx - hx < l[2] and ny + hy > l[3] and ny - hy < l[4] then
						hit = true
						if (l[2] - l[1]) < (l[4] - l[3]) then
							nx = nx >= (l[1] + l[2]) / 2 and l[2] + hx + 0.1 or l[1] - hx - 0.1
						else
							ny = ny >= (l[3] + l[4]) / 2 and l[4] + hy + 0.1 or l[3] - hy - 0.1
						end
					end
				end
				local d = math.sqrt(nx * nx + ny * ny)
				local reach = math.max(h[1], h[2])
				if d + reach > RING_IN and d - reach < RING_OUT then -- the circle line
					hit = true
					local want = d < (RING_IN + RING_OUT) / 2 and RING_IN - reach - 0.1 or RING_OUT + reach + 0.1
					nx, ny = nx * want / d, ny * want / d
				end
				if not hit then
					break
				end
			end
			if math.abs(nx - x) > 0.01 or math.abs(ny - y) > 0.01 then
				local delta = Vector3.new(-(nx - x) * S, 0, (ny - y) * S)
				local function near(p, r)
					return Vector2.new(p.X - pivot.X, p.Z - pivot.Z).Magnitude < r
				end
				for _, c in town.Collision:GetChildren() do
					if c.Name:sub(1, #m.Name) == m.Name and near(c.Position, 1.2) then
						c.CFrame += delta
					end
				end
				if m.Name == "Planter" then
					for _, b in town.Nature:GetChildren() do
						if b.Name == "Bush" and near(b:GetPivot().Position, 4.5) then
							b:PivotTo(b:GetPivot() + delta)
						end
					end
				end
				m:PivotTo(pivot + delta)
				moved += 1
			end
		end
	end
	return moved
end

-- street lamps stand only beside the streets, few and mirrored (user 2026-12-07)
local function placeLamps(town)
	local template = town.Props:FindFirstChild("Lamp")
	if not template then
		return
	end
	template = template:Clone()
	for _, f in { town.Props, town.Collision } do
		for _, c in f:GetChildren() do
			if c.Name == "Lamp" or c.Name == "Lamp_Col" then
				c:Destroy()
			end
		end
	end
	local spots = {}
	for _, sx in { -1, 1 } do
		for _, p in { { 7.0, -62 }, { 7.0, -46 }, { 6.2, 46 }, { 6.2, 60 }, -- royal road
			{ 36.2, -14 }, { 36.2, 14 }, -- side streets
			{ 18, -30.4 }, { 18, 30.4 }, { 48, -30.4 }, { 48, 30.4 } } do -- cross streets
			table.insert(spots, { sx * p[1], p[2] })
		end
	end
	local y0 = template:GetPivot().Y
	for _, p in spots do
		local pos = Vector3.new(CENTER.X - p[1] * S, y0, CENTER.Z + p[2] * S)
		local m = template:Clone()
		m:PivotTo(CFrame.new(pos))
		m.Parent = town.Props
		local col = Instance.new("Part")
		col.Name = "Lamp_Col"
		col.Anchored, col.CanTouch, col.CastShadow, col.Transparency = true, false, false, 1
		col.Size = Vector3.new(11.4, 1.94, 1.94)
		col.CFrame = CFrame.new(pos + Vector3.new(0, 5.7, 0)) * CFrame.Angles(0, 0, math.pi / 2)
		col.Parent = town.Collision
	end
end

function M.Apply()
	local town = workspace.Map.Town
	local tiles = town.Ground:FindFirstChild("Tiles") -- the old square tiles from Blender (user: remove)
	if tiles then
		tiles:Destroy()
	end
	local old = town:FindFirstChild("Paving")
	if old then
		old:Destroy()
	end
	folder = Instance.new("Folder")
	folder.Name = "Paving"
	folder:SetAttribute("PlaceGroup", "B")
	folder.Parent = town
	lines = {}
	floorLayer()
	streets()
	plazaRing()
	lawn()
	placeLamps(town)
	local moved = clearLines(town)
	return string.format("paving parts %d, props moved off lines %d", #folder:GetChildren(), moved)
end

return M
