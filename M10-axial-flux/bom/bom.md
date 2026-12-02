# M10 9N12P axial-flux (YASA) - bill of materials

Prices are Canadian retail **estimates** (late 2026), pro-rated where only part of a pack is used. Product links are blank: no specific listing was verified. Shared test equipment (ESC, Arduino, sensors, supply) is in the [test-rig BOM](../test-rig/README.md).

## Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| B01 | Magnet wire | BNTECHGO 28 AWG enamelled copper magnet wire, 113 g spool | 0.31 dia bare | Enamelled copper | 10.24 | 0.086 | 0.88 | Amazon.ca (BNTECHGO) |  | 10.2 m of a ~163 m spool (cost pro-rated) |
| B02 | Magnets | N42 neodymium block magnet 12 x 15 x 3 mm | 12 x 15 x 3 | NdFeB N42, Ni plated | 24 | 0.32 | 7.68 | Amazon.ca / K&J-type suppliers |  | Magnetised through the 3 mm thickness. Mark N faces before fitting |
| B03 | Bearings | 6000-2RS sealed deep-groove ball bearing | 10 x 26 x 8 | Steel | 2 | 1.2 | 2.4 | Amazon.ca (EATAKWARD) |  |  |
| B04 | Iron wire | 0.5 mm annealed black iron (tie) wire, varnished | 0.5 dia | Soft iron | 15.44 | 0.1667 | 2.57 | Home Depot / craft store |  | 0.5 mm iron wire (m) for 9 cores (78 wires each) |
| B05 | Steel sheet (shoes) | 1.5 mm mild steel offcut for pole-shoe discs | 8.5 x 1.5 discs | Mild steel | 1 | 2.0 | 2.0 | Home Depot (hobby metal) |  | Drill / punch 8.5 mm discs; about 1/50 of a 300 x 300 sheet |
| B07 | Rotor discs | 80 mm x 1.5 mm mild steel discs, 10 mm bore | 80 x 1.5 | Mild steel | 2 | 1.6667 | 3.33 | Home Depot (hobby metal) |  | Back iron for each magnet ring; cut / drill from sheet |
| B10 | Shaft | 10 mm steel rod (drill rod or ground) | 10 x 52 | Steel | 52.0 | 0.04 | 2.08 | Princess Auto / Metal Supermarkets |  | Cut, deburr, chamfer both ends |
| B18 | Epoxy | 5-min epoxy: magnets, back iron, cores | - | - | 1 | 1.0 | 1.0 | Canadian Tire |  |  |
| B19 | CA glue | Coil ends, bobbins | - | - | 1 | 0.4 | 0.4 | Dollarama |  |  |
| B20 | Insulation | Polyimide tape on every core before the bobbin (no bare wire on steel) | - | - | 1 | 0.5 | 0.5 | Amazon.ca |  |  |
| B21 | Hardware | M3 screws / nuts for the mount | - | - | 1 | 0.8 | 0.8 | Home Depot |  |  |
| B22 | Solder | Phase joints + heat-shrink | - | - | 1 | 0.3 | 0.3 | - |  |  |
| B30 | PLA filament | 1.75 mm PLA for all printed parts | - | PLA | 44.17 | 0.025 | 1.1 | Amazon.ca |  |  |
| | **Total** | | | | | | **$25.04** | | | |

## Manufactured / identified parts

PLA rows are printed. Everything else is metal, magnet, copper or bought.

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | Axial stator ring with bearing hub and mounting tab | printed | 90.0 x 79.8 x 16.5 | PLA (3-D printed) | 1 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 40 % infill, flat, supports: none; ~24.7 g, ~140 min each |
| S02 | Tooth core: iron-wire bundle + steel shoe | stator core | 16.5 x 8.5 x 8.5 | Metal / bought - NOT printable | 9 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| S01 | Lower pole shoe 8.5 x 1.5 mm steel disc | stator core | 8.5 x 8.5 x 1.5 | Metal / bought - NOT printable | 9 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| P02 | Bobbin (coil former) | printed | 15.0 x 8.9 x 8.9 | PLA (3-D printed) | 9 |  |  | Made in shop |  | 0.12 mm layers, 3 walls, 100 % infill, axis vertical, supports: none; ~0.2 g, ~6 min each |
| W01 | Coil, 40 turns 28 AWG | winding | 13.0 x 7.9 x 7.9 | 28 AWG copper (wound by hand) | 9 |  |  | Made in shop |  | 40 turns, 2 layers, 1.03 m each |
| P03 | Magnet carrier ring (through pockets) | printed | 82.0 x 81.8 x 3.0 | PLA (3-D printed) | 2 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 40 % infill, pockets up, supports: none; ~6.0 g, ~38 min each |
| S03 | Rotor back-iron disc 80 x 1.5 mm mild steel | rotor | 80.0 x 79.8 x 1.5 | Metal / bought - NOT printable | 2 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| P04 | Rotor hub (PLA, glued to disc and shaft) | printed | 20.0 x 19.9 x 6.0 | PLA (3-D printed) | 2 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 60 % infill, flat, supports: none; ~1.6 g, ~14 min each |
| M01 | N42 magnet 12 x 15 x 3 mm | magnet | 15.0 x 12.0 x 3.0 | Bought - NOT printable | 24 |  |  | See purchased |  |  |
| B01 | 6000-2RS bearing 10 x 26 x 8 | bearing | 26.0 x 25.9 x 8.0 | Bought - NOT printable | 2 |  |  | See purchased |  |  |
| S04 | Shaft 10 mm steel rod, 47 mm | shaft | 47.0 x 10.0 x 10.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |

## Material quantities

* magnet wire 28 AWG (m, incl. leads, +10 % spare): **10.2**
* N42 magnets 12x15x3: **24**
* 6000-2RS bearings: **2**
* 0.5 mm iron wire (m) for 9 cores (78 wires each): **15.4**
* steel shoe discs 8.5 x 1.5 mm (from sheet): **9**
* lower shoe discs 8.5 x 1.5 mm (from sheet): **9**
* rotor discs 80 x 1.5 mm mild steel: **2**
* 10 mm steel shaft (mm): **52.0**
* PLA (g, incl. 5 % purge): **44.2**
