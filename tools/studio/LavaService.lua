-- LavaService (user 2026-12-07): standing in Terrain lava (CrackedLava) costs Config.Lava.Percent of max HP
-- every Config.Lava.Interval seconds. Works on any floor: it only looks at what is under the character's feet,
-- so stone bridges and jumping over the lava are safe. DEF / dodge / shields do not apply.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local Nearby = require(script.Parent.Nearby)

local LavaService = {}
local CHECK = 0.2
local nextHurt: { [Player]: number } = {}

local function onLava(char: Model, root: BasePart, hum: Humanoid): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { char }
	params.RespectCanCollide = true
	local feet = hum.HipHeight + root.Size.Y / 2 -- also right while mounted (HipHeight is raised)
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -(feet + 1.2), 0), params)
	return hit ~= nil and hit.Instance == workspace.Terrain and hit.Material == Enum.Material.CrackedLava
end

local function check(player: Player, now: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and root and hum) or hum.Health <= 0 or player:GetAttribute("DevInfinite") == true then
		return
	end
	if now < (nextHurt[player] or 0) or not onLava(char, root, hum) then
		return
	end
	nextHurt[player] = now + Config.Lava.Interval
	local amount = math.max(1, math.ceil(hum.MaxHealth * Config.Lava.Percent))
	player:SetAttribute("LastCombat", workspace:GetServerTimeNow())
	hum:TakeDamage(amount)
	Nearby.Fire(Remotes.DamageNumber, root.Position + Vector3.new(0, 3, 0), amount, "PlayerHurt")
end

function LavaService.Init()
	Players.PlayerRemoving:Connect(function(player)
		nextHurt[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(CHECK)
			local now = os.clock()
			for _, player in Players:GetPlayers() do
				check(player, now)
			end
		end
	end)
end

return LavaService
