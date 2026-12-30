"""Parametric model of the underwater electrode-feed welding gun (build123d).

Frame: X = forward (towards the weld), Y = side, Z = up. Barrel axis is Y=0, Z=0,
the head's front face is X=0. Units: mm.
"""
import math
import build123d as bd

# ---------------------------------------------------------------- parameters
ELECTRODE_L, CORE_R, COAT_R, BARE_L = 350.0, 2.0, 3.2, 25.0

# telescope: stage 0 is fixed in the head, stage 5 is the rearmost and thinnest
N_SLIDE = 5
WALL, FLANGE, GAP = 1.2, 0.9, 0.3          # tube wall, collar height, radial running gap
STAGE_L, COLLAR_L, LIP_L = 50.0, 10.0, 2.0
R5 = 5.5                                   # outer radius of the rearmost stage
RO = [R5 + (N_SLIDE - i) * (WALL + FLANGE + GAP) for i in range(N_SLIDE + 1)]   # 17.5 ... 5.5
S0_FRONT, S0_REAR = -66.0, -122.0
PITCH = STAGE_L - COLLAR_L - LIP_L         # 38
STROKE = N_SLIDE * PITCH                   # 190

# feed wheel and ratchet
WHEEL_R, TEETH = 18.0, 30
WC = (-42.0, -(COAT_R + WHEEL_R))          # wheel centre (X, Z)
RAT_HI, RAT_LO = 14.5, 12.7
CLICKS = 2                                 # ratchet teeth per trigger pull
ARM_SWING = CLICKS * 360 / TEETH           # 24 deg
ARM_LUG_R, PAWL_R = 10.0, 18.3
FEED_PER_PULL = math.radians(ARM_SWING) * WHEEL_R

# trigger
TP = (-140.0, -28.0)                       # pivot (X, Z)
TRIG_LUG_R = 14.0
ROD_TRAVEL = 2 * ARM_LUG_R * math.sin(math.radians(ARM_SWING / 2))
TRIG_SWING = 2 * math.degrees(math.asin(ROD_TRAVEL / 2 / TRIG_LUG_R))

BODY_HY, BODY_BOT = 26.0, -48.0
SCREWS = [(-12, 19), (-12, -32), (-76.5, 21.7), (-72, -43.4), (-95, -23.2),
          (-166.5, -38), (-190.5, -38), (-222, -24)]
GUARD_SCREW = [(-22.5, 10.5), (-22.5, -10.5)]     # X, Y  (vertical)
FOOT_SCREW = [(11.0, -201.0), (-11.0, -201.0)]      # Y, Z  (along X)
CABLE_DIR = (-0.7071, 0.0, -0.7071)
CABLE_EXIT = (-275.0, 0.0, -209.0)


# ------------------------------------------------------------------- helpers
def slab(pts, y0, y1):
    """Polygon in (X, Z) extruded from Y=y0 to Y=y1."""
    face = bd.make_face(bd.Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return bd.extrude(face, y1 - y0, dir=(0, 1, 0))


def ycyl(x, z, r, y0, y1):
    return bd.Pos(x, (y0 + y1) / 2, z) * bd.Rot(90, 0, 0) * bd.Cylinder(r, abs(y1 - y0))


def xcyl(r, x0, x1, y=0, z=0):
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, abs(x1 - x0))


def zcyl(r, z0, z1, x=0, y=0):
    return bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(r, abs(z1 - z0))


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def turned(profile):
    """Solid of revolution about the X axis from (X, R) points."""
    face = bd.make_face(bd.Polyline(*[(x, 0, r) for x, r in profile], close=True))
    return bd.revolve(face, axis=bd.Axis.X)


def pol(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def hull2(c1, r1, c2, r2, y0, y1):
    """Slotted link plate between two bosses in the XZ plane."""
    d = math.dist(c1, c2)
    base = math.atan2(c2[1] - c1[1], c2[0] - c1[0])
    off = math.acos((r1 - r2) / d)
    q = [pol(c1, r1, math.degrees(base + off)), pol(c1, r1, math.degrees(base - off)),
         pol(c2, r2, math.degrees(base - off)), pol(c2, r2, math.degrees(base + off))]
    return slab(q, y0, y1) + ycyl(*c1, r1, y0, y1) + ycyl(*c2, r2, y0, y1)


def solid(s):
    """One clean solid; fails loudly when a boolean left loose pieces."""
    ss = s.solids()
    ss = sorted(ss, key=lambda k: -k.volume)
    assert ss, "empty result"
    assert len(ss) == 1 or ss[1].volume < 1.0, [round(k.volume, 1) for k in ss]
    return ss[0]


def soften(s, edges, sizes):
    for r in sizes:
        try:
            t = s.fillet(r, edges(s))
            if t.is_valid:
                return t
        except Exception:
            pass
    return s


# ----------------------------------------------------------------- telescope
def stage(i):
    """Tube i with its front end at X=0, running to X=-length."""
    ro = RO[i]
    length = (S0_FRONT - S0_REAR) if i == 0 else STAGE_L
    ri = ro - WALL
    if i < N_SLIDE:
        lip = RO[i + 1] + GAP
        inner = [(0, ri), (-length + LIP_L + (ri - lip), ri), (-length + LIP_L, lip), (-length, lip)]
    else:
        inner = [(0, ri), (-length, ri)]
    if i == 0:                                             # clamping flange, held by the shells
        outer = [(-length, ro), (-5, ro), (-5, 20), (-2, 20), (-2, ro), (0, ro)]
    else:                                                  # guide collar, 45 deg under for printing
        rc = ro + FLANGE
        outer = [(-length, ro), (-COLLAR_L, ro), (-COLLAR_L + FLANGE, rc), (0, rc)]
    return solid(turned(inner + outer))


def stage_front(i, feed):
    """X of tube i's front end, feed 0 = extended, 1 = fully drawn in."""
    if i == 0:
        return S0_FRONT
    rear = S0_REAR - i * PITCH * (1 - feed)
    return rear + STAGE_L


CAP_X = S0_REAR - STROKE                                   # cap seat when extended


def end_cap():
    """Rear cap with the electrode clamp. X=0 is the seat on stage 5."""
    s = turned([(8, CORE_R + .1), (8, 4.2), (0, 4.2), (0, 7.7), (-1, 8.2), (-11, 8.2), (-13, 6.2),
                (-13, 0), (-4, 0), (-4, CORE_R + .1)])
    s -= [bd.Rot(a, 0, 0) * bd.Pos(-6, 8.9, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(1.3, 8) for a in range(0, 360, 30)
          if a != 90]
    return solid(s - zcyl(1.25, 0, 10, x=-2.5))            # M3 grub screw


def electrode():
    """Rear (bare) end at X=0, running forward."""
    core = xcyl(CORE_R, 0, ELECTRODE_L)
    return solid(core + xcyl(COAT_R, BARE_L, ELECTRODE_L - 2))


# ----------------------------------------------------------------- mechanism
def feed_wheel():
    """Wheel + ratchet, axis on Y through the origin, ratchet on the +Y side."""
    n = 40
    pts = []
    for k in range(n):
        a = 360 / n * k
        pts += [pol((0, 0), WHEEL_R, a - 2.7), pol((0, 0), WHEEL_R, a + 2.7), pol((0, 0), WHEEL_R - .9, a + 4.5)]
    w = slab(pts, -6, 6)
    p, rat = 360 / TEETH, []
    for k in range(TEETH):
        a = p * k
        rat += [pol((0, 0), RAT_LO, a), pol((0, 0), (RAT_LO + RAT_HI) / 2 - .02, a + p / 2), pol((0, 0), RAT_HI, a + p - .15)]
    w = w + slab(rat, 6, 12)
    return solid(w - ycyl(0, 0, 3.15, -7, 13))


RATCHET_PHASE = 8.0
DRIVE_PAWL_A, HOLD_PAWL_A = 200.0, 8.0


def pawl():
    """Tip on the ratchet face at 0 deg, pivot at +36 deg; origin = ratchet centre."""
    o = (0, 0)
    body = slab([pol(o, 13.0, .4), pol(o, 15.1, 12.3), pol(o, 15.1, 24), pol(o, 15.4, 35),
                 pol(o, 21.0, 36), pol(o, 18.6, 18), pol(o, 16.2, .4)], 6.6, 11.6)
    c = pol(o, PAWL_R, 36)
    return solid(body + ycyl(*c, 3.0, 6.6, 11.6) - ycyl(*c, 1.6, 6, 12))


def drive_arm():
    """Rest position; origin = wheel centre."""
    o = (0, 0)
    lug, pw = pol(o, ARM_LUG_R, -90 + ARM_SWING / 2), pol(o, PAWL_R, DRIVE_PAWL_A)
    s = hull2(o, 7, lug, 4.2, 12.4, 17.4) + hull2(o, 7, pw, 3.0, 12.4, 17.4)
    return solid(s - ycyl(0, 0, 3.15, 12, 18) - ycyl(*lug, 1.6, 12, 18) - ycyl(*pw, 1.5, 12, 18))


ARM_LUG0 = pol(WC, ARM_LUG_R, -90 + ARM_SWING / 2)
TRIG_LUG0 = pol(TP, TRIG_LUG_R, -90 + TRIG_SWING / 2)


def pull_rod():
    """World position at rest."""
    s = hull2(ARM_LUG0, 3.8, TRIG_LUG0, 3.8, 18, 22)
    return solid(s - ycyl(*ARM_LUG0, 1.6, 17, 23) - ycyl(*TRIG_LUG0, 1.6, 17, 23))


def trigger():
    """World position at rest: a four-finger lever for a gloved hand."""
    front = [(-134.5, -30), (-133, -50), (-129, -60), (-129.5, -78), (-131.5, -92), (-129, -114), (-122, -132)]
    rear = [(-130, -137), (-138, -116), (-141.5, -92), (-140.5, -66), (-146, -48), (-146.4, -30)]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                a = bd.Spline(*front)
                b = bd.Spline(*rear)
                bd.Line(a @ 1, b @ 0)
                bd.Line(b @ 1, a @ 0)
            bd.make_face()
        bd.extrude(amount=11, both=True)
    s = solid(bp.part)
    s = soften(s, lambda k: [e for e in k.edges() if abs(abs(e.center().Y) - 11) < .01
                             and e.center().Z < -60 and e.length > 20], (3, 2, 1.2))
    s = s + ycyl(*TP, 6.5, -11, 17.4) + hull2(TP, 6.5, TRIG_LUG0, 4.2, 12.4, 17.4)
    # grip ribs on the finger face
    fs = bd.Spline(*[(x, 0, z) for x, z in front])
    for k in range(8):
        q = fs @ (.38 + .07 * k)
        s = s - ycyl(q.X + .9, q.Z, 1.9, -12, 12)
    return solid(s - ycyl(*TP, 2.6, -12, 18) - ycyl(*TRIG_LUG0, 1.6, 12, 18))


def trigger_spring(x0, x1):
    turns = 6
    path = bd.Helix(pitch=(x1 - x0) / turns, height=x1 - x0, radius=4.0)
    prof = bd.Plane(origin=path @ 0, z_dir=path % 0) * bd.Circle(.55)
    return bd.Pos(x0, 0, -70) * bd.Rot(0, 90, 0) * bd.sweep(prof, path=path, is_frenet=True)


LEVER_P, IDLER_C, IDLER_R = (-22.0, 17.0), (WC[0], COAT_R + 8.0), 8.0


def pressure_lever():
    pts = [(-17.5, 15), (-19, 21), (-24, 22), (-42, 18.5), (-55, 27.5), (-98, 46), (-101, 41),
           (-60, 23), (-47, 7.6), (-37, 7.6), (-24, 12.2), (-19, 12.6)]
    s = slab(pts, -11, 11)
    s = soften(s, lambda k: [e for e in k.edges() if abs(abs(e.center().Y) - 11) < .01 and e.center().X < -70], (2, 1))
    s = s - box(-52, -32.5, -5.4, 5.4, 0, 40)
    s = s - [bd.Pos(-70 - 6 * k, 0, 36.6 + 2.6 * k) * bd.Rot(90, 0, 0) * bd.Cylinder(1.6, 30) for k in range(5)]
    return solid(s - ycyl(*LEVER_P, 2.1, -12, 12) - ycyl(*IDLER_C, 1.6, -12, 12))


def idler():
    s = ycyl(0, 0, IDLER_R, -5, 5) - ycyl(0, 0, 1.65, -6, 6)
    return solid(s)


def nozzle():
    return solid(turned([(8, COAT_R + .4), (8, 6), (3, 9), (-8, 9), (-8, 12), (-12, 12), (-12, 9),
                         (-14, 9), (-14, 5.2), (-12, COAT_R + .4)]))


# ------------------------------------------------------------------ housing
def body_full():
    prof = [(0, -30), (0, 14), (-11, 26), (-84, 26), (-67, -4), (-232, -4), (-246, -14), (-246, -20), (-236, -30),
            (-214, -33), (-203, BODY_BOT), (-18, BODY_BOT), (-6, BODY_BOT), (0, -40)]
    b = slab(prof, -BODY_HY, BODY_HY)
    b = soften(b, lambda k: [e for e in k.edges() if abs(abs(e.center().Y) - BODY_HY) < .01], (5, 4, 3, 2))
    for sgn in (1, -1):
        b = b + ycyl(*WC, 25, sgn * 20, sgn * 28.5)                    # round mechanism boss of the sketch
        b = b - (ycyl(*WC, 19.5, sgn * 27.3, sgn * 30) - ycyl(*WC, 17.5, sgn * 27, sgn * 30))
        b = b - ycyl(*WC, 9, sgn * 27.3, sgn * 30)
    # --- cavities
    cuts = [
        turned([(1, 0), (1, 9.15), (-7.85, 9.15), (-7.85, 12.2), (-12.15, 12.2), (-12.15, 9.15), (-17, 9.15),
                (-17, 5.5), (-67, 5.5), (-67, 0)]),
        ycyl(*WC, 21.5, -6.6, 22.6),
        turned([(S0_FRONT + .1, 0), (S0_FRONT + .1, 17.75), (S0_FRONT - 1.85, 17.75), (S0_FRONT - 1.85, 20.2),
                (S0_FRONT - 5.15, 20.2), (S0_FRONT - 5.15, 17.75), (-260, 17.75), (-260, 0)]),
        box(-66.3, -16.2, -11.5, 11.5, 2, 40), box(-70.5, -60, -11.5, 11.5, 23, 40),                         # lever / idler slot
        # pull rod channel
        slab([(-34, -24.8), (-150, -35.4), (-150, -47.0), (-34, -36.8)], 17.5, 22.6),
        # trigger slot and side-lug pocket
        box(-157.5, -131, -11.6, 11.6, -60, -30), box(-157.5, -140, -11.6, 11.6, -31, -24.5), ycyl(*TP, 7.1, -11.6, 18),
        slab([(-133, -25), (-150, -25), (-152, -46.7), (-129, -46.7)], 11, 22.6),
        # copper strip groove, grip tenon pocket
        box(-172, -104, -5.3, 5.3, -19.9, -10), box(-199.2, -160.8, -10.2, 10.2, -50, -29.8),
        slab([(-160, -17), (-166.5, -17), (-173.5, -31), (-167, -31)], -5.5, 5.5),
        # pins
        ycyl(*WC, 3.05, -25.2, 25.2), ycyl(*TP, 2.55, -22, 24), ycyl(*LEVER_P, 2.05, -22, 22),
        ycyl(*pol(WC, PAWL_R, HOLD_PAWL_A), 1.5, 6, 24),
    ]
    for c in cuts:
        b = b - c
    for x, z in SCREWS:                                                # M3 through, head + nut pockets
        b = b - ycyl(x, z, 1.7, -30, 30) - ycyl(x, z, 3.1, 23, 30)
        b = b - bd.Pos(x, -26.5, z) * bd.Rot(90, 0, 0) * bd.extrude(bd.RegularPolygon(3.2, 6), 3.5, both=True)
    for x, y in GUARD_SCREW:
        b = b - zcyl(2.8, BODY_BOT - 1, BODY_BOT + 9, x, y)            # M4 heat-set inserts
    return b


def shells():
    b = body_full()
    right = solid(b & box(-300, 50, 0, 60, -100, 100))                 # +Y half, carries the mechanism
    left = solid(b & box(-300, 50, -60, 0, -100, 100))
    return right, left


# --------------------------------------------------------------------- grip
def sup(cx, z, hx, hy, n=2.6, m=28):
    pts = []
    for k in range(m):
        t = 2 * math.pi * k / m
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + hx * math.copysign(abs(c) ** (2 / n), c), hy * math.copysign(abs(s) ** (2 / n), s), z))
    return bd.make_face(bd.Spline(*pts, periodic=True))


SLOT_A, SLOT_B = (-164.5, -18.0), (-248.0, -186.0)


def grip_core():
    return solid(bd.loft([sup(-179, -48, 22, 20), sup(-194, -74, 26, 19), sup(-212, -110, 25, 20),
                          sup(-230, -145, 26, 19.5), sup(-246, -178, 28, 21)]))


def pad_tool(grow=0.0):
    prof = [(-187, -72), (-207, -68), (-250, -158), (-232, -164)]
    out = []
    for a, b in ((15.5 - grow, 30), (-30, -15.5 + grow)):
        f = bd.make_face(bd.Polyline(*[(x, a, z) for x, z in prof], close=True))
        if grow:
            f = bd.offset(f, grow, kind=bd.Kind.INTERSECTION)
        out.append(bd.extrude(f, b - a, dir=(0, 1, 0)))
    return out


def grip():
    core = grip_core()
    foot = slab([(-206, -170), (-206, -210), (-214, -219), (-265, -219), (-285, -199), (-285, -186), (-272, -170)], -25, 25)
    foot = soften(foot, lambda k: [e for e in k.edges() if abs(abs(e.center().Y) - 25) < .01 and e.center().X < -207], (5, 4, 3))
    s = core + foot + box(-199, -161, -10, 10, -52, -30)
    for t in pad_tool(.2):
        s = s - t
    d = bd.Vector(SLOT_B[0] - SLOT_A[0], 0, SLOT_B[1] - SLOT_A[1])
    ang = math.degrees(math.atan2(d.Z, d.X))
    s = s - bd.Pos((SLOT_A[0] + SLOT_B[0]) / 2, 0, (SLOT_A[1] + SLOT_B[1]) / 2) * bd.Rot(0, -ang, 0) * bd.Box(d.length + 6, 11, 5)
    cab = bd.Plane(origin=CABLE_EXIT, z_dir=CABLE_DIR)
    s = s - cab * bd.Pos(0, 0, -8) * bd.Cylinder(9.2, 60) - cab * bd.Pos(0, 0, -2) * bd.Cylinder(12.2, 16)
    for x in (-166.5, -190.5):
        s = s - ycyl(x, -38, 1.7, -12, 12)
    for y, z in FOOT_SCREW:
        s = s - xcyl(2.8, -216, -200, y, z)
    s = s - bd.Pos(-160, 0, -70) * bd.Rot(0, 90, 0) * bd.Cylinder(5, 22)      # spring seat
    return solid(s)


def pads():
    core, out = grip_core(), []
    for t in pad_tool(0):
        p = solid(core & t)
        sgn = 1 if p.center().Y > 0 else -1
        for k in range(8):                                                   # slanted ribs of the sketch
            p = p - bd.Pos(-206 - 4.2 * k, sgn * 19.6, -78 - 10.4 * k) * bd.Rot(0, -20, 0) * bd.Box(40, 2.4, 2.6)
        out.append(max(p.solids(), key=lambda q: q.volume))
    return out


def bus_bar():
    """Copper strip: gland -> grip -> underside of the fixed tube."""
    d = bd.Vector(SLOT_B[0] - SLOT_A[0], 0, SLOT_B[1] - SLOT_A[1])
    ang = math.degrees(math.atan2(d.Z, d.X))
    t = 1.8
    zt = -17.6
    top = box(-165.0, -106, -5, 5, zt - t, zt)
    dn = bd.Pos(SLOT_A[0] + d.X * .5, 0, SLOT_A[1] + d.Z * .5) * bd.Rot(0, -ang, 0) * bd.Box(d.length, 10, t)
    return solid(top + dn)


def gland():
    pl = bd.Plane(origin=CABLE_EXIT, z_dir=CABLE_DIR)
    s = pl * bd.Pos(0, 0, 0) * bd.Cylinder(12, 20)
    s = s + pl * bd.Pos(0, 0, 13) * bd.extrude(bd.RegularPolygon(16, 6), 5, both=True)
    s = s + pl * bd.Pos(0, 0, 24) * bd.Cone(13, 10, 12)
    return solid(s - pl * bd.Cylinder(8.6, 90))


def cable():
    p0 = bd.Vector(*CABLE_EXIT)
    d = bd.Vector(*CABLE_DIR)
    a = p0 - d * 24
    m = p0 + d * 32
    path = bd.Spline(m, (-372, 0, -262), tangents=(d, (-1, 0, .1)))
    pl = bd.Plane(origin=a, z_dir=d)
    return solid(pl * bd.Pos(0, 0, 28) * bd.Cylinder(8.3, 56) + bd.sweep(bd.Plane(origin=m, z_dir=d) * bd.Circle(8.3), path=path))


# -------------------------------------------------------------- spoon guard
#        X      Z    half-width depth
GUARD = [(-2, -48, 25, 38), (-17, -84, 37, 50), (-38, -122, 44, 54), (-66, -157, 45, 46), (-101, -186, 42, 37),
         (-150, -206, 34, 30), (-206, -216, 27, 25)]
GT = 4.0


def guard_frames():
    pts = [bd.Vector(x, 0, z) for x, z, _, _ in GUARD]
    out = []
    for i, p in enumerate(pts):
        if i == 0:
            t = bd.Vector(0, 0, -1)
        elif i == len(pts) - 1:
            t = bd.Vector(-1, 0, 0)
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        out.append((p, t, bd.Vector(t.Z, 0, -t.X)))          # n points at the hand
    return out


def guard_band(o0, o1, m=8):
    """Loft of half-ellipse bands between inward offsets o0 and o1."""
    secs = []
    for (p, t, n), (_, _, a, b) in zip(guard_frames(), GUARD):
        def arc(o):
            return [p + n * (o + (b - o) * (1 - math.cos(f))) + bd.Vector(0, (a - o) * math.sin(f), 0)
                    for f in [math.pi * (k / (2 * m) - .5) for k in range(2 * m + 1)]]
        A, B = arc(o0), arc(o1)
        ea, eb = bd.Spline(*A), bd.Spline(*B)
        w = bd.Wire([ea.edge(), bd.Line(A[-1], B[-1]).edge(), eb.edge(), bd.Line(B[0], A[0]).edge()])
        secs.append(bd.Face(w))
    return solid(bd.loft(secs))


def guard_fill(o, m=8):
    """Everything inside the spoon, from inward offset o up to the rim plane."""
    secs = []
    for (p, t, n), (_, _, a, b) in zip(guard_frames(), GUARD):
        A = [p + n * (o + (b - o) * (1 - math.cos(f))) + bd.Vector(0, (a - o) * math.sin(f), 0)
             for f in [math.pi * (k / (2 * m) - .5) for k in range(2 * m + 1)]]
        secs.append(bd.Face(bd.Wire([bd.Spline(*A).edge(), bd.Line(A[-1], A[0]).edge()])))
    return solid(bd.loft(secs))


SPLIT = 3                                                   # guard section where it is parted


def guards():
    band = guard_band(0, GT)
    p, t, n = guard_frames()[SPLIT]
    pl = bd.Plane(origin=p, x_dir=(0, 1, 0), z_dir=t)
    half = bd.Pos(0, 0, 200) * bd.Box(600, 600, 400)
    lower = band & (pl * half)
    upper = band & (pl * bd.Rot(180, 0, 0) * half)
    core = guard_fill(GT - .6)                         # filler for end plugs
    plug_u = core & box(-32, 0, -40, 40, -57, -48)
    upper = upper + plug_u
    for x, y in GUARD_SCREW:
        upper = upper - zcyl(2.2, -70, -40, x, y) - zcyl(4.2, -70, -53.5, x, y)
    plug_l = core & box(-206, -196, -40, 40, -230, -196)
    lower = lower + plug_l
    # lap tongue
    tongue = (guard_band(GT + .2, GT + 3.0) & (pl * bd.Pos(0, 0, -7) * bd.Box(600, 600, 14))) \
        + (guard_band(GT - 1.0, GT + 3.0) & (pl * bd.Pos(0, 0, 6) * bd.Box(600, 600, 12)))
    lower = lower + tongue
    for y, z in FOOT_SCREW:
        lower = lower - xcyl(2.2, -215, -190, y, z) - xcyl(4.2, -199.5, -182, y, z)
    for y in (-22, 0, 22):
        h = bd.Plane(origin=p - t * 7 + bd.Vector(0, y, 0), z_dir=n) * bd.Cylinder(1.7, 44)
        upper, lower = upper - h, lower - h
    return solid(upper), solid(lower)


# ----------------------------------------------------------------- hardware
def m3_bolt(x, z):
    y0, y1 = -23.4, 23.0
    s = ycyl(x, z, 1.5, y0, y1) + ycyl(x, z, 2.75, y1, y1 + 3) - ycyl(x, z, 1.25, y1 + 1.4, y1 + 4)
    nut = bd.Pos(x, -24.6, z) * bd.Rot(90, 0, 0) * bd.extrude(bd.RegularPolygon(3.0, 6), 1.2, both=True)
    return solid(s + nut)


def cap_screw(plane, length, r=2.0):
    s = plane * bd.Pos(0, 0, -length / 2) * bd.Cylinder(r, length) + plane * bd.Pos(0, 0, r) * bd.Cylinder(r * 1.8, 2 * r)
    return solid(s - plane * bd.Pos(0, 0, 2 * r) * bd.extrude(bd.RegularPolygon(r * .85, 6), r * .9, both=True))


# ----------------------------------------------------------------- assembly
OLIVE, BLACK, ORANGE, STEEL, COPPER, DARK, BRASS, RUBBER = (
    "#8F9226", "#23262B", "#E8641B", "#B9BEC4", "#B87333", "#3A3E45", "#C6A04A", "#17181A")

# name, material family, colour
_cache = {}


def static_parts():
    if _cache:
        return _cache
    r, l = shells()
    gu, gl = guards()
    pr, pl = sorted(pads(), key=lambda q: -q.center().Y)
    _cache.update(
        shell_right=(r, OLIVE), shell_left=(l, OLIVE), grip=(grip(), OLIVE),
        guard_upper=(gu, OLIVE), guard_lower=(gl, OLIVE),
        grip_pad_right=(pr, RUBBER), grip_pad_left=(pl, RUBBER),
        nozzle=(nozzle(), BLACK), trigger=(trigger(), STEEL), pull_rod=(pull_rod(), STEEL),
        drive_arm=(drive_arm(), STEEL), pawl=(pawl(), DARK), feed_wheel=(feed_wheel(), BRASS),
        pressure_lever=(pressure_lever(), ORANGE), idler=(idler(), STEEL),
        end_cap=(end_cap(), ORANGE), electrode=(electrode(), DARK),
        bus_bar=(bus_bar(), COPPER), cable_gland=(gland(), BLACK), cable=(cable(), RUBBER),
        **{f"stage_{i}": (stage(i), STEEL) for i in range(N_SLIDE + 1)})
    return _cache


def rot_y(c, deg):
    """Rotate about a Y-parallel axis through (X, Z)=c so that angles atan2(Z, X) grow by deg."""
    return bd.Pos(c[0], 0, c[1]) * bd.Rot(0, -deg, 0) * bd.Pos(-c[0], 0, -c[1])


def assembly(feed=0.0, pull=0.0, hardware=True):
    """feed 0..1 telescope draw-in, pull 0..1 trigger stroke. Returns {name: placed shape}."""
    P = {k: v[0] for k, v in static_parts().items()}
    col = {k: v[1] for k, v in static_parts().items()}
    arm = ARM_SWING * pull
    beta = -90 + ARM_SWING / 2 - arm
    dx = pol(WC, ARM_LUG_R, beta)[0] - ARM_LUG0[0]
    ca = -90 + TRIG_SWING / 2
    ta = math.degrees(math.acos(max(-1, min(1, math.cos(math.radians(ca)) + dx / TRIG_LUG_R))))
    trig = -ta - ca
    w = bd.Pos(WC[0], 0, WC[1])
    phase = RATCHET_PHASE - arm
    cap_x = S0_REAR - STROKE * (1 - feed)
    out = {}

    def add(name, shape, src=None):
        s = bd.Solid(shape.wrapped) if not isinstance(shape, bd.Solid) else shape
        s.label, s.color = name, bd.Color(col[src or name])
        out[name] = s

    for k in ("shell_right", "shell_left", "grip", "guard_upper", "guard_lower", "grip_pad_right", "grip_pad_left",
              "nozzle", "bus_bar", "cable_gland", "cable", "pressure_lever"):
        add(k, bd.Pos(0, 0, 0) * P[k])
    add("trigger", rot_y(TP, trig) * P["trigger"])
    add("pull_rod", bd.Pos(dx, 0, 0) * P["pull_rod"])
    add("feed_wheel", w * bd.Rot(0, -phase, 0) * P["feed_wheel"])
    add("drive_arm", w * bd.Rot(0, arm, 0) * P["drive_arm"])
    add("pawl_drive", w * bd.Rot(0, -(DRIVE_PAWL_A - 36 - arm), 0) * P["pawl"], "pawl")
    add("pawl_hold", w * bd.Rot(0, -(HOLD_PAWL_A - 36), 0) * P["pawl"], "pawl")
    add("idler", bd.Pos(IDLER_C[0], 0, IDLER_C[1]) * P["idler"])
    for i in range(N_SLIDE + 1):
        add(f"stage_{i}", bd.Pos(stage_front(i, feed), 0, 0) * P[f"stage_{i}"])
    add("end_cap", bd.Pos(cap_x, 0, 0) * P["end_cap"])
    add("electrode", bd.Pos(cap_x - 4, 0, 0) * P["electrode"])
    if hardware:
        def hw(name, s, c=STEEL):
            s.label, s.color = name, bd.Color(c)
            out[name] = s
        sp = trigger_spring(-170.5, -142.0 - 13.4 * pull)
        hw("trigger_spring", sp.solids()[0])
        for k, (x, z) in enumerate(SCREWS):
            hw(f"screw_M3_{k+1}", m3_bolt(x, z))
        for k, (x, y) in enumerate(GUARD_SCREW):
            hw(f"screw_M4_top_{k+1}", cap_screw(bd.Plane(origin=(x, y, -53.5), z_dir=(0, 0, -1)), 14))
        for k, (y, z) in enumerate(FOOT_SCREW):
            hw(f"screw_M4_foot_{k+1}", cap_screw(bd.Plane(origin=(-199.5, y, z), z_dir=(1, 0, 0)), 15))
        hw("pin_wheel", solid(ycyl(*WC, 3.0, -25, 25)))
        hw("pin_trigger", solid(ycyl(*TP, 2.5, -21.5, 23.5)))
        hw("pin_lever", solid(ycyl(*LEVER_P, 2.0, -21.5, 21.5)))
        hw("pin_idler", solid(ycyl(*IDLER_C, 1.5, -10.8, 10.8)))
        hw("pin_pawl_hold", solid(ycyl(*pol(WC, PAWL_R, HOLD_PAWL_A), 1.45, 6.6, 23.5)))
        hw("pin_pawl_drive", solid(ycyl(*pol(WC, PAWL_R, DRIVE_PAWL_A - arm), 1.45, 6.6, 17.4)))
        hw("pin_rod_front", solid(ycyl(ARM_LUG0[0] + dx, ARM_LUG0[1] + (pol(WC, ARM_LUG_R, beta)[1] - ARM_LUG0[1]), 1.45, 12.4, 22)))
        hw("pin_rod_rear", solid(ycyl(TRIG_LUG0[0] + dx, pol(TP, TRIG_LUG_R, ca + trig)[1], 1.45, 12.4, 22)))
    return out


def compound(parts, label="underwater_welding_gun"):
    c = bd.Compound(children=list(parts.values()))
    c.label = label
    return c
