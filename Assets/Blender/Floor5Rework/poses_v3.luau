local RIG = {}
RIG.F5Ashmole = {
	Body = { { 0, 0.4, 0.9 } },
	Head = { { 0, -0.4, 0.95 }, "Body" },
	Jaw = { { 0, -0.7, 0.6 }, "Head" },
	Tail = { { 0, 1.05, 0.72 }, "Body" },
	ArmL = { { -0.65, -0.1, 1.15 }, "Body" },
	ArmR = { { 0.65, -0.1, 1.15 }, "Body" },
	LegL = { { -0.45, 0.85, 0.85 }, "Body" },
	LegR = { { 0.45, 0.85, 0.85 }, "Body" },
}
RIG.F5Cinderspine = {
	Body = { { 0, 0.1, 1.2 } },
	Head = { { 0, -0.3, 1.8 }, "Body" },
	Tail = { { 0, 0.6, 1.0 }, "Body" },
	ArmL = { { -0.3, -0.1, 1.7 }, "Body" },
	ArmR = { { 0.3, -0.1, 1.7 }, "Body" },
	LegL = { { -0.22, 0.45, 1.05 }, "Body" },
	LegR = { { 0.22, 0.45, 1.05 }, "Body" },
}
RIG.F5Basaltram = {
	Body = { { 0, 0.3, 1.3 } },
	Head = { { 0, -0.55, 1.35 }, "Body" },
	Tail = { { 0, 1.0, 1.2 }, "Body" },
	Leg0L = { { -0.55, 0.75, 1.15 }, "Body" },
	Leg0R = { { 0.55, 0.75, 1.15 }, "Body" },
	Leg1L = { { -0.55, -0.35, 1.15 }, "Body" },
	Leg1R = { { 0.55, -0.35, 1.15 }, "Body" },
}
RIG.F5Lavafin = {
	Body = { { 0, 0.8, 0.62 } },
	Head = { { 0, -0.75, 0.62 }, "Body" },
	Tail = { { 0, 2.45, 0.95 }, "Body" },
	Leg0L = { { -0.38, -0.25, 0.6 }, "Body" },
	Leg0R = { { 0.38, -0.25, 0.6 }, "Body" },
	Leg1L = { { -0.38, 1.2, 0.6 }, "Body" },
	Leg1R = { { 0.38, 1.2, 0.6 }, "Body" },
}
RIG.F5Slagtitan = {
	Body = { { 0, 0, 1.75 } },
	Head = { { 0, -0.1, 3.3 }, "Body" },
	ArmR = { { 0.95, 0, 3.05 }, "Body" },
	ArmL = { { -0.95, 0, 3.05 }, "Body" },
	LegL = { { -0.42, 0, 1.55 } },
	LegR = { { 0.42, 0, 1.55 } },
}
RIG.F5Crucible = {
	Body = { { 0, 0, 2.7 } },
	Head = { { 0, 0, 3.0 }, "Body" },
	Arm = { { 0, 0, 2.3 }, "Body" },
	Tail = { { 0, 0, 2.3 }, "Body" },
}
local POSE = {}
function POSE.F5Ashmole(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2.5 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (7 * sin(((w * 4) + 0.6))), 0, (22 * sin((w + 0.4))) })
		r.Jaw = T(nil, { (3 + (3 * sin(((w * 4) + 1)))), 0, 0 })
		r.ArmL = T(nil, { k(t, { 0, 0, 0.25, (-16), 0.5, 0, 1, 0 }), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { k(t, { 0, 0, 0.55, 0, 0.8, (-16), 1, 0 }), 0, ((-3) * sin(w)) })
		r.LegL = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (18 * sin((w + 1.4))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.04 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (5 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (10 * sin((w + 1))) })
		r.Jaw = T(nil, { 2, 0, 0 })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 3 })
		r.ArmR = T(nil, { (26 * sin(w)), 0, (-3) })
		r.LegL = T(nil, { (22 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-22) * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (20 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.45) * d) })
		r.Body = T(nil, { (18 * d), (8 * d), (6 * d) })
		r.Head = T(nil, { (38 * d), 0, (20 * d) })
		r.Jaw = T(nil, { (22 * d), 0, 0 })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-36) * d) })
		r.ArmR = T(nil, { ((-24) * d), 0, (36 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (26 * d), 0, ((-8) * d) })
		r.Tail = T(nil, { 0, 0, (36 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.25, 0.55, (-0.7), 0.78, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.55, 16, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-20), 0.55, 28, 1, 0 }), 0, 0 })
	r.Jaw = T(nil, { k(t, { 0, 0, 0.3, 5, 0.5, 34, 0.7, 8, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 50, 0.4, 58, 0.55, (-52), 0.78, (-14), 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, 50, 0.44, 58, 0.58, (-52), 0.8, (-14), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.55, 8, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.55, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 18, 0.55, (-20), 1, 0 }) })
	return r
end
function POSE.F5Cinderspine(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (3 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.025 * sin((w * 2)))))
		r.Head = T(nil, { (6 * sin(((w * 3) + 0.5))), 0, (24 * sin((w + 0.2))) })
		r.ArmL = T(nil, { (8 * sin(((w * 3) + 1))), 0, (6 * sin((w * 2))) })
		r.ArmR = T(nil, { (8 * sin(((w * 3) + 3))), 0, ((-6) * sin((w * 2))) })
		r.LegL = T(nil, { (3 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-3) * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { (6 * sin((w * 2))), 0, (22 * sin((w + 0.8))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-4), 0, (10 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-20) * sin(w)), 0, 4 })
		r.ArmR = T(nil, { (20 * sin(w)), 0, (-4) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (22 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.9) * d) })
		r.Body = T(nil, { ((-70) * d), 0, (8 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.LegL = T(nil, { (40 * d), 0, (10 * d) })
		r.LegR = T(nil, { (30 * d), 0, ((-10) * d) })
		r.Tail = T(nil, { ((-20) * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.5, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 16, 0.45, 18, 0.5, (-14), 0.78, (-4), 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.08, 0.5, (-0.05), 1, 0 })))
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 14, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, (-4), 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 6, 0.5, (-4), 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 26, 0.5, (-18), 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Basaltram(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.03 * sin((w * 2)))))
		r.Head = T(nil, { k(t, { 0, 0, 0.3, 12, 0.55, 12, 0.8, (-4), 1, 0 }), 0, (8 * sin(w)) })
		r.Leg0L = T(nil, { k(t, { 0, 0, 0.6, 0, 0.7, (-26), 0.85, 12, 1, 0 }), 0, 0 })
		r.Leg0R = T(nil, { 0, 0, 0 })
		r.Leg1L = T(nil, { 0, 0, 0 })
		r.Leg1R = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.Tail = T(nil, { 0, 0, (20 * sin(((w * 2) + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (5 * sin(((w * 2) + 1))), 0, (8 * sin(w)) })
		r.Leg0L = T(nil, { (24 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (24 * sin(w)), 0, 0 })
		r.Tail = T(nil, { 0, 0, (16 * sin((w + 1))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Body = T(nil, { (6 * d), (70 * d), (6 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Leg0L = T(nil, { 0, 0, (30 * d) })
		r.Leg0R = T(nil, { 0, 0, ((-30) * d) })
		r.Leg1L = T(nil, { 0, 0, (36 * d) })
		r.Leg1R = T(nil, { 0, 0, ((-36) * d) })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.5, 0.52, (-1.1), 0.78, (-0.5), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 14, 0.78, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.52, 38, 0.78, 10, 1, 0 }), 0, 0 })
	r.Leg0L = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-16), 1, 0 }), 0, 0 })
	r.Leg0R = T(nil, { k(t, { 0, 0, 0.3, 14, 0.52, (-16), 1, 0 }), 0, 0 })
	r.Leg1L = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 10, 1, 0 }), 0, 0 })
	r.Leg1R = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.52, 10, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 16, 0.52, (-16), 1, 0 }) })
	return r
end
function POSE.F5Lavafin(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (7 * sin(w)) })
		r.Head = T(nil, { (5 * sin(((w * 2) + 0.7))), 0, (16 * sin((w + 0.9))) })
		r.Leg0L = T(nil, { (6 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-6) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-6) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (6 * sin(w)), 0, 0 })
		r.Tail = T(nil, { (10 * sin((w * 2))), 0, (14 * sin((w + 1.6))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 * sin((w * 2))), 0, (12 * sin(w)) })
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (14 * sin((w + 1.5))) })
		r.Leg0L = T(nil, { (24 * sin(w)), 0, 0 })
		r.Leg0R = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1L = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.Leg1R = T(nil, { (24 * sin(w)), 0, 0 })
		r.Tail = T(nil, { (8 * sin((w * 2))), 0, (20 * sin((w + 2))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { (10 * d), (90 * d), (12 * d) })
		r.Head = T(nil, { (30 * d), 0, (30 * d) })
		r.Leg0L = T(nil, { 0, 0, (30 * d) })
		r.Leg0R = T(nil, { 0, 0, ((-30) * d) })
		r.Leg1L = T(nil, { 0, 0, (30 * d) })
		r.Leg1R = T(nil, { 0, 0, ((-30) * d) })
		r.Tail = T(nil, { ((-40) * d), 0, (24 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.1), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 14, 0.5, (-10), 0.78, (-2), 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.5, 22, 0.78, 6, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-30), 0.5, 20, 1, 0 }), 0, 0 })
	r.Leg0L = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.5, 6, 1, 0 }), 0, 0 })
	r.Leg0R = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.5, 6, 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Slagtitan(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.03 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 1))), 0, (18 * sin((w + 0.5))) })
		r.ArmR = T(nil, { k(t, { 0, 0, 0.35, (-22), 0.55, (-22), 0.75, 4, 1, 0 }), 0, (2 * sin(w)) })
		r.ArmL = T(nil, { (6 * sin(((w * 3) + 1))), 0, (5 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.07 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 2, 0, (5 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (6 * sin((w + 1))) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, (-2) })
		r.ArmL = T(nil, { ((-26) * sin(w)), 0, 3 })
		r.LegL = T(nil, { (20 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-20) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (22 * d) })
		r.ArmR = T(nil, { ((-50) * d), 0, (34 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-30) * d) })
		r.LegL = T(nil, { (24 * d), 0, (8 * d) })
		r.LegR = T(nil, { (20 * d), 0, ((-8) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.56, (-0.9), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.42, (-20), 0.56, 22, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.56, (-8), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.56, 16, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-120), 0.44, (-135), 0.56, 40, 0.8, 14, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, 30, 0.56, (-24), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.56, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 8, 0.56, (-10), 1, 0 }), 0, 0 })
	return r
end
function POSE.F5Crucible(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Move = T({ 0, 0, (0.22 * sin(w)) })
		r.Body = T(nil, { (3 * sin((w + 0.6))), (3 * sin((w + 1.5))), (6 * sin(w)) }, sq((0.03 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (18 * sin((w + 0.3))) })
		r.Arm = T(nil, { (14 * sin((w * 2))), (8 * sin(((w * 2) + 1))), (10 * sin((w + 1))) })
		r.Tail = T(nil, { (14 * sin(((w * 2) + 3.1))), (8 * sin(((w * 2) + 4))), (10 * sin((w + 4))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.2 * sin((w * 2))) })
		r.Body = T(nil, { 6, (4 * sin(w)), (6 * sin(w)) })
		r.Head = T(nil, { (4 * sin((w * 2))), 0, (14 * sin((w + 1))) })
		r.Arm = T(nil, { (20 * sin((w * 2))), (8 * sin(((w * 2) + 1))), (10 * sin(w)) })
		r.Tail = T(nil, { (20 * sin(((w * 2) + 3.1))), (8 * sin(((w * 2) + 4))), (10 * sin((w + 3))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.7) * d) })
		r.Body = T(nil, { (24 * d), (18 * d), (12 * d) }, sq(((-0.25) * d)))
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.Arm = T(nil, { (50 * d), (20 * d), (30 * d) })
		r.Tail = T(nil, { ((-50) * d), (20 * d), ((-30) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.3, 0.5, (-0.2), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.5, 0.0, 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-18), 0.5, 16, 0.78, 4, 1, 0 }), 0, 0 }, sq(k(t, { 0, 0, 0.3, 0.1, 0.5, (-0.06), 1, 0 })))
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 20, 1, 0 }), 0, 0 })
	r.Arm = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.5, 40, 0.78, 8, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, 28, 0.5, (-40), 0.78, (-8), 1, 0 }), 0, 0 })
	return r
end
