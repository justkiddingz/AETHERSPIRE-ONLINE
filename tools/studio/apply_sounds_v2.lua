-- Put sounds v2 into Shared.Config. Run once in Studio EDIT mode on the CLOUD place, then save_place.
-- Then rebuild the loading list in a SEPARATE call (~80 s): require(game.ServerStorage.PreloadListBuilder:Clone()).Build()
local ids = { SwordShield="111200569469562", Spear="117441326196689", Daggers="124048967403777", Bow="123722323468548", Greatsword="136859702828148", Staff="94881463327840", Grimoire="88716232600126" }
local data = "BastionSlam_Skill,0.1,2.7;Consecration_Skill,3.3,2.5;GuardedRetreat_Skill,6.3,1.1;HoldTheLine_Skill,7.9,1.6;RadiantSmite_Skill,10,2.1;SanctifiedCleave_Skill,12.6,1.8;ShieldBash_Skill,14.9,1.6;ShieldCharge_Skill,17,1.55;SwordShield_Bash,19.05,0.8;SwordShield_Slash1,20.35,0.6;SwordShield_Slash2,21.45,0.6;CycloneSweep_Skill,0.1,2;GaleLunge_Skill,2.6,1.5;GaleWall_Skill,4.6,1.6;PinningThrust_Skill,6.7,1.8;RazorGale_Skill,9,1.8;RendingFlurry_Skill,11.3,2.1;Skyfall_Skill,13.9,2.2;Spear_Thrust1,16.6,0.6;Spear_Thrust2,17.7,0.6;Spear_Thrust3,18.8,0.8;WindVault_Skill,20.1,0.85;Dagger_Slash1,0.1,0.32;Dagger_Slash2,0.92,0.32;Dagger_Slash3,1.74,0.32;DancingBlades_Skill,2.56,2;FadeStep_Skill,5.06,0.9;Hemorrhage_Skill,6.46,2.1;NerveStrike_Skill,9.06,1.8;ShadowStab_Skill,11.36,1.6;SmokeVeil_Skill,13.46,1.4;UmbralFlash_Skill,15.36,2.2;VenomCyclone_Skill,18.06,2.2;ArrowRain_Skill,0.1,2.7;BarbedVolley_Skill,3.3,1.8;Bow_Shot1,5.6,0.6;Bow_Shot2,6.7,0.6;Bow_Shot3,7.8,0.6;EvasiveRoll_Skill,8.9,0.9;MirageStep_Skill,10.3,1.1;PinningShot_Skill,11.9,1.5;SerratedArrow_Skill,13.9,1.4;ShockwaveArrow_Skill,15.8,1.6;SomersaultVolley_Skill,17.9,1.2;CinderCleave_Skill,0.1,1.6;FlameWave_Skill,2.2,1.6;GreatParry_Counter,4.3,1.4;GreatParry_Skill,6.2,1.5;Greatsword_Chop,8.2,1;Greatsword_Slam,9.7,1.6;Greatsword_Sweep,11.8,1;LeapSlam_Skill,13.3,2;MagmaCrusher_Skill,15.8,1.8;PowerSlash_Skill,18.1,2.9;SanguineBulwark_Skill,21.5,1.6;SearingUppercut_Skill,23.6,2.2;AetherOrb_Skill,0.1,2.1;ArcaneComet_Skill,2.7,2.3;BlinkAway_Skill,5.5,0.9;Blizzard_Skill,6.9,2.6;FrostBarrier_Skill,10,1.4;GlacialSlam_Skill,11.9,1.7;IceShackle_Skill,14.1,1.7;RimeNeedle_Skill,16.3,1.6;Staff_OrbBig,18.4,1.1;Staff_OrbCurve,20,0.85;Staff_OrbLight,21.35,0.8;DevouringMire_Skill,0.1,2.3;GiantsEmbrace_Skill,2.9,1.5;GiantsFist_Skill,4.9,2;GnawingShade_Skill,7.4,1.4;Grimoire_Cast1,9.3,0.65;Grimoire_Cast2,10.45,0.65;Grimoire_Cast3,11.6,1;NightClap_Skill,13.1,1.7;ShadowBind_Skill,15.3,1.8;ShadowSwap_Skill,17.6,1.8;UmbralVeil_Skill,19.9,1.4"
local reg = {}
for k, s, l in data:gmatch("([%w_]+),([%d%.]+),([%d%.]+)") do reg[k] = { s, l } end
local C = game.ReplicatedStorage.Shared.Config
local src = C.Source:gsub("
", "
")
local n = 0
src = src:gsub('{ "([%w_]+)", "(%a+)", ([%d%.]+), ([%d%.]+), ([%d%.]+) },', function(k, w, s, l, v)
	local r = reg[k]
	if not r then return nil end
	n += 1
	return string.format('{ "%s", "%s", %s, %s, %s },', k, w, r[1], r[2], v)
end)
assert(n == 78, "rows " .. n)
local old = { SwordShield="111751527858685", Spear="87066169733542", Daggers="79151719973789", Bow="93987623977071", Greatsword="82853111044266", Staff="83188538510263", Grimoire="88146881149593" }
for w, id in pairs(ids) do
	src = src:gsub(old[w], id)
	assert(src:find(id, 1, true), "id missing " .. w)
end
assert(loadstring(src))
game:GetService("ScriptEditorService"):UpdateSourceAsync(C, function() return src end)
return "sounds v2 applied"
