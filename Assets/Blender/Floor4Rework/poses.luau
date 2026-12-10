local RIG = {}
RIG.F4Yetling = {
	Legs = { { 0, 0, 0.9 } },
	Body = { { 0, 0.05, 0.9 } },
	Head = { { 0, -0.02, 1.52 }, "Body" },
	ArmL = { { -0.26, 0, 1.45 }, "Body" },
	ArmR = { { 0.26, 0, 1.45 }, "Body" },
	Chain = { { 0.5, -0.3, 0.7 }, "Body" },
}
RIG.F4Frostquill = {
	Bar = { { 0, 0, 3.0 } },
	Strings = { { 0, 0, 3.0 } },
	Body = { { 0, 0, 1.5 } },
	Head = { { 0, 0, 1.9 }, "Body" },
	ArmL = { { -0.28, 0, 1.72 }, "Body" },
	ArmR = { { 0.28, 0, 1.72 }, "Body" },
	LegL = { { -0.12, 0, 1.1 }, "Body" },
	LegR = { { 0.12, 0, 1.1 }, "Body" },
	Needles = { { 0, -0.2, 1.4 } },
}
RIG.F4RimeElk = {
	Wheels = { { 0, 0, 0.55 } },
	Cart = { { 0, 0.05, 0.7 } },
	Ram = { { 0, 0.3, 1.25 }, "Cart" },
	Rider = { { 0, 0.9, 1.5 }, "Cart" },
	Banner = { { 0, 1.25, 1.3 }, "Cart" },
}
RIG.F4RimeWraith = {
	Legs = { { 0, 0, 0.62 } },
	Frame = { { 0, 0, 0.62 } },
	Glass = { { 0, 0, 1.55 }, "Frame" },
	Hands = { { 0, -0.05, 1.3 }, "Frame" },
	Snowball = { { 0, -0.95, 1.45 }, "Frame" },
}
RIG.F4Shardback = {
	Wheel = { { 0, 0, 0.0 } },
	Body = { { 0, 0, 1.6 }, "Wheel" },
	Chains = { { 0, 0, 1.1 }, "Wheel" },
}
RIG.F4GlacierBrute = {
	Legs = { { 0, 0.1, 1.7 } },
	Body = { { 0, 0.25, 1.8 } },
	Creel = { { 0, 0.82, 2.3 }, "Body" },
	Head = { { 0, -0.1, 3.3 }, "Body" },
	ArmL = { { -0.5, 0.1, 2.9 }, "Body" },
	ArmR = { { 0.5, 0.1, 2.9 }, "Body" },
	Sling = { { 0.9, -0.2, 3.7 }, "ArmR" },
}
local POSE = {}
function POSE.F4Yetling(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (7 * sin((w + 0.6))), 0, (9 * sin(w)) })
		r.ArmL = T(nil, { (6 * sin((w + 1))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin((w + 2))), 0, ((-3) * sin(w)) })
		r.Chain = T(nil, { (3 * sin((w + 2))), (2 * sin(w)), 0 })
		r.Legs = T(nil, { 0, 0, (1.5 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local p = {}
		p.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		p.Body = T(nil, { (4 + (2 * sin((w * 2)))), 0, (4 * sin(w)) })
		p.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		p.ArmL = T(nil, { ((-22) * sin(w)), 0, 4 })
		p.ArmR = T(nil, { (22 * sin(w)), 0, (-4) })
		p.Chain = T(nil, { (8 * sin((w * 2))), (5 * sin(w)), 0 })
		p.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return p
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (30 * d) })
		r.Chain = T(nil, { (30 * d), 0, 0 })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local up = k(t, { 0, 0, 0.3, 1, 0.42, 1, 0.52, 0, 0.7, 0.1, 1, 0 })
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.52, (-0.5), 0.7, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.42, (-16), 0.54, 26, 0.74, 8, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.54, 18, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 160, 0.54, (-70), 0.74, (-30), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-50), 1, 0 }), 0, 0 })
	r.Chain = T(nil, { k(t, { 0, 0, 0.3, 90, 0.44, 100, 0.54, (-62), 0.62, (-40), 0.8, 0, 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F4Frostquill(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (6 * sin((step(t, 8) * TAU))) })
		r.Head = T(nil, { (10 * sin((((step((t * 3), 6) * TAU) / 3) + 1))), 0, (22 * sin((step(t, 12) * TAU))) })
		r.ArmL = T(nil, { (8 * sin(((w * 2) + 1))), 0, ((-10) * sin((w * 2))) })
		r.ArmR = T(nil, { (8 * sin((w * 2))), 0, (10 * sin(((w * 2) + 1))) })
		r.Needles = T(nil, { 0, 0, (360 * t) })
		r.LegL = T(nil, { (10 * sin((w * 2))), 0, (3 * sin(w)) })
		r.LegR = T(nil, { (10 * sin(((w * 2) + 1.4))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.06 * abs(sin((w * 2)))) })
		r.Bar = T(nil, { 0, 0, (6 * sin(w)) })
		r.Body = T(nil, { 5, 0, (5 * sin((w * 2))) })
		r.Head = T(nil, { 0, 0, (14 * sin(((w * 2) + 1))) })
		r.ArmL = T(nil, { ((-30) * sin(w)), 0, (-10) })
		r.ArmR = T(nil, { (30 * sin(w)), 0, 10 })
		r.LegL = T(nil, { ((-32) * sin(w)), 0, 0 })
		r.LegR = T(nil, { (32 * sin(w)), 0, 0 })
		r.Needles = T(nil, { 0, 0, (360 * t) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.7) * d) })
		r.Bar = T({ 0, 0, (0.3 * d) }, { (30 * d), 0, (40 * d) })
		r.Body = T(nil, { (60 * d), 0, (20 * d) })
		r.Head = T(nil, { (40 * d), 0, (40 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-60) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (60 * d) })
		r.LegL = T(nil, { (20 * d), 0, ((-10) * d) })
		r.LegR = T(nil, { ((-30) * d), 0, (20 * d) })
		r.Needles = T(nil, { 0, 0, (200 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.2, 0.5, 0, 1, 0 }) })
	r.Bar = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-22), 0.75, 4, 1, 0 }), 0, 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-22), 0.76, 0, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-120), 0.75, (-60), 1, 0 }), 0, (-12) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-120), 0.75, (-60), 1, 0 }), 0, 12 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-10), 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 20, 0.5, (-10), 1, 0 }), 0, 0 })
	r.Needles = T(nil, { 0, 0, ((360 * t) * 3) }, (1 + (0.3 * arc(t, 0.3, 0.6))))
	return r
end
function POSE.F4RimeElk(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Cart = T({ 0, 0, (0.012 * sin((w * 4))) }, { (0.8 * sin((w * 2))), (0.8 * sin(w)), 0 })
		r.Ram = T(nil, { (2.5 * sin(((w * 2) + 1))), 0, (1.2 * sin(w)) })
		r.Rider = T(nil, { (2 * sin((w * 2))), 0, (6 * sin((w + 0.5))) }, sq((0.01 * sin((w * 2)))))
		r.Banner = T(nil, { (6 * sin(((w * 2) + 1))), (5 * sin((w * 3))), (8 * sin((w + 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Cart = T({ 0, 0, (0.03 * abs(sin((w * 4)))) }, { (1.5 * sin((w * 4))), (1.5 * sin((w * 2))), 0 })
		r.Ram = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Rider = T(nil, { (3 * sin(((w * 4) + 1))), 0, (5 * sin(w)) })
		r.Banner = T(nil, { (8 * sin(((w * 2) + 1))), (6 * sin((w * 3))), (10 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Cart = T(nil, { ((-10) * d), (55 * d), 0 })
		r.Ram = T(nil, { (25 * d), 0, (20 * d) })
		r.Rider = T({ 0, 0, (0.2 * d) }, { (60 * d), 0, (40 * d) })
		r.Banner = T(nil, { (70 * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.6, 0.5, 0.7, 0.58, (-1.2), 0.78, (-1.0), 1, 0 }), 0 })
	r.Cart = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, 8, 0.58, (-6), 0.8, 0, 1, 0 }), 0, 0 })
	r.Ram = T(nil, { k(t, { 0, 0, 0.3, 10, 0.5, 12, 0.58, (-14), 0.8, 0, 1, 0 }), 0, 0 })
	r.Rider = T(nil, { k(t, { 0, 0, 0.3, 12, 0.5, 14, 0.58, (-22), 0.8, 0, 1, 0 }), 0, 0 })
	r.Banner = T(nil, { k(t, { 0, 0, 0.5, 10, 0.62, (-40), 1, 0 }), 0, (10 * sin((w * 3))) })
	return r
end
function POSE.F4RimeWraith(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Frame = T({ 0, 0, (0.01 * sin((w * 4))) }, { (1.5 * sin((w * 2))), (3 * sin(w)), 0 })
		r.Glass = T(nil, nil, { 1, (1 + (0.01 * sin((w * 3)))), (1 + (0.015 * sin((w * 2)))) })
		r.Hands = T({ 0, ((-0.04) * sin((w * 2))), (0.04 * sin(((w * 2) + 1))) }, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Snowball = T({ 0, 0, (0.06 * sin(((w * 2) + 1))) }, nil, (1 + (0.05 * sin((w * 4)))))
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * sin((w * 2))) })
		r.Frame = T(nil, { 4, (3 * sin(w)), (4 * sin(w)) })
		r.Glass = T(nil, nil, { 1, (1 + (0.01 * sin((w * 3)))), 1 })
		r.Legs = T(nil, { 0, 0, (8 * sin((w * 2))) })
		r.Hands = T(nil, { (10 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Snowball = T({ 0, 0, (0.04 * sin((w * 4))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Frame = T(nil, { (70 * d), 0, (15 * d) })
		r.Glass = T(nil, nil, { 1, 1, (1 - (0.7 * d)) })
		r.Legs = T(nil, { 0, 0, (20 * d) })
		r.Hands = T(nil, { ((-50) * d), 0, (30 * d) })
		r.Snowball = T(nil, nil, (1 - (0.9 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.25), 1, 0 }), 0 })
	r.Frame = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.76, 0, 1, 0 }), 0, 0 })
	r.Glass = T(nil, nil, { 1, 1, 1 })
	r.Hands = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.5, (-0.5), 0.76, (-0.1), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.5, 0.15, 1, 0 }) }, { k(t, { 0, 0, 0.3, 30, 0.5, (-50), 1, 0 }), 0, 0 })
	r.Snowball = T({ 0, k(t, { 0, 0, 0.3, 0.45, 0.5, (-0.7), 0.52, (-0.7), 1, 0 }), 0 }, nil, k(t, { 0, 1, 0.3, 1.15, 0.5, 1.2, 0.52, 0.05, 0.8, 0.05, 1, 1 }))
	return r
end
function POSE.F4Shardback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Wheel = T(nil, { (1.5 * sin((w * 2))), 0, (2.5 * sin(w)) })
		r.Body = T(nil, { (5 * sin((w + 0.5))), 0, (4 * sin((w * 2))) })
		r.Chains = T(nil, { (3 * sin(((w * 2) + 1))), 0, (5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Wheel = T(nil, { (3 * sin((w * 2))), (6 * sin(w)), (8 * sin(w)) })
		r.Body = T(nil, { 6, 0, (6 * sin((w * 2))) })
		r.Chains = T(nil, { (10 * sin((w * 2))), 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Wheel = T(nil, { (70 * d), (15 * d), 0 })
		r.Body = T(nil, { (30 * d), 0, (20 * d) })
		r.Chains = T(nil, { ((-40) * d), 0, (30 * d) })
		return r
	end
	local spin = k(t, { 0, 0, 0.3, (-40), 0.55, 540, 0.8, 720, 1, 720 })
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.55, (-1.1), 0.8, (-0.8), 1, 0 }), 0 })
	r.Wheel = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.55, 12, 1, 0 }), 0, spin })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 16, 0.55, (-10), 1, 0 }), 0, 0 })
	r.Chains = T(nil, { k(t, { 0, 0, 0.3, 20, 0.55, (-30), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4GlacierBrute(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Legs = T(nil, { 0, 0, (0.8 * sin(w)) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Creel = T(nil, { (2 * sin(((w * 2) + 1))), 0, (2 * sin(w)) })
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (14 * sin((w + 0.3))) })
		r.ArmL = T(nil, { (1.0 * sin((w * 2))), 0, (0.8 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin((w * 2))), 0, ((-3) * sin(w)) })
		r.Sling = T(nil, { (6 * sin(((w * 2) + 1))), (4 * sin((w * 2))), (8 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Legs = T(nil, { 0, 0, (4 * sin(w)) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Creel = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-18) * sin(w)), 0, 4 })
		r.ArmR = T(nil, { (12 * sin(w)), 0, (-4) })
		r.Sling = T(nil, { (8 * sin((w * 2))), 0, (10 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		r.Body = T(nil, { (75 * d), 0, (10 * d) })
		r.Creel = T(nil, { (20 * d), 0, (30 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Sling = T(nil, { (40 * d), 0, 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.52, (-0.35), 0.76, (-0.2), 1, 0 }), 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-18), 0.54, 22, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 14, 0.54, (-12), 1, 0 }) })
	r.Creel = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 10, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 30, 0.54, (-60), 1, 0 }), 0, 8 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 140, 0.42, 160, 0.54, (-40), 0.76, (-20), 1, 0 }), 0, 0 })
	r.Sling = T(nil, { k(t, { 0, 0, 0.3, 70, 0.42, 90, 0.54, (-80), 0.7, (-30), 1, 0 }), 0, 0 }, k(t, { 0, 1, 0.54, 1, 0.56, 0.2, 0.85, 0.2, 1, 1 }))
	return r
end
