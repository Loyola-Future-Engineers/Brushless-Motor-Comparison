"""Guarded low-energy test fixture (shared by all ten motors): CAD, renders, wiring diagram."""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from .geometry import Box, Part, T_translate, T_rot, cq_part
from .catalog import designs
from .model import MotorModel
from . import render, export

ROOT = Path(__file__).resolve().parents[1]


class RigModel:
    """The rig with the baseline motor installed (for renders); `parts` excludes the motor for STL export."""
    def __init__(self):
        self.id, self.slug, self.title = 0, "test-rig", "Guarded motor test rig"
        P = []
        P.append(cq_part("rig_base", "", "pla", "rig_base", T_translate(0, 0, -37.5), desc="Rig base plate 220 x 160 x 6",
                         category="rig", step=1))
        P.append(cq_part("brake_drum", "", "pla", "brake_drum", T_translate(0, 0, 32.0), desc="Prony brake drum (on the shaft extension)",
                         category="rig", group="rotor", step=2, r=15.0, h=10.0))
        P.append(cq_part("brake_arm", "", "pla", "brake_arm", T_translate(0, 0, 32.0), desc="Brake arm with felt-lined collar",
                         category="rig", step=2, L=80.0, drum_r=15.3))
        P.append(Part("load_cell", "", "hardware", Box(80.0, 12.7, 12.7), T_translate(95.0, 0, 18.0),
                      desc="1 kg bar load cell + HX711 (bought)", category="rig", step=3))
        P.append(cq_part("cell_post", "", "pla", "rig_upright", T_translate(125.0, 0, -37.5), desc="Load-cell post",
                         category="rig", step=3, h=48.0, w=20.0, t=12.7))
        P.append(cq_part("hall_bracket", "", "pla", "sensor_bracket", T_translate(-48.0, 0, -34.5) @ T_rot("z", 90),
                         desc="Hall-sensor bracket (A3144 1-2 mm from the rotor magnet)", category="rig", step=3, h=42.0))
        # polycarbonate guard: 5 panels (bought, cut to size) + printed corners
        W, D, H = 280.0, 170.0, 130.0        # bought polycarbonate panels: they stand on the table around the printed base
        z0 = -43.5
        for nm, spec, T in (("guard_front", Box(W, 2.0, H), T_translate(0, -D / 2, z0 + H / 2)),
                            ("guard_back", Box(W, 2.0, H), T_translate(0, D / 2, z0 + H / 2)),
                            ("guard_left", Box(2.0, D, H), T_translate(-W / 2, 0, z0 + H / 2)),
                            ("guard_right", Box(2.0, D, H), T_translate(W / 2, 0, z0 + H / 2)),
                            ("guard_lid", Box(W, D, 2.0), T_translate(0, 0, z0 + H + 1.0))):
            P.append(Part(nm, "", "guard", spec, T, desc="3 mm polycarbonate guard panel (bought, cut)", category="guard", step=4))
        for sx in (-1, 1):
            for sy in (-1, 1):
                P.append(cq_part(f"corner{sx}{sy}", "", "pla", "guard_corner",
                                 T_translate(sx * (W / 2 - 10), sy * (D / 2 - 10), z0 + 1.5) @ T_rot("z", 0 if (sx, sy) == (1, 1) else
                                 90 if (sx, sy) == (-1, 1) else 180 if (sx, sy) == (-1, -1) else 270),
                                 desc="Guard corner bracket", category="guard", step=4))
        P.append(Part("lid_switch", "", "hardware", Box(20.0, 10.0, 6.0), T_translate(W / 2 - 20, D / 2 - 12, z0 + H - 3),
                      desc="Lid interlock micro-switch (NC)", category="guard", step=4))
        self.rig_parts = P
        self.motor = MotorModel(designs()[0])
        self.parts = P + self.motor.parts
        k = 0
        for p in P:
            k += 1
            p.pid = f"R{k:02d}"
        self.groups = ["stator", "rotor"]

    def pose(self, group, s):
        return T_rot("z", 60.0 * s) if group == "rotor" else np.eye(4)

    def parts_at(self, s):
        return [(p, self.pose(p.group, s)) for p in self.parts]


def wiring_diagram(path_png):
    fig, ax = plt.subplots(figsize=(16, 9.5), dpi=120)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9.5); ax.axis("off")
    C = {"pwr": "#ec4647", "gnd": "#191919", "sig": "#257de0", "i2c": "#6a4ce2", "ph": "#f47230", "sw": "#008a17"}

    def box(x, y, w, h, title, sub="", fc="#f4f6fa"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec="#555"))
        ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=9.5, weight="bold")
        if sub:
            ax.text(x + w / 2, y + h - 0.6, sub, ha="center", va="top", fontsize=7.3, color="#444")

    def wire(pts, c, lab=None, lw=1.8):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=C[c], lw=lw)
        if lab:
            ax.text((xs[-2] + xs[-1]) / 2, (ys[-2] + ys[-1]) / 2 + 0.08, lab, fontsize=7, color=C[c], ha="center")

    box(0.4, 6.6, 3.0, 1.8, "Bench supply 12 V 3 A", "current limit set to 2 A,\nor 3S Li-ion pack + fuse", "#fff8e6")
    box(4.4, 6.9, 1.4, 1.2, "Fuse 3 A", "fast blow")
    box(6.6, 6.9, 2.0, 1.2, "E-stop pole 2 (NC)", "cuts ESC power")
    box(9.4, 6.6, 2.2, 1.8, "INA219", "high-side shunt 0.1 ohm\nI2C 0x40")
    box(12.4, 6.0, 3.2, 2.6, "Brushless ESC 30 A", "sensorless, 2-3S, BLHeli/SimonK\nservo signal 1000-2000 us", "#eef4fc")
    box(12.6, 2.6, 2.8, 2.2, "Test motor (M01-M10)", "3 phase wires A B C\n(order sets direction)", "#fff1ea")
    box(5.6, 1.4, 3.6, 4.6, "Arduino Uno", "USB-powered from the laptop\n(logs CSV to serial)")
    box(0.4, 4.4, 3.2, 1.2, "Hall A3144 + 10 k pull-up", "1 magnet on the rotor bell")
    box(0.4, 2.8, 3.2, 1.2, "DS18B20 x2 + 4.7 k", "winding (epoxied) + ambient")
    box(0.4, 1.2, 3.2, 1.2, "HX711 + 1 kg load cell", "prony-brake torque")
    box(9.8, 1.2, 2.2, 1.2, "Guard lid switch", "NC, opens with the lid")
    box(9.8, 3.0, 2.2, 1.2, "E-stop pole 1 (NC)", "to D3")
    wire([(3.4, 7.5), (4.4, 7.5)], "pwr", "+12 V")
    wire([(5.8, 7.5), (6.6, 7.5)], "pwr")
    wire([(8.6, 7.5), (9.4, 7.5)], "pwr")
    wire([(11.6, 7.5), (12.4, 7.5)], "pwr", "Vin+")
    wire([(1.9, 6.6), (1.9, 6.2), (14.0, 6.2), (14.0, 6.0)], "gnd", "GND (common with the Uno)")
    for k, ph in enumerate("ABC"):
        wire([(13.3 + 0.6 * k, 6.0), (13.3 + 0.6 * k, 4.8)], "ph", ph, lw=3)
    wire([(12.4, 6.4), (9.2, 6.4), (9.2, 5.6)], "sig", "D9 signal")
    wire([(10.5, 6.6), (10.5, 5.2), (9.2, 5.2)], "i2c", "SDA A4 / SCL A5")
    wire([(3.6, 5.0), (5.6, 5.0)], "sig", "D2")
    wire([(3.6, 3.4), (5.6, 3.4)], "sig", "D4")
    wire([(3.6, 1.8), (5.6, 1.8)], "sig", "D5 DOUT / D6 SCK")
    wire([(9.8, 1.8), (9.2, 1.8)], "sw", "D7")
    wire([(9.8, 3.6), (9.2, 3.6)], "sw", "D3")
    ax.text(5.6, 0.6, "ESC BEC (red 5 V wire) NOT connected to the Uno. All grounds common. Switch inputs use INPUT_PULLUP;\n"
            "NC contacts to GND so a broken wire also stops the motor.", fontsize=8, color="#444")
    ax.text(0.4, 9.1, "Motor test rig - wiring diagram", fontsize=13, weight="bold")
    fig.savefig(path_png, facecolor="white")
    fig.savefig(str(path_png).replace(".png", ".svg"), facecolor="white")
    plt.close(fig)


def build_rig():
    out = ROOT / "test-rig"
    for sub in ("stl", "step", "renders"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    rig = RigModel()

    class _Only:
        parts = [p for p in rig.rig_parts if p.kind == "pla"]
    import cadquery as cq
    from .geometry import cq_of
    for p in _Only.parts:
        if p.pid and not (out / "stl" / f"{p.pid}_{export.slugify(p.desc)}.stl").exists() or True:
            m = p.local_mesh.copy()
            m.apply_translation([-m.bounds.mean(axis=0)[0], -m.bounds.mean(axis=0)[1], -m.bounds[0][2]])
            m.export(out / "stl" / f"{p.pid}_{export.slugify(p.desc)}.stl")
            cq.exporters.export(cq.Workplane().add(cq_of(p.spec)), str(out / "step" / f"{p.pid}_{export.slugify(p.desc)}.step"))
    render.render(rig, out / "renders" / "rig.png", 0.0, "iso", title="Guarded test rig with the baseline motor", size=(9, 6.5))
    render.render(rig, out / "renders" / "rig_open.png", 0.0, "iso", title="Lid and front panel removed",
                  hide={"guard"}, size=(9, 6.5))
    wiring_diagram(out / "wiring_diagram.png")
    return rig
