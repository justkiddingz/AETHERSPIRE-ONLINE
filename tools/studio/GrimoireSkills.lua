-- Soul GRIMOIRE SKILLS (Summoner, server side, user 2026-12-07). Installed by SkillService (env = its local helpers), same shape as StaffSkills.
-- Roster: docs/claude-memory/project-grimoire-skill-roster.md. Moves: Shared.GrimoireSkillMoves. Visuals: StarterPlayerScripts.GrimoireSkillClient.
-- Mage rules (cast bar, movement lock, stun cancels, MP + cooldown on success) live in SkillService. Attacks are multi-beat: HitTimes + HitShares
-- split the damage; the client plays the whole shadow choreography from one "GrmShow" event fired at the start of the release.
return function(env)
	local handlers, canCast = env.handlers, env.canCast
	local Config, Enemies, PlayerService, Remotes = env.Config, env.Enemies, env.PlayerService, env.Remotes
	local alive, pickTarget, reachOf, aimDir, skillDamage, hitFlash, flat, castTargets =
		env.alive, env.pickTarget, env.reachOf, env.aimDir, env.skillDamage, env.hitFlash, env.flat, env.castTargets
	local castPoints, releaseHooks = env.castPoints, env.releaseHooks
	local Nearby = require(script.Parent.Nearby)

	local function now(): number
		return workspace:GetServerTimeNow()
	end
	local function dotDps(player: Player, skill): number
		return Config.Weapons[skill.Weapon].Damage * (skill.DotDamage or 0) * PlayerService.DamageMultiplier(player)
	end
	local function inRadius(e, model: Model, origin: Vector3, radius: number): boolean
		local d = flat(e.Root.Position - origin).Magnitude - (model:GetAttribute("Radius") or 1.5)
		return d <= radius and math.abs(e.Root.Position.Y - origin.Y) <= Config.Combat.HitHeight + 4
	end
	local function show(player: Player, skill, root: BasePart, extra: any)
		extra.id = skill.Id
		Nearby.Fire(Remotes.SkillFX, player, "GrmShow", root.Position, flat(root.CFrame.LookVector), extra)
	end

	-- ===== single target: Shadow Swap (warp), Gnawing Shade (DoT), Shadow Bind (stun)
	local function needTarget(player: Player, skill, root: BasePart)
		local model = pickTarget(player, root, skill.Range)
		if not alive(model) then
			castTargets[player] = nil
			PlayerService.Notify(player, "Out of range", Color3.fromRGB(255, 160, 120))
			Remotes.SkillFX:FireClient(player, player, skill.Id .. "CastCancel", nil, nil, { Why = "range" })
			return false
		end
		castTargets[player] = model
		return true
	end
	local function singleStart(player: Player, skill, root: BasePart)
		local model = castTargets[player]
		local e = alive(model)
		show(player, skill, root, { target = e and model or nil, at = e and e.Root.Position or (root.Position + aimDir(player, root) * 12) })
	end
	local function single(player: Player, skill, root: BasePart, hit: number?)
		local i = hit or 1
		local model = castTargets[player]
		local e = alive(model)
		if e and reachOf(model :: Model, root) <= skill.Range + 8 then
			Enemies.Damage(model :: Model, player, skillDamage(player, skill, skill.HitShares[i]))
			hitFlash(model :: Model)
			if i == 1 and skill.StunDuration then
				Enemies.Stun(model :: Model, skill.StunDuration)
			end
			if i == 1 and skill.DotStatus then
				Enemies.Dot(model :: Model, player, skill.DotStatus, dotDps(player, skill), skill.DotTime)
			end
		end
		return true
	end
	for _, id in ipairs({ "ShadowSwap", "GnawingShade", "ShadowBind" }) do
		canCast[id] = needTarget
		handlers[id] = single
		releaseHooks[id] = singleStart
	end

	-- Shadow Swap warps the caster next to the target as the release begins (mages warp, they never dash)
	releaseHooks.ShadowSwap = function(player: Player, skill, root: BasePart)
		local model = castTargets[player]
		local e = alive(model)
		if not (e and reachOf(model :: Model, root) <= skill.WarpRange + 2) then
			singleStart(player, skill, root)
			return
		end
		local from = root.Position
		local tpos = e.Root.Position
		local away = flat(from - tpos)
		away = away.Magnitude > 0.5 and away.Unit or -flat(root.CFrame.LookVector)
		local land = tpos + away * (skill.WarpStop + (model:GetAttribute("Radius") or 1.5))
		local rp = RaycastParams.new()
		rp.FilterType = Enum.RaycastFilterType.Exclude
		local ex = { workspace:FindFirstChild("Enemies") }
		for _, p in ipairs(game:GetService("Players"):GetPlayers()) do
			if p.Character then
				table.insert(ex, p.Character)
			end
		end
		rp.FilterDescendantsInstances = ex
		local function groundY(p: Vector3, fallback: number): number
			local r = workspace:Raycast(p + Vector3.new(0, 8, 0), Vector3.new(0, -40, 0), rp)
			return r and r.Position.Y or fallback
		end
		local dest = Vector3.new(land.X, groundY(land, from.Y - 3) + (from.Y - groundY(from, from.Y - 3)), land.Z)
		require(script.Parent.GateService).NoteTeleport(player, 1.5)
		if player.Character then
			player.Character:PivotTo(CFrame.lookAt(dest, Vector3.new(tpos.X, dest.Y, tpos.Z)))
		end
		show(player, skill, root, { target = model, at = tpos, from = from, to = dest })
	end

	-- ===== placed circles: Giant's Fist (3 smashes), Devouring Mire (DoT), Night Clap (stun on the clap)
	local function placedStart(player: Player, skill, root: BasePart)
		local centre = castPoints[player] or (root.Position + aimDir(player, root) * 15)
		castPoints[player] = centre
		show(player, skill, root, { at = centre, radius = skill.Radius })
	end
	local function placed(player: Player, skill, root: BasePart, hit: number?)
		local i = hit or 1
		local centre = castPoints[player]
		if not centre then
			return true
		end
		for _, model in ipairs(workspace.Enemies:GetChildren()) do
			local e = alive(model)
			if e and not (e.CanBeTargeted and not e.CanBeTargeted(player)) and inRadius(e, model, centre, skill.Radius) then
				Enemies.Damage(model, player, skillDamage(player, skill, skill.HitShares[i]))
				hitFlash(model)
				if skill.StunDuration and i == (skill.StunAt or 1) then
					Enemies.Stun(model, skill.StunDuration)
				end
				if skill.DotStatus and i == 1 then
					Enemies.Dot(model, player, skill.DotStatus, dotDps(player, skill), skill.DotTime)
				end
			end
		end
		env.DebugDraw.Circle(centre, skill.Radius)
		return true
	end
	for _, id in ipairs({ "GiantsFist", "DevouringMire", "NightClap" }) do
		handlers[id] = placed
		releaseHooks[id] = placedStart
	end

	-- ===== buffs. targetsFor = who receives it (the caster now; Soul Harvest goes to the PARTY within 30 studs once parties exist)
	local function targetsFor(player: Player): { Player }
		return { player }
	end
	local function fx(player: Player, skill, root: BasePart, extra: any?)
		Nearby.Fire(Remotes.SkillFX, player, skill.Id, root.Position, flat(root.CFrame.LookVector), extra or { duration = skill.Duration })
	end
	handlers.DarkPact = function(player: Player, skill, root: BasePart)
		player:SetAttribute("Buff_MagicDmg", skill.MagicDmgBonus)
		player:SetAttribute("Buff_MagicDmgUntil", now() + skill.Duration)
		player:SetAttribute("GrmPactUntil", now() + skill.Duration)
		fx(player, skill, root)
		return true
	end
	handlers.TwinShade = function(player: Player, skill, root: BasePart)
		player:SetAttribute("GrmTwinUntil", now() + skill.Duration)
		fx(player, skill, root)
		return true
	end
	handlers.SoulHarvest = function(player: Player, skill, root: BasePart)
		for _, p in ipairs(targetsFor(player)) do
			p:SetAttribute("Buff_MPRegen", skill.MPRegenMult)
			p:SetAttribute("Buff_MPRegenUntil", now() + skill.Duration)
			p:SetAttribute("Lifesteal", skill.Lifesteal)
			p:SetAttribute("LifestealUntil", now() + skill.Duration)
			p:SetAttribute("GrmHarvestUntil", now() + skill.Duration)
		end
		fx(player, skill, root)
		return true
	end
	-- Twin Shade: every direct hit of the owner is repeated by the small shadow for EchoShare of the damage (DoT ticks and echoes are not repeated)
	local damage = Enemies.Damage
	Enemies.Damage = function(model: Model, player: Player, amount: number, kind: string?): boolean
		local done = damage(model, player, amount, kind)
		local skill = Config.Skills.TwinShade
		if kind == nil and skill and player:GetAttribute("Weapon") == "Grimoire" and now() < (player:GetAttribute("GrmTwinUntil") or 0) then
			task.delay(skill.EchoDelay, function()
				local e = alive(model)
				if e then
					local at = e.Root.Position
					damage(model, player, amount * skill.EchoShare, "Normal")
					Nearby.Fire(Remotes.SkillFX, player, "GrmEcho", at, nil, { target = model })
				end
			end)
		end
		return done
	end

	-- ===== defense: Giant's Embrace = shield of ShieldPct x MAX MP; Umbral Veil = dodge value (not invulnerability)
	handlers.GiantsEmbrace = function(player: Player, skill, root: BasePart)
		PlayerService.AddShield(player, (player:GetAttribute("MaxMP") or 0) * skill.ShieldPct, skill.ShieldTime)
		fx(player, skill, root, { duration = skill.ShieldTime })
		return true
	end
	handlers.UmbralVeil = function(player: Player, skill, root: BasePart)
		player:SetAttribute("EvadeChance", skill.EvadeChance)
		player:SetAttribute("EvadeUntil", now() + skill.IFrames)
		player:SetAttribute("InvulnUntil", now() + skill.IFrames) -- buff bar icon (BuffBarClient)
		player:SetAttribute("InvulnSkill", skill.Id)
		fx(player, skill, root, { duration = skill.IFrames })
		return true
	end
end
