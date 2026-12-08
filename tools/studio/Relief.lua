-- Relief: the ONE height rule for floor terrain (user 2026-12-07: every floor must have clear height differences,
-- same standard). Lives in the place as ServerStorage.WorldGen.Relief; floor builders require it.
-- o = { base, amp, sx, sz,
--       soft(x, z) -> 0..1   wide fade of the hills towards roads / water / floor ends,
--       hard(x, z) -> 0..1   what must stay exactly level (road surface, water banks, bridge ends),
--       fixed = { {x, z, r} } level at base height (camp, bridges, lava pools),
--       plateaus = { {x, z, r} } level at THEIR OWN height (monster camps, structures) -> terraces }
local function sstep(a, b, x)
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

return function(o)
	local base, amp = o.base, o.amp or 9
	local function fixedMask(x, z, fade)
		local m = 1
		for _, f in o.fixed do
			local dx, dz = x - f[1], z - f[2]
			local far = f[3] + fade
			if math.abs(dx) < far and math.abs(dz) < far then
				m = math.min(m, sstep(f[3], far, math.sqrt(dx * dx + dz * dz)))
			end
		end
		return m
	end
	local function rough(x, z)
		local n = math.noise(x / 62 + o.sx, z / 54 + o.sz, 0.5) + 0.45 * math.noise(x / 27 + o.sz, z / 29 + o.sx, 2.2)
		return base + amp * sstep(-0.46, 0.26, n) * o.soft(x, z) * fixedMask(x, z, 16)
	end
	local plats = {}
	for _, p in o.plateaus do
		table.insert(plats, { p[1], p[2], p[3], rough(p[1], p[2]) })
	end
	return function(x, z)
		local h = rough(x, z)
		for _, p in plats do
			local dx, dz = x - p[1], z - p[2]
			local far = p[3] + 18
			if math.abs(dx) < far and math.abs(dz) < far then
				h += (p[4] - h) * (1 - sstep(p[3], far, math.sqrt(dx * dx + dz * dz)))
			end
		end
		return base + (h - base) * math.min(o.hard(x, z), fixedMask(x, z, 14))
	end
end
