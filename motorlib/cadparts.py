"""CadQuery builders for every motor part (printed and purchased/metal).

Conventions: the motor axis is Z.  Builders return a cq.Workplane with one solid.
Radial parts (teeth, bobbins, coils) are built along +X and rotated into place.
PRINT gives print orientation / supports / infill for the printed (PLA) builders.
"""
from __future__ import annotations

import math

import cadquery as cq

PRINT = {
    "bobbin": dict(orientation="axis vertical", supports="none", infill_pct=100, layer_mm=0.12),
    "out_hub": dict(orientation="flange down", supports="none", infill_pct=40),
    "rotor_cup": dict(orientation="open end down", supports="none", infill_pct=40),
    "base_plate": dict(orientation="flat", supports="none", infill_pct=25),
    "end_bell": dict(orientation="outer face down", supports="none", infill_pct=40),
    "rotor_spider": dict(orientation="flat", supports="none", infill_pct=60),
    "axial_stator": dict(orientation="flat", supports="none", infill_pct=40),
    "magnet_carrier": dict(orientation="pockets up", supports="none", infill_pct=40),
    "spacer": dict(orientation="flat", supports="none", infill_pct=60),
    "rig_base": dict(orientation="flat", supports="none", infill_pct=20),
    "rig_upright": dict(orientation="on its side", supports="none", infill_pct=30),
    "brake_arm": dict(orientation="flat", supports="none", infill_pct=60),
    "sensor_bracket": dict(orientation="flat", supports="none", infill_pct=40),
    "guard_corner": dict(orientation="flat", supports="none", infill_pct=25),
    "brake_drum": dict(orientation="flat", supports="none", infill_pct=100),
}


def _ann(r_out, r_in, h, z0=0.0):
    w = cq.Workplane("XY").circle(r_out)
    if r_in > 0:
        w = w.circle(r_in)
    return w.extrude(h).translate((0, 0, z0))


def _cyl_x(r, L, x0=0.0):
    return cq.Workplane("YZ").circle(r).extrude(L).translate((x0, 0, 0))


# ------------------------------------------------------------------ purchased / metal
def annulus(r_out=10.0, r_in=5.0, h=5.0):
    return _ann(r_out, r_in, h, -h / 2)


def shaft(d=10.0, L=70.0):
    return cq.Workplane("XY").circle(d / 2).extrude(L).translate((0, 0, -L / 2)).edges().chamfer(0.5)


def bearing(d=10.0, D=26.0, B=8.0):
    outer = _ann(D / 2, D / 2 - 2.2, B, -B / 2)
    inner = _ann(d / 2 + 2.2, d / 2, B, -B / 2)
    seal = _ann(D / 2 - 2.2, d / 2 + 2.2, B - 1.0, -(B - 1.0) / 2)
    return outer.union(inner).union(seal)


def magnet(w=12.0, t=3.0, l=15.0):
    """Block magnet: t along X (magnetisation), w along Y, l along Z."""
    return cq.Workplane("XY").box(t, w, l).edges("|Z").chamfer(0.3)


def bolt_core(L=20.0, d=5.0, head_d=8.5, head_t=3.5):
    """M5 bolt as a radial tooth: shank from x=0 to L, head (pole shoe) at x=L..L+head_t."""
    sh = _cyl_x(d / 2, L)
    hd = cq.Workplane("YZ").polygon(6, head_d * 1.08).extrude(head_t).translate((L, 0, 0))
    hd = hd.intersect(_cyl_x(head_d / 2, head_t, L))
    return sh.union(hd)


def wire_core(L=20.0, d=5.0, shoe_d=8.5, shoe_t=1.5):
    """Iron-wire bundle core (shown as a cylinder, d) with a steel shoe disc at the face."""
    return _cyl_x(d / 2, L).union(_cyl_x(shoe_d / 2, shoe_t, L))


def coil(r_in=3.1, r_out=4.5, L=11.0):
    """Winding: annulus along X from x=0 to L."""
    return cq.Workplane("YZ").circle(r_out).circle(r_in).extrude(L)


def yoke_tube(r_out=17.0, r_in=14.5, h=15.0, n=9, hole_d=5.2):
    t = _ann(r_out, r_in, h, -h / 2)
    for k in range(n):
        a = 360.0 * k / n
        t = t.cut(_cyl_x(hole_d / 2, 2 * r_out + 10, -5).rotate((0, 0, 0), (0, 0, 1), a))
    return t


def yoke_tube_in(r_in=42.8, wall=1.6, h=15.0, n=9, hole_d=5.2):
    return yoke_tube(r_in + wall, r_in, h, n, hole_d)


def band(r_in=37.5, t=0.8, h=15.0):
    return _ann(r_in + t, r_in, h, -h / 2)


def nut(af=8.0, t=4.0, d=5.0):
    """Hex nut with its axis along X."""
    return cq.Workplane("YZ").polygon(6, af * 1.1547).extrude(t).cut(_cyl_x(d / 2, t + 2, -1))


def disc(r=40.0, t=1.5, bore=10.0):
    return _ann(r, bore / 2, t, -t / 2)


def wrap(r_in=27.2, t=0.4, h=15.0):
    return _ann(r_in + t, r_in, h, -h / 2)


# ------------------------------------------------------------------ printed
def bobbin(core_d=5.2, wall=0.5, L=11.0, flange_d=10.5, flange_t=1.0):
    """Coil former along X: tube with two flanges; x = 0 at the yoke end."""
    r_in = core_d / 2
    tube = cq.Workplane("YZ").circle(r_in + wall).circle(r_in).extrude(L + 2 * flange_t)
    f1 = cq.Workplane("YZ").circle(flange_d / 2).circle(r_in).extrude(flange_t)
    f2 = cq.Workplane("YZ").circle(flange_d / 2).circle(r_in).extrude(flange_t).translate((L + flange_t, 0, 0))
    return tube.union(f1).union(f2)


def out_hub(r_top=14.4, h_top=15.0, r_neck=16.5, h_neck=26.0, bearing_D=26.0, bearing_B=8.0, shaft_d=10.0,
            flange_r=28.0, flange_t=4.0, n_screw=4, screw_pcd=44.0):
    """Outrunner stator hub: top section (inside the yoke tube), neck with two bearing pockets, flange.
    z = 0 at the stator mid-plane; neck below."""
    top = _ann(r_top, shaft_d / 2 + 1.5, h_top, -h_top / 2)
    neck = _ann(r_neck, 0, h_neck, -h_top / 2 - h_neck)
    flange = _ann(flange_r, 0, flange_t, -h_top / 2 - h_neck)
    h = top.union(neck).union(flange)
    zb = -h_top / 2 - h_neck
    h = h.cut(_ann(bearing_D / 2 + 0.1, 0, bearing_B + 0.2, zb - 0.1))                  # lower bearing pocket
    h = h.cut(_ann(bearing_D / 2 + 0.1, 0, bearing_B + 0.2, -h_top / 2 - bearing_B - 0.1))   # upper bearing pocket
    h = h.cut(_ann(shaft_d / 2 + 1.0, 0, h_neck + h_top + 2, zb - 1))
    for k in range(n_screw):
        a = math.radians(45 + 90 * k)
        h = h.cut(cq.Workplane("XY").circle(1.7).extrude(10).translate((screw_pcd / 2 * math.cos(a), screw_pcd / 2 * math.sin(a), zb - 1)))
    return h


def rotor_cup(r_out=40.8, r_in=38.3, h=19.0, top_t=3.0, boss_r=10.0, boss_h=10.0, shaft_d=10.0):
    """Outrunner rotor bell: wall from z=-h/2 to h/2 - top_t ... top plate at the top, boss above."""
    wall = _ann(r_out, r_in, h, -h / 2)
    top = _ann(r_out, shaft_d / 2, top_t, h / 2 - top_t)
    boss = _ann(boss_r, shaft_d / 2, boss_h, h / 2)
    c = wall.union(top).union(boss)
    for k in range(6):                                      # cooling / lightening holes
        a = math.radians(60 * k + 30)
        r = (r_in + boss_r) / 2 + 2
        c = c.cut(cq.Workplane("XY").circle(5.5).extrude(top_t + 2).translate((r * math.cos(a), r * math.sin(a), h / 2 - top_t - 1)))
    return c.cut(_ann(shaft_d / 2, 0, 100, -50))


def base_plate(w=90.0, t=4.0, hub_r=16.6, pcd=44.0, rig=70.0):
    p = cq.Workplane("XY").box(w, w, t).translate((0, 0, -t / 2)).edges("|Z").fillet(6)
    p = p.cut(cq.Workplane("XY").circle(hub_r).extrude(t + 2).translate((0, 0, -t - 1)))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p = p.cut(cq.Workplane("XY").circle(1.7).extrude(t + 2).translate((pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), -t - 1)))
        sx, sy = (1 if k in (0, 3) else -1), (1 if k < 2 else -1)
        p = p.cut(cq.Workplane("XY").circle(1.7).extrude(t + 2).translate((sx * rig / 2, sy * rig / 2, -t - 1)))
    return p


def end_bell(r_out=46.0, r_seat=44.45, seat_d=3.0, t=4.0, bearing_D=26.0, bearing_B=8.0, boss_h=8.0, shaft_d=10.0, feet=True):
    """Inrunner end cap: disc with a spigot that locates in the yoke tube, central bearing boss.
    z = 0 at the inner face; disc extends to -t, boss outward to -t-boss_h."""
    d = _ann(r_out, 0, t, -t)
    spig = _ann(r_seat - 0.1, r_seat - 3.0, seat_d, 0)
    boss = _ann(bearing_D / 2 + 3.0, 0, boss_h, -t - boss_h)
    e = d.union(spig).union(boss)
    e = e.cut(_ann(bearing_D / 2 + 0.1, 0, bearing_B + 0.2, -t - boss_h - 0.1))          # bearing pocket in the boss
    e = e.cut(_ann(shaft_d / 2 + 1.0, 0, 50, -25))
    for k in range(6):
        a = math.radians(60 * k)
        r = (r_out + bearing_D / 2 + 3) / 2
        e = e.cut(cq.Workplane("XY").circle(4.0).extrude(t + 2).translate((r * math.cos(a), r * math.sin(a), -t - 1)))
    if feet:
        e = e.union(cq.Workplane("XY").box(2 * r_out, 10, t).translate((0, -r_out - 3, -t / 2)))
        e = e.union(cq.Workplane("XY").box(2 * r_out, 4, 18).translate((0, -r_out - 6, -t / 2 + 0)).translate((0, 0, 0)))
    return e


def rotor_spider(r_out=21.6, t=6.0, shaft_d=10.0, n_arm=4):
    s = _ann(r_out, shaft_d / 2, t, -t / 2)
    for k in range(n_arm):
        a = math.radians(90 * k + 45)
        r = (r_out + shaft_d / 2) / 2 + 1
        s = s.cut(cq.Workplane("XY").circle(4.0).extrude(t + 2).translate((r * math.cos(a), r * math.sin(a), -t / 2 - 1)))
    return s


def axial_stator(r_core=31.0, n=9, t=10.0, r_out=40.0, hub_r=16.5, bearing_D=26.0, bearing_B=8.0, shaft_d=10.0,
                 hole_d=5.3, tab=True):
    """Axial-flux stator: PLA ring holding the axial cores, bearing hub at the centre, mounting tab."""
    ring = _ann(r_out, r_core - 8.0, t, -t / 2)
    hub = _ann(hub_r, 0, 2 * bearing_B + 0.5, -(2 * bearing_B + 0.5) / 2)
    spokes = cq.Workplane("XY")
    s = ring.union(hub)
    for k in range(n):
        a = 360.0 * (k + 0.5) / n
        s = s.union(cq.Workplane("XY").box(r_core - hub_r, 5.0, t).translate(((r_core + hub_r) / 2 - 4, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a))
    for k in range(n):
        a = math.radians(360.0 * k / n)
        s = s.cut(cq.Workplane("XY").circle(hole_d / 2).extrude(t + 2).translate((r_core * math.cos(a), r_core * math.sin(a), -t / 2 - 1)))
    s = s.cut(_ann(bearing_D / 2 + 0.1, 0, bearing_B + 0.2, -(2 * bearing_B + 0.5) / 2 - 0.1))
    s = s.cut(_ann(bearing_D / 2 + 0.1, 0, bearing_B + 0.2, (2 * bearing_B + 0.5) / 2 - bearing_B - 0.1))
    s = s.cut(_ann(shaft_d / 2 + 1.0, 0, 60, -30))
    if tab:
        s = s.union(cq.Workplane("XY").box(30, 2 * r_out, t).translate((0, 0, 0)).intersect(
            cq.Workplane("XY").box(30, 12, t).translate((0, -r_out - 4, 0))).union(
            cq.Workplane("XY").box(30, 12, t).translate((0, -r_out - 4, 0))))
    return s


def magnet_carrier(r_mean=31.0, n=12, mw=12.0, ml=15.0, mt=3.0, rim=2.5):
    """PLA ring (z = 0..mt) with n rectangular through-pockets: the magnets sit in the pockets directly
    on the steel back-iron disc (no PLA in the magnetic path)."""
    c = _ann(r_mean + ml / 2 + rim, r_mean - ml / 2 - rim, mt, 0)
    for k in range(n):
        a = 360.0 * k / n
        c = c.cut(cq.Workplane("XY").box(ml + 0.3, mw + 0.3, mt + 2).translate((r_mean, 0, mt / 2)).rotate((0, 0, 0), (0, 0, 1), a))
    return c


def spacer(r_out=8.0, r_in=5.0, h=5.0):
    return _ann(r_out, r_in, h, -h / 2)


# ------------------------------------------------------------------ test rig
def rig_base(w=220.0, d=160.0, t=6.0):
    p = cq.Workplane("XY").box(w, d, t).translate((0, 0, -t / 2)).edges("|Z").fillet(8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cq.Workplane("XY").circle(2.2).extrude(t + 2).translate((sx * (w / 2 - 10), sy * (d / 2 - 10), -t - 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cq.Workplane("XY").circle(1.7).extrude(t + 2).translate((sx * 35, sy * 35, -t - 1)))
    return p


def rig_upright(h=60.0, w=90.0, t=6.0):
    return cq.Workplane("XY").box(w, t, h).translate((0, 0, h / 2)).union(cq.Workplane("XY").box(w, 30, t).translate((0, 15, t / 2)))


def brake_drum(r=15.0, h=10.0, shaft_d=10.0):
    return _ann(r, shaft_d / 2 - 0.05, h, -h / 2)


def brake_arm(L=80.0, w=12.0, t=6.0, drum_r=15.2):
    a = cq.Workplane("XY").box(L, w, t).translate((L / 2, 0, 0))
    ring = _ann(drum_r + 5, drum_r, t, -t / 2)
    a = a.union(ring).cut(_ann(drum_r, 0, t + 2, -t / 2 - 1))
    return a.cut(cq.Workplane("XY").circle(1.7).extrude(t + 2).translate((L - 5, 0, -t / 2 - 1)))


def sensor_bracket(h=30.0):
    return cq.Workplane("XY").box(20, 4, h).translate((0, 0, h / 2)).union(cq.Workplane("XY").box(20, 15, 4).translate((0, 7.5, 2)))


def guard_corner(s=20.0, t=3.0):
    c = cq.Workplane("XY").box(s, s, t)
    c = c.union(cq.Workplane("XY").box(s, t, s).translate((0, -s / 2 + t / 2, s / 2)))
    c = c.union(cq.Workplane("XY").box(t, s, s).translate((-s / 2 + t / 2, 0, s / 2)))
    return c
