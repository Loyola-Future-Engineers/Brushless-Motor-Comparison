# M09 9N12P inrunner - bill of materials

Prices are Canadian retail **estimates** (late 2026), pro-rated where only part of a pack is used. Product links are blank: no specific listing was verified. Shared test equipment (ESC, Arduino, sensors, supply) is in the [test-rig BOM](../test-rig/README.md).

## Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| B01 | Magnet wire | BNTECHGO 28 AWG enamelled copper magnet wire, 113 g spool | 0.31 dia bare | Enamelled copper | 10.24 | 0.086 | 0.88 | Amazon.ca (BNTECHGO) |  | 10.2 m of a ~163 m spool (cost pro-rated) |
| B02 | Magnets | N42 neodymium block magnet 12 x 15 x 3 mm | 12 x 15 x 3 | NdFeB N42, Ni plated | 12 | 0.32 | 3.84 | Amazon.ca / K&J-type suppliers |  | Magnetised through the 3 mm thickness. Mark N faces before fitting |
| B03 | Bearings | 6000-2RS sealed deep-groove ball bearing | 10 x 26 x 8 | Steel | 2 | 1.2 | 2.4 | Amazon.ca (EATAKWARD) |  |  |
| B04 | Iron wire | 0.5 mm annealed black iron (tie) wire, varnished | 0.5 dia | Soft iron | 12.53 | 0.1667 | 2.09 | Home Depot / craft store |  | 0.5 mm iron wire (m) for 9 cores (78 wires each) |
| B05 | Steel sheet (shoes) | 1.5 mm mild steel offcut for pole-shoe discs | 8.5 x 1.5 discs | Mild steel | 1 | 2.0 | 2.0 | Home Depot (hobby metal) |  | Drill / punch 8.5 mm discs; about 1/50 of a 300 x 300 sheet |
| B06 | Nuts | M5 hex nut | M5 | Steel | 9 | 0.06 | 0.54 | Home Depot |  |  |
| B07 | Yoke tube | 3.5 in x 1.6 mm steel exhaust tube slice | 88.9 OD x 25 | Low-carbon steel | 28.0 | 0.0667 | 1.87 | Canadian Tire / Princess Auto |  | Cut square, drill 9 x 5.2 mm radially |
| B08 | Rotor hub tube | 1-1/2 in steel pipe slice (48.3 x 2.6) | 48.3 OD x 17 | Low-carbon steel | 17.0 | 0.04 | 0.68 | Metal Supermarkets |  | Magnet back iron |
| B09 | Retention tape | Glass-fibre filament tape, 2 layers + thin CA | 12 wide | Glass fibre / polyester | 1 | 1.0 | 1.0 | Home Depot |  | Magnet retention: PLA must NOT be used to contain the magnets |
| B10 | Shaft | 10 mm steel rod (drill rod or ground) | 10 x 74 | Steel | 74.0 | 0.04 | 2.96 | Princess Auto / Metal Supermarkets |  | Cut, deburr, chamfer both ends |
| B21 | Epoxy | 5-min epoxy: magnets, back iron, cores | - | - | 1 | 1.0 | 1.0 | Canadian Tire |  |  |
| B22 | CA glue | Coil ends, bobbins | - | - | 1 | 0.4 | 0.4 | Dollarama |  |  |
| B23 | Insulation | Polyimide tape on every core before the bobbin (no bare wire on steel) | - | - | 1 | 0.5 | 0.5 | Amazon.ca |  |  |
| B24 | Hardware | M3 screws / nuts for the mount | - | - | 1 | 0.8 | 0.8 | Home Depot |  |  |
| B25 | Solder | Phase joints + heat-shrink | - | - | 1 | 0.3 | 0.3 | - |  |  |
| B30 | PLA filament | 1.75 mm PLA for all printed parts | - | PLA | 74.35 | 0.025 | 1.86 | Amazon.ca |  |  |
| | **Total** | | | | | | **$23.12** | | | |

## Manufactured / identified parts

PLA rows are printed. Everything else is metal, magnet, copper or bought.

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | Stator yoke: 3.5 in x 1.6 mm steel tube | stator core | 88.9 x 88.7 x 25.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| S02 | Tooth core: iron-wire bundle + steel shoe | stator core | 19.5 x 8.5 x 8.5 | Metal / bought - NOT printable | 9 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| H01 | M5 nut | stator core | 9.2 x 8.0 x 4.0 | Metal / bought - NOT printable | 9 |  |  | See purchased |  | Purchased |
| P01 | Bobbin (coil former) | printed | 12.1 x 8.9 x 8.9 | PLA (3-D printed) | 9 |  |  | Made in shop |  | 0.12 mm layers, 3 walls, 100 % infill, axis vertical, supports: none; ~0.2 g, ~6 min each |
| W01 | Coil, 40 turns 28 AWG | winding | 10.1 x 7.9 x 7.9 | 28 AWG copper (wound by hand) | 9 |  |  | Made in shop |  | 40 turns, 2 layers, 1.03 m each |
| P03 | End bell with bearing seat | printed | 91.9 x 91.6 x 15.0 | PLA (3-D printed) | 2 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 40 % infill, outer face down, supports: none; ~27.3 g, ~154 min each |
| B01 | 6000-2RS bearing 10 x 26 x 8 | bearing | 26.0 x 25.9 x 8.0 | Bought - NOT printable | 2 |  |  | See purchased |  |  |
| S03 | Rotor back iron: 1-1/2 in steel pipe 48.3 x 2.6 mm | rotor | 48.3 x 48.2 x 15.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |
| P02 | Rotor spider (PLA, pressed on the shaft) | printed | 42.9 x 42.8 x 6.0 | PLA (3-D printed) | 2 |  |  | Made in shop |  | 0.2 mm layers, 3 walls, 60 % infill, flat, supports: none; ~7.1 g, ~44 min each |
| M01 | N42 magnet 12 x 15 x 3 mm | magnet | 15.0 x 12.0 x 3.0 | Bought - NOT printable | 12 |  |  | See purchased |  |  |
| H02 | Glass-fibre tape retention wrap 0.4 mm + CA | rotor | 56.5 x 56.3 x 15.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Purchased |
| S04 | Shaft 10 mm steel rod, 69 mm | shaft | 69.0 x 10.0 x 10.0 | Metal / bought - NOT printable | 1 |  |  | See purchased |  | Cut / drill / tap as described in the build steps |

## Material quantities

* magnet wire 28 AWG (m, incl. leads, +10 % spare): **10.2**
* N42 magnets 12x15x3: **12**
* 6000-2RS bearings: **2**
* 0.5 mm iron wire (m) for 9 cores (78 wires each): **12.5**
* steel shoe discs 8.5 x 1.5 mm (from sheet): **9**
* M5 nuts: **9**
* stator yoke: 3.5 in x 1.6 mm tube slice (mm): **28.0**
* rotor hub: 1-1/2 in steel pipe slice (mm): **17.0**
* glass-fibre filament tape (m): **1.0**
* 10 mm steel shaft (mm): **74.0**
* PLA (g, incl. 5 % purge): **74.3**
