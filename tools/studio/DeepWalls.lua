-- DeepWalls (user 2026-12-07: "every invisible wall must start deeper in the ground" - you could wade under the Floor 4
-- boundary through the stream). Pushes the bottom of every boundary wall 40 studs down, keeping its top.
-- ServerStorage.WorldGen.DeepWalls; require(it:Clone()).Apply() after building or adding any boundary wall.
-- Skipped on purpose: sky walls above gates (attribute GateSky): lower ones would block players who may pass.
local DEPTH = 40
local M = {}

local NAMES = { InvisibleWall = true, Rail = true, PassWall = true, CaveWall = true, MouthSide = true, Wall8m_Col = true,
	WaterGate_Col = true }

function M.Apply()
	local n = 0
	for _, p in workspace.Map:GetDescendants() do
		if p:IsA("BasePart") and NAMES[p.Name] and p.CanCollide and p.Transparency >= 0.95 and not p:GetAttribute("GateSky")
			and not p:GetAttribute("DeepWall") and math.abs(p.CFrame.UpVector.Y) > 0.99 then
			p.Size = p.Size + Vector3.new(0, DEPTH, 0)
			p.CFrame = p.CFrame - Vector3.new(0, DEPTH / 2, 0)
			p:SetAttribute("DeepWall", true)
			n += 1
		end
	end
	return n
end

return M
