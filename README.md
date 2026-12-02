# Brushless Motor Comparison: ten custom BLDC motors from magnet wire, steel and PLA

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
| **[M01 Baseline 9N12P outrunner](M01-baseline-outrunner/README.md)**<br>(baseline) | ![](M01-baseline-outrunner/renders/assembled.png) | ![](M01-baseline-outrunner/animations/spin.gif) |
| **[M02 20 turns per tooth](M02-20-turns/README.md)**<br>turns 40 -> 20 | ![](M02-20-turns/renders/assembled.png) | ![](M02-20-turns/animations/spin.gif) |
| **[M03 80 turns per tooth](M03-80-turns/README.md)**<br>turns 40 -> 80 | ![](M03-80-turns/renders/assembled.png) | ![](M03-80-turns/animations/spin.gif) |
| **[M04 Delta connection](M04-delta/README.md)**<br>winding connection star -> delta | ![](M04-delta/renders/assembled.png) | ![](M04-delta/animations/spin.gif) |
| **[M05 9N8P (8 poles)](M05-9N8P/README.md)**<br>poles 12 -> 8 | ![](M05-9N8P/renders/assembled.png) | ![](M05-9N8P/animations/spin.gif) |
| **[M06 12N16P (12 slots)](M06-12N16P/README.md)**<br>slots 9 -> 12 (poles 12 -> 16, same slot/pole ratio) | ![](M06-12N16P/renders/assembled.png) | ![](M06-12N16P/animations/spin.gif) |
| **[M07 2 mm air gap](M07-2mm-gap/README.md)**<br>air gap 1.0 -> 2.0 mm | ![](M07-2mm-gap/renders/assembled.png) | ![](M07-2mm-gap/animations/spin.gif) |
| **[M08 Solid steel cores](M08-solid-cores/README.md)**<br>cores 0.5 mm iron-wire bundle -> solid M5 bolt | ![](M08-solid-cores/renders/assembled.png) | ![](M08-solid-cores/animations/spin.gif) |
| **[M09 9N12P inrunner](M09-inrunner/README.md)**<br>architecture outrunner -> inrunner | ![](M09-inrunner/renders/assembled.png) | ![](M09-inrunner/animations/spin.gif) |
| **[M10 9N12P axial-flux (YASA)](M10-axial-flux/README.md)**<br>architecture radial -> axial (dual rotor) | ![](M10-axial-flux/renders/assembled.png) | ![](M10-axial-flux/animations/spin.gif) |

## Results at a glance (estimates)

| Motor | Changed | Kv (rpm/V) | Kt (mN m/A) | R (ohm) | No-load rpm @11.1 V | Peak eff. | Cont. torque @500 rpm | Iron loss @3000 rpm | Speed limit | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| [M01 Baseline 9N12P outrunner](M01-baseline-outrunner/README.md) | (baseline) | 342 | 28.0 | 1.49 | 3528 | 62 % | 33 mN m | 1.7 W | 6000 rpm | $22.71 |
| [M02 20 turns per tooth](M02-20-turns/README.md) | turns 40 -> 20 | 683 | 14.0 | 0.84 | 6911 | 56 % | 19 mN m | 1.7 W | 5771 rpm | $22.31 |
| [M03 80 turns per tooth](M03-80-turns/README.md) | turns 40 -> 80 | 171 | 55.9 | 2.87 | 1780 | 65 % | 51 mN m | 1.7 W | 6000 rpm | $23.56 |
| [M04 Delta connection](M04-delta/README.md) | winding connection star -> delta | 592 | 16.1 | 0.53 | 6178 | 65 % | 32 mN m | 1.7 W | 6000 rpm | $22.71 |
| [M05 9N8P (8 poles)](M05-9N8P/README.md) | poles 12 -> 8 | 683 | 14.0 | 1.49 | 6833 | 53 % | 15 mN m | 0.9 W | 6000 rpm | $21.43 |
| [M06 12N16P (12 slots)](M06-12N16P/README.md) | slots 9 -> 12 (poles 12 -> 16, same slot/pole ratio) | 182 | 52.5 | 1.97 | 1890 | 64 % | 64 mN m | 3.0 W | 5349 rpm | $25.20 |
| [M07 2 mm air gap](M07-2mm-gap/README.md) | air gap 1.0 -> 2.0 mm | 360 | 26.5 | 1.49 | 3724 | 62 % | 31 mN m | 1.5 W | 6000 rpm | $22.59 |
| [M08 Solid steel cores](M08-solid-cores/README.md) | cores 0.5 mm iron-wire bundle -> solid M5 bolt | 283 | 33.8 | 1.49 | 2073 | 16 % | 21 mN m | 28.4 W | 647 rpm | $19.82 |
| [M09 9N12P inrunner](M09-inrunner/README.md) | architecture outrunner -> inrunner | 339 | 28.2 | 1.49 | 3449 | 58 % | 27 mN m | 2.5 W | 3160 rpm | $23.12 |
| [M10 9N12P axial-flux (YASA)](M10-axial-flux/README.md) | architecture radial -> axial (dual rotor) | 333 | 28.7 | 1.49 | 3490 | 67 % | 34 mN m | 0.9 W | 6000 rpm | $25.04 |


| Purpose | Theoretically best |
|---|---|
| Low-speed torque | M06 12N16P (12 slots) |
| High efficiency | M10 9N12P axial-flux (YASA) |
| Ease of manufacturing | M08 Solid steel cores (only below about 647 rpm; easiest practical: M02) |
| Educational experimentation | M01 Baseline 9N12P outrunner |

**Key findings:**

* **Kv scales as 1/turns.** Delta raises Kv by sqrt3 with the same motor constant.
* **The 5 mm cores saturate,** so neither a smaller gap nor stronger magnets help much. The core cross-section is the limit.
* **Solid steel cores waste 28 W in eddy currents at 3000 rpm** (vs 1.7 W with
  varnished iron-wire bundles) and overheat above about 647 rpm. **Laminate the cores.**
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
ten needs about **$228 CAD** in parts: 101 m of 28 AWG wire (0.6
spools) and 132 magnets. The shared [test rig](test-rig/README.md), with its ESC, Arduino and sensors, adds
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
