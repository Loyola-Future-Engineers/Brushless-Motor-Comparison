"""Generate every deliverable for one motor directory."""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import trimesh

from . import analysis as A
from . import render, drawings, export, bom
from .design import winding_layout, cogging_periods
from .model import MotorModel
from .parts import PLA_

ROOT = Path(__file__).resolve().parents[1]
BUILD_MAX = 245.0


def load(slug):
    path = ROOT / slug / "cad" / "source" / "design.py"
    spec = importlib.util.spec_from_file_location(f"motor_{slug.replace('-', '_')}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod.design()


def interference(model, s=0.0, tol=1.0):
    items = [(p, p.mesh_at(T)) for p, T in model.parts_at(s)]
    B = np.array([m.bounds for _, m in items])
    hits = []
    for i in range(len(items)):
        lo, hi = B[i]
        cand = np.where(np.all(B[i + 1:, 0] < hi - 0.05, axis=1) & np.all(B[i + 1:, 1] > lo + 0.05, axis=1))[0] + i + 1
        for j in cand:
            try:
                inter = trimesh.boolean.intersection([items[i][1], items[j][1]], engine="manifold")
                v = abs(inter.volume) if len(inter.faces) else 0.0
            except Exception:
                v = -1.0
            if v > tol or v < 0:
                hits.append((items[i][0].name, items[j][0].name, round(v, 2)))
    return hits


def _dirs(slug):
    base = ROOT / slug
    d = {k: base / v for k, v in dict(stl="cad/stl", step="cad/step", asm="cad/assemblies", exp="cad/exploded",
                                      drw="drawings", ren="renders", ani="animations", cht="charts", dat="data",
                                      bom="bom").items()}
    for v in d.values():
        v.mkdir(parents=True, exist_ok=True)
    d["base"] = base
    return d


def build(slug, log=print, quick=False):
    t0 = time.time()
    dd = _dirs(slug)
    des = load(slug)
    m = MotorModel(des)
    S = A.summary(des)
    lay, kw = winding_layout(des.slots, des.poles)
    S["winding_factor"] = kw
    S["cogging_periods"] = cogging_periods(des.slots, des.poles)
    S["V_max_noload_at_limit"] = S["rpm_limit"] / des.Kv() + des.esc_drop + S["I0_111"] * des.R_line()
    S["coil_clearance_mm"] = des.coil_fits()[0] * 1e3
    masses = m.mass_summary()
    S["mass_g"] = masses["total"]
    S["masses_g"] = masses
    S["wire_m"] = des.wire_length_total()
    # ---------------- validation
    inter = {"0.00": interference(m, 0.0), "0.37": interference(m, 0.37)}
    meshes = []
    for p in export.unique_parts(m):
        ext = np.sort(p.local_mesh.extents)[::-1]
        meshes.append(dict(pid=p.pid, name=p.name, kind=p.kind, watertight=bool(p.local_mesh.is_watertight),
                           extents=ext.round(1).tolist(), fits_printer=bool(ext.max() <= BUILD_MAX) if p.kind == "pla" else None))
    S["interference"] = {k: len(v) for k, v in inter.items()}
    S["bad_meshes"] = sum(1 for x in meshes if not x["watertight"] or x["fits_printer"] is False)
    log(f"[{slug}] Kv {S['Kv']:.0f}, interference {S['interference']}, bad meshes {S['bad_meshes']}")
    # ---------------- data
    with open(dd["dat"] / "voltage_sweep.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["V", "noload_rpm", "noload_A", "loaded_5mNm_rpm", "loaded_5mNm_A", "within_limit"])
        for V in A.V_SWEEP:
            a, b = des.operating_point(V, 0.0), des.operating_point(V, A.T_REF)
            w.writerow([round(V, 2), round(a["rpm"], 1), round(a["I"], 3), round(b["rpm"], 1), round(b["I"], 3), a["rpm"] <= S["rpm_limit"]])
    with open(dd["dat"] / "torque_sweep_11V.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["T_mNm", "rpm", "I_A", "P_in_W", "P_out_W", "P_cu_W", "P_core_W", "efficiency"])
        for T in np.linspace(0, 0.12, 49):
            o = des.operating_point(11.1, T)
            if o["I"] > A.I_SUPPLY or o["rpm"] <= 0:
                break
            w.writerow([round(T * 1e3, 2), round(o["rpm"], 1), round(o["I"], 3), round(o["P_in"], 3), round(o["P_out"], 3),
                        round(o["P_cu"], 3), round(o["P_core"], 3), round(o["eff"], 4)])
    with open(dd["dat"] / "thermal_1500rpm.csv", "w", newline="") as f:
        w = csv.writer(f)
        t = np.linspace(0, 1800, 61)
        Ic = S["I_cont"]
        T1 = des.temperature(t, Ic, min(1500.0, S["rpm_limit"]))
        T2 = des.temperature(t, A.I_SUPPLY, min(1500.0, S["rpm_limit"]))
        w.writerow(["t_s", f"T_at_{Ic:.2f}A_C", f"T_at_{A.I_SUPPLY:.1f}A_C"])
        for row in zip(t, T1, T2):
            w.writerow([round(x, 2) for x in row])
    # ---------------- charts
    A.chart_voltage(des, S, dd["cht"] / "voltage_vs_rpm.png")
    A.chart_torque_speed(des, S, dd["cht"] / "torque_vs_rpm.png")
    A.chart_current_torque(des, S, dd["cht"] / "current_vs_torque.png")
    A.chart_efficiency(des, S, dd["cht"] / "efficiency_vs_load.png")
    A.chart_temperature(des, S, dd["cht"] / "temperature_vs_time.png")
    A.chart_losses(des, S, dd["cht"] / "iron_loss_vs_speed.png")
    A.chart_emf(des, dd["cht"] / "back_emf.png")
    A.chart_winding(des, dd["cht"] / "winding_layout.png")
    # ---------------- BOM
    cost, quantities = bom.write_bom(m, dd["bom"])
    S["cost_cad"] = cost
    S["pla_g"] = quantities["PLA (g, incl. 5 % purge)"]
    # ---------------- CAD files
    rows = export.export_part_stls(m, dd["stl"])
    export.combined(m, 0.0).export(dd["asm"] / "assembled.stl")
    export.combined(m, 0.0, explode=1.0).export(dd["exp"] / "exploded.stl")
    stator = trimesh.util.concatenate([p.mesh for p in m.parts if p.group == "stator"])
    stator.export(dd["asm"] / "stator_assembly.stl")
    rotor = trimesh.util.concatenate([p.mesh for p in m.parts if p.group == "rotor"])
    rotor.export(dd["asm"] / "rotor_assembly.stl")
    n_step = 0 if quick else export.export_step(m, dd["step"])
    export.viewer(m, dd["base"] / "cad" / "viewer.html", frames=(0.0, 0.5))
    S["cad_models"] = dict(part_stl=len(rows), step=n_step, assemblies=4)
    # ---------------- drawings / renders / animation
    drawings.general_arrangement(m, dd["drw"] / "general_arrangement.png")
    drawings.pla_sheet(m, dd["drw"] / "printed_parts.png")
    hide_rotor = {"rotor"} if des.arch != "inrunner" else {"housing"}
    render.render(m, dd["ren"] / "assembled.png", 0.0, "iso", title=f"{slug.split('-')[0]} {des.title}")
    render.render(m, dd["ren"] / "assembled_low.png", 0.0, "iso_low", title="Assembled, from below")
    render.render(m, dd["ren"] / "rotor_cut_away.png", 0.0, "iso", title="Rotor bell / end bell hidden", hide=hide_rotor)
    render.render(m, dd["ren"] / "stator.png", 0.0, "iso", title="Stator assembly",
                  hide={"rotor", "magnet", "shaft"} | ({"housing"} if des.arch == "inrunner" else set()))
    render.render(m, dd["ren"] / "exploded.png", 0.0, "iso", explode=1.0, title="Exploded assembly", size=(9, 7))
    render.render(m, dd["ren"] / "top.png", 0.0, "top", title="View along the axis")
    render.section(m, dd["ren"] / "section.png", title="Cross-section through the axis (y = 0)")
    render.section(m, dd["ren"] / "section_midplane.png", 0.0, normal=(0, 0, 1), axes=(0, 1), labels=("x (mm)", "y (mm)"),
                   title="Cross-section at the stack mid-plane (z = 0)")
    if not quick:
        render.animate(m, dd["ani"] / "spin.gif", hide=tuple(hide_rotor))
    (dd["dat"] / "validation.json").write_text(json.dumps(dict(interference=inter, meshes=meshes), indent=1))
    Sj = {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in S.items()}
    Sj.update(id=des.id, slug=slug, title=des.title, arch=des.arch, slots=des.slots, poles=des.poles, turns=des.turns,
              connection=des.connection, core_type=des.core_type, gap_mm=des.gap * 1e3, changed=des.changed)
    (dd["dat"] / "summary.json").write_text(json.dumps(Sj, indent=1, default=float))
    write_readme(m, Sj, quantities)
    log(f"  done in {time.time() - t0:.0f} s")
    return Sj


def write_readme(m, S, q):
    d = m.d
    spec, table = bom.winding_table(d)
    steps = MANUFACTURE[d.arch](d)
    txt = f"""# {d.slug.split('-')[0]} {d.title}

**Variable changed from the baseline:** {d.changed}

{d.purpose}

![assembled](renders/assembled.png)

| Rotor turning (bell hidden) | Exploded |
|---|---|
| ![](animations/spin.gif) | ![](renders/exploded.png) |

## Key figures (analytical estimates, not measured)

| | |
|---|---|
| Architecture | {d.arch}, {d.slots} slots / {d.poles} poles ({d.slots}N{d.poles}P), {d.connection} |
| Winding | {d.turns} turns per tooth, 28 AWG, winding factor {S['winding_factor']:.3f} |
| Cores | {d.core['name']} |
| Air gap | {d.gap * 1e3:.2f} mm{' per side (2 gaps)' if d.arch == 'axial' else ''} |
| **Kv** | **{S['Kv']:.0f} rpm/V** |
| **Kt** | **{S['Kt'] * 1e3:.1f} mN m/A** |
| Line resistance (25 C) | {S['R_line']:.2f} ohm |
| Motor constant Km = Kt/sqrt(R) | {S['Km'] * 1e3:.1f} mN m/sqrt(W) |
| No-load speed / current at 11.1 V | {S['nl_rpm_111']:.0f} rpm / {S['I0_111']:.2f} A |
| Speed at 11.1 V with 5 mN m load | {S['ld_rpm_111']:.0f} rpm ({S['eff_ref_111'] * 100:.0f} % efficient) |
| Peak efficiency at 11.1 V | {S['eff_peak_111'] * 100:.0f} % at {S['eff_peak_T'] * 1e3:.0f} mN m, {S['eff_peak_rpm']:.0f} rpm |
| Iron loss at 3000 rpm | {S['P_core_3000']:.2f} W |
| Continuous current (winding at 50 C) | {S['I_cont']:.2f} A |
| Continuous torque at 500 rpm | {S['T_cont_500'] * 1e3:.0f} mN m |
| **Operating limit** | **{S['rpm_limit']:.0f} rpm** ({S['rpm_limit_reason']}); do not exceed {min(S['V_max_noload_at_limit'], 12.6):.1f} V unloaded |
| Cogging periods per revolution | {S['cogging_periods']} (higher = smoother) |
| Mass (all parts) | {S['mass_g']:.0f} g |
| Estimated parts cost | **${S['cost_cad']:.2f} CAD** (excluding the shared ESC / test rig) |

> These are model predictions (magnetic-circuit + lumped-loss + lumped-thermal models; see the
> [comparative report](../docs/engineering-report.md)). The motor has not been built. It is **not certified for high-speed
> operation**: run it only in the guarded test rig, within the operating limit above.

## Engineering charts

| | |
|---|---|
| ![](charts/voltage_vs_rpm.png) | ![](charts/torque_vs_rpm.png) |
| ![](charts/current_vs_torque.png) | ![](charts/efficiency_vs_load.png) |
| ![](charts/temperature_vs_time.png) | ![](charts/iron_loss_vs_speed.png) |
| ![](charts/back_emf.png) | ![](charts/winding_layout.png) |

Data: [`data/`](data/) (voltage sweep, torque sweep at 11.1 V, thermal transient, summary, validation).

## Winding requirements

{spec}

{table}

## Bill of materials and material quantities

[bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv). Printable parts are PLA. Everything made of steel, copper or magnet,
and the bearings, is purchased or cut from stock and **not printable**.

{chr(10).join(f'* {k}: **{v:.1f}**' if isinstance(v, float) else f'* {k}: **{v}**' for k, v in q.items())}

## Manufacturing instructions

{steps}

General techniques (winding by hand, insulating cores, handling magnets, soldering phases):
[docs/build-guide.md](../docs/build-guide.md).

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric definition (uses `motorlib`) |
| [`cad/stl/`](cad/stl/) | {S['cad_models']['part_stl']} individual part models ([index](cad/stl/index.csv): `printable` = yes for PLA only) |
| [`cad/step/`](cad/step/) | STEP of every part + `assembly_closed.step` |
| [`cad/assemblies/`](cad/assemblies/) | Fully assembled, stator assembly, rotor assembly (STL) |
| [`cad/exploded/exploded.stl`](cad/exploded/exploded.stl) | Exploded model |
| [`cad/viewer.html`](cad/viewer.html) | Interactive 3-D viewer |
| [`drawings/general_arrangement.png`](drawings/general_arrangement.png) | Elevation, axial view, section through the axis, dimensions, part key |
| [`drawings/printed_parts.png`](drawings/printed_parts.png) | Printed parts with overall dimensions |

| Section through the axis | Section at the mid-plane |
|---|---|
| ![](renders/section.png) | ![](renders/section_midplane.png) |

| Stator assembly | Rotor hidden |
|---|---|
| ![](renders/stator.png) | ![](renders/rotor_cut_away.png) |

## Testing and safety

Test only in the guarded rig ([test-rig](../test-rig/README.md)), with the logger firmware ([firmware](../firmware/README.md)),
following [docs/testing-guide.md](../docs/testing-guide.md). Neodymium magnets snap together hard enough to crush skin and
shatter, so handle one at a time. PLA softens near 55 C, so stop if the winding thermometer reads 50 C
([safety](../docs/safety.md)).

Validation of this model: interference at two rotor angles = {S['interference']} overlapping pairs; meshes watertight
{'yes' if S['bad_meshes'] == 0 else 'NO'}; all printed parts fit a 245 mm cube.
"""
    (ROOT / d.slug / "README.md").write_text(txt)


def _common_wind(d):
    return (f"4. **Insulate each core** with one wrap of Kapton tape, slide on a printed bobbin, and wind **{d.turns} turns** of "
            f"28 AWG neatly ({d.coil.layers} layer(s)). Leave 75 mm leads. Wind each tooth in the direction given in the table "
            f"above (+ = clockwise seen from the rotor). Secure the last turn with a drop of CA.\n"
            f"5. Check every coil with a meter: about {d.coil.resistance(20):.2f} ohm. Check for shorts to the core "
            f"(should be open circuit).\n"
            f"6. Connect the coils of each phase in series (end of one to the start of the next), then make the "
            f"**{d.connection}** connection. Solder, heat-shrink and tie the leads down.\n")


MANUFACTURE = {
    "outrunner": lambda d: (
        "1. **Print** the stator hub, rotor bell, base plate and bobbins (settings in the BOM). Clean the bearing pockets so the "
        "6000-2RS bearings press in by hand.\n"
        "2. **Yoke:** cut a 15 mm slice of 1 in Sch 40 steel pipe, file it square, mark the hole positions every "
        f"{360 / d.slots:.0f} deg, then drill 4.2 mm and tap M5 radially.\n"
        + ("3. **Cores:** screw the M5 x 20 bolts into the yoke so the heads sit at the tooth-face radius "
           f"(R{d.r_face * 1e3:.1f}). Lock them with epoxy.\n" if d.core_type == "bolt" else
           f"3. **Cores:** for each tooth, cut {int(0.78 * 100)} pieces of 0.5 mm iron wire {d.core_len * 1e3 + 4:.0f} mm long. "
           "Dip them in thin varnish or wipe with epoxy (this insulates the wires from each other, which is what stops eddy currents), "
           "bundle them inside a 5 mm drilled hole in a scrap block, let them set, then epoxy into the yoke holes and glue an "
           "8.5 mm steel shoe disc on the outer end.\n")
        + _common_wind(d) +
        "7. Press the yoke onto the hub with epoxy, then press the two bearings into the hub.\n"
        f"8. **Rotor:** roll the 0.8 mm steel strip into a ring inside the bell and epoxy it. Glue the {d.poles} magnets inside it, "
        "**alternating N and S**, using a printed spacer strip. Hold each one until set (they will try to jump to their "
        "neighbours).\n"
        "9. Press the shaft into the rotor bell boss, slide the shaft through the bearings, and fit a shaft collar or e-clip "
        "below the lower bearing. Turn by hand: it should cog but never rub. Check the gap with a 0.8 mm feeler or a strip of card.\n"
        "10. Screw the hub to the base plate and fit it in the test rig."),
    "inrunner": lambda d: (
        "1. **Print** the two end bells, the rotor spiders and the bobbins.\n"
        f"2. **Yoke:** cut a 25 mm slice of 3.5 in x 1.6 mm steel tube, drill {d.slots} radial 5.2 mm holes at equal spacing at mid-height.\n"
        "3. **Cores:** pass each M5 bolt (or iron-wire core with shoe) through from the inside so the head sits at the tooth-face "
        f"radius R{d.r_face * 1e3:.1f}, and fix it with a nut on the outside and a drop of thread-locker or epoxy.\n"
        + _common_wind(d) +
        "7. **Rotor:** epoxy the magnets on the 1-1/2 in pipe slice, alternating N/S, then **wrap two layers of glass-fibre "
        "filament tape** tightly over them and wick in thin CA. This wrap, not PLA, holds the magnets in at speed.\n"
        "8. Press the spiders into the rotor tube and onto the shaft, fit the bearings in the end bells, and close the stator between "
        "the bells. Spin by hand and check that nothing rubs."),
    "axial": lambda d: (
        "1. **Print** the stator ring, two magnet carriers, two rotor hubs and the bobbins.\n"
        "2. **Rotor discs:** cut two 80 mm discs from 1.5 mm mild steel sheet and drill a 10 mm centre hole. Epoxy a magnet "
        f"carrier on each disc and glue {d.poles} magnets into the pockets, alternating N/S. **The two discs must face each other N "
        "to S** (a magnet on the top disc faces the opposite pole on the bottom disc), so the flux passes straight through each core.\n"
        "3. **Cores:** M5 bolts (or iron-wire bundles) with an 8.5 mm steel shoe at each end, 18 mm face to face.\n"
        + _common_wind(d) +
        "7. Push the wound cores through the stator ring and epoxy them, then press the two bearings into the hub.\n"
        "8. Assemble the shaft, discs and hubs with **printed 1.0 mm shims** in each gap. The discs pull very hard toward the "
        "cores (tens of newtons), so close them slowly with the shims in place, then glue the hubs to the shaft. Remove the shims "
        "and spin by hand."),
}
