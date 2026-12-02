# Guarded low-energy test rig (shared by all ten motors)

![rig](renders/rig.png)

| Guard removed | Wiring |
|---|---|
| ![](renders/rig_open.png) | ![](wiring_diagram.png) |

* **Base:** 220 x 160 mm printed plate. Each outrunner's 90 mm mount plate bolts on with the 70 mm square pattern;
  the inrunner and axial motors mount through their end bell or stator tab.
* **Guard:** 3 mm polycarbonate panels (cut from a sheet) with printed corner brackets, 280 x 170 x 130 mm, standing on the
  table around the base. A normally closed micro-switch under the lid stops the motor when the lid lifts.
* **Load:** a prony brake. A PLA drum on the shaft extension sits inside a felt-lined collar on a 50-80 mm arm that
  presses on a 1 kg bar load cell. Torque = load-cell force x arm length.
* **Speed:** A3144 Hall switch on a printed bracket, 1-2 mm from a 3 mm magnet glued to the rotor.
* **Energy limits:** at most 12.6 V and 2-3 A (about 35 W). At the 6000 rpm rig limit an outrunner rotor stores
  about 25 J (J about 1.3e-4 kg m^2). That is why the guard is required. A single magnet thrown off at that speed
  carries about 1 J (4 g at 23 m/s), well within what 3 mm polycarbonate stops. **Start every new motor at no more
  than 2000 rpm.**

Printable parts: [`stl/`](stl/), [`step/`](step/) (PLA, 0.2 mm layers, 3 walls, 20-60 % infill as in the motor BOMs).

## Test-rig bill of materials (shared equipment, estimates in CAD)

| Part ID | Component | Description | Qty | Unit (CAD) | Total (CAD) | Supplier | Notes |
|---|---|---|---|---|---|---|---|
| T01 | Arduino Uno R3 | or compatible | 1 | 25.00 | 25.00 | Amazon.ca / Elegoo | USB-powered from the laptop |
| T02 | Brushless ESC | 30 A sensorless, 2-3S, BLHeli_S or SimonK | 1 | 18.00 | 18.00 | Amazon.ca / hobby shop | timing "medium", brake off; the BEC is not used |
| T03 | INA219 module | 26 V, 0.1 ohm shunt, I2C | 1 | 6.00 | 6.00 | Amazon.ca | |
| T04 | A3144 Hall switch + 10 k | | 1 | 1.00 | 1.00 | | + one 3 x 1 mm magnet |
| T05 | DS18B20 (waterproof probe or TO-92) + 4.7 k | | 2 | 3.00 | 6.00 | | one epoxied on a coil |
| T06 | 1 kg bar load cell + HX711 | | 1 | 8.00 | 8.00 | Amazon.ca | |
| T07 | Polycarbonate sheet 3 mm | 600 x 450 mm, cut into 5 panels | 1 | 25.00 | 25.00 | Home Depot | not acrylic (acrylic shatters) |
| T08 | Micro-switch (lid interlock) | KW11 roller, NC contact used | 1 | 1.00 | 1.00 | | |
| T09 | E-stop, 2-pole NC latching | 22 mm | 1 | 8.00 | 8.00 | Amazon.ca | |
| T10 | Fuse holder + 3 A fast fuse | | 1 | 4.00 | 4.00 | | |
| T11 | Bench supply 0-15 V 3 A (current-limited) | or a 3S pack + fuse | 1 | 60.00 | 60.00 | Amazon.ca | a current limit is strongly preferred |
| T12 | Felt pad, M3/M4 screws, wires, XT60 / 3.5 mm bullet connectors | | 1 | 8.00 | 8.00 | | |
| T13 | PLA for the rig parts | about 230 g | 230 | 0.025 | 5.75 | | |
| | **Total** | | | | **$175.75** | | one-off, shared by all ten motors |

Product links are blank: no specific listing was verified. Any equivalent part works.
