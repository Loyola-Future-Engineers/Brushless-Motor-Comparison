"""Turn a MotorDesign into placed parts (CAD) for the three architectures.

Groups: "stator" (fixed) and "rotor" (spins).  Kinds: pla, steel, copper, magnet,
bearing, hardware.  All dimensions in mm (the design model is in metres).
"""
from __future__ import annotations

import math

import numpy as np

from .design import MotorDesign, winding_layout
from .geometry import Part, T_translate, T_rot, cq_part

N_COLOR = (0.80, 0.22, 0.24)    # north-face magnets
S_COLOR = (0.23, 0.42, 0.80)    # south-face magnets


def _radial(a_deg, r0, flip=False):
    """Place a +X-built part starting at radius r0 along angle a (flip: pointing inward)."""
    T = T_rot("z", a_deg) @ T_translate(r0, 0, 0)
    return T @ T_rot("z", 180) if flip else T


def build_parts(d: MotorDesign):
    mm = 1e3
    parts: list[Part] = []
    add = parts.append
    lay, _ = winding_layout(d.slots, d.poles)
    phase_color = {"A": (0.85, 0.47, 0.18), "B": (0.78, 0.55, 0.25), "C": (0.70, 0.40, 0.15)}
    c = d.coil
    r_bob = c.r_bobbin * mm
    r_cu = c.r_out * mm
    coil_od = 2 * r_cu
    stack = d.stack * mm
    is_bolt = d.core_type == "bolt"

    if d.arch == "outrunner":
        r_face, r_y = d.r_face * mm, d.r_yoke * mm
        wall = d.yoke_wall * mm
        head_t = 3.5 if is_bolt else 1.5
        r_y_in = r_y - wall
        free = r_face - head_t - r_y
        pitch = 2 * r_y * math.sin(math.pi / d.slots)
        flange = min(coil_od + 1.0, pitch - 0.4)
        add(cq_part("yoke", "", "steel", "yoke_tube", np.eye(4), desc="Stator yoke tube 34 x 2.5 mm (low-carbon steel), tapped M5",
                    category="stator core", step=2, r_out=r_y, r_in=r_y_in, h=stack, n=d.slots, hole_d=5.05))
        add(cq_part("hub", "", "pla", "out_hub", np.eye(4), desc="Stator hub with two bearing pockets", category="housing",
                    step=1, r_top=r_y_in - 0.1, h_top=stack, r_neck=16.5, h_neck=26.0))
        z_hub_bot = -stack / 2 - 26.0
        for k, ph, sg, a in lay:
            ang = 360.0 * k / d.slots
            if is_bolt:
                add(cq_part(f"core{k}", "", "steel", "bolt_core", _radial(ang, r_y_in), desc="Tooth core: M5 x 20 steel bolt (head = pole shoe)",
                            category="stator core", step=2, L=r_face - head_t - r_y_in, head_t=head_t))
            else:
                add(cq_part(f"core{k}", "", "steel", "wire_core", _radial(ang, r_y_in),
                            desc="Tooth core: 0.5 mm iron-wire bundle + 1.5 mm steel shoe", category="stator core", step=2,
                            L=r_face - head_t - r_y_in, shoe_t=head_t))
            add(cq_part(f"bobbin{k}", "", "pla", "bobbin", _radial(ang, r_y), desc="Bobbin (coil former)", category="winding",
                        step=3, L=free - 2.0, flange_d=flange))
            p = cq_part(f"coil{k}", "", "copper", "coil", _radial(ang, r_y + 1.0), desc=f"Coil, {d.turns} turns 28 AWG",
                        category="winding", step=3, r_in=r_bob + 0.05, r_out=r_cu, L=free - 2.0)
            p.color = phase_color[ph]
            add(p)
        add(cq_part("base", "", "pla", "base_plate", T_translate(0, 0, z_hub_bot), desc="Mounting plate (test-rig pattern 70 mm)",
                    category="mount", step=6))
        # rotor
        r_mag = d.r_mag * mm
        mt = d.magnet_t * mm
        r_band = math.hypot(r_mag + mt, d.magnet_w * mm / 2) + 0.05     # clears the flat magnets' corners (epoxy fills the gap)
        r_cup_in = r_band + (0.8 if d.back_iron else 0.0)
        r_cup_out = d.r_rotor_out * mm
        h_cup = stack + 2.0 + 3.0
        zc = -stack / 2 - 1.0 + h_cup / 2
        add(cq_part("cup", "", "pla", "rotor_cup", T_translate(0, 0, zc), desc="Rotor bell (PLA)", category="rotor", group="rotor",
                    step=4, r_out=r_cup_out, r_in=r_cup_in, h=h_cup, top_t=3.0))
        if d.back_iron:
            add(cq_part("band", "", "steel", "band", np.eye(4), desc="Rotor back-iron band 0.8 x 15 mm mild steel strip",
                        category="rotor", group="rotor", step=4, r_in=r_band, t=0.8, h=stack))
        for j in range(d.poles):
            ang = 360.0 * j / d.poles
            p = cq_part(f"mag{j}", "", "magnet", "magnet", T_rot("z", ang) @ T_translate(r_mag + mt / 2, 0, 0),
                        desc="N42 magnet 12 x 15 x 3 mm", category="magnet", group="rotor", step=4)
            p.color = N_COLOR if j % 2 == 0 else S_COLOR
            add(p)
        z_top = zc + h_cup / 2 + 10.0
        L_sh = z_top + 2.0 - (z_hub_bot - 2.0)
        add(cq_part("shaft", "", "steel", "shaft", T_translate(0, 0, (z_top + 2.0 + z_hub_bot - 2.0) / 2),
                    desc=f"Shaft 10 mm steel rod, {L_sh:.0f} mm", category="shaft", group="rotor", step=5, d=10.0, L=L_sh))
        for nm, z in (("bearing_lo", z_hub_bot + 4.0), ("bearing_hi", -stack / 2 - 4.0)):
            add(cq_part(nm, "", "bearing", "bearing", T_translate(0, 0, z), desc="6000-2RS bearing 10 x 26 x 8", category="bearing", step=5))
        explode_rules(parts, "outrunner")
        return parts

    if d.arch == "inrunner":
        r_face, r_y = d.r_face * mm, d.r_yoke * mm
        wall = d.yoke_wall * mm
        r_y_out = r_y + wall
        head_t = 3.5 if is_bolt else 1.5
        L_tube = stack + 10.0
        add(cq_part("yoke", "", "steel", "yoke_tube_in", np.eye(4), desc="Stator yoke: 3.5 in x 1.6 mm steel tube",
                    category="stator core", step=2, r_in=r_y, wall=wall, h=L_tube, n=d.slots, hole_d=5.2))
        r_far = r_y_out + 4.0
        L_core = r_far - head_t - r_face
        free = r_y - (r_face + head_t)
        for k, ph, sg, a in lay:
            ang = 360.0 * k / d.slots
            builder = "bolt_core" if is_bolt else "wire_core"
            kw = dict(L=L_core, head_t=head_t) if is_bolt else dict(L=L_core, shoe_t=head_t)
            add(cq_part(f"core{k}", "", "steel", builder, _radial(ang, r_far, flip=True),
                        desc="Tooth core: M5 x 20 steel bolt (head = pole shoe), nut outside" if is_bolt else "Tooth core: iron-wire bundle + steel shoe",
                        category="stator core", step=2, **kw))
            add(cq_part(f"nut{k}", "", "hardware", "nut", _radial(ang, r_y_out), desc="M5 nut", category="stator core", step=2))
            sag = r_y - math.sqrt(r_y ** 2 - ((coil_od + 1.0) / 2) ** 2) + 0.05      # flat flange inside a curved tube
            add(cq_part(f"bobbin{k}", "", "pla", "bobbin", _radial(ang, r_y - sag, flip=True), desc="Bobbin (coil former)", category="winding",
                        step=3, L=free - 2.0 - sag, flange_d=min(coil_od + 1.0, 2 * (r_face + head_t) * math.sin(math.pi / d.slots) - 0.4)))
            p = cq_part(f"coil{k}", "", "copper", "coil", _radial(ang, r_y - sag - 1.0, flip=True), desc=f"Coil, {d.turns} turns 28 AWG",
                        category="winding", step=3, r_in=r_bob + 0.05, r_out=r_cu, L=free - 2.0 - sag)
            p.color = phase_color[ph]
            add(p)
        for nm, z, rot in (("bell_lo", -L_tube / 2, np.eye(4)), ("bell_hi", L_tube / 2, T_rot("x", 180))):
            add(cq_part(nm, "", "pla", "end_bell", T_translate(0, 0, z) @ rot, desc="End bell with bearing seat", category="housing",
                        step=6, r_out=r_y_out + 1.5, r_seat=r_y, feet=False))
        for nm, z in (("bearing_lo", -L_tube / 2 - 4.0 - 4.0), ("bearing_hi", L_tube / 2 + 4.0 + 4.0)):
            add(cq_part(nm, "", "bearing", "bearing", T_translate(0, 0, z), desc="6000-2RS bearing 10 x 26 x 8", category="bearing", step=5))
        # rotor
        mt = d.magnet_t * mm
        r_hub = 24.15                                   # 1-1/2 in pipe outside radius
        r_corner = math.hypot(r_hub + mt, d.magnet_w * mm / 2)
        add(cq_part("rotor_hub", "", "steel", "annulus", np.eye(4), desc="Rotor back iron: 1-1/2 in steel pipe 48.3 x 2.6 mm",
                    category="rotor", group="rotor", step=4, r_out=r_hub, r_in=r_hub - 2.6, h=stack))
        for nm, z in (("spider_lo", -stack / 2 + 3.0), ("spider_hi", stack / 2 - 3.0)):
            add(cq_part(nm, "", "pla", "rotor_spider", T_translate(0, 0, z), desc="Rotor spider (PLA, pressed on the shaft)",
                        category="rotor", group="rotor", step=4, r_out=r_hub - 2.6 - 0.1, t=6.0))
        for j in range(d.poles):
            ang = 360.0 * j / d.poles
            p = cq_part(f"mag{j}", "", "magnet", "magnet", T_rot("z", ang) @ T_translate(r_hub + mt / 2, 0, 0),
                        desc="N42 magnet 12 x 15 x 3 mm", category="magnet", group="rotor", step=4)
            p.color = N_COLOR if j % 2 == 0 else S_COLOR
            add(p)
        add(cq_part("wrap", "", "hardware", "wrap", np.eye(4), desc="Glass-fibre tape retention wrap 0.4 mm + CA",
                    category="rotor", group="rotor", step=4, r_in=r_corner + 0.02, t=0.4, h=stack))
        L_sh = L_tube + 2 * 12.0 + 20.0
        add(cq_part("shaft", "", "steel", "shaft", T_translate(0, 0, 10.0), desc=f"Shaft 10 mm steel rod, {L_sh:.0f} mm",
                    category="shaft", group="rotor", step=5, d=10.0, L=L_sh))
        explode_rules(parts, "inrunner")
        return parts

    # ---------------------------------------------------------------- axial (YASA, dual rotor)
    r_c = d.r_face * mm
    half = d.core_len * mm / 2
    head_t = 3.5 if is_bolt else 1.5
    shoe_t = 1.5
    free = 2 * half - head_t - shoe_t
    add(cq_part("stator", "", "pla", "axial_stator", np.eye(4), desc="Axial stator ring with bearing hub and mounting tab",
                category="housing", step=1, r_core=r_c, n=d.slots, t=6.0, r_out=40.0, hole_d=coil_od + 0.4))
    for k, ph, sg, a in lay:
        ang = math.radians(360.0 * k / d.slots)
        x, y = r_c * math.cos(ang), r_c * math.sin(ang)
        Tz = T_translate(x, y, -half + shoe_t) @ T_rot("y", -90)       # +X -> +Z
        if is_bolt:
            add(cq_part(f"core{k}", "", "steel", "bolt_core", Tz, desc="Tooth core: M5 bolt (head = upper shoe)", category="stator core",
                        step=2, L=2 * half - head_t - shoe_t, head_t=head_t))
        else:
            add(cq_part(f"core{k}", "", "steel", "wire_core", Tz, desc="Tooth core: iron-wire bundle + steel shoe", category="stator core",
                        step=2, L=2 * half - head_t - shoe_t, shoe_t=head_t))
        add(cq_part(f"shoe{k}", "", "steel", "annulus", T_translate(x, y, -half + shoe_t / 2), desc="Lower pole shoe 8.5 x 1.5 mm steel disc",
                    category="stator core", step=2, r_out=d.shoe_d * mm / 2, r_in=2.6, h=shoe_t))
        add(cq_part(f"bobbin{k}", "", "pla", "bobbin", T_translate(x, y, -half + shoe_t) @ T_rot("y", -90), desc="Bobbin (coil former)",
                    category="winding", step=3, L=free - 2.0, flange_d=coil_od + 1.0))
        p = cq_part(f"coil{k}", "", "copper", "coil", T_translate(x, y, -half + shoe_t + 1.0) @ T_rot("y", -90),
                    desc=f"Coil, {d.turns} turns 28 AWG", category="winding", step=3, r_in=r_bob + 0.05, r_out=r_cu, L=free - 2.0)
        p.color = phase_color[ph]
        add(p)
    mt = d.magnet_t * mm
    gz = half + d.gap * mm
    for side, sgn in (("hi", 1), ("lo", -1)):
        rot = np.eye(4) if sgn > 0 else T_rot("x", 180)
        add(cq_part(f"carrier_{side}", "", "pla", "magnet_carrier", T_translate(0, 0, sgn * gz) @ rot,
                    desc="Magnet carrier ring (through pockets)", category="rotor", group="rotor", step=4,
                    r_mean=r_c, n=d.poles, mw=d.magnet_w * mm, ml=stack, mt=mt))
        add(cq_part(f"disc_{side}", "", "steel", "disc", T_translate(0, 0, sgn * (gz + mt + 0.75)),
                    desc="Rotor back-iron disc 80 x 1.5 mm mild steel", category="rotor", group="rotor", step=4, r=40.0, t=1.5))
        add(cq_part(f"rhub_{side}", "", "pla", "spacer", T_translate(0, 0, sgn * (gz + mt + 1.5 + 3.0)),
                    desc="Rotor hub (PLA, glued to disc and shaft)", category="rotor", group="rotor", step=4, r_out=10.0, r_in=5.0, h=6.0))
        for j in range(d.poles):
            ang = 360.0 * j / d.poles
            p = cq_part(f"mag_{side}{j}", "", "magnet", "magnet",
                        T_translate(0, 0, sgn * (gz + mt / 2)) @ T_rot("z", ang) @ T_translate(r_c, 0, 0) @ T_rot("y", -90),
                        desc="N42 magnet 12 x 15 x 3 mm", category="magnet", group="rotor", step=4)
            # facing magnets across the stator have opposite faces so flux goes straight through each core
            p.color = N_COLOR if (j % 2 == 0) == (sgn > 0) else S_COLOR
            add(p)
    for nm, z in (("bearing_lo", -4.25), ("bearing_hi", 4.25)):
        add(cq_part(nm, "", "bearing", "bearing", T_translate(0, 0, z), desc="6000-2RS bearing 10 x 26 x 8", category="bearing", step=5))
    L_sh = 2 * (gz + mt + 1.5 + 6.0) + 6.0
    add(cq_part("shaft", "", "steel", "shaft", np.eye(4), desc=f"Shaft 10 mm steel rod, {L_sh:.0f} mm", category="shaft", group="rotor",
                step=5, d=10.0, L=L_sh))
    explode_rules(parts, "axial")
    return parts


def explode_rules(parts, arch):
    for p in parts:
        c = p.mesh.center_mass
        r = np.array([c[0], c[1], 0.0])
        n = np.linalg.norm(r)
        u = r / n if n > 1e-6 else np.zeros(3)
        z = np.array([0, 0, 1.0])
        if arch == "axial":
            if p.group == "rotor":
                e = z * (40.0 if c[2] > 0 else -40.0) * (1.6 if p.category == "magnet" else 1.0)
            elif p.category == "winding":
                e = z * (25.0 if "coil" in p.name else 12.0) + u * 0
            elif p.category == "stator core":
                e = z * 50.0
            elif p.category == "bearing":
                e = z * (-20.0 if c[2] < 0 else 20.0) * 0.6
            else:
                e = np.zeros(3)
        else:
            if p.group == "rotor":
                e = z * 70.0 + (u * 25.0 if p.category == "magnet" else 0)
                if p.name == "shaft":
                    e = z * 110.0
            elif p.category == "winding":
                e = u * (30.0 if "coil" in p.name else 18.0)
            elif p.category == "stator core":
                e = u * (48.0 if "core" in p.name else 60.0) if ("core" in p.name or "nut" in p.name) else np.zeros(3)
            elif p.category == "bearing":
                e = z * (-45.0 if c[2] < -20 else -30.0)
            elif p.category == "mount":
                e = z * -70.0
            elif p.category == "housing":
                e = z * (-30.0 if c[2] < 0 else 30.0) if arch == "inrunner" else z * -15.0
            else:
                e = np.zeros(3)
        p.explode = tuple(e)
