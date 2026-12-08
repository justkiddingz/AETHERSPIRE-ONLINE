# Natural two-hand grip for the greatsword BASIC moves (user 2026-12-08 "the basic attack holds the sword strangely").
# exec'd INSIDE the greatsword_skills_v2 namespace; call regrip(MOVES, names) after build_gs().
# Why it was wrong: the grip welds the back edge (item +X) to hand +Y = "toward the elbow". The moves chose the back edge from the direction of
# the cut alone, so the forearm had to come from there and both wrists flipped (150-177 deg). Here the roll round the blade is free, the blade
# may tilt and the hands may shift a little; the choice is made for the WHOLE move at once (so the sword never rolls over between two keys).
GRIP_LOG = []
SWORD_SCALE = globals().get("SWORD_SCALE", 1.0)
_RPOLES = ((1, -0.6, 0.3), (1, -1, 0), (1, -0.2, 0.5), (0.6, -1, 0.4), (1, 0.2, 0.3), (0.8, -1, -0.4), (1, -1, 1), (0.3, -1, 0.6))
_LPOLES = ((-1, -0.6, 0.2), (-1, -1, 0), (-1, -0.2, 0.4), (-0.6, -1, 0.3), (-1, 0.2, 0.2), (-0.8, -1, -0.5), (-0.3, -1, 0.5))


# ---- body collision (part half sizes measured on the preview rig, roblox axes)
_SOLIDS = (("UpperTorso", Vector((0.70, 0.72, 0.43))), ("Head", Vector((0.60, 0.60, 0.60))), ("LowerTorso", Vector((0.70, 0.18, 0.43))))
_LIMB = {"Hand": (0.30, 0.12, 0.36), "LowerArm": (0.30, 0.40, 0.36)}


def _depth(p, inv):
    worst = 0.0
    for iv, half in inv:
        q = iv @ p
        d = min(half.x - abs(q.x), half.y - abs(q.y), half.z - abs(q.z)) + 0.05  # 0.05 = keep a little air
        if d > 0 and q.z > 0 and half.z < 0.5:
            d *= 3.0  # back half of the torso: it shows through to the game camera behind
        worst = max(worst, d)
    return worst


def _solids(W):
    return [(W[n].inverted(), half) for n, half in _SOLIDS]


def _arm_hit(W, side, inv):
    """how deep this side's hand and forearm sit inside the body"""
    total = 0.0
    for part, (hx, hy, hz) in _LIMB.items():
        M = W[side + part]
        total += max(_depth(M @ Vector((x, y, z)), inv) for x in (-hx, 0, hx) for y in (-hy, 0, hy) for z in (-hz, 0, hz))
    return total


def _blade_hit(piv, inv):
    k = SWORD_SCALE
    return max(_depth(piv @ Vector((x * k, y * k, 0)), inv) for y in (0.9, 1.7, 2.5, 3.3, 4.1, 4.7) for x in (-0.35, 0.35))


def _bend(tr, side):
    return 2 * math.acos(min(1.0, abs(tr[side + "Wrist"].to_quaternion().w)))


def _soft(a):  # a wrist is comfortable up to ~60 deg, ugly beyond ~85
    return a + 3.0 * max(0.0, a - math.radians(62))


def _try(side, tr0, hand, pole):
    n = len(warnings)
    tr = dict(tr0)
    W = solve_arm(tr, fk(tr), side, hand, pole, "grip")
    miss = len(warnings) - n
    del warnings[n:]
    return tr, W, miss


TIP_ALLOW = globals().get("TIP_ALLOW", {})  # move -> how far the tip may sink under the floor (planting moves)


def _candidates(k, base, name=""):
    """the best few ways of holding this one key"""
    spec = _idle_spec
    grip0, head0, edge0 = k["Rhold"]
    grip0, h0, e0 = Vector(grip0), Vector(head0).normalized(), Vector(edge0).normalized()
    a1 = h0.orthogonal().normalized()
    a2 = h0.cross(a1).normalized()
    W0 = fk(base)
    inv = _solids(W0)  # torso and head do not depend on the arms
    chest = W0["UpperTorso"].to_3x3()
    cr, cu, cf = chest @ Vector((1, 0, 0)), chest @ Vector((0, 1, 0)), chest @ Vector((0, 0, -1))

    def right(roll, pole, tilt=(0, 0), shift=(0, 0, 0)):
        h = (h0 + a1 * tilt[0] + a2 * tilt[1]).normalized()
        e = (e0 - h * e0.dot(h)).normalized()
        e = Matrix.Rotation(math.radians(roll), 3, h) @ e
        piv = item_frame(tuple(grip0 + Vector(shift)), tuple(h), tuple(e))
        tr, W, miss = _try("Right", base, hold_hand(piv, **spec.holdR), pole)
        off = abs((roll + 180) % 360 - 180)  # how far the cutting edge is turned from the direction of the cut
        left_grip = _depth(piv @ Vector((0, k["Lon"], 0)), inv) if "Lon" in k else 0.0  # the other hand has to get there too
        cost = (_soft(_bend(tr, "Right")) + (1.2 if k.get("flat") else 0.12) * math.radians(off) + 1.1 * h.angle(h0) + 0.45 * Vector(shift).length + 12 * miss
                + 14 * (_arm_hit(W, "Right", inv) + left_grip + _blade_hit(piv, inv))
                + 5 * max(0.0, GROUND_Y - TIP_ALLOW.get(name, 0.1) - (piv @ Vector((0, 4.7 * SWORD_SCALE, 0))).y))
        return {"cost": cost, "tr": tr, "piv": piv, "roll": roll, "re": W["RightLowerArm"].translation.copy(), "pole": pole, "tilt": tilt,
                "shift": shift}

    per_roll = [min((right(roll, p) for p in _RPOLES), key=lambda c: c["cost"]) for roll in range(0, 360, 15)]
    per_roll.sort(key=lambda c: c["cost"])
    out = []
    for c in per_roll[:12]:
        opts = [c] + [right(c["roll"], c["pole"], (x, y)) for x in (-0.5, -0.25, 0, 0.25, 0.5) for y in (-0.5, -0.25, 0, 0.25, 0.5)]
        c = min(opts, key=lambda o: o["cost"])
        # the hands may move out from the body (chest frame: forward, sideways, up / down)
        shifts = [tuple(cf * f + cr * r + cu * u) for f in (0, 0.3, 0.6, 0.9) for r in (-0.4, 0, 0.4) for u in (-0.35, 0, 0.35, 0.7)]
        c = min([c] + [right(c["roll"], c["pole"], c["tilt"], s) for s in shifts], key=lambda o: o["cost"])
        c = min([c] + [right(c["roll"], p, c["tilt"], c["shift"]) for p in _RPOLES], key=lambda o: o["cost"])
        if "Lon" not in k:  # one-handed key: the left arm is posed elsewhere
            out.append({"cost": c["cost"], "tr": c["tr"], "piv": c["piv"], "re": c["re"], "le": W0["LeftLowerArm"].translation.copy(),
                        "roll": c["roll"], "h": h0})
            continue
        # left hand: free to turn about the hilt
        hr = spec.holdR
        best = None
        for lon in (k["Lon"], k["Lon"] - 0.15, k["Lon"] + 0.12):
            g = Vector(hr.get("grip", (0, 0, 0))) + Vector((0, lon, 0))
            for turn in range(0, 360, 15):
                hand = c["piv"] @ T(*g) @ Ry(turn) @ hand_rot(hr.get("shaft", (0, 1, 0)), hr.get("forearm", (0, 0, 1))) @ T(0, HAND_BACK, 0)
                for pole in _LPOLES:
                    tr, W, miss = _try("Left", c["tr"], hand, pole)
                    elbow = W["LeftLowerArm"].translation
                    cost = (_soft(_bend(tr, "Left")) + 12 * miss + 1.5 * max(0.0, elbow.x - c["re"].x + 0.4) + 0.5 * abs(lon - k["Lon"])
                            + 14 * _arm_hit(W, "Left", inv))
                    if best is None or cost < best[0]:
                        best = (cost, tr, elbow.copy())
        out.append({"cost": c["cost"] + best[0], "tr": best[1], "piv": c["piv"], "re": c["re"], "le": best[2], "roll": c["roll"], "h": h0})
    return out


def _fixed(pose):  # an idle key: nothing to choose
    W = fk(pose)
    piv = W["RightHand"] @ mount_of(**_idle_spec.holdR)
    return {"cost": 0.0, "tr": pose, "piv": piv, "re": W["RightLowerArm"].translation.copy(), "le": W["LeftLowerArm"].translation.copy(),
            "roll": 0, "h": (piv.to_3x3() @ Vector((0, 1, 0))).normalized()}


def _turn(a, b):
    return a.to_quaternion().rotation_difference(b.to_quaternion()).angle % (2 * math.pi)


def _between_hit(a, b):
    total = 0.0
    for u in (0.33, 0.66):
        W = fk({j: m.lerp(b["tr"].get(j, m), u) for j, m in a["tr"].items()})
        inv = _solids(W)
        total += _arm_hit(W, "Right", inv) + _arm_hit(W, "Left", inv)
    return total


def _step_cost(a, b):
    spin = _turn(a["piv"], b["piv"])
    spin = min(spin, 2 * math.pi - spin)
    swing = a["h"].angle(b["h"])  # the part of the rotation the move itself asks for
    cost = 1.6 * max(0.0, spin - swing - 0.25) + 0.35 * ((a["re"] - b["re"]).length + (a["le"] - b["le"]).length)
    for j in ("RightWrist", "LeftWrist", "RightShoulder", "LeftShoulder"):
        d = _turn(a["tr"][j], b["tr"][j])
        cost += 0.18 * min(d, 2 * math.pi - d)
    return cost + 6 * _between_hit(a, b)


def regrip(moves, names):
    _idle_spec.ref_torso = None
    for name in names:
        src = MOVES_SRC[name]["Keys"]
        keys = moves[name]["Keys"]
        layers = []
        for k, built in zip(src, keys):
            if k.get("fromKey"):  # starts on another move's hold pose: take it AFTER that move was re-gripped
                ref = k["fromKey"]
                at_ = MOVES_SRC[ref]["Strike"]
                built["pose"] = dict(next(kk for kk in moves[ref]["Keys"] if abs(kk["t"] - at_) < 1e-6)["pose"])
            if k.get("idle") or "Rhold" not in k:
                layers.append([_fixed(built["pose"])])
            else:
                layers.append(_candidates(k, built["pose"], name))
        total = [c["cost"] for c in layers[0]]
        back = []
        for i in range(1, len(layers)):
            nxt, ptr = [], []
            for c in layers[i]:
                j = min(range(len(layers[i - 1])), key=lambda n: total[n] + _step_cost(layers[i - 1][n], c))
                nxt.append(total[j] + _step_cost(layers[i - 1][j], c) + c["cost"])
                ptr.append(j)
            total, back = nxt, back + [ptr]
        pick = min(range(len(total)), key=lambda n: total[n])
        chosen = [pick]
        for ptr in reversed(back):
            chosen.append(ptr[chosen[-1]])
        chosen.reverse()
        for i, (built, c) in enumerate(zip(keys, (layers[i][n] for i, n in enumerate(chosen)))):
            built["pose"] = c["tr"]
            if len(layers[i]) > 1:
                GRIP_LOG.append((name, built["t"], round(math.degrees(_bend(c["tr"], "Right"))), round(math.degrees(_bend(c["tr"], "Left"))), c["roll"]))
