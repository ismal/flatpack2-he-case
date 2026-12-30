"""Parametric rear case for Eltek Flatpack2 HE 48/2000 + neggles/flatpack2-adapter PCB.

    pip install cadquery
    python flatpack2_case.py            -> writes stl/ and step/ next to this file

Frame (mm): origin = PCB edge-connector tip, PCB centre line, PCB TOP surface.
  +X out of the back of the PSU, +Y towards the DC connector, +Z up.
"""
from pathlib import Path
import cadquery as cq

# ---------- measure these on your own unit, then re-run ----------
PSU_W = 107.0        # metal body width at the rear (the 109 mm in the datasheet is the front bezel)
PSU_H = 42.0         # body height at the rear
PCB_TOP = 8.0        # PSU underside -> TOP of the plugged-in PCB
PSU_REAR = 6.9       # PCB tip -> PSU rear face (how deep the PCB plugs in)
PSU_YOFF = 0.6       # PSU centre line relative to PCB centre line (+ = towards DC side)
# ---------- options ----------
DC_CONN = "XT60PW"   # "XT60PW" (Amass, -M or -F) or "TE" (TE ELCON Mini 3/6 pin)
GLAND_D = 20.5       # mains cable gland hole (M20 = 20.5, PG13.5 = 20.8, PG9 = 15.6)
CLR = 0.6            # clearance per side around the PSU
OVERLAP = 15.0       # how far the case grips the PSU (top rivets begin at about 17 mm)
SHIM = 1.0           # the standoffs are this much short, made up with printed shims
WALL, FLOOR, LID = 2.8, 3.0, 3.2
SCREW_PILOT = 2.6    # M3 self-tapping; use 4.0 for M3 heat-set inserts
PCB_PILOT = 2.1      # M2.5 self-tapping
SLOT, RIB = 2.5, 2.3 # ventilation slots (2.5 mm: a finger or wire > 2.5 mm cannot enter)

# ---------- PCB facts, from EltekFlatpack2.kicad_pcb ----------
PCB_T = 1.6
PCB_X, PCB_Y, SHOULDER, TONGUE_Y = 43.75, 40.5, 18.5, 34.25
HOLES = [(x, y) for x in (21.25, 41.0) for y in (-37.75, 37.75)]
AC = (-32.62, -15.38, 22.35, 35.75, 12.5)    # y0, y1, x0, x1, height
DC = {"TE": (12.4, 30.6, 21.35, 42.3, 20.8),
      "XT60PW": (13.75, 29.25, 31.2, 49.4, 8.4)}[DC_CONN]   # Amass drawing: 15.5 x 8.4 x 18.2
CAN = (-6.2, 5.7, 35.0, 43.5, 7.6)

# ---------- derived ----------
Z0 = -PCB_TOP                       # inner floor = PSU underside
ZT = Z0 + PSU_H + 0.2               # top of the base walls = underside of the lid
YL = PSU_YOFF - PSU_W / 2 - CLR     # inner side faces
YR = PSU_YOFF + PSU_W / 2 + CLR
XF = PSU_REAR - OVERLAP             # front edge of the case
XR = PCB_X + 0.7                    # inner rear face, DC/CAN section
XA = XR + 32.0                      # inner rear face, mains section (room for plug + wire bend)
YA = -11.5                          # inner side face of the mains section
YG, ZG = (YL + YA) / 2, 8.5         # gland centre
# DC window y0,y1,z0,z1; the XT60 sits inside its window and pokes out about 2 mm
DCW = {"TE": (DC[0] - 1.5, DC[1] + 1.5, -0.6, 25.0),
       "XT60PW": (DC[0] - 0.9, DC[1] + 0.9, -0.9, 9.3)}[DC_CONN]
DCY = (DC[0] + DC[1]) / 2
CANW = (-6.6, 6.6, -0.6, 12.0)
BR = 3.5                            # screw boss radius
BOSS = [(PSU_REAR + 1.2 + BR, YL + BR - .1), (PSU_REAR + 1.2 + BR, YR - BR + .1),
        (XR - BR + .1, YR - BR + .1), (XA - BR + .1, YL + BR - .1), (XA - BR + .1, YA - BR + .1)]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, z0, z1, d):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def footprint(o, x0):
    """L-shaped plan outline, offset outwards by o."""
    return [(x0, YL - o), (XA + o, YL - o), (XA + o, YA + o), (XR + o, YA + o), (XR + o, YR + o), (x0, YR + o)]


def prism(o, x0, z0, z1):
    return cq.Workplane("XY").polyline(footprint(o, x0)).close().extrude(z1 - z0).translate((0, 0, z0))


def label(txt, size, depth, y, z):
    """Text engraved in the outer rear panel, readable from behind."""
    pl = cq.Plane(origin=(XR + WALL, y, z), xDir=(0, 1, 0), normal=(1, 0, 0))
    return cq.Workplane(pl).text(txt, size, -depth, combine=False, kind="bold")


def slots(a0, a1):
    n = int((a1 - a0 + RIB) // (SLOT + RIB))
    pad = (a1 - a0 - (n * SLOT + (n - 1) * RIB)) / 2
    return [a0 + pad + i * (SLOT + RIB) for i in range(n)]


def make_base():
    b = prism(WALL, XF, Z0 - FLOOR, ZT)
    b = b.edges("|Z").edges(">X or <Y or >Y").fillet(2.0)
    b = b.cut(prism(0, XF - 1, Z0, ZT + 1))
    # clamp-screw pads on the sides, running down to the bed so they need no support
    xs = XF + 7.5
    for y0, y1 in ((YL - WALL - 3, YL - .5), (YR + .5, YR + WALL + 3)):
        b = b.union(box(xs - 5, xs + 5, y0, y1, Z0 - FLOOR, Z0 + 26).cut(box(xs - 6, xs + 6, YL, YR, Z0, ZT)))
    b = b.cut(cq.Workplane("XZ").circle(SCREW_PILOT / 2).extrude(200, both=True).translate((xs, 0, Z0 + 20)))
    # lid screw bosses, first pair doubles as the PSU end stop
    inner = prism(0.5, XF, Z0 - .5, ZT)
    for i, (x, y) in enumerate(BOSS):
        if i < 3:
            c = cyl(x, y, Z0 - .5, ZT, 2 * BR)
            sx = x - BR if i < 2 else x
            c = c.union(box(sx, sx + (2 * BR if i < 2 else BR + .4), *sorted((y, YL - .4 if y < 0 else YR + .4)), Z0 - .5, ZT))
        else:   # hanging corner bosses that clear the gland nut: 45 degree cone below
            s = -1 if i == 3 else 1
            c = cyl(x, y, ZT - 12, ZT, 2 * BR).union(box(x, XA + .4, *sorted((y, y + s * (BR + .3))), ZT - 12, ZT))
            tip = cq.Workplane("XY").rect(2 * BR + .4, 2 * BR + .4).workplane(offset=-8).center(BR, s * BR).rect(.6, .6).loft()
            c = c.union(tip.translate((x, y, ZT - 12)))
        b = b.union(c.intersect(inner))
    for x, y in BOSS:
        b = b.cut(cyl(x, y, ZT - 11, ZT + 1, SCREW_PILOT))
    # PCB standoffs
    for x, y in HOLES:
        b = b.union(cyl(x, y, Z0 - .5, -PCB_T - SHIM, 5.6))
        b = b.cut(cyl(x, y, Z0 - 1.8, 1, PCB_PILOT))
    # DC notch (open to the top), CAN window, gland hole
    b = b.cut(box(XR - 1, XR + WALL + 1, DCW[0], DCW[1], DCW[2], ZT + 1))
    b = b.cut(box(XR - 1, XR + WALL + 1, CANW[0], CANW[1], CANW[2], CANW[3]))
    b = b.cut(cq.Workplane("YZ").circle(GLAND_D / 2).extrude(WALL + 4).translate((XA - 2, YG, ZG)))
    # ventilation: side walls and rear panel
    x0 = PSU_REAR + 1.2 + 2 * BR + 1.5
    for x in slots(x0, XR - 2 * BR - 1):
        b = b.cut(box(x, x + SLOT, YR - .1, YR + WALL + 1, 1, ZT - 5))
    for x in slots(x0, XA - 2 * BR - 3):
        b = b.cut(box(x, x + SLOT, YL - WALL - 1, YL + .1, 1, ZT - 5))
    for y in slots(-6.6, 7.6):
        b = b.cut(box(XR - .1, XR + WALL + 1, y, y + SLOT, 16, ZT - 5))
    for y in slots(DCW[1] + 3, YR - 2 * BR - .5):
        b = b.cut(box(XR - .1, XR + WALL + 1, y, y + SLOT, 1, ZT - 5))
    # labels (polarity per the PCB nets) and recesses for 10 mm rubber feet
    yp, ym, yv = (14.3, 28.7, 21.5) if DC_CONN == "TE" else (17.9, 25.1, 36.0)
    b = b.cut(label("+", 6, .6, yp, -5.2)).cut(label("48V", 4, .6, yv, -5.2)).cut(label("-", 6, .6, ym, -5.2))
    b = b.cut(label("CAN", 4, .6, 0, -5.2))
    for x, y in ((3, YL + 9), (3, YR - 9), (XA - 9, YL + 9), (XR - 9, YR - 9)):
        b = b.cut(cyl(x, y, Z0 - FLOOR - 1, Z0 - FLOOR + 1, 10.6))
    return b


def make_lid():
    l = prism(WALL, XF, ZT, ZT + LID)
    l = l.edges("|Z").edges(">X or <Y or >Y").fillet(2.0).faces(">Z").edges().chamfer(0.6)
    # small pads that bear on the PSU, taking up the height tolerance
    for y in (-45, -15, 15, 45):
        l = l.union(box(XF + 1, PSU_REAR - 2, y - 2, y + 2, ZT - .4, ZT + .5))
    # insulating barrier between mains and low voltage, stops 1 mm above the PCB
    l = l.union(box(PSU_REAR + 3, XR - .4, YA, YA + 2.0, 1.0, ZT + .5))
    # tab that closes the DC notch
    l = l.union(box(XR + .15, XR + WALL - .15, DCW[0] + .3, DCW[1] - .3, DCW[3], ZT + .5))
    if DC_CONN == "XT60PW":     # long tab: stiffening rib behind it, a vent slot either side
        l = l.union(box(XR - 6, XR + 1, DCY - 1.2, DCY + 1.2, DCW[3] + 2, ZT + .5))
        for y in (DCY - 5.6, DCY + 3.1):
            l = l.cut(box(XR, XR + WALL, y, y + SLOT, DCW[3] + 5, ZT - 4))
    for x, y in BOSS:
        l = l.cut(cyl(x, y, ZT - 1, ZT + LID + 1, 3.4))
        cone = cq.Workplane("XY").circle(1.7).workplane(offset=1.75).circle(3.35).loft()
        l = l.cut(cone.translate((x, y, ZT + LID - 1.7)))
    # vents, slots parallel to the airflow with cross ribs between the rows
    def row(x0, x1, y0, y1):
        nonlocal l
        for y in slots(y0, y1):
            if y < YA + 2.8 and y + SLOT > YA - .8:
                continue            # keep the barrier rooted in solid material
            if any(x0 - 4.4 < bx < x1 + 4.4 and y - 4.4 < by < y + SLOT + 4.4 for bx, by in BOSS):
                continue            # keep the screw heads in solid material
            l = l.cut(box(x0, x1, y, y + SLOT, ZT - 1, ZT + LID + 1))
    xs = PSU_REAR + 2.0
    row(xs, xs + 15.5, YL + 1, YR - 1)
    row(xs + 18, XR - 1.8, YL + 1, YR - 1)
    row(XR + 1, XA - 10, YL + 1, YA - 1)
    row(XA - 7.5, XA - 1.5, YL + 1, YA - 1)
    return l


def make_front_foot():
    """Cradle that lifts the front of the PSU by the same amount as the case floor."""
    w = PSU_W / 2 + CLR
    f = box(0, 22, -w - WALL, w + WALL, -FLOOR, 12).edges("|X and <Z").fillet(1.5)
    f = f.cut(box(-1, 23, -w, w, 0, 20))
    for y in (-w + 9, w - 9):
        f = f.cut(cyl(11, y, -FLOOR - 1, -FLOOR + 1, 10.6))
    return f.cut(box(5, 17, -w + 20, w - 20, -9, 9))


def make_shims():
    s = None
    for i, t in enumerate((SHIM,) * 4 + (0.4,) * 8):
        c = cyl((i % 4) * 8, (i // 4) * 8, 0, t, 5.6).cut(cyl((i % 4) * 8, (i // 4) * 8, -1, 5, 2.9))
        s = c if s is None else s.add(c)
    return s


def make_fit_test(base):
    """Low slice of the base with most of the floor removed: a quick print that checks
    PSU width, PCB height, hole pattern and plug-in depth before the real thing."""
    t = base.intersect(box(XF, XR - .01, YL - 9, YR + 9, Z0 - FLOOR, 1.0))
    t = t.cut(box(XF + 5, 15, YL + 14, YR - 14, -50, Z0 + .01))
    return t.cut(box(25, XR - 7, YL + 6, YR - 6, -50, Z0 + .01))


def make_reference():
    """Simple PSU body and PCB for checking the fit (not for printing)."""
    psu = box(PSU_REAR - 60, PSU_REAR, PSU_YOFF - PSU_W / 2, PSU_YOFF + PSU_W / 2, Z0, Z0 + PSU_H)
    psu = psu.cut(box(-.5, PSU_REAR + 1, -TONGUE_Y - .5, TONGUE_Y + .5, -PCB_T - .5, .5))
    pcb = box(SHOULDER, PCB_X, -PCB_Y, PCB_Y, -PCB_T, 0).union(box(0, SHOULDER, -TONGUE_Y, TONGUE_Y, -PCB_T, 0))
    for x, y in HOLES:
        pcb = pcb.cut(cyl(x, y, -5, 5, 2.7))
    con = {n: box(c[2], c[3], c[0], c[1], 0, c[4]) for n, c in (("ac", AC), ("dc", DC), ("can", CAN))}
    return psu, pcb, con


def build():
    base = make_base()
    return dict(base=base, lid=make_lid(), front_foot=make_front_foot(), shims=make_shims(), fit_test=make_fit_test(base))


if __name__ == "__main__":
    out = Path(__file__).resolve().parent
    (out / "stl").mkdir(exist_ok=True)
    (out / "step").mkdir(exist_ok=True)
    for name, part in build().items():
        cq.exporters.export(part, str(out / "step" / f"{name}.step"))
        p = part.rotate((0, 0, 0), (1, 0, 0), 180) if name == "lid" else part     # lid prints top-down
        bb = p.combine().val().BoundingBox() if name == "shims" else p.val().BoundingBox()
        p = p.translate((-bb.xmin, -bb.ymin, -bb.zmin))
        cq.exporters.export(p, str(out / "stl" / f"{name}.stl"), tolerance=0.05, angularTolerance=0.15)
        print(f"{name:11s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f} mm")
