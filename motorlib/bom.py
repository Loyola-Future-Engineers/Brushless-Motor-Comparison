"""Bill of materials, material quantities and winding requirements for one motor."""
from __future__ import annotations

import csv
import math
from collections import OrderedDict

import numpy as np

from .design import winding_layout
from .parts import PRICES, WIRE, MAGNET, CORES

COLUMNS = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty",
           "Unit cost (CAD)", "Total cost (CAD)", "Supplier", "Product link", "Manufacturing / purchasing notes"]


def _dims(p):
    e = np.sort(p.local_mesh.extents)[::-1]
    return " x ".join(f"{v:.1f}" for v in e)


def material_quantities(model):
    d = model.d
    q = OrderedDict()
    q["magnet wire 28 AWG (m, incl. leads, +10 % spare)"] = d.wire_length_total() * 1.10
    q["N42 magnets 12x15x3"] = d.poles * (2 if d.arch == "axial" else 1)
    q["6000-2RS bearings"] = 2
    if d.core_type == "bolt":
        q["M5 x 20 steel bolts (cores)"] = d.slots
    else:
        n_w = int(CORES["wire"]["fill"] * (d.core_d / 0.5e-3) ** 2)
        q[f"0.5 mm iron wire (m) for {d.slots} cores ({n_w} wires each)"] = d.slots * n_w * (d.core_len + 4e-3)
        q["steel shoe discs 8.5 x 1.5 mm (from sheet)"] = d.slots
    if d.arch == "inrunner" or d.arch == "axial" and d.core_type == "bolt":
        q["M5 nuts"] = d.slots
    if d.arch == "axial":
        q["lower shoe discs 8.5 x 1.5 mm (from sheet)"] = d.slots
        q["rotor discs 80 x 1.5 mm mild steel"] = 2
    if d.arch == "outrunner":
        q["stator yoke: 1 in Sch 40 pipe slice (mm)"] = d.stack * 1e3 + 3
        q["back-iron strip 0.8 x 15 mm (mm)"] = 2 * math.pi * (d.r_mag + d.magnet_t) * 1e3 + 10
    if d.arch == "inrunner":
        q["stator yoke: 3.5 in x 1.6 mm tube slice (mm)"] = d.stack * 1e3 + 13
        q["rotor hub: 1-1/2 in steel pipe slice (mm)"] = d.stack * 1e3 + 2
        q["glass-fibre filament tape (m)"] = 1.0
    sh = [p for p in model.parts if p.name == "shaft"][0]
    q["10 mm steel shaft (mm)"] = float(sh.local_mesh.extents.max()) + 5
    from .model import MotorModel  # noqa
    q["PLA (g, incl. 5 % purge)"] = sum(model.part_mass(p) for p in model.parts if p.kind == "pla") * 1.05
    return q


def bom_rows(model):
    d = model.d
    q = material_quantities(model)
    P = PRICES
    purchased = []

    def add(pid, comp, desc, dims, mat, qty, unit, supplier, note):
        purchased.append([pid, comp, desc, dims, mat, round(qty, 2), round(unit, 4), round(qty * unit, 2), supplier, "", note])

    wire_m = q["magnet wire 28 AWG (m, incl. leads, +10 % spare)"]
    add("B01", "Magnet wire", WIRE.name, "0.31 dia bare", "Enamelled copper", wire_m, P["wire"][1] / WIRE.spool_length, P["wire"][3],
        f"{wire_m:.1f} m of a ~{WIRE.spool_length:.0f} m spool (cost pro-rated)")
    add("B02", "Magnets", MAGNET.name, "12 x 15 x 3", "NdFeB N42, Ni plated", q["N42 magnets 12x15x3"], P["magnet"][1], P["magnet"][3],
        "Magnetised through the 3 mm thickness. Mark N faces before fitting")
    add("B03", "Bearings", "6000-2RS sealed deep-groove ball bearing", "10 x 26 x 8", "Steel", 2, P["bearing"][1], P["bearing"][3], "")
    if d.core_type == "bolt":
        add("B04", "Core bolts", "M5 x 20 zinc-plated steel bolt (grade 4.8 = low-carbon steel)", "M5 x 20", "Low-carbon steel",
            d.slots, P["bolt_m5"][1], P["bolt_m5"][3], "Solid steel core: the comparison case for eddy-current loss")
    else:
        k = [x for x in q if x.startswith("0.5 mm iron wire")][0]
        add("B04", "Iron wire", "0.5 mm annealed black iron (tie) wire, varnished", "0.5 dia", "Soft iron", q[k], P["iron_wire"][1],
            P["iron_wire"][3], k)
        add("B05", "Steel sheet (shoes)", "1.5 mm mild steel offcut for pole-shoe discs", "8.5 x 1.5 discs", "Mild steel",
            1, 2.0, P["sheet"][3], "Drill / punch 8.5 mm discs; about 1/50 of a 300 x 300 sheet")
    if "M5 nuts" in q:
        add("B06", "Nuts", "M5 hex nut", "M5", "Steel", q["M5 nuts"], P["nut_m5"][1], P["nut_m5"][3], "")
    if d.arch == "outrunner":
        add("B07", "Yoke tube", "1 in Sch 40 steel pipe slice (33.4 x 3.4, turned to 34 x 2.5 is not needed: use as is)",
            "33.4 OD x 15", "Low-carbon steel", q["stator yoke: 1 in Sch 40 pipe slice (mm)"], P["tube_yoke"][1], P["tube_yoke"][3],
            "Cut square, drill + tap M5 radially at equal spacing (drill guide)")
        add("B08", "Back-iron strip", "0.8 x 25 mm mild steel strip, cut to 15 mm wide", "0.8 x 15", "Mild steel",
            q["back-iron strip 0.8 x 15 mm (mm)"], P["strip"][1], P["strip"][3], "Roll into a ring inside the rotor bell, epoxy")
    if d.arch == "inrunner":
        add("B07", "Yoke tube", "3.5 in x 1.6 mm steel exhaust tube slice", "88.9 OD x 25", "Low-carbon steel",
            q["stator yoke: 3.5 in x 1.6 mm tube slice (mm)"], P["tube_3in"][1], P["tube_3in"][3], "Cut square, drill 9 x 5.2 mm radially")
        add("B08", "Rotor hub tube", "1-1/2 in steel pipe slice (48.3 x 2.6)", "48.3 OD x 17", "Low-carbon steel",
            q["rotor hub: 1-1/2 in steel pipe slice (mm)"], P["tube_40"][1], P["tube_40"][3], "Magnet back iron")
        add("B09", "Retention tape", "Glass-fibre filament tape, 2 layers + thin CA", "12 wide", "Glass fibre / polyester", 1,
            P["fibre"][1], P["fibre"][3], "Magnet retention: PLA must NOT be used to contain the magnets")
    if d.arch == "axial":
        add("B07", "Rotor discs", "80 mm x 1.5 mm mild steel discs, 10 mm bore", "80 x 1.5", "Mild steel", 2, P["sheet"][1],
            P["sheet"][3], "Back iron for each magnet ring; cut / drill from sheet")
    add("B10", "Shaft", "10 mm steel rod (drill rod or ground)", f"10 x {q['10 mm steel shaft (mm)']:.0f}", "Steel",
        q["10 mm steel shaft (mm)"], P["rod_10"][1], P["rod_10"][3], "Cut, deburr, chamfer both ends")
    for key, comp, desc in (("epoxy", "Epoxy", "5-min epoxy: magnets, back iron, cores"), ("ca", "CA glue", "Coil ends, bobbins"),
                            ("kapton", "Insulation", "Polyimide tape on every core before the bobbin (no bare wire on steel)"),
                            ("m3", "Hardware", "M3 screws / nuts for the mount"), ("solder", "Solder", "Phase joints + heat-shrink")):
        add(f"B{11 + len(purchased)}", comp, desc, "-", "-", 1, P[key][1], P[key][3], "")
    g = q["PLA (g, incl. 5 % purge)"]
    add("B30", "PLA filament", "1.75 mm PLA for all printed parts", "-", "PLA", g, P["pla"][1], P["pla"][3], "")
    # manufactured
    groups = OrderedDict()
    for p in model.parts:
        groups.setdefault(p.pid, []).append(p)
    made = []
    for pid, plist in groups.items():
        p = plist[0]
        if p.kind == "pla":
            ps = dict(layer_mm=0.2, walls=3, infill_pct=25)
            ps.update(p.print_settings)
            g = model.part_mass(p)
            note = (f"{ps['layer_mm']} mm layers, {ps['walls']} walls, {ps['infill_pct']} % infill, {ps.get('orientation', 'flat')}, "
                    f"supports: {ps.get('supports', 'none')}; ~{g:.1f} g, ~{g / 11 * 60 + 5:.0f} min each")
            made.append([pid, p.desc, "printed", _dims(p), "PLA (3-D printed)", len(plist), "", "", "Made in shop", "", note])
        elif p.kind in ("steel", "hardware") and pid not in ("",):
            made.append([pid, p.desc, p.category, _dims(p), "Metal / bought - NOT printable", len(plist), "", "", "See purchased", "",
                         "Cut / drill / tap as described in the build steps" if p.kind == "steel" else "Purchased"])
        elif p.kind == "copper":
            made.append([pid, p.desc, "winding", _dims(p), "28 AWG copper (wound by hand)", len(plist), "", "", "Made in shop", "",
                         f"{d.turns} turns, {d.coil.layers} layers, {d.coil.wire_length:.2f} m each"])
        else:
            made.append([pid, p.desc, p.category, _dims(p), "Bought - NOT printable", len(plist), "", "", "See purchased", "", ""])
    return purchased, made, q


def write_bom(model, out_dir):
    purchased, made, q = bom_rows(model)
    total = sum(r[7] for r in purchased)
    with open(out_dir / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Section"] + COLUMNS)
        for r in purchased:
            w.writerow(["Purchased"] + r)
        for r in made:
            w.writerow(["Manufactured"] + r)
        w.writerow(["Total"] + [""] * 7 + [round(total, 2)] + [""] * 3)
    d = model.d
    md = [f"# {d.slug.split('-')[0]} {d.title} - bill of materials\n",
          "Prices are Canadian retail **estimates** (late 2026), pro-rated where only part of a pack is used. "
          "Product links are blank: no specific listing was verified. Shared test equipment (ESC, Arduino, sensors, supply) "
          "is in the [test-rig BOM](../test-rig/README.md).\n",
          "## Purchased\n", "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in purchased]
    md.append(f"| | **Total** | | | | | | **${total:.2f}** | | | |\n")
    md += ["## Manufactured / identified parts\n", "PLA rows are printed. Everything else is metal, magnet, copper or bought.\n",
           "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in made]
    md += ["\n## Material quantities\n"] + [f"* {k}: **{v:.1f}**" if isinstance(v, float) else f"* {k}: **{v}**" for k, v in q.items()]
    (out_dir / "bom.md").write_text("\n".join(md) + "\n")
    return total, q


def winding_table(d):
    lay, kw = winding_layout(d.slots, d.poles)
    c = d.coil
    rows = ["| Tooth | Phase | Direction (seen from the rotor) |", "|---|---|---|"]
    for k, ph, sg, a in lay:
        rows.append(f"| T{k + 1} | {ph} | {'clockwise (+)' if sg > 0 else 'anticlockwise (-)'} |")
    conn = ("**Star:** join the three phase END wires together (neutral, insulate it); the three START wires go to the ESC."
            if d.connection == "star" else
            "**Delta:** join A-end to B-start, B-end to C-start, C-end to A-start; the three junctions go to the ESC.")
    spec = (f"* Wire: 28 AWG (0.31 mm bare) enamelled copper\n* **{d.turns} turns per tooth**, {c.layers} layer(s) of up to "
            f"{c.per_layer} turns on a {c.length * 1e3:.1f} mm bobbin\n* Mean turn {c.mean_turn * 1e3:.1f} mm, "
            f"{c.wire_length:.2f} m per coil incl. 2 x 75 mm leads, **{d.wire_length_total():.1f} m total**\n"
            f"* Resistance: {c.resistance(20):.3f} ohm per coil, {d.R_phase(20):.3f} ohm per phase, "
            f"{d.R_line(20) - 0.05:.3f} ohm line-to-line (20 C)\n* Coils in series per phase: {d.slots // 3}; winding factor {kw:.3f}\n"
            f"* Connection: {conn}")
    return spec, "\n".join(rows)
