local RIG = {}
RIG.F4Hoarstalker = {
	Body = { { 0, 0.5, 1.6 } },
	Head = { { 0, -0.25, 2.2 }, "Body" },
	Jaw = { { 0, -1.05, 2.5 }, "Head" },
	Tail = { { 0, 0.55, 1.3 }, "Body" },
	ArmL = { { -0.6, -0.12, 2.18 }, "Body" },
	ArmR = { { 0.6, -0.12, 2.18 }, "Body" },
	LegL = { { -0.28, 0.48, 1.4 }, "Body" },
	LegR = { { 0.28, 0.48, 1.4 }, "Body" },
}
RIG.F4Rimeback = {
	Body = { { 0, 0, 0.8 } },
	ClawL = { { -0.95, -0.65, 0.85 }, "Body" },
	ClawR = { { 0.95, -0.55, 0.85 }, "Body" },
	Leg0L = { { -0.95, -0.27999999999999997, 0.68 }, "Body" },
	Leg0R = { { 0.95, -0.27999999999999997, 0.68 }, "Body" },
	Leg1L = { { -0.95, 0.12000000000000002, 0.68 }, "Body" },
	Leg1R = { { 0.95, 0.12000000000000002, 0.68 }, "Body" },
	Leg2L = { { -0.95, 0.52, 0.68 }, "Body" },
	Leg2R = { { 0.95, 0.52, 0.68 }, "Body" },
}
RIG.F4Tuskmaw = {
	Body = { { 0, 0.1, 1.0 } },
	Head = { { 0, -0.3, 2.5 }, "Body" },
	Jaw = { { 0, -0.5, 2.45 }, "Head" },
	ArmL = { { -1.0, 0.0, 2.3 }, "Body" },
	ArmR = { { 1.0, 0.0, 2.3 }, "Body" },
	LegL = { { -0.46, 0.05, 1.1 } },
	LegR = { { 0.46, 0.05, 1.1 } },
}
RIG.F4Rimecrane = {
	Body = { { 0, 0.1, 1.6 } },
	Head = { { 0, -0.4, 1.95 }, "Body" },
	Tail = { { 0, 0.78, 1.55 }, "Body" },
	WingL = { { -0.45, -0.05, 2.0 }, "Body" },
	WingR = { { 0.45, -0.05, 2.0 }, "Body" },
	LegL = { { -0.25, 0.25, 1.5 } },
	LegR = { { 0.25, 0.25, 1.5 } },
}
RIG.F4Driftwyrm = {
	Body = { { 0, 1.3, 0.6 } },
	Head = { { 0, -0.6, 1.3 }, "Body" },
	Tail = { { 0, 3.0, 0.1 }, "Body" },
	ArmL = { { -0.5, -0.45, 1.25 }, "Body" },
	ArmR = { { 0.5, -0.45, 1.25 }, "Body" },
}
RIG.F4Gloomwing = {
	Body = { { 0, 0, 1.5 } },
	Head = { { 0, -0.2, 2.6 }, "Body" },
	WingL = { { -0.22, 0.05, 2.3 }, "Body" },
	WingR = { { 0.22, 0.05, 2.3 }, "Body" },
	LegL = { { -0.1, -0.1, 1.95 }, "Body" },
	LegR = { { 0.1, -0.1, 1.95 }, "Body" },
}
local POSE = {}
function POSE.F4Hoarstalker(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin(((w * 2) + 0.8))), 0, (16 * sin(w)) })
		r.Jaw = T(nil, { (3 + (3 * sin(((w * 2) + 1)))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (12 * sin((w + 1.2))) })
		r.ArmL = T(nil, { (5 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { ((-5) * sin((w * 2))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { (1.5 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 2))) })
		r.ArmL = T(nil, { ((-22) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (22 * sin(w)), 0, (-2) })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.75) * d) })
		r.Body = T(nil, { (20 * d), (6 * d), (8 * d) })
		r.Head = T(nil, { (40 * d), 0, (25 * d) })
		r.Jaw = T(nil, { (20 * d), 0, 0 })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		r.LegL = T(nil, { (45 * d), 0, (10 * d) })
		r.LegR = T(nil, { (40 * d), 0, ((-10) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.5, (-0.45), 0.76, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 0.76, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.5, 34, 0.76, 8, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.3, 4, 0.46, 34, 0.62, 10, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-30), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 18, 0.5, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Rimeback(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { sin((w * 2)), (1.2 * sin(w)), (1.5 * sin(w)) })
		r.ClawL = T({ 0, ((-0.03) * sin((w * 2))), 0 }, { (3 * sin(((w * 2) + 1))), 0, (4 * sin(w)) })
		r.ClawR = T(nil, { (5 * sin(((w * 4) + 0.5))), 0, (8 * sin((w * 2))) })
		r.Leg0L = T(nil, { 0, (4 * sin(((w * 3) + 0))), (3 * sin((w * 3))) })
		r.Leg0R = T(nil, { 0, (4 * sin(((w * 3) + 2.4))), (3 * sin(((w * 3) + 2.4))) })
		r.Leg1L = T(nil, { 0, (4 * sin(((w * 3) + 1.7))), (3 * sin(((w * 3) + 1.7))) })
		r.Leg1R = T(nil, { 0, (4 * sin(((w * 3) + 4.1))), (3 * sin(((w * 3) + 4.1))) })
		r.Leg2L = T(nil, { 0, (4 * sin(((w * 3) + 3.4))), (3 * sin(((w * 3) + 3.4))) })
		r.Leg2R = T(nil, { 0, (4 * sin(((w * 3) + 5.8))), (3 * sin(((w * 3) + 5.8))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 3)))) })
		r.Body = T(nil, { sin((w * 3)), (2 * sin((w * 3))), (2 * sin(w)) })
		r.ClawL = T(nil, { ((-4) * sin((w * 3))), 0, (4 * sin(w)) })
		r.ClawR = T(nil, { (4 * sin(((w * 3) + 1))), 0, ((-4) * sin(w)) })
		r.Leg0L = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg0R = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		r.Leg1L = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		r.Leg1R = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg2L = T(nil, { 0, (16 * sin((w * 3))), (10 * sin((w * 3))) })
		r.Leg2R = T(nil, { 0, (16 * sin(((w * 3) + 3.14))), (10 * sin(((w * 3) + 3.14))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, (0.5 * d) })
		r.Body = T(nil, { (6 * d), (170 * d), (10 * d) })
		r.ClawL = T(nil, { ((-30) * d), 0, (25 * d) })
		r.ClawR = T(nil, { ((-20) * d), 0, ((-25) * d) })
		r.Leg0L = T(nil, { 0, (40 * d), (30 * d) })
		r.Leg0R = T(nil, { 0, ((-40) * d), ((-30) * d) })
		r.Leg1L = T(nil, { 0, (44 * d), (30 * d) })
		r.Leg1R = T(nil, { 0, ((-44) * d), ((-30) * d) })
		r.Leg2L = T(nil, { 0, (40 * d), (30 * d) })
		r.Leg2R = T(nil, { 0, ((-40) * d), ((-30) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.52, (-0.7), 0.78, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.52, 10, 1, 0 }), 0, 0 })
	r.ClawL = T(nil, { k(t, { 0, 0, 0.3, (-45), 0.42, (-52), 0.52, 38, 0.78, 12, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.52, (-10), 1, 0 }) })
	r.ClawR = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 14, 1, 0 }), 0, k(t, { 0, 0, 0.3, 25, 0.52, (-22), 0.78, 0, 1, 0 }) })
	r.Leg0L = T(nil, { 0, k(t, { 0, 0, 0.3, 8, 0.52, (-6), 1, 0 }), 0 })
	r.Leg0R = T(nil, { 0, k(t, { 0, 0, 0.3, (-8), 0.52, 6, 1, 0 }), 0 })
	return r
end
function POSE.F4Tuskmaw(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (1.5 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (8 * sin(w)) })
		r.Jaw = T(nil, { (2 + (2 * sin((w * 2)))), 0, 0 })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, sin(w) })
		r.ArmR = T(nil, { ((-3) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { sin(w), 0, 0 })
		r.LegR = T(nil, { (-sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.07 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + (1.5 * sin((w * 2)))), 0, (4 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin(((w * 2) + 1))), 0, (6 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.ArmL = T(nil, { ((-20) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (8 * sin(w)), 0, (-2) })
		r.LegL = T(nil, { (18 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-18) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.6) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (25 * d), 0, (20 * d) })
		r.Jaw = T(nil, { (25 * d), 0, 0 })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-25) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (35 * d) })
		r.LegL = T(nil, { (30 * d), 0, (6 * d) })
		r.LegR = T(nil, { (24 * d), 0, ((-6) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.55, (-0.5), 0.78, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-14), 0.42, (-16), 0.55, 20, 0.78, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, 8, 0.55, (-8), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-12), 0.55, 18, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.32, 8, 0.55, 30, 0.8, 6, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-60), 0.42, (-72), 0.55, 70, 0.78, 28, 1, 0 }), 0, k(t, { 0, 0, 0.32, 6, 0.55, (-10), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, 20, 0.55, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-8), 0.55, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 6, 0.55, (-8), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Rimecrane(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Head = T(nil, { (6 * sin(((w * 2) + 0.6))), 0, (22 * sin((w + 0.3))) })
		r.WingL = T(nil, { 0, 0, ((3 * sin((w * 2))) + 2) })
		r.WingR = T(nil, { 0, 0, (((-3) * sin(((w * 2) + 0.3))) - 2) })
		r.Tail = T(nil, { (4 * sin((w * 2))), 0, (5 * sin(w)) })
		r.LegL = T(nil, { (2 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (10 * sin(((w * 2) + 1.2))), 0, (8 * sin((w + 1))) })
		r.WingL = T(nil, { 0, 0, ((4 * sin((w * 2))) + 3) })
		r.WingR = T(nil, { 0, 0, (((-4) * sin(((w * 2) + 0.4))) - 3) })
		r.Tail = T(nil, { (6 * sin((w * 2))), 0, (6 * sin(w)) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.85) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (40 * d), 0, (30 * d) })
		r.WingL = T(nil, { 0, (25 * d), (70 * d) })
		r.WingR = T(nil, { 0, ((-25) * d), ((-70) * d) })
		r.Tail = T(nil, { ((-20) * d), 0, (15 * d) })
		r.LegL = T(nil, { (50 * d), 0, (8 * d) })
		r.LegR = T(nil, { (44 * d), 0, ((-8) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.3), 0.76, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.5, 10, 0.76, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.5, 38, 0.76, 10, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, 18, 0.5, 6, 1, 0 }), k(t, { 0, 0, 0.3, 55, 0.5, 40, 0.8, 8, 1, 0 }) })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, (-18), 0.5, (-6), 1, 0 }), k(t, { 0, 0, 0.3, (-55), 0.5, (-40), 0.8, (-8), 1, 0 }) })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 12, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 6, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 6, 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Driftwyrm(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.04 * sin(w)) }, { (2.5 * sin(w)), 0, (2 * sin((w * 2))) })
		r.Head = T(nil, { (7 * sin((w + 0.5))), 0, (10 * sin((w * 2))) })
		r.Tail = T(nil, { (3 * sin((w * 2))), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-3) * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 * sin((w * 2))), 0, (8 * sin(w)) })
		r.Head = T(nil, { (6 * sin(((w * 2) + 1))), 0, (10 * sin((w + 1.5))) })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 2))) })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 2 })
		r.ArmR = T(nil, { (26 * sin(w)), 0, (-2) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.1) * d) })
		r.Body = T(nil, { (14 * d), (22 * d), (6 * d) })
		r.Head = T(nil, { (50 * d), 0, (20 * d) })
		r.Tail = T(nil, { 0, 0, (50 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-30) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.52, (-0.8), 0.78, (-0.45), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.42, (-26), 0.52, 14, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-20), 0.52, 34, 0.78, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-10), 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 28, 0.52, (-38), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 28, 0.52, (-38), 1, 0 }), 0, 0 })
	return r
end
function POSE.F4Gloomwing(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.12 * sin(((w * 3) + 0.5))) }, { (3 * sin((w * 3))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 3) + 1))), 0, (8 * sin(w)) })
		r.WingL = T(nil, { 0, (22 * sin((w * 3))), (3 * sin((w * 3))) })
		r.WingR = T(nil, { 0, ((-22) * sin((w * 3))), ((-3) * sin((w * 3))) })
		r.LegL = T(nil, { (6 * sin(((w * 3) + 1))), (4 * sin(w)), 0 })
		r.LegR = T(nil, { (6 * sin(((w * 3) + 1.4))), ((-4) * sin(w)), 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Body = T({ 0, 0, (0.14 * sin((w * 3))) }, { 5, 0, (3 * sin(w)) })
		r.Head = T(nil, { (4 * sin(((w * 3) + 1))), 0, (8 * sin(w)) })
		r.WingL = T(nil, { 0, (28 * sin((w * 3))), (3 * sin((w * 3))) })
		r.WingR = T(nil, { 0, ((-28) * sin((w * 3))), ((-3) * sin((w * 3))) })
		r.LegL = T(nil, { (14 * sin(((w * 3) + 1))), (4 * sin(w)), 0 })
		r.LegR = T(nil, { (14 * sin(((w * 3) + 1.4))), ((-4) * sin(w)), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (30 * d), (50 * d), (10 * d) })
		r.Head = T(nil, { (40 * d), 0, (20 * d) })
		r.WingL = T(nil, { 0, (75 * d), (15 * d) })
		r.WingR = T(nil, { 0, ((-45) * d), ((-25) * d) })
		r.LegL = T(nil, { (30 * d), (10 * d), 0 })
		r.LegR = T(nil, { (24 * d), ((-10) * d), 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.5, (-0.35), 0.76, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 16, 0.76, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 22, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.18, (-34), 0.3, (-40), 0.46, 52, 0.6, 20, 0.8, 36, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.18, 34, 0.3, 40, 0.46, (-52), 0.6, (-20), 0.8, (-36), 1, 0 }), 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	return r
end
