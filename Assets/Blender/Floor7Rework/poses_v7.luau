local RIG = {}
RIG.F7Dawnblade = {
	Body = { { 0, 0, 0.65 } },
	Head = { { 0, 0, 1.5 }, "Body" },
	ArmL = { { -0.5, 0.0, 1.2 }, "Body" },
	ArmR = { { 0.5, 0.0, 1.2 }, "Body" },
	LegL = { { -0.17, 0.0, 0.64 }, "Body" },
	LegR = { { 0.17, 0.0, 0.64 }, "Body" },
	WingL = { { -0.22, 0.28, 1.18 }, "Body" },
	WingR = { { 0.22, 0.28, 1.18 }, "Body" },
	Motes = { { 0, 0, 1.3 } },
}
RIG.F7Skyarcher = {
	Body = { { 0, 0, 0.1 } },
	Head = { { 0, 0, 1.2 }, "Body" },
	ArmL = { { -0.2, 0.0, 1.05 }, "Body" },
	ArmR = { { 0.2, 0.0, 1.05 }, "Body" },
	LegL = { { -0.13, 0.0, 0.1 }, "Body" },
	LegR = { { 0.13, 0.0, 0.1 }, "Body" },
	WingL = { { -0.2, 0.26, 1.0 }, "Body" },
	WingR = { { 0.2, 0.26, 1.0 }, "Body" },
	Motes = { { 0, 0, 1.0 } },
}
RIG.F7Bulwark = {
	Body = { { 0, 0, 0.6 } },
	Head = { { 0, 0, 1.45 }, "Body" },
	ArmL = { { -0.68, 0.0, 1.2 }, "Body" },
	ArmR = { { 0.68, 0.0, 1.2 }, "Body" },
	LegL = { { -0.24, 0.0, 0.62 }, "Body" },
	LegR = { { 0.24, 0.0, 0.62 }, "Body" },
	WingL = { { -0.3, 0.3, 1.1 }, "Body" },
	WingR = { { 0.3, 0.3, 1.1 }, "Body" },
	Ring = { { 0, 0, 0.03 } },
}
RIG.F7Choirmage = {
	Body = { { 0, 0, 0.06 } },
	Head = { { 0, 0, 1.1 }, "Body" },
	ArmL = { { -0.22, 0.0, 0.98 }, "Body" },
	ArmR = { { 0.22, 0.0, 0.98 }, "Body" },
	Orbs = { { 0, 0, 1.2 } },
}
RIG.F7Duelist = {
	Body = { { 0, 0, 0.82 } },
	Head = { { 0, 0, 1.7 }, "Body" },
	ArmL = { { -0.4, 0.0, 1.35 }, "Body" },
	ArmR = { { 0.4, 0.0, 1.35 }, "Body" },
	LegL = { { -0.16, 0.04, 0.82 }, "Body" },
	LegR = { { 0.16, 0.04, 0.82 }, "Body" },
	WingL = { { -0.16, 0.24, 1.3 }, "Body" },
	WingR = { { 0.16, 0.24, 1.3 }, "Body" },
}
RIG.F7Veilwarden = {
	Body = { { 0, 0, 0.5 } },
	Head = { { 0, 0, 1.8 }, "Body" },
	ArmL = { { -0.32, 0.0, 1.6 }, "Body" },
	ArmR = { { 0.32, 0.0, 1.6 }, "Body" },
	LegL = { { -0.15, 0.0, 0.1 }, "Body" },
	LegR = { { 0.15, 0.0, 0.1 }, "Body" },
	Blades = { { 0, 0.46, 2.0 }, "Body" },
}
local POSE = {}
function POSE.F7Dawnblade(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.02 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.015 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.6))), 0, (10 * sin((w + 0.4))) })
		r.ArmR = T(nil, { (2 * sin(((w * 2) + 1))), 0, (3 * sin((w * 2))) })
		r.ArmL = T(nil, { ((-2) * sin(((w * 2) + 1))), 0, ((-2) * sin(w)) })
		r.LegL = T(nil, { (1.5 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-1.5) * sin((w * 2))), 0, 0 })
		r.WingL = T(nil, { 0, ((-8) * sin((w * 2))), (3 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (8 * sin((w * 2))), ((-3) * sin(((w * 2) + 1))) })
		r.Motes = T({ 0, 0, (0.06 * sin((w * 2))) }, { 0, 0, (30 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (3 + sin((w * 2))), 0, (4 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-22) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, 3 })
		r.LegL = T(nil, { (24 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-24) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-16) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (16 * sin((w * 2))), 0 })
		r.Motes = T(nil, { 0, 0, (60 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.55) * d) })
		r.Body = T(nil, { (60 * d), 0, (10 * d) })
		r.Head = T(nil, { (28 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-34) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (40 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (24 * d), 0, ((-8) * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		r.Motes = T(nil, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.56, (-0.95), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-14), 0.56, 22, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, (-10), 0.56, 8, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-16), 0.56, 14, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-145), 0.44, (-160), 0.56, 40, 0.8, 14, 1, 0 }), 0, k(t, { 0, 0, 0.32, 10, 0.56, (-10), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, (-40), 0.56, 20, 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 10, 0.56, (-12), 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.32, (-34), 0.56, 14, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.32, 34, 0.56, (-14), 1, 0 }), 0 })
	return r
end
function POSE.F7Skyarcher(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T(nil, { (1.2 * sin((w * 2))), 0, (3 * sin(w)) }, sq((0.012 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (14 * sin((w + 0.2))) })
		r.ArmL = T(nil, { (2.5 * sin(((w * 2) + 1))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 3))), 0, ((-2) * sin(w)) })
		r.WingL = T(nil, { 0, ((-9) * sin(((w * 3) + 1))), (3 * sin(((w * 3) + 2))) })
		r.WingR = T(nil, { 0, (9 * sin(((w * 3) + 1))), ((-3) * sin(((w * 3) + 2))) })
		r.Motes = T({ 0, 0, (0.05 * sin((w * 3))) }, { 0, 0, (40 * sin(w)) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { (4 + sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-3) })
		r.ArmR = T(nil, { (18 * sin(w)), 0, 3 })
		r.LegL = T(nil, { (18 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-18) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-20) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (20 * sin((w * 2))), 0 })
		r.Motes = T(nil, { 0, 0, (70 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.35) * d) })
		r.Body = T(nil, { ((-65) * d), 0, (8 * d) })
		r.Head = T(nil, { ((-30) * d), 0, (18 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-50) * d), 0, (40 * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		r.Motes = T(nil, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.5, (-0.2), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, 8, 0.46, 10, 0.5, (-12), 0.78, (-3), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-14), 0.5, 6, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-8), 0.5, 8, 1, 0 }), 0, k(t, { 0, 0, 0.3, 10, 0.5, (-4), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.22, (-78), 0.46, (-86), 0.58, (-70), 1, 0 }), 0, k(t, { 0, 0, 0.22, 10, 0.5, 4, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.22, (-60), 0.46, (-92), 0.5, (-40), 0.7, (-10), 1, 0 }), 0, k(t, { 0, 0, 0.46, 40, 0.5, 10, 1, 0 }) })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.3, (-26), 0.5, 10, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.3, 26, 0.5, (-10), 1, 0 }), 0 })
	r.Motes = T(nil, { 0, 0, k(t, { 0, 0, 0.5, 160, 1, 0 }) })
	return r
end
function POSE.F7Bulwark(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.025 * sin((w * 2))) }, { (1.5 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (8 * sin(w)) })
		r.ArmL = T(nil, { (2 * sin(((w * 2) + 1))), 0, (2 * sin((w * 2))) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 2))), 0, ((-2) * sin((w * 2))) })
		r.WingL = T(nil, { 0, ((-4) * sin((w * 2))), (2 * sin(((w * 2) + 1))) })
		r.WingR = T(nil, { 0, (4 * sin((w * 2))), ((-2) * sin(((w * 2) + 1))) })
		r.Ring = T(nil, { 0, 0, (t * 360) }, (1 + (0.04 * sin((w * 2)))))
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 2, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-8) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (16 * sin(w)), 0, 2 })
		r.LegL = T(nil, { (20 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-20) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-8) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (8 * sin((w * 2))), 0 })
		r.Ring = T(nil, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.5) * d) })
		r.Body = T(nil, { (14 * d), (70 * d), (8 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-20) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-40) * d), 0, (40 * d) })
		r.LegL = T(nil, { (30 * d), 0, (8 * d) })
		r.LegR = T(nil, { (20 * d), 0, ((-8) * d) })
		r.WingL = T(nil, { 0, (30 * d), (8 * d) })
		r.WingR = T(nil, { 0, ((-30) * d), ((-8) * d) })
		r.Ring = T(nil, nil, (1 - (0.9 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.32, 0.25, 0.56, (-0.8), 0.8, (-0.3), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.32, (-12), 0.56, 20, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.32, (-8), 0.56, 8, 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, 16, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.32, (-140), 0.46, (-150), 0.56, 45, 0.8, 16, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.32, (-10), 0.56, (-62), 0.76, (-30), 1, 0 }), 0, 0 })
	r.LegL = T(nil, { k(t, { 0, 0, 0.32, (-8), 0.56, 12, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.32, 8, 0.56, (-10), 1, 0 }), 0, 0 })
	r.Ring = T(nil, { 0, 0, k(t, { 0, 0, 0.56, 180, 1, 360 }) }, (1 + (0.1 * k(t, { 0, 0, 0.56, 1, 1, 0 }))))
	return r
end
function POSE.F7Choirmage(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.07 + (0.05 * sin(w))) }, { (1 * sin((w * 2))), 0, (3 * sin(w)) })
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.7))), 0, (12 * sin((w + 0.9))) })
		r.ArmL = T(nil, { (4 * sin((w * 2))), 0, (3 * sin(w)) })
		r.ArmR = T(nil, { (3 * sin(((w * 2) + 2))), 0, ((-3) * sin(w)) })
		r.Orbs = T({ 0, 0, (0.05 * sin(w)) }, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.08 * sin((w * 2))) })
		r.Body = T(nil, { 4, 0, (4 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (8 * sin(w)), 0, 2 })
		r.Orbs = T(nil, { 0, 0, (t * 360) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.1) * d) })
		r.Body = T(nil, { (70 * d), 0, (10 * d) })
		r.Head = T(nil, { (30 * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-40) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-60) * d), 0, (36 * d) })
		r.Orbs = T({ 0, 0, ((-0.8) * d) }, nil, (1 - (0.95 * d)))
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.15, 0.5, (-0.35), 1, 0 }), k(t, { 0, 0, 0.3, 0.2, 0.5, 0, 1, 0 }) })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.5, 14, 0.78, 3, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-22), 0.5, 12, 1, 0 }), 0, 0 })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-110), 0.44, (-118), 0.5, (-50), 0.78, (-12), 1, 0 }), 0, k(t, { 0, 0, 0.3, 18, 0.5, (-8), 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-90), 0.44, (-98), 0.5, (-40), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-20), 0.5, 12, 1, 0 }) })
	r.Orbs = T({ 0, k(t, { 0, 0, 0.5, 0, 0.58, (-0.6), 1, 0 }), 0 }, { 0, 0, (t * 720) }, (1 + (0.25 * k(t, { 0, 0, 0.44, 1, 0.6, 0.6, 1, 0 }))))
	return r
end
function POSE.F7Duelist(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.04 * sin((w * 2))) }, { (2 * sin((w * 2))), 0, (5 * sin(w)) }, sq((0.02 * sin((w * 2)))))
		r.Head = T(nil, { (3 * sin(((w * 2) + 0.5))), 0, (12 * sin((w + 0.8))) })
		r.ArmL = T(nil, { (5 * sin((w * 2))), 0, ((-9) * sin(((w * 2) + 0.5))) })
		r.ArmR = T(nil, { (5 * sin(((w * 2) + 1.6))), 0, (9 * sin((((w * 2) + 0.5) + 3.1))) })
		r.LegL = T(nil, { (2 * sin((w * 2))), 0, 0 })
		r.LegR = T(nil, { ((-2) * sin((w * 2))), 0, 0 })
		r.WingL = T(nil, { 0, ((-6) * sin(((w * 2) + 2))), (2 * sin((w * 2))) })
		r.WingR = T(nil, { 0, (6 * sin(((w * 2) + 2))), ((-2) * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.06 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 4, 0, (6 * sin(w)) })
		r.Head = T(nil, { (-3), 0, (8 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-14) * sin(w)), 0, (-6) })
		r.ArmR = T(nil, { (14 * sin(w)), 0, 6 })
		r.LegL = T(nil, { (26 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-26) * sin(w)), 0, 0 })
		r.WingL = T(nil, { 0, ((-14) * sin((w * 2))), 0 })
		r.WingR = T(nil, { 0, (14 * sin((w * 2))), 0 })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.7) * d) })
		r.Body = T(nil, { ((-56) * d), 0, (12 * d) })
		r.Head = T(nil, { ((-26) * d), 0, (22 * d) })
		r.ArmL = T(nil, { ((-50) * d), 0, ((-40) * d) })
		r.ArmR = T(nil, { ((-44) * d), 0, (40 * d) })
		r.LegL = T(nil, { (34 * d), 0, (10 * d) })
		r.LegR = T(nil, { (26 * d), 0, ((-10) * d) })
		r.WingL = T(nil, { 0, (40 * d), (10 * d) })
		r.WingR = T(nil, { 0, ((-40) * d), ((-10) * d) })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.28, 0.2, 0.5, (-1.0), 0.8, (-0.4), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 20, 0.8, 6, 1, 0 }), 0, k(t, { 0, 0, 0.28, 26, 0.38, 30, 0.5, (-26), 0.8, (-6), 1, 0 }) })
	r.Head = T(nil, { k(t, { 0, 0, 0.28, (-8), 0.5, 12, 1, 0 }), 0, k(t, { 0, 0, 0.28, (-14), 0.5, 12, 1, 0 }) })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.28, (-150), 0.38, (-160), 0.5, 30, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.28, 20, 0.5, (-40), 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.28, (-150), 0.4, (-160), 0.52, 30, 0.8, 10, 1, 0 }), 0, k(t, { 0, 0, 0.28, (-20), 0.52, 40, 1, 0 }) })
	r.LegL = T(nil, { k(t, { 0, 0, 0.28, (-10), 0.5, 14, 1, 0 }), 0, 0 })
	r.LegR = T(nil, { k(t, { 0, 0, 0.28, 10, 0.5, (-14), 1, 0 }), 0, 0 })
	r.WingL = T(nil, { 0, k(t, { 0, 0, 0.28, (-30), 0.5, 12, 1, 0 }), 0 })
	r.WingR = T(nil, { 0, k(t, { 0, 0, 0.28, 30, 0.5, (-12), 1, 0 }), 0 })
	return r
end
function POSE.F7Veilwarden(clip, t)
	local w = t * TAU
	if clip == "idle" then
		local r = {}
		r.Body = T({ 0, 0, (0.025 * sin((w * 2))) }, { (1 * sin((w * 2))), 0, (2 * sin(w)) }, sq((0.01 * sin((w * 2)))))
		r.Head = T(nil, { (2 * sin((w * 2))), 0, (12 * sin((w + 0.3))) })
		r.ArmL = T(nil, { (2 * sin((w * 2))), 0, (2 * sin(w)) })
		r.ArmR = T(nil, { (2 * sin(((w * 2) + 2))), 0, ((-2) * sin(w)) })
		r.Blades = T({ 0, 0, (0.06 * sin(w)) }, { (3 * sin(w)), 0, (4 * sin((w * 2))) })
		return r
	end
	if (clip == "walk") then
		local r = {}
		r.Move = T({ 0, 0, (0.05 * abs(sin((w * 2)))) })
		r.Body = T(nil, { 3, 0, (3 * sin(w)) })
		r.Head = T(nil, { (-2), 0, (6 * sin((w + 1))) })
		r.ArmL = T(nil, { ((-10) * sin(w)), 0, (-2) })
		r.ArmR = T(nil, { (10 * sin(w)), 0, 2 })
		r.LegL = T(nil, { (14 * sin(w)), 0, 0 })
		r.LegR = T(nil, { ((-14) * sin(w)), 0, 0 })
		r.Blades = T({ 0, 0, (0.1 * sin((w * 2))) }, { 0, 0, (8 * sin(w)) })
		return r
	end
	if (clip == "death") then
		local d = dcurve(t)
		local r = {}
		r.Move = T({ 0, 0, ((-0.3) * d) })
		r.Body = T(nil, { ((-60) * d), 0, (10 * d) })
		r.Head = T(nil, { ((-26) * d), 0, (20 * d) })
		r.ArmL = T(nil, { ((-30) * d), 0, ((-38) * d) })
		r.ArmR = T(nil, { ((-30) * d), 0, (38 * d) })
		r.LegL = T(nil, { (26 * d), 0, (8 * d) })
		r.LegR = T(nil, { (22 * d), 0, ((-8) * d) })
		r.Blades = T({ 0, 0, ((-1.9) * d) }, { (70 * d), 0, 0 })
		return r
	end
	local r = {}
	r.Move = T({ 0, k(t, { 0, 0, 0.3, 0.2, 0.55, (-0.4), 0.8, (-0.15), 1, 0 }), 0 })
	r.Body = T(nil, { k(t, { 0, 0, 0.3, (-10), 0.55, 12, 0.8, 4, 1, 0 }), 0, 0 })
	r.Head = T(nil, { k(t, { 0, 0, 0.3, (-14), 0.55, 10, 1, 0 }), 0, 0 })
	r.ArmL = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.4, (-78), 0.55, (-30), 1, 0 }), 0, k(t, { 0, 0, 0.3, (-24), 0.55, 10, 1, 0 }) })
	r.ArmR = T(nil, { k(t, { 0, 0, 0.3, (-70), 0.4, (-78), 0.55, (-30), 1, 0 }), 0, k(t, { 0, 0, 0.3, 24, 0.55, (-10), 1, 0 }) })
	r.Blades = T({ 0, k(t, { 0, 0, 0.3, 0.35, 0.4, 0.5, 0.55, (-2.2), 0.8, (-0.7), 1, 0 }), k(t, { 0, 0, 0.3, 0.3, 0.55, (-0.2), 1, 0 }) }, { k(t, { 0, 0, 0.3, (-22), 0.4, (-26), 0.55, 70, 0.8, 24, 1, 0 }), 0, 0 }, (1 + (0.35 * k(t, { 0, 0, 0.4, 0, 0.55, 1, 0.8, 0.4, 1, 0 }))))
	return r
end
