# M10 9N12P axial-flux (YASA)

**Variable changed from the baseline:** architecture radial -> axial (dual rotor)

Axial-flux, yokeless-and-segmented-armature (YASA) layout: nine axial cores between two magnet discs. Two air gaps and two magnets per tooth, no stator yoke (less iron loss), pancake shape.

![assembled](renders/assembled.png)

| Rotor turning (bell hidden) | Exploded |
|---|---|
| ![](animations/spin.gif) | ![](renders/exploded.png) |

## Key figures (analytical estimates, not measured)

| | |
|---|---|
| Architecture | axial, 9 slots / 12 poles (9N12P), star |
| Winding | 40 turns per tooth, 28 AWG, winding factor 0.866 |
| Cores | Bundle of 0.5 mm annealed soft-iron wire (lamination equivalent) |
| Air gap | 1.00 mm per side (2 gaps) |
| **Kv** | **333 rpm/V** |
| **Kt** | **28.7 mN m/A** |
| Line resistance (25 C) | 1.49 ohm |
| Motor constant Km = Kt/sqrt(R) | 23.5 mN m/sqrt(W) |
| No-load speed / current at 11.1 V | 3490 rpm / 0.21 A |
| Speed at 11.1 V with 5 mN m load | 3404 rpm (42 % efficient) |
| Peak efficiency at 11.1 V | 67 % at 30 mN m, 2975 rpm |
| Iron loss at 3000 rpm | 0.86 W |
| Continuous current (winding at 50 C) | 1.48 A |
| Continuous torque at 500 rpm | 34 mN m |
| **Operating limit** | **6000 rpm** (test-rig guard rating); do not exceed 12.6 V unloaded |
| Cogging periods per revolution | 36 (higher = smoother) |
| Mass (all parts) | 357 g |
| Estimated parts cost | **$25.04 CAD** (excluding the shared ESC / test rig) |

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
* N42 magnets 12x15x3: **24**
* 6000-2RS bearings: **2**
* 0.5 mm iron wire (m) for 9 cores (78 wires each): **15.4**
* steel shoe discs 8.5 x 1.5 mm (from sheet): **9**
* lower shoe discs 8.5 x 1.5 mm (from sheet): **9**
* rotor discs 80 x 1.5 mm mild steel: **2**
* 10 mm steel shaft (mm): **52.0**
* PLA (g, incl. 5 % purge): **44.2**

## Manufacturing instructions

1. **Print** the stator ring, two magnet carriers, two rotor hubs and the bobbins.
2. **Rotor discs:** cut two 80 mm discs from 1.5 mm mild steel sheet and drill a 10 mm centre hole. Epoxy a magnet carrier on each disc and glue 12 magnets into the pockets, alternating N/S. **The two discs must face each other N to S** (a magnet on the top disc faces the opposite pole on the bottom disc), so the flux passes straight through each core.
3. **Cores:** M5 bolts (or iron-wire bundles) with an 8.5 mm steel shoe at each end, 18 mm face to face.
4. **Insulate each core** with one wrap of Kapton tape, slide on a printed bobbin, and wind **40 turns** of 28 AWG neatly (2 layer(s)). Leave 75 mm leads. Wind each tooth in the direction given in the table above (+ = clockwise seen from the rotor). Secure the last turn with a drop of CA.
5. Check every coil with a meter: about 0.24 ohm. Check for shorts to the core (should be open circuit).
6. Connect the coils of each phase in series (end of one to the start of the next), then make the **star** connection. Solder, heat-shrink and tie the leads down.
7. Push the wound cores through the stator ring and epoxy them, then press the two bearings into the hub.
8. Assemble the shaft, discs and hubs with **printed 1.0 mm shims** in each gap. The discs pull very hard toward the cores (tens of newtons), so close them slowly with the shims in place, then glue the hubs to the shaft. Remove the shims and spin by hand.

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
