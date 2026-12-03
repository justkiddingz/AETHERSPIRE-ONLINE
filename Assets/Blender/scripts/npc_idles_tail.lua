
-- ===== parsing + sampling (hand-written tail, appended by town_npc_idles.py) =====
NpcIdles.Data = {}
for kind, raw in pairs(RAW) do
	local keys = {}
	for line in string.gmatch(raw.keys, "[^\n]+") do
		local pose = {}
		local j = 0
		for part in string.gmatch(line, "[^|]+") do
			j += 1
			local v = {}
			for n in string.gmatch(part, "[^,]+") do
				table.insert(v, tonumber(n) :: number)
			end
			if j == 1 then
				pose.Root = CFrame.new(v[1], v[2], v[3]) * A(v[4], v[5], v[6])
			else
				pose[JOINT_ORDER[j]] = A(v[1], v[2], v[3])
			end
		end
		table.insert(keys, pose)
	end
	NpcIdles.Data[kind] = { Length = raw.length, Keys = keys }
end

function NpcIdles.Has(kind: string): boolean
	return NpcIdles.Data[kind] ~= nil
end

-- pose { joint = CFrame } of idle `kind` at `clock` seconds (loops)
function NpcIdles.PoseAt(kind: string, clock: number): { [string]: CFrame }
	local d = NpcIdles.Data[kind]
	local n = #d.Keys - 1
	local f = (clock % d.Length) / d.Length * n
	local i = math.floor(f)
	local a = d.Keys[i + 1]
	local b = d.Keys[math.min(i + 2, n + 1)]
	local k = f - i
	local out = {}
	for joint, cf in pairs(a) do
		out[joint] = cf:Lerp(b[joint], k)
	end
	return out
end

-- part frames relative to the HumanoidRootPart for a pose (nil = rest pose)
function NpcIdles.FK(pose: { [string]: CFrame }?): { [string]: CFrame }
	local W: { [string]: CFrame } = { HRP = CFrame.identity }
	for _, j in ipairs(NpcIdles.Joints) do
		local t = pose and pose[j[1]] or CFrame.identity
		W[j[3]] = W[j[2]] * CFrame.new(j[4]) * t * CFrame.new(j[5]):Inverse()
	end
	return W
end

return NpcIdles
