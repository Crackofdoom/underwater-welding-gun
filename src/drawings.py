"""Technical drawings (A3 PDF) projected from the model. Run: cad run src/drawings.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build123d as bd
import torch_model as m
from cad.eng_drawing import Sheet, eng_drawing

import cad.eng_drawing as _ed

_project = _ed._project_to_viewport


def _clean(*a, **k):
    """Drop projected edges too short to draw (slivers where lofts meet cuts)."""
    return tuple([e for e in half if e.length > .05] for half in _project(*a, **k))


_ed._project_to_viewport = _clean

GEN = "ISO 2768-m"
DATE = "2026-12-30"


def S(size, scale, title, pn, mat, notes=()):
    return Sheet(size, scale=scale, title=title, part_number=pn, material=mat, revision="A", author="M. SEFTALI",
                 general_tolerance=GEN, notes=list(notes), revisions=[("A", DATE, "INITIAL RELEASE")])


def comp(parts):
    return bd.Compound(children=[p for p in parts])


def part(n):
    return m.static_parts()[n][0]


def halves(shape):
    """Split on Y=0 so the outline of the lofted parts is a real edge in side view."""
    out = []
    for sgn in (1, -1):
        h = shape & (bd.Pos(0, sgn * 200, 0) * bd.Box(1200, 400, 1200))
        out += h.solids()
    return out


@eng_drawing(out="../drawings/underwater_welding_gun_drawings.pdf")
def drawings():
    sheets = []
    A = m.assembly(0, 0)
    noext = {k: v for k, v in A.items() if not k.startswith(("cable", "screw", "trigger_spring"))}
    asm = comp(noext.values())
    # 1 general arrangement
    s = S("A3", 0.5, "GENERAL ARRANGEMENT", "UWG-000", "SEE PARTS",
          ["TELESCOPE SHOWN EXTENDED (NEW ELECTRODE).", "ELECTRODE 4.0 x 350, COATING DIA 6.4."])
    side = []
    for k, v in noext.items():
        side += halves(v) if k in ("grip", "guard_upper", "guard_lower") else [v]
    f = s.view(comp(side), "front", at=(125, 165), hidden=False, label="SIDE VIEW")
    r = s.view(asm, "right", at=(262, 165), hidden=False, label="FRONT VIEW")
    s.view(asm, "iso", at=(355, 175), hidden=False, scale=.25, label="ISOMETRIC (1:4)")
    cap = m.S0_REAR - m.STROKE
    f.overall()
    f.dim((cap, 0, 0), (m.S0_REAR, 0, 0), offset=32)
    f.dim((0, 0, m.BODY_BOT), (0, 0, 26), offset=30)
    r.overall()
    sheets.append(s)

    # 2 longitudinal section, extended / retracted
    cut = bd.Pos(0, 200, 0) * bd.Box(1200, 400, 1200)
    def sect(P):
        out = []
        for k, v in P.items():
            if k.startswith(("cable", "trigger_spring", "grip_pad", "pin_", "pawl", "screw", "pin_rod", "pull_rod")):
                continue
            c = v & cut
            out += c.solids() if c is not None else []
        return comp(out)
    s = S("A2", 0.5, "SECTION ON CENTRE PLANE", "UWG-000", "SEE PARTS",
          ["LEFT: FULLY EXTENDED. RIGHT: FULLY DRAWN IN.", f"TELESCOPE STROKE {m.STROKE:.0f}, FEED {m.FEED_PER_PULL:.1f} PER TRIGGER PULL."])
    a = s.view(sect(A), "front", at=(150, 280), hidden=False, centre_marks=False, label="SECTION - EXTENDED")
    b = s.view(sect(m.assembly(1, 0)), "front", at=(425, 280), hidden=False, centre_marks=False, label="SECTION - DRAWN IN")
    a.dim((cap, 0, 0), (m.S0_REAR, 0, 0), offset=22)
    a.note("END CAP / CLAMP", (cap - 8, 0, -8), offset=(6, -22))
    a.note("FIXED FRONT TUBE", (-100, 0, 17), offset=(-14, 34))
    a.note("PRESSURE LEVER", (-90, 0, 41), offset=(24, 20))
    a.note("NOZZLE", (4, 0, 8), offset=(16, 12))
    a.note("FEED WHEEL", (m.WC[0], 0, m.WC[1]), offset=(42, -20))
    a.note("SPOON HAND GUARD", (-38, 0, -122), offset=(24, -8))
    a.note("TRIGGER", (-128, 0, -118), offset=(-92, 18))
    b.note("ALL STAGES NESTED IN FRONT TUBE", (-100, 0, 17), offset=(-30, 34))
    sheets.append(s)

    # 3 feed mechanism
    keys = ["feed_wheel", "drive_arm", "pawl_drive", "pawl_hold", "pull_rod", "trigger", "idler", "pressure_lever",
            "pin_wheel", "pin_trigger", "pin_lever", "pin_idler", "pin_pawl_hold", "pin_pawl_drive", "pin_rod_front", "pin_rod_rear"]
    mech = comp([A[k] for k in keys])
    s = S("A2", 1, "FEED MECHANISM", "UWG-100", "SEE PARTS",
          [f"TRIGGER SWING {m.TRIG_SWING:.1f} DEG = {m.CLICKS} RATCHET TEETH.", f"FEED {m.FEED_PER_PULL:.2f} MM PER PULL.",
           "SHOWN AT REST, SEEN FROM RATCHET SIDE."])
    v = s.view(mech, "back", at=(150, 215), hidden=False, label="RATCHET SIDE")
    w = s.view(mech, "top", at=(150, 365), hidden=False, label="TOP")
    s.view(mech, "iso", at=(400, 260), hidden=False, scale=1.4, label="ISOMETRIC (1.4:1)")
    v.dim((m.WC[0], 0, m.WC[1]), (m.TP[0], 0, m.TP[1]), orientation="h", offset=80)
    v.dim((m.ARM_LUG0[0], 0, m.ARM_LUG0[1]), (m.TRIG_LUG0[0], 0, m.TRIG_LUG0[1]), orientation="h", offset=-115, text="ROD <>")
    v.dim((m.TP[0], 0, m.TP[1]), (-130, 0, -137), orientation="v")
    sheets.append(s)

    # 4 telescope tubes
    s = S("A3", 1, "TELESCOPE TUBES 0-5", "UWG-200", "PETG (MOCK-UP) / BRASS",
          [f"WALL {m.WALL}, RUNNING GAP {m.GAP} RADIAL.", "COLLAR AND LIP CONES 45 DEG.", "STAGE 0 IS FIXED IN THE HOUSING."])
    pos = [(60, 235), (150, 235), (240, 235), (60, 140), (150, 140), (240, 140)]
    for i, at in enumerate(pos):
        half = m.stage(i) & (bd.Pos(0, 200, 0) * bd.Box(400, 400, 400))
        q = s.view(comp(half.solids()), "front", at=at, hidden=False, centre_marks=False, label=f"STAGE {i} (SECTION)")
        L = 56 if i == 0 else m.STAGE_L
        ro = m.RO[i]
        q.dim((-L, 0, ro), (0, 0, ro), offset=12 if i else 10, orientation="h")
        q.dim((-L, 0, -ro), (-L, 0, ro), orientation="v", text="%%c<>" if False else "DIA <>")
    sheets.append(s)

    # 5 housing
    sh = part("shell_right")
    s = S("A3", 0.8, "HOUSING, RIGHT HALF", "UWG-301", "PETG / ASA",
          ["LEFT HALF UWG-302: MIRRORED OUTSIDE, HEX NUT POCKETS.", "M4 HEAT-SET INSERTS IN GUARD HOLES (2x)."])
    v = s.view(sh, "front", at=(135, 175), hidden=False, label="INSIDE (SPLIT FACE)")
    t = s.view(sh, "top", at=(135, 98), hidden=False, label="TOP")
    s.view(sh, "iso", at=(335, 170), hidden=False, scale=.45, label="ISOMETRIC")
    v.overall(); t.overall()
    v.hole((m.SCREWS[4][0], 0, m.SCREWS[4][1]), 3.4, thru=True, count=len(m.SCREWS), angle=250)
    v.dim((0, 0, 0), (m.WC[0], 0, 0), orientation="h", offset=36)
    v.dim((0, 0, 0), (m.TP[0], 0, 0), orientation="h", offset=46)
    sheets.append(s)

    # 6 grip   7 guard
    s = S("A3", 0.5, "GRIP", "UWG-303", "PETG / ASA", ["CABLE BORE DIA 18.4, STRIP SLOT 11 x 5.", "M4 HEAT-SET INSERTS FOR GUARD (2x)."])
    top, front, right = s.three_views(comp(halves(part("grip"))), hidden=False)
    s.view(part("grip"), "iso", at=(350, 165), hidden=False, scale=.4, label="ISOMETRIC (1:2.5)")
    top.overall(); front.overall(); right.overall()
    sheets.append(s)
    g = comp(halves(part("guard_upper")) + halves(part("guard_lower")))
    s = S("A3", 0.5, "SPOON HAND GUARD (2 PIECES)", "UWG-304 / 305", "PETG / ASA",
          [f"WALL {m.GT:.0f}.", "LAP JOINT, 3x M3."])
    top, front, right = s.three_views(g, hidden=False)
    s.view(comp([part("guard_upper"), part("guard_lower")]), "iso", at=(355, 165), hidden=False, scale=.33, label="ISOMETRIC (1:3)")
    top.overall(); front.overall(); right.overall()
    sheets.append(s)

    # 8 small parts
    s = S("A3", 1, "FEED PARTS", "UWG-101...106", "PETG / PA (MOCK-UP)",
          [f"RATCHET {m.TEETH} TEETH, DIA {2*m.RAT_HI:.0f} / {2*m.RAT_LO:.1f}.", f"FEED WHEEL DIA {2*m.WHEEL_R:.0f}, KNURL 40, BORE DIA 6.3."])
    def two(n, x, name, view="back"):
        a = s.view(part(n), view, at=(x, 232), hidden=False, label=name)
        b = s.view(part(n), "top", at=(x, 172), hidden=False)
        return a, b
    a, b = two("feed_wheel", 52, "FEED WHEEL"); a.overall(); b.overall()
    a, b = two("drive_arm", 115, "DRIVE ARM"); a.overall(); b.overall()
    a, b = two("pawl", 175, "PAWL (2x)"); a.overall(); b.overall()
    a, b = two("idler", 230, "IDLER"); a.overall(); b.overall()
    a, b = two("end_cap", 285, "END CAP"); a.overall(); b.overall()
    a, b = two("nozzle", 345, "NOZZLE"); a.overall(); b.overall()
    a = s.view(part("pull_rod"), "back", at=(90, 112), hidden=False, label="PULL ROD"); a.overall()
    a = s.view(part("pressure_lever"), "front", at=(225, 105), hidden=False, label="PRESSURE LEVER"); a.overall()
    sheets.append(s)
    return sheets


if __name__ == "__main__":
    drawings()
