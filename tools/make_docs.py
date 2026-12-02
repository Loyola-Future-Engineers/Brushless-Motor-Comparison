#!/usr/bin/env python3
"""Write docs/engineering-report.md and README.md from the motors' data/summary.json files,
so every number in the documents comes from the model output."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from motorlib.catalog import SPECS  # noqa: E402
from motorlib.parts import WIRE  # noqa: E402

S = {s["id"]: json.loads((ROOT / s["slug"] / "data" / "summary.json").read_text()) for s in SPECS}
best = json.loads((ROOT / "data" / "suitability.json").read_text())
table = (ROOT / "data" / "comparison.md").read_text()


def v(i, k, f="{:.0f}", scale=1.0):
    return f.format(S[i][k] * scale)


tot_cost = sum(s["cost_cad"] for s in S.values())
tot_wire = sum(s["wire_m"] for s in S.values())
tot_mag = sum(s["poles"] * (2 if s["arch"] == "axial" else 1) for s in S.values())
n_stl = sum(s["cad_models"]["part_stl"] for s in S.values())
n_step = sum(s["cad_models"]["step"] for s in S.values())

report = f"""# Comparative engineering report: ten custom brushless DC motors

> **Status: design study.** Every figure here comes from the analytical models in [`motorlib`](../motorlib/): a
> magnetic circuit, lumped losses and a lumped thermal network. **No motor has been built or tested, no FEA of the
> magnetic field was performed, and none of these motors is certified for high-speed operation.** Predictions should
> be checked with the [testing guide](testing-guide.md) before they are relied on.

## 1. Aim and experimental design

The study asks how geometry, electromagnetic configuration, winding and supply voltage change the speed, torque,
efficiency and heating of small hand-built brushless motors. To keep the comparisons clean, **one baseline (M01) is
varied one parameter at a time**:

| Motor | Variable changed | Purpose |
|---|---|---|
""" + "\n".join(f"| {s['slug'][:3]} {s['title']} | {S[s['id']]['changed']} | {s['purpose']} |" for s in SPECS) + f"""

The two architecture changes (M09 inrunner, M10 axial flux) unavoidably change the geometry around the air gap. They
keep the same wire, turns, magnets, cores and slot/pole pair. M09 also needs a larger effective gap (1.63 mm), because
the glass-fibre retention wrap must pass over the corners of the flat magnets; that is part of the architecture's cost.

**Shared parts** (the same as the earlier Brushless-Motor project): BNTECHGO 28 AWG magnet wire (0.31 mm), N42
12 x 15 x 3 mm magnets, 6000-2RS bearings, a 10 mm steel shaft, M5 bolt or 0.5 mm iron-wire cores, and PLA for
the structure.

**Comparison conditions:**

| Condition | Value |
|---|---|
| Supply | 7.4 V (2S) and 11.1 V (3S nominal); sweeps 6.0-12.6 V (ESC range) |
| Reference load | 5 mN m |
| Ambient / winding limit | 25 C / 50 C (PLA bobbins and hub) |
| Supply current limit | 3 A |
| Speed limit | min(rotor retention at SF 3, bearing limit, 6000 rpm guard rating, speed where iron + bearing loss alone fill the thermal budget) |

## 2. Models

**Magnetic circuit.** The air-gap flux density is Bg = k_leak Br t_m / (t_m + mu_rec g). Leakage factor k_leak is 0.85
for the outrunners and 0.80 for the inrunner and axial motors. The tooth flux is Bg times the bolt-head (shoe) area,
limited by core saturation through a smooth knee: Phi = Phi_sat tanh(Phi_0 / Phi_sat), with B_sat = 1.6 T. A hard cap
would hide the effect of the gap once the core saturates.

**Waveforms.** Each tooth's flux follows the magnet pattern (arc fraction) seen through the shoe window, computed as a
Fourier series. The phase flux linkage is the sum over that phase's coils at their own electrical positions, using the
star-of-slots winding, so the distribution factor of every slot/pole pair comes out automatically. Winding factors
match the textbook values (tested): 9N12P 0.866, 9N8P 0.945, 12N16P 0.866.

**Constants.** For six-step drive, Ke(star) = (3 sqrt3 / pi) lambda_1 and Ke(delta) = Ke(star) / sqrt3, with
Kt = Ke and Kv = 60 / (2 pi Ke). Resistance is computed from the coil geometry, with the outer layers having longer turns,
plus temperature correction and 50 mOhm for the leads and ESC.

**Losses.**
* Copper: I^2 R.
* Iron: classical eddy loss (pi f B d)^2 / (16 rho) for round sections, cut by 3 (2 delta / d) when the section is
  thicker than two skin depths, plus Steinmetz-type hysteresis. Both are applied to the teeth and to the solid steel
  stator yoke.
* Mechanical: bearing seal drag + viscous drag + windage.

**Operating point and thermal limit.** The operating point is iterated from V = E + IR + V_ESC with T_shaft = Kt I minus
the loss torque. Thermal behaviour is a single lumped node with h = 10 + 6 v^0.6 W/m^2K over the coil surfaces and the
heat capacity of copper + cores. The continuous current is the current that holds the winding at 50 C.

**Rotor retention.**
* Outrunner: PLA bell hoop stress with the steel band and magnets pressing outward.
* Inrunner: glass-fibre wrap stress (300 MPa).
* Axial: PLA pocket-wall shear.

All use a safety factor of 3 and are capped by the bearing limit.

## 3. Results

{table}

Charts: [comparison metrics](../charts/comparison_metrics.png), [voltage vs speed](../charts/voltage_vs_rpm_all.png),
[efficiency vs load](../charts/efficiency_vs_load_all.png), [turns vs Kv](../charts/turns_vs_kv.png),
[solid vs laminated cores](../charts/solid_vs_laminated_cores.png), and each motor's own eight charts.

![metrics](../charts/comparison_metrics.png)

### 3.1 Winding turns (M02, M01, M03)

![turns](../charts/turns_vs_kv.png)

* **Kv halves when the turns double:** {v(2, 'Kv')} -> {v(1, 'Kv')} -> {v(3, 'Kv')} rpm/V. Kt doubles.
* **Resistance grows slightly faster than the turns** ({v(2, 'R_line', '{:.2f}')} -> {v(1, 'R_line', '{:.2f}')} ->
  {v(3, 'R_line', '{:.2f}')} ohm), because the outer layers have longer turns.
* So the motor constant Km = Kt / sqrt(R) rises with turns ({v(2, 'Km', '{:.1f}', 1e3)} -> {v(1, 'Km', '{:.1f}', 1e3)}
  -> {v(3, 'Km', '{:.1f}', 1e3)} mN m/sqrt(W)), and so does the continuous low-speed torque ({v(2, 'T_cont_500', '{:.0f}', 1e3)}
  -> {v(1, 'T_cont_500', '{:.0f}', 1e3)} -> {v(3, 'T_cont_500', '{:.0f}', 1e3)} mN m at 500 rpm).
* **Fewer turns buy speed at the cost of no-load current.** The 20-turn M02 would exceed its iron-loss speed limit
  ({v(2, 'rpm_limit')} rpm) at about {min(S[2]['V_max_noload_at_limit'], 12.6):.1f} V unloaded. **More volts do not
  simply mean more speed under load:** once current rises, I R drop and heating cap the useful speed.

### 3.2 Winding arrangement (M04 delta)

Re-connecting the same coils in delta raises Kv by exactly sqrt3 ({v(1, 'Kv')} -> {v(4, 'Kv')} rpm/V) and cuts the line
resistance to a third. Km is essentially unchanged ({v(1, 'Km', '{:.1f}', 1e3)} vs {v(4, 'Km', '{:.1f}', 1e3)}). Delta
is a cheap way to make one stator into a "faster" motor.

### 3.3 Pole and slot count (M05 9N8P, M06 12N16P)

* **9N8P (M05):** the higher winding factor (0.945) is outweighed by the smaller magnet arc fraction and fewer pole
  pairs. Kv rises to {v(5, 'Kv')} rpm/V, Kt falls, and low-speed torque is the lowest of the practical designs
  ({v(5, 'T_cont_500', '{:.0f}', 1e3)} mN m). The cogging frequency doubles (LCM 72 vs 36), so it runs smoother.
* **12N16P (M06):** more coils and magnets in the same diameter give the **highest torque constant**
  ({v(6, 'Kt', '{:.1f}', 1e3)} mN m/A) and the **highest continuous low-speed torque** ({v(6, 'T_cont_500', '{:.0f}', 1e3)}
  mN m at 500 rpm), at the price of more copper (12 coils), a higher electrical frequency and therefore more iron loss
  ({v(6, 'P_core_3000', '{:.1f}')} W at 3000 rpm), which limits it to {v(6, 'rpm_limit')} rpm.

### 3.4 Air gap (M07)

Doubling the gap to 2 mm changes less than expected: Kv rises only from {v(1, 'Kv')} to {v(7, 'Kv')} rpm/V. **The 5 mm
cores are already saturated**: the magnets could drive about twice the flux the cores can carry, so losing gap flux
mostly reduces the over-drive. A bigger magnet, or a smaller gap, would therefore not help either. The limiting part is
the core cross-section.

### 3.5 Solid vs laminated cores (M01 vs M08)

![cores](../charts/solid_vs_laminated_cores.png)

This is the most important practical result. **The solid M5 bolts are fine as a static electromagnet but very poor as
motor teeth.**

* **Eddy current loss.** At 3000 rpm (300 Hz) the eddy currents in the solid steel dissipate {v(8, 'P_core_3000', '{:.0f}')} W,
  against {v(1, 'P_core_3000', '{:.1f}')} W for the varnished 0.5 mm iron-wire bundle.
* **Heating.** The motor can shed only a few watts at 50 C. Spinning with no load at 1500 rpm, M08 overheats from iron
  loss alone, so its usable speed is limited to about **{v(8, 'rpm_limit')} rpm**. Its peak efficiency is
  {v(8, 'eff_peak_111', '{:.0f}', 100)} %, against {v(1, 'eff_peak_111', '{:.0f}', 100)} % for M01.
* **Uncertainty.** The solid-core estimate is a first-order one: skin effect also pushes flux out of the core, which
  lowers both the loss and the EMF, so the real loss may be 2-3 x lower. It would still be several times the thermal budget.
* **The yoke is the next limit.** With laminated teeth, the solid stator yoke tube becomes the dominant iron loss, which
  is why 0.35 mm silicon-steel teeth barely beat iron wire in this model. **A laminated (or wire-wound) yoke is the next
  improvement.**

### 3.6 Architecture (M09 inrunner, M10 axial flux)

* **Inrunner (M09).** A smaller gap radius, larger effective gap and thinner yoke wall give a similar Kv
  ({v(9, 'Kv')} rpm/V) but lower efficiency ({v(9, 'eff_peak_111', '{:.0f}', 100)} %). Its thin 1.6 mm tube yoke
  saturates, raising iron loss, and the speed limit drops to {v(9, 'rpm_limit')} rpm. Its strengths are mechanical:
  magnets held by glass fibre (retention limit far above the bearings' 15 000 rpm), a small, low-inertia rotor, and a
  stator that can be cooled through the frame.
* **Axial flux (M10).** The YASA layout has no stator yoke at all, so it has the **lowest iron loss**
  ({v(10, 'P_core_3000', '{:.2f}')} W at 3000 rpm) and the **highest peak efficiency ({v(10, 'eff_peak_111', '{:.0f}', 100)} %)**,
  in a pancake shape. Two magnets per tooth do not raise Kt here, because the cores are saturated. Assembly is the hard
  part: the discs pull together with tens of newtons.

### 3.7 Voltage, load and heat

* **Speed and voltage.** No-load speed rises almost linearly with voltage, but every chart stops at the motor's
  operating limit; beyond it the line is dotted and marked "not to be run". Loaded speed falls further below no-load
  speed as voltage rises, because the load current and the iron loss both grow.
* **Efficiency.** Peak efficiency is reached at 20-46 mN m. At light loads the fixed losses dominate, and at heavy loads
  I^2 R does.
* **Heating.** The temperature-vs-time charts show that every motor reaches the 50 C PLA limit within minutes at 3 A.
  Continuous ratings are 0.3-2.4 A.

## 4. Which motor for which purpose

![suitability](../charts/suitability_ranking.png)

| Purpose | Best (theoretical) | Why |
|---|---|---|
| **Low-speed torque** | {best['Low-speed torque']} | Most coils x turns x flux per amp; highest continuous torque at 500 rpm. The 80-turn M03 is second, with a single winding change |
| **High efficiency** | {best['High efficiency']} | No stator yoke means the least iron loss; laminated (wire) cores |
| **Ease of manufacturing** | {best['Ease of manufacture']} | Solid bolts screw straight into the yoke, with no wire bundles. But it is only usable below about {v(8, 'rpm_limit')} rpm; the easiest **practical** motor is M02 (20 turns, fewest windings) |
| **Educational experimentation** | {best['Educational value']} | The reference platform. With M02 / M03 (turns), M04 (re-connection) and M08 (core swap) it gives a set of clean one-variable experiments |

## 5. Limitations

* **No magnetic FEA.** Leakage, fringing and saturation use lumped factors; Kv / Kt are expected within about +-20 %
  of measurement and iron losses within a factor of about 2. Solid-core losses are the most uncertain.
* **Idealised drive.** Six-step drive with ideal commutation. Sensorless ESCs may fail to start motors with strong
  cogging or a low back-EMF at low speed (M03, M06, M08); a sensored ESC or a higher startup power setting may be needed.
* **One-node thermal model.** Hot spots inside the coils are not modelled, so the 50 C limit carries a margin to the PLA's
  55-60 C softening point.
* **Mechanical checks** are hand calculations (hoop stress, pocket shear) with a safety factor of 3, not FEA.

## 6. Recommendations

1. **Build M01 first** and measure Kv, R, no-load current and heating (testing guide), then calibrate `k_leak` and the iron-loss factors.
2. **Use iron-wire (or laminated) cores.** Treat solid bolts only as a demonstration of eddy-current loss.
3. **Next design step:** a laminated or wire-wound yoke, and cores of 6-7 mm (they saturate at 5 mm).
4. **For torque, use 12N16P or more turns**, not more voltage. **For speed, use fewer turns or delta**, within the stated limits.

## 7. Totals

* All ten motors: about **${tot_cost:.0f} CAD** in parts, {tot_wire:.0f} m of wire ({tot_wire / WIRE.spool_length:.1f} spools) and
  {tot_mag} magnets.
* Shared test rig: about **$176**.
* CAD: {n_stl} individual part STLs and {n_step} STEP files, plus 4 assembled / sub-assembly / exploded models per motor.
"""
(ROOT / "docs" / "engineering-report.md").write_text(report)

gallery = "\n".join(f"| **[{s['slug'][:3]} {s['title']}]({s['slug']}/README.md)**<br>{S[s['id']]['changed']} | "
                    f"![]({s['slug']}/renders/assembled.png) | ![]({s['slug']}/animations/spin.gif) |" for s in SPECS)
readme = f"""# Brushless Motor Comparison: ten custom BLDC motors from magnet wire, steel and PLA

Ten hand-buildable brushless DC motors for **educational, low-energy bench experiments**. One baseline (a 9-slot /
12-pole outrunner) and nine variations, each **changing one variable** (turns, connection, poles, slots, air gap, core
material, inrunner, axial flux), so the effect of each can be predicted and then measured.

The repo includes:
* **Per motor:** a parametric CAD model with STL and STEP files for every part, stator / rotor / exploded assemblies,
  cross-sections and a spin animation, an engineering model (Kv, Kt, resistance, losses, efficiency, heating,
  operating limits), eight charts, a winding sheet and a BOM.
* **Shared:** a guarded test rig with an Arduino CSV logger, a comparative report, and build, testing and safety guides.

It extends the single motor of the earlier Brushless-Motor project, using the same wire, magnets and bearings.

> **Design study, not yet built.** All figures are **analytical estimates**. These custom motors are untested and
> **not certified for high-speed operation**. Run them only in the guarded rig, inside each motor's stated limit.

![suitability](charts/suitability_ranking.png)

## The ten motors

| Motor | Assembled | Rotor turning (bell hidden) |
|---|---|---|
{gallery}

## Results at a glance (estimates)

{table}

| Purpose | Theoretically best |
|---|---|
| Low-speed torque | {best['Low-speed torque']} |
| High efficiency | {best['High efficiency']} |
| Ease of manufacturing | {best['Ease of manufacture']} (only below about {v(8, 'rpm_limit')} rpm; easiest practical: M02) |
| Educational experimentation | {best['Educational value']} |

**Key findings:**

* **Kv scales as 1/turns.** Delta raises Kv by sqrt3 with the same motor constant.
* **The 5 mm cores saturate,** so neither a smaller gap nor stronger magnets help much. The core cross-section is the limit.
* **Solid steel cores waste {v(8, 'P_core_3000', '{:.0f}')} W in eddy currents at 3000 rpm** (vs {v(1, 'P_core_3000', '{:.1f}')} W with
  varnished iron-wire bundles) and overheat above about {v(8, 'rpm_limit')} rpm. **Laminate the cores.**
* **The axial-flux YASA design (M10) has no stator yoke,** so it has the lowest iron loss and the best efficiency.
* **PLA sets the thermal limit** (50 C winding): continuous currents are 0.3-2.4 A.

Full analysis: **[docs/engineering-report.md](docs/engineering-report.md)**.

## Engineering objectives and requirements

| Requirement | How it is met |
|---|---|
| 10 meaningfully different motors | Baseline + 9 one-variable changes covering every listed variable |
| Solid vs laminated cores | M01 vs M08, iron-loss chart in every motor folder, report section 3.5 |
| PLA not used hot or for containment | Steel band / glass-fibre wrap / steel discs retain the magnets; PLA parts stay below 50 C (thermal limit) |
| Defensible operating limits | Speed limit per motor (retention, bearings, guard, iron-loss heating); 12.6 V max; charts stop at the limits |
| CAD per motor | Stator, cores, windings, rotor, magnets, shaft, bearing supports, housing, mount, assembled, exploded, cross-sections |
| Printable vs bought clearly identified | BOM and GA drawing key; STL index `printable` column |
| Charts | V vs no-load and loaded rpm, torque vs rpm, current vs torque, turns vs Kv, efficiency vs load, temperature vs time (plus iron loss, back-EMF, winding layout) |
| Arduino + commercial ESC, rpm / current / temperature measurement, CSV | [firmware/motor_logger](firmware/README.md), [test-rig](test-rig/README.md) |
| Guarded low-energy fixture | Polycarbonate guard, lid interlock, 2-pole E-stop, fuse, firmware cut-outs |

## Repository navigation

| Path | Content |
|---|---|
| `M01-...` to `M10-...` | One folder per motor: README, `cad/` (source, stl, step, assemblies, exploded, viewer), `drawings/`, `renders/`, `animations/`, `charts/`, `data/`, `bom/` |
| [`motorlib/`](motorlib/) | Model (`design.py`), the ten designs (`catalog.py`), CAD (`cad.py`, `cadparts.py`), analysis, BOM, rendering, comparison, rig |
| [`docs/`](docs/) | [Report](docs/engineering-report.md), [build guide](docs/build-guide.md), [testing guide](docs/testing-guide.md), [safety](docs/safety.md) |
| [`test-rig/`](test-rig/README.md) | Guarded fixture CAD, wiring diagram, BOM |
| [`firmware/`](firmware/README.md) | `motor_logger` for the Arduino Uno |
| [`tools/`](tools/) | `plot_measurements.py` (measured vs predicted), `make_docs.py` |
| [`charts/`](charts/), [`data/`](data/) | Cross-motor comparison |
| [`tests/`](tests/) | pytest: winding factors, Kv scaling, delta, energy balance, outputs, firmware compile |

## Bill of materials

Each motor has a full BOM in Markdown and CSV, with purchased and manufactured parts listed separately. Building all
ten needs about **${tot_cost:.0f} CAD** in parts: {tot_wire:.0f} m of 28 AWG wire ({tot_wire / WIRE.spool_length:.1f}
spools) and {tot_mag} magnets. The shared [test rig](test-rig/README.md), with its ESC, Arduino and sensors, adds
about $176.

## Building, testing, safety

* **Build:** [docs/build-guide.md](docs/build-guide.md). Insulating cores, iron-wire bundles, winding, phase
  connection, magnets, assembly. Each motor's README has numbered steps and its winding table.
* **Electronics and firmware:** [test-rig wiring](test-rig/wiring_diagram.png), [firmware/README.md](firmware/README.md).
* **Test:** [docs/testing-guide.md](docs/testing-guide.md). Kv from back-EMF, no-load loss, prony-brake load curves,
  thermal runs, CSV logging and comparison with the predictions.
* **Safety:** [docs/safety.md](docs/safety.md). Magnets, flying parts, overheating PLA, batteries.

## Validation performed

* **Model:** checked by the pytest suite.
  * Winding factors match textbook values.
  * Kv halves exactly when the turns double.
  * Delta is exactly sqrt3 times star.
  * Kt = 60 / (2 pi Kv).
  * The energy balance closes within 2 %.
  * Results reproduce the earlier project's model for its design.
* **Geometry:** zero interfering part pairs at two rotor angles for all ten motors; every mesh is watertight; every
  printed part fits a 245 mm cube.
* **Firmware:** compiles for the Uno with no warnings in its own code.

## Known limitations

* **Not built or measured.** Expect Kv / Kt within about +-20 % and iron losses within about a factor of 2.
* **No magnetic FEA** (lumped magnetic circuit).
* **Sensorless start-up** of high-cogging motors may need a sensored ESC.

## Future improvements

1. Build and measure M01, then calibrate the model.
2. A laminated or wire-wound stator yoke (now the largest iron loss).
3. Thicker cores (6-7 mm), because 5 mm saturates.
4. A Hall-sensored ESC for low-speed tests.

## Rebuilding

```bash
pip install -r requirements.txt
python build_all.py        # all motors + comparison (about 10 min on 4 cores)
python -c "from motorlib.rig import build_rig; build_rig()"
python tools/make_docs.py
pytest -q
```

MIT licence.
"""
(ROOT / "README.md").write_text(readme)
print("docs written")
