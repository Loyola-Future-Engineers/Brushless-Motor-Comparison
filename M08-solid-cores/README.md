# M08 Solid steel cores

**Variable changed from the baseline:** cores 0.5 mm iron-wire bundle -> solid M5 bolt

Same motor with solid M5 low-carbon steel bolts as cores: the classic 'experimental electromagnet' core. Eddy currents in the solid steel dominate the losses above a few hundred rpm.

![assembled](renders/assembled.png)

| Rotor turning (bell hidden) | Exploded |
|---|---|
| ![](animations/spin.gif) | ![](renders/exploded.png) |

## Key figures (analytical estimates, not measured)

| | |
|---|---|
| Architecture | outrunner, 9 slots / 12 poles (9N12P), star |
| Winding | 40 turns per tooth, 28 AWG, winding factor 0.866 |
| Cores | Solid M5 low-carbon steel bolt (grade 4.8) |
| Air gap | 1.00 mm |
| **Kv** | **283 rpm/V** |
| **Kt** | **33.8 mN m/A** |
| Line resistance (25 C) | 1.49 ohm |
| Motor constant Km = Kt/sqrt(R) | 27.7 mN m/sqrt(W) |
| No-load speed / current at 11.1 V | 2073 rpm / 2.32 A |
| Speed at 11.1 V with 5 mN m load | 2022 rpm (4 % efficient) |
| Peak efficiency at 11.1 V | 16 % at 28 mN m, 1789 rpm |
| Iron loss at 3000 rpm | 28.36 W |
| Continuous current (winding at 50 C) | 0.27 A |
| Continuous torque at 500 rpm | 21 mN m |
| **Operating limit** | **647 rpm** (iron-loss heating); do not exceed 6.1 V unloaded |
| Cogging periods per revolution | 36 (higher = smoother) |
| Mass (all parts) | 284 g |
| Estimated parts cost | **$19.82 CAD** (excluding the shared ESC / test rig) |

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

* Wire: 28 AWG (0.31 mm bare) enamelled copper
* **40 turns per tooth**, 2 layer(s) of up to 31 turns on a 11.0 mm bobbin
* Mean turn 22.1 mm, 1.03 m per coil incl. 2 x 75 mm leads, **9.3 m total**
* Resistance: 0.236 ohm per coil, 0.707 ohm per phase, 1.414 ohm line-to-line (20 C)
* Coils in series per phase: 3; winding factor 0.866
* Connection: **Star:** join the three phase END wires together (neutral, insulate it); the three START wires go to the ESC.

| Tooth | Phase | Direction (seen from the rotor) |
|---|---|---|
| T1 | A | clockwise (+) |
| T2 | C | clockwise (+) |
| T3 | B | clockwise (+) |
| T4 | A | clockwise (+) |
| T5 | C | clockwise (+) |
| T6 | B | clockwise (+) |
| T7 | A | clockwise (+) |
| T8 | C | clockwise (+) |
| T9 | B | clockwise (+) |

## Bill of materials and material quantities

[bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv). Printable parts are PLA. Everything made of steel, copper or magnet,
and the bearings, is purchased or cut from stock and **not printable**.

* magnet wire 28 AWG (m, incl. leads, +10 % spare): **10.2**
* N42 magnets 12x15x3: **12**
* 6000-2RS bearings: **2**
* M5 x 20 steel bolts (cores): **9**
* stator yoke: 1 in Sch 40 pipe slice (mm): **18.0**
* back-iron strip 0.8 x 15 mm (mm): **245.6**
* 10 mm steel shaft (mm): **64.0**
* PLA (g, incl. 5 % purge): **79.1**

## Manufacturing instructions

1. **Print** the stator hub, rotor bell, base plate and bobbins (settings in the BOM). Clean the bearing pockets so the 6000-2RS bearings press in by hand.
2. **Yoke:** cut a 15 mm slice of 1 in Sch 40 steel pipe, file it square, mark the hole positions every 40 deg, then drill 4.2 mm and tap M5 radially.
3. **Cores:** screw the M5 x 20 bolts into the yoke so the heads sit at the tooth-face radius (R33.5). Lock them with epoxy.
4. **Insulate each core** with one wrap of Kapton tape, slide on a printed bobbin, and wind **40 turns** of 28 AWG neatly (2 layer(s)). Leave 75 mm leads. Wind each tooth in the direction given in the table above (+ = clockwise seen from the rotor). Secure the last turn with a drop of CA.
5. Check every coil with a meter: about 0.24 ohm. Check for shorts to the core (should be open circuit).
6. Connect the coils of each phase in series (end of one to the start of the next), then make the **star** connection. Solder, heat-shrink and tie the leads down.
7. Press the yoke onto the hub with epoxy, then press the two bearings into the hub.
8. **Rotor:** roll the 0.8 mm steel strip into a ring inside the bell and epoxy it. Glue the 12 magnets inside it, **alternating N and S**, using a printed spacer strip. Hold each one until set (they will try to jump to their neighbours).
9. Press the shaft into the rotor bell boss, slide the shaft through the bearings, and fit a shaft collar or e-clip below the lower bearing. Turn by hand: it should cog but never rub. Check the gap with a 0.8 mm feeler or a strip of card.
10. Screw the hub to the base plate and fit it in the test rig.

General techniques (winding by hand, insulating cores, handling magnets, soldering phases):
[docs/build-guide.md](../docs/build-guide.md).

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric definition (uses `motorlib`) |
| [`cad/stl/`](cad/stl/) | 11 individual part models ([index](cad/stl/index.csv): `printable` = yes for PLA only) |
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

Validation of this model: interference at two rotor angles = {'0.00': 0, '0.37': 0} overlapping pairs; meshes watertight
yes; all printed parts fit a 245 mm cube.
