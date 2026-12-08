-- LowStandable (user rule 2026-12-07): anything not taller than the character (5.5 studs) can be jumped onto, every floor.
-- For every invisible prop collider it measures the REAL height of the visible mesh inside the collider's footprint
-- (EditableMesh triangles). If what you see is low, the collider is cut down to that height; tall things keep their walls.
-- Edit mode: require(it:Clone()).Run("Floor3", false)  -- false = report only, true = apply.  Restore("Floor3") undoes it.
-- Every changed part keeps its old shape in the attributes OrigSize / OrigCFrame.
local AssetService = game:GetService("AssetService")

local M = {}
local MAX_STAND = 5.5
local CELL = 8
-- boundaries, decks and rails are not props
local SKIP = { PassWall = true, BridgeRail = true, BridgeDeck = true, BridgePillar = true, CaveWall = true, RingWall = true,
	VillageSpawn = true, Ground = true, Root = true, DaisOuter = true, DaisInner = true }

local meshCache = {}
local function meshOf(part)
	local id = part.MeshId
	local got = meshCache[id]
	if got == nil then
		local ok, em = pcall(AssetService.CreateEditableMeshAsync, AssetService, part.MeshContent)
		got = false
		if ok then
			local verts, index = {}, {}
			local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
			for _, v in em:GetVertices() do
				local p = em:GetPosition(v)
				index[v] = p
				lo, hi = lo:Min(p), hi:Max(p)
			end
			for _, f in em:GetFaces() do
				local a, b, c = table.unpack(em:GetFaceVertices(f))
				table.insert(verts, { index[a], index[b], index[c] })
			end
			got = { tris = verts, centre = (lo + hi) / 2, extent = (hi - lo):Max(Vector3.one * 0.001) }
			em:Destroy()
		end
		meshCache[id] = got
	end
	return got
end

local function targets(floor)
	local list = {}
	for _, d in floor:GetDescendants() do
		if d:IsA("BasePart") and d.CanCollide and d.Transparency >= 1 and not SKIP[d.Name] then
			table.insert(list, d)
		end
	end
	return list
end

local function describe(part)
	local cf, size = part.CFrame, part.Size
	local axes = { { cf.RightVector, size.X / 2 }, { cf.UpVector, size.Y / 2 }, { cf.LookVector, size.Z / 2 } }
	table.sort(axes, function(a, b) return math.abs(a[1].Y) > math.abs(b[1].Y) end)
	local up, u, w = axes[1], axes[2], axes[3]
	local round = part:IsA("Part") and part.Shape == Enum.PartType.Cylinder
	local reach = Vector2.new(u[2], w[2]).Magnitude
	return { part = part, pos = cf.Position, u = u[1], hu = u[2], w = w[1], hw = w[2], half = up[2], round = round, reach = reach }
end

function M.Run(floorName, apply)
	local floor = workspace.Map[floorName]
	local include = { workspace.Terrain }
	for _, d in workspace.Map:GetDescendants() do
		if d:IsA("Part") and d.CanCollide and d.Transparency < 1 then
			table.insert(include, d)
		end
	end
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = include
	rp.IgnoreWater = true

	local cols, grid = {}, {}
	for _, part in targets(floor) do
		local c = describe(part)
		local top = c.pos.Y + c.half
		local bottom = c.pos.Y - c.half
		local hit = workspace:Raycast(Vector3.new(c.pos.X, bottom + 9, c.pos.Z), Vector3.new(0, -60, 0), rp)
		c.ground = hit and hit.Position.Y or (bottom + 3)
		c.top = top
		if top - c.ground > MAX_STAND + 0.3 then
			table.insert(cols, c)
			for x = math.floor((c.pos.X - c.reach) / CELL), math.floor((c.pos.X + c.reach) / CELL) do
				for z = math.floor((c.pos.Z - c.reach) / CELL), math.floor((c.pos.Z + c.reach) / CELL) do
					local k = x * 100000 + z
					grid[k] = grid[k] or {}
					table.insert(grid[k], c)
				end
			end
		end
	end

	-- keep the part of a polygon with (p - origin):Dot(axis) <= limit
	local function clip(poly, origin, axis, limit)
		local out = {}
		for i, p in poly do
			local q = poly[i % #poly + 1]
			local dp, dq = (p - origin):Dot(axis) - limit, (q - origin):Dot(axis) - limit
			if dp <= 0 then
				table.insert(out, p)
			end
			if (dp < 0 and dq > 0) or (dp > 0 and dq < 0) then
				table.insert(out, p:Lerp(q, dp / (dp - dq)))
			end
		end
		return out
	end
	-- exact highest point of triangle abc inside the collider's footprint (a round collider counts as its square)
	local function take(col, a, b, c)
		local poly = clip({ a, b, c }, col.pos, col.u, col.hu + 0.15)
		poly = clip(poly, col.pos, -col.u, col.hu + 0.15)
		poly = clip(poly, col.pos, col.w, col.hw + 0.15)
		poly = clip(poly, col.pos, -col.w, col.hw + 0.15)
		for _, p in poly do
			local h = p.Y - col.ground
			if h >= 0.3 and h <= 16 and (not col.seen or h > col.seen) then
				col.seen = h
				col.tall = h > MAX_STAND
			end
		end
	end

	local parts, missing = 0, 0
	local slice = os.clock()
	for _, d in workspace.Map:GetDescendants() do
		if not (d:IsA("MeshPart") and d.Transparency < 1) then
			continue
		end
		local reach = d.Size.Magnitude / 2
		local near = false
		for x = math.floor((d.Position.X - reach) / CELL), math.floor((d.Position.X + reach) / CELL) do
			for z = math.floor((d.Position.Z - reach) / CELL), math.floor((d.Position.Z + reach) / CELL) do
				if grid[x * 100000 + z] then
					near = true
					break
				end
			end
			if near then
				break
			end
		end
		if not near then
			continue
		end
		local mesh = meshOf(d)
		if not mesh then
			missing += 1
			continue
		end
		parts += 1
		local scale = d.Size / mesh.extent
		local cf = d.CFrame
		for _, t in mesh.tris do
			local a = cf:PointToWorldSpace((t[1] - mesh.centre) * scale)
			local b = cf:PointToWorldSpace((t[2] - mesh.centre) * scale)
			local c = cf:PointToWorldSpace((t[3] - mesh.centre) * scale)
			local lo, hi = a:Min(b):Min(c), a:Max(b):Max(c)
			local x0, x1 = math.floor(lo.X / CELL), math.floor(hi.X / CELL)
			local z0, z1 = math.floor(lo.Z / CELL), math.floor(hi.Z / CELL)
			if x1 - x0 > 12 or z1 - z0 > 12 then
				continue
			end
			for x = x0, x1 do
				for z = z0, z1 do
					for _, col in grid[x * 100000 + z] or {} do
						if not col.tall and hi.Y - col.ground > 0.3 and (not col.seen or hi.Y - col.ground > col.seen)
							and lo.X <= col.pos.X + col.reach and hi.X >= col.pos.X - col.reach
							and lo.Z <= col.pos.Z + col.reach and hi.Z >= col.pos.Z - col.reach then
							take(col, a, b, c)
						end
					end
				end
			end
			if os.clock() - slice > 0.05 then
				task.wait()
				slice = os.clock()
			end
		end
	end

	local changed, tall, empty, names = 0, 0, 0, {}
	for _, c in cols do
		if c.tall then
			tall += 1
		elseif not c.seen or c.seen < 0.6 then
			empty += 1 -- nothing visible here: a boundary, leave it
		else
			changed += 1
			local key = c.part.Name
			if key == "Col" or key == "Collider" then
				key = c.part.Parent.Name
			end
			names[key] = (names[key] or 0) + 1
			if apply then
				local part = c.part
				if part:GetAttribute("OrigSize") == nil then
					part:SetAttribute("OrigSize", part.Size)
					part:SetAttribute("OrigCFrame", part.CFrame)
				end
				local cut = c.top - (c.ground + c.seen)
				local cf = part.CFrame
				local size = part.Size
				local ax = { math.abs(cf.RightVector.Y), math.abs(cf.UpVector.Y), math.abs(cf.LookVector.Y) }
				if ax[1] > ax[2] and ax[1] > ax[3] then
					size -= Vector3.new(cut, 0, 0)
				elseif ax[3] > ax[2] then
					size -= Vector3.new(0, 0, cut)
				else
					size -= Vector3.new(0, cut, 0)
				end
				part.Size = size
				part.CFrame = cf - Vector3.new(0, cut / 2, 0)
			end
		end
	end
	local list = {}
	for k, v in names do
		table.insert(list, k .. " x" .. v)
	end
	table.sort(list)
	return string.format("%s: %d walls checked, %d low -> %s, %d tall kept, %d without mesh kept, meshes %d (unreadable %d)\n  %s",
		floorName, #cols, changed, apply and "cut" or "would cut", tall, empty, parts, missing, table.concat(list, ", "))
end

function M.Restore(floorName)
	local n = 0
	for _, d in workspace.Map[floorName]:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("OrigSize") then
			d.Size = d:GetAttribute("OrigSize")
			d.CFrame = d:GetAttribute("OrigCFrame")
			d:SetAttribute("OrigSize", nil)
			d:SetAttribute("OrigCFrame", nil)
			n += 1
		end
	end
	return n
end

return M
