local RIG = {}
RIG.F6Cogfang = {
	Body = { { 0, 0, 0.62 } },
	Head = { { 0, -0.45, 0.8 }, "Body" },
	LegL = { { -0.14, 0.0, 0.52 }, "Body" },
	LegR = { { 0.14, 0.0, 0.52 }, "Body" },
	Tail = { { 0, 0.34, 0.62 }, "Body" },
}
RIG.F6Wraith = {
	Body = { { 0, 0, 0.3 } },
	Head = { { 0, 0, 1.4 }, "Body" },
	ArmL = { { -0.2, 0.0, 1.22 }, "Body" },
	ArmR = { { 0.2, 0.0, 1.22 }, "Body" },
}
RIG.F6Crab = {
	Body = { { 0, -0.1, 0.3 } },
	ArmL = { { -0.42, -0.26, 0.38 }, "Body" },
	ArmR = { { 0.42, -0.26, 0.38 }, "Body" },
	LegL = { { -0.38, 0.0, 0.32 }, "Body" },
	LegR = { { 0.38, 0.0, 0.32 }, "Body" },
	Shell = { { 0, 0.3, 0.62 }, "Body" },
}
RIG.F6Skyray = {
	Body = { { 0, 0, 1.25 } },
	WingL = { { -0.3, -0.18, 1.27 }, "Body" },
	WingR = { { 0.3, -0.18, 1.27 }, "Body" },
	Tail = { { 0, 0.46, 1.23 }, "Body" },
}
RIG.F6Stag = {
	Body = { { 0, 0, 0.95 } },
	Head = { { 0, -0.62, 1.55 }, "Body" },
	LegL = { { -0.17, 0.0, 0.86 }, "Body" },
	LegR = { { 0.17, 0.0, 0.86 }, "Body" },
	Tail = { { 0, 0.5, 1.0 }, "Body" },
}
RIG.F6Orrery = {
	Body = { { 0, 0, 0.3 } },
	Eye = { { 0, 0, 1.3 } },
	Ring = { { 0, 0, 1.3 }, "Eye" },
	RingR = { { 0, 0, 1.3 }, "Eye" },
	RingL = { { 0, 0, 1.3 }, "Eye" },
	Tent = { { 0, 0, 1.0 }, "Eye" },
}
local POSE = {}
function POSE.F6Cogfang(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.012 * sin((w * 2))) }, { (1.2 * sin(w)), 0, (1.0 * sin((w + 1))) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin((w + 0.6))), 0, (6 * sin(w)) })
		r.Tail = T(nil, { (2 * sin((w * 2))), 0, (9 * sin(((w * 2) + 1))) })
		r.LegL = T(nil, { (1.5 * sin((w + 1))), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin((w + 1))), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (2 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.Tail = T(nil, { 0, 0, (18 * sin((w * 2))) })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.38) * d) })
		r.Body = T(nil, { (8 * d), (75 * d), 0 })
		r.Head = T(nil, { (24 * d), 0, (18 * d) })
		r.Tail = T(nil, { 0, 0, (30 * d) })
		r.LegL = T(nil, { (30 * d), 0, (14 * d) })
		r.LegR = T(nil, { ((-24) * d), 0, ((-14) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.28, 0.2, 0.5, (-0.75), 0.8, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 16, 0.8, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.28, (-22), 0.5, 24, 0.7, 12, 1, 0 }), 0, 0 })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.28, 20, 0.5, (-26), 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.28, (-12), 0.5, 20, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.28, 12, 0.5, (-18), 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Wraith(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.07 * sin(w)) }, { (2 * sin(w)), 0, (3 * sin((w + 1))) })
		r.Head = T(nil, { (3 * sin((w + 1.2))), 0, (6 * sin((w + 2))) })
		r.ArmL = T(nil, { (5 * sin(w)), 0, ((-4) * sin((w + 1))) })
		r.ArmR = T(nil, { (3 * sin((w + 0.5))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * sin((w * 2))) })
		r.Body = T(nil, { 5, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-12) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (14 * sin(w)), 0, 3 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.45) * d) })
		r.Body = T(nil, { ((-70) * d), 0, (6 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (16 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-50) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (55 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.22), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-50), 0.5, (-20), 1, 0 }), 0, k(t, { 0, 0, 0.3, 20, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-130), 0.45, (-140), 0.55, 25, 0.8, 8, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Crab(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.014 * sin((w * 2))) }, { 0, 0, (1.5 * sin(w)) })
		r.ArmL = T(nil, { 0, 0, ((-9) * sin((w + 1.5))) })
		r.ArmR = T(nil, { 0, 0, (6 * sin(w)) })
		r.LegL = T(nil, { (4 * sin((w * 2))), 0, (2 * sin(w)) })
		r.LegR = T(nil, { ((-4) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.Shell = T(nil, { (2 * sin(w)), 0, (2.5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.025 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 0, 0, (3 * sin(w)) })
		r.ArmL = T(nil, { 0, 0, ((-7) * sin(w)) })
		r.ArmR = T(nil, { 0, 0, (5 * sin(w)) })
		r.LegL = T(nil, { (18 * sin((w * 2))), 0, (6 * sin(w)) })
		r.LegR = T(nil, { ((-18) * sin((w * 2))), 0, ((-6) * sin(w)) })
		r.Shell = T(nil, { (3 * sin((w * 2))), 0, (3 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.2) * d) })
		r.Body = T(nil, { (10 * d), (30 * d), 0 })
		r.ArmL = T(nil, { 0, 0, (40 * d) })
		r.ArmR = T(nil, { ((-20) * d), 0, ((-50) * d) })
		r.LegL = T(nil, { 0, 0, (55 * d) })
		r.LegR = T(nil, { 0, 0, ((-55) * d) })
		r.Shell = T(nil, { (25 * d), 0, (40 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.54, (-0.5), 0.8, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-55), 0.42, (-62), 0.54, 38, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.3, 18, 0.54, (-22), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-28), 0.54, 18, 1, 0 }), 0, k(t, { 0, 0, 0.54, 14, 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.54, 10, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, 8, 0.54, (-10), 1, 0 }), 0, 0 })
	r.Shell = T(nil, { k(t, { 0, 0, 0.3, (-6), 0.54, 10, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Skyray(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.08 * sin(w)) }, { (3 * sin((w + 1.2))), 0, (2 * sin(w)) })
		r.WingL = T(nil, { 0, ((-14) * sin(w)), (3 * sin((w + 1))) })
		r.WingR = T(nil, { 0, (14 * sin(w)), ((-3) * sin((w + 1))) })
		r.Tail = T(nil, { (5 * sin((w + 1))), 0, (8 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Body = T(nil, { (5 * sin(((w * 2) + 1))), 0, (3 * sin(w)) })
		r.WingL = T(nil, { 0, ((-22) * sin((w * 2))), (4 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (22 * sin((w * 2))), ((-4) * sin(((w * 2) + 1))) })
		r.Tail = T(nil, { (6 * sin(((w * 2) + 1))), 0, (14 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-1.0) * d) })
		r.Body = T(nil, { (30 * d), (40 * d), (10 * d) })
		r.WingL = T(nil, { 0, (62 * d), 0 })
		r.WingR = T(nil, { 0, ((-62) * d), 0 })
		r.Tail = T(nil, { (40 * d), 0, (30 * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.25), 1, 0 }), k(t, { 0, 0, 0.3, 0.12, 0.5, (-0.1), 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.5, 12, 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, (-46), 0.5, 20, 0.8, (-6), 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, 46, 0.5, (-20), 0.8, 6, 1, 0 }), 0 })
	r.Tail = T(nil, { k(t, { 0, 0, 0.3, (-24), 0.5, 20, 1, 0 }), 0, k(t, { 0, 0, 0.3, 16, 0.5, (-18), 1, 0 }) })
	return r
end
function POSE.F6Stag(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ (0.01 * sin(w)), 0, (0.01 * sin((w * 2))) }, { (0.8 * sin((w * 2))), 0, 0 }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (4 * sin((w + 0.4))), 0, (9 * sin((w - 0.5))) })
		r.Tail = T(nil, { 0, 0, (10 * sin((w * 2))) })
		r.LegL = T(nil, { (1 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-1) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.03 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) })
		r.Head = T(nil, { ((-2) + (3 * sin((w * 2)))), 0, (5 * sin((w + 1))) })
		r.Tail = T(nil, { 0, 0, (14 * sin((w * 2))) })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.55) * d) })
		r.Body = T(nil, { (6 * d), (78 * d), 0 })
		r.Head = T(nil, { (28 * d), 0, (22 * d) })
		r.Tail = T(nil, { 0, 0, (34 * d) })
		r.LegL = T(nil, { (30 * d), 0, (16 * d) })
		r.LegR = T(nil, { ((-26) * d), 0, ((-16) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.12, 0.55, (-0.55), 0.8, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-16), 0.55, 14, 0.8, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-24), 0.55, 28, 0.8, 8, 1, 0 }), 0, k(t, { 0, 0, 0.55, 10, 1, 0 }) })
	r.Tail = T(nil, { 0, 0, k(t, { 0, 0, 0.3, 18, 0.55, (-24), 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.55, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.3, (-26), 0.55, 14, 1, 0 }), 0, 0 })
	return r
end
function POSE.F6Orrery(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Eye = T({ 0, 0, (0.05 * sin(w)) }, { (4 * sin(w)), 0, (8 * sin((w + 1.5))) })
		r.Ring = T(nil, { 0, (360 * t), 0 })
		r.RingR = T(nil, { (10 * sin(w)), 0, 0 })
		r.RingL = T(nil, { 0, 0, (12 * sin((w + 1))) })
		r.Tent = T(nil, { (5 * sin(w)), 0, (5 * sin((w + 1))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, 0.0 })
		r.Eye = T({ 0, 0, (0.06 * sin((w * 2))) }, { (3 * sin((w * 2))), 0, (8 * sin(w)) })
		r.Ring = T(nil, { 0, ((360 * t) * 2), 0 })
		r.RingR = T(nil, { (14 * sin(w)), 0, 0 })
		r.RingL = T(nil, { 0, 0, (16 * sin((w + 1))) })
		r.Tent = T(nil, { (9 * sin((w * 2))), 0, (9 * sin(((w * 2) + 1))) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.8) * d) })
		r.Eye = T(nil, { (30 * d), 0, (40 * d) }, (1 - (0.2 * d)))
		r.Ring = T(nil, { 0, (200 * d), 0 }, (1 - (0.95 * d)))
		r.RingR = T(nil, { (40 * d), 0, 0 }, (1 - (0.95 * d)))
		r.RingL = T(nil, { 0, 0, (50 * d) }, (1 - (0.95 * d)))
		r.Tent = T(nil, { (40 * d), 0, 0 }, (1 - (0.7 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.14, 0.55, (-0.2), 1, 0 }), 0 })
	r.Eye = T(nil, { k(t, { 0, 0, 0.3, (-12), 0.55, 8, 1, 0 }), 0, 0 }, (1 + (0.12 * k(t, { 0, 0, 0.3, 1, 0.55, 0, 1, 0 }))))
	r.Ring = T(nil, { 0, k(t, { 0, 0, 0.55, 540, 1, 720 }), 0 })
	r.RingR = T(nil, { k(t, { 0, 0, 0.55, 50, 1, 0 }), 0, 0 })
	r.RingL = T(nil, { 0, 0, k(t, { 0, 0, 0.55, (-60), 1, 0 }) })
	r.Tent = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.55, 18, 1, 0 }), 0, 0 })
	return r
end
