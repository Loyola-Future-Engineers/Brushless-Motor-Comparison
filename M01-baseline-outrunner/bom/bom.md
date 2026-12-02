# M01 Baseline 9N12P outrunner - bill of materials

Prices are Canadian retail **estimates** (late 2026), pro-rated where only part of a pack is used. Product links are blank: no specific listing was verified. Shared test equipment (ESC, Arduino, sensors, supply) is in the [test-rig BOM](../test-rig/README.md).

## Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| B01 | Magnet wire | BNTECHGO 28 AWG enamelled copper magnet wire, 113 g spool | 0.31 dia bare | Enamelled copper | 10.24 | 0.086 | 0.88 | Amazon.ca (BNTECHGO) |  | 10.2 m of a ~163 m spool (cost pro-rated) |
| B02 | Magnets | N42 neodymium block magnet 12 x 15 x 3 mm | 12 x 15 x 3 | NdFeB N42, Ni plated | 12 | 0.32 | 3.84 | Amazon.ca / K&J-type suppliers |  | Magnetised through the 3 mm thickness. Mark N faces before fitting |
| B03 | Bearings | 6000-2RS sealed deep-groove ball bearing | 10 x 26 x 8 | Steel | 2 | 1.2 | 2.4 | Amazon.ca (EATAKWARD) |  |  |
| B04 | Iron wire | 0.5 mm annealed black iron (tie) wire, varnished | 0.5 dia | Soft iron | 16.15 | 0.1667 | 2.69 | Home Depot / craft store |  | 0.5 mm iron wire (m) for 9 cores (78 wires each) |
| B05 | Steel sheet (shoes) | 1.5 mm mild steel offcut for pole-shoe discs | 8.5 x 1.5 discs | Mild steel | 1 | 2.0 | 2.0 | Home Depot (hobby metal) |  | Drill / punch 8.5 mm discs; about 1/50 of a 300 x 300 sheet |
| B07 | Yoke tube | 1 in Sch 40 steel pipe slice (33.4 x 3.4, turned to 34 x 2.5 is not needed: use as is) | 33.4 OD x 15 | Low-carbon steel | 18.0 | 0.05 | 0.9 | Home Depot / plumbing |  | Cut square, drill + tap M5 radially at equal spacing (drill guide) |
| B08 | Back-iron strip | 0.8 x 25 mm mild steel strip, cut to 15 mm wide | 0.8 x 15 | Mild steel | 245.62 | 0.01 | 2.46 | Home Depot (hobby metal) |  | Roll into a ring inside the rotor bell, epoxy |
| B10 | Shaft | 10 mm steel rod (drill rod or ground) | 10 x 64 | Steel | 64.0 | 0.04 | 2.56 | Princess Auto / Metal Supermarkets |  | Cut, deburr, chamfer both ends |
| B19 | Epoxy | 5-min epoxy: magnets, back iron, cores | - | - | 1 | 1.0 | 1.0 | Canadian Tire |  |  |
| B20 | CA glue | Coil ends, bobbins | - | - | 1 | 0.4 | 0.4 | Dollarama |  |  |
| B21 | Insulation | Polyimide tape on every core before the bobbin (no bare wire on steel) | - | - | 1 | 0.5 | 0.5 | Amazon.ca |  |  |
| B22 | Hardware | M3 screws / nuts for the mount | - | - | 1 | 0.8 | 0.8 | Home Depot |  |  |
| B23 | Solder | Phase joints + heat-shrink | - | - | 1 | 0.3 | 0.3 | - |  |  |
| B30 | PLA filament | 1.75 mm PLA for all printed parts | - | PLA | 79.28 | 0.025 | 1.98 | Amazon.ca |  |  |
| | **Total** | | | | | | **$22.71** | | | |

## Manufactured / identified parts

PLA rows are printed. Everything else is metal, magnet, copper or bought.

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | Stator yoke tube 34 x 2.5 mm (low-carbon steel), tapped M5 | stator core | 34.0 x 34.0 x 15.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| P01 | Stator hub with two bearing pockets | printed | 56.0 x 55.8 x 41.0 | PLA (3-D printed) | 1 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 40 % infill, flange down, supports: none; ~22.2 g, ~126 min each |
| S02 | Tooth core: 0.5 mm iron-wire bundle + 1.5 mm steel shoe | stator core | 19.0 x 8.5 x 8.5 | Metal / bought - NOT printable | 9 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| P02 | Bobbin (coil former) | printed | 15.0 x 8.9 x 8.9 | PLA (3-D printed) | 9 |  |  | Made in shop |  | 0.12 mm layers, 3 walls, 100 % infill, axis vertical, supports: none; ~0.2 g, ~6 min each |
| W01 | Coil, 40 turns 28 AWG | winding | 13.0 x 7.9 x 7.9 | 28 AWG copper (wound by hand) | 9 |  |  | Made in shop |  | 40 turns, 2 layers, 1.03 m each |
| P04 | Mounting plate (test-rig pattern 70 mm) | printed | 90.0 x 90.0 x 4.0 | PLA (3-D printed) | 1 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 25 % infill, flat, supports: none; ~24.1 g, ~137 min each |
| P03 | Rotor bell (PLA) | printed | 81.6 x 81.4 x 30.0 | PLA (3-D printed) | 1 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 40 % infill, open end down, supports: none; ~27.0 g, ~152 min each |
| S03 | Rotor back-iron band 0.8 x 15 mm mild steel strip | rotor | 77.7 x 77.4 x 15.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| M01 | N42 magnet 12 x 15 x 3 mm | magnet | 15.0 x 12.0 x 3.0 | Bought - NOT printable | 12 |  |  | See purchased |  |  |
| S04 | Shaft 10 mm steel rod, 59 mm | shaft | 59.0 x 10.0 x 10.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| B01 | 6000-2RS bearing 10 x 26 x 8 | bearing | 26.0 x 25.9 x 8.0 | Bought - NOT printable | 2 |  |  | See purchased |  |  |

## Material quantities

* magnet wire 28 AWG (m, incl. leads, +10 % spare): **10.2**
* N42 magnets 12x15x3: **12**
* 6000-2RS bearings: **2**
* 0.5 mm iron wire (m) for 9 cores (78 wires each): **16.1**
* steel shoe discs 8.5 x 1.5 mm (from sheet): **9**
* stator yoke: 1 in Sch 40 pipe slice (mm): **18.0**
* back-iron strip 0.8 x 15 mm (mm): **245.6**
* 10 mm steel shaft (mm): **64.0**
* PLA (g, incl. 5 % purge): **79.3**
