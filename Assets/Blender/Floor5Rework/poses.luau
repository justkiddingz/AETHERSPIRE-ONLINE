local RIG = {}
RIG.F5Kilnback = {
	Legs = { { 0, 0, 0.85 } },
	Body = { { 0, 0, 0.9 } },
	Chimney = { { 0.1, 0.15, 2.3 }, "Body" },
	ArmL = { { -0.55, 0, 1.8 }, "Body" },
	ArmR = { { 0.55, 0, 1.8 }, "Body" },
}
RIG.F5Sparkwright = {
	Legs = { { 0, 0, 0.95 } },
	Body = { { 0, 0, 0.9 } },
	Pack = { { 0, 0.36, 1.05 }, "Body" },
	Head = { { 0, -0.03, 1.75 }, "Body" },
	ArmL = { { -0.27, 0, 1.5 }, "Body" },
	ArmR = { { 0.27, 0, 1.5 }, "Body" },
	Gun = { { 0, -0.47, 1.35 }, "Body" },
}
RIG.F5LadleKnight = {
	Legs = { { 0, 0, 1.15 } },
	Body = { { 0, 0, 1.15 } },
	Head = { { 0, -0.02, 2.05 }, "Body" },
	ArmL = { { -0.5, 0, 2.0 }, "Body" },
	ArmR = { { 0.5, 0, 2.0 }, "Body" },
}
RIG.F5FurnaceLantern = {
	Frame = { { 0, 0, 1.6 } },
	Ring = { { 0, 0, 2.9 }, "Frame" },
	Core = { { 0, 0, 1.6 }, "Frame" },
	ArmL = { { -0.35, 0, 0.9 }, "Frame" },
	ArmR = { { 0.35, 0, 0.9 }, "Frame" },
}
RIG.F5Tongwalker = {
	Legs = { { 0, 0.05, 2.0 } },
	Body = { { 0, 0, 2.6 } },
	Head = { { 0, 0, 3.3 }, "Body" },
	ArmL = { { -0.5, 0, 2.9 }, "Body" },
	ArmR = { { 0.5, 0, 2.9 }, "Body" },
}
RIG.F5SmelterSaint = {
	Robe = { { 0, 0, 0.7 } },
	Head = { { 0, 0, 2.3 }, "Robe" },
	ArmL = { { -0.4, 0, 2.1 }, "Robe" },
	ArmR = { { 0.4, 0, 2.1 }, "Robe" },
	Halo = { { 0, 0.35, 2.5 }, "Robe" },
}
local POSE = {}
function POSE.F5Kilnback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.015 * sin((w * 2)))))
		r.Chimney = T(nil, { (3 * sin(((w * 2) + 1))), (2 * sin(w)), 0 })
		r.ArmL = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1.5 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + (1.5 * sin((w * 2)))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Chimney = T(nil, { (4 * sin(((w * 2) + 1))), (2 * sin(w)), 0 })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (14 * sin(w)), 0, (-3) })
		r.Legs = T(nil, { 0, 0, (4 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.2) * d) })
		r.Body = T(nil, { (60 * d), 0, (12 * d) }, sq(((-0.1) * d)))
		r.Chimney = T(nil, { (40 * d), (20 * d), 0 })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (6 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.55), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.42, (-14), 0.56, 20, 0.78, 6, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.06, 0.56, (-0.05), 1, 0 })))
	r.Chimney = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 165, 0.56, (-50), 0.78, (-20), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 30, 0.56, (-40), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5Sparkwright(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.02 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 2) + 1))), 0, (14 * sin((w + 0.4))) })
		r.Pack = T(nil, { (2 * sin((w * 2))), 0, 0 }, sq((0.05 * sin((w * 2)))))
		r.ArmL = T(nil, { ((-4) * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-3) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.Gun = T(nil, { (3 * sin(((w * 2) + 1))), 0, (4 * sin(w)) })
		r.Legs = T(nil, { 0, 0, (2 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (10 * sin((w + 1))) })
		r.Pack = T(nil, { (2 * sin((w * 2))), 0, 0 }, sq((0.06 * sin((w * 2)))))
		r.ArmL = T(nil, { ((-16) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Gun = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.25) * d) })
		r.Body = T(nil, { (75 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Pack = T(nil, { (20 * d), 0, 0 }, sq(((-0.3) * d)))
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Gun = T(nil, { (30 * d), 0, (20 * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local pump = sin((w * 5))
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, 0.2, 0.6, 0.05, 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, (-4), 0.6, 10, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.52, 6, 1, 0 }), 0, 0 })
	r.Pack = T(nil, { k(t, { 0, 0, 0.5, 4, 0.6, (-6), 1, 0 }), 0, 0 }, sq(((0.12 * pump) * arc(t, 0.1, 0.5))))
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.52, (-75), 0.8, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.52, (-75), 0.8, (-30), 1, 0 }), 0, 0 })
	r.Gun = T({ 0, k(t, { 0, 0, 0.5, 0, 0.54, 0.22, 0.8, 0.03, 1, 0 }), 0 }, { k(t, { 0, 0, 0.3, (-10), 0.5, (-4), 0.54, 18, 0.8, 4, 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5LadleKnight(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (8 * sin((w + 0.8))) })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, (1.5 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-8) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (12 * sin(w)), 0, (-2) })
		r.Legs = T(nil, { 0, 0, (5 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { (70 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (25 * d) })
		r.ArmL = T(nil, { ((-60) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (8 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.5), 0.78, (-0.35), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.42, (-16), 0.56, 22, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.56, (-12), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-40), 0.56, (-70), 0.8, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 165, 0.56, (-55), 0.78, (-25), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, 0 })
	return r
end
function POSE.F5FurnaceLantern(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.12 * sin(w)) })
		r.Frame = T(nil, { (3 * sin((w * 2))), (4 * sin(w)), (5 * sin((w + 1))) })
		r.Ring = T(nil, { 0, (6 * sin(w)), 0 })
		r.Core = T(nil, nil, (1 + (0.08 * sin((w * 4)))))
		r.ArmL = T(nil, { (8 * sin((w * 2))), 0, (6 * sin(((w * 2) + 1))) })
		r.ArmR = T(nil, { (8 * sin(((w * 2) + 1.5))), 0, ((-6) * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.1 * sin((w * 2))) })
		r.Frame = T(nil, { 6, (4 * sin(w)), (5 * sin((w + 1))) })
		r.Ring = T(nil, { 0, (6 * sin(w)), 0 })
		r.Core = T(nil, nil, (1 + (0.06 * sin((w * 4)))))
		r.ArmL = T(nil, { (14 * sin((w * 2))), 0, (6 * sin(((w * 2) + 1))) })
		r.ArmR = T(nil, { (14 * sin(((w * 2) + 1.5))), 0, ((-6) * sin((w * 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.4) * d) })
		r.Frame = T(nil, { (50 * d), 0, (70 * d) })
		r.Ring = T(nil, { 0, (30 * d), 0 })
		r.Core = T(nil, nil, (1 - (0.8 * d)))
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.52, (-0.5), 0.78, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.1, 0.52, 0, 1, 0 }) })
	r.Frame = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.42, (-25), 0.54, 28, 0.8, 6, 1, 0 }), 0, 0 })
	r.Ring = T(nil, { k(t, { 0, 0, 0.3, 12, 0.54, (-14), 1, 0 }), 0, 0 })
	r.Core = T(nil, nil, k(t, { 0, 1, 0.3, 1.3, 0.5, 1.45, 0.54, 0.7, 0.8, 1, 1, 1 }))
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-60), 1, 0 }), 0, 10 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 40, 0.54, (-60), 1, 0 }), 0, (-10) })
	return r
end
function POSE.F5Tongwalker(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1 * sin((w * 2))), 0, (1.5 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { (3 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-6) * sin(((w * 2) + 1))), 0, ((-4) * sin(w)) })
		r.Legs = T(nil, { 0, 0, (1 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 3, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Legs = T(nil, { 0, 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.4) * d) })
		r.Body = T(nil, { (70 * d), 0, (15 * d) })
		r.Head = T(nil, { (30 * d), 0, (25 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.Legs = T(nil, { 0, 0, (10 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.56, (-0.6), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.44, (-16), 0.58, 24, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 8, 0.58, (-10), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.58, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 150, 0.44, 168, 0.58, (-55), 0.8, (-20), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 30, 0.58, (-40), 1, 0 }), 0, 0 })
	r.Legs = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 4, 0.58, (-5), 1, 0 }) })
	return r
end
function POSE.F5SmelterSaint(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin(w)) })
		r.Robe = T(nil, { (2 * sin((w * 2))), (3 * sin(w)), (3 * sin((w + 1))) })
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (6 * sin((w + 0.5))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		r.Halo = T(nil, { 0, (360 * t), 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Robe = T(nil, { 5, (3 * sin(w)), (3 * sin((w + 1))) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 0.5))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-3) })
		r.Halo = T(nil, { 0, (360 * t), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Robe = T(nil, { (60 * d), 0, (20 * d) })
		r.Head = T(nil, { (30 * d), 0, (30 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.Halo = T(nil, { 0, (200 * d), 0 }, (1 - (0.8 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.5, (-0.25), 1, 0 }), k(t, { 0, 0, 0.3, 0.15, 0.5, 0.05, 1, 0 }) })
	r.Robe = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.76, 0, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 10, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 40, 0.5, (-30), 1, 0 }), 0, (-10) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 150, 0.42, 160, 0.52, (-60), 0.78, (-20), 1, 0 }), 0, 0 })
	r.Halo = T(nil, { 0, ((360 * t) * 3), 0 }, (1 + (0.15 * arc(t, 0.25, 0.6))))
	return r
end
