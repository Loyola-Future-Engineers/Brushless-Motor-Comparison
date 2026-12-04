# Safety

These are **experimental, untested, home-built motors**. They are **not certified for any use**, and in particular not
for high-speed operation. Run them only in the guarded rig, below each motor's stated operating limit, at no more than
12.6 V.

| Hazard | Where | Precautions |
|---|---|---|
| Magnet pinching / shattering | N42 magnets, rotor assembly | One at a time, slide apart, safety glasses, keep away from electronics and medical implants. An assembled rotor snaps onto steel without warning |
| Flying parts | Rotor (magnets, PLA), brake arm | Polycarbonate guard with a lid interlock; speed limit with a safety factor of 3 on magnet retention; never stand in the rotor plane; magnets never retained by PLA alone |
| Overheating, PLA softening | Windings, bobbins, hub, M08 solid cores | Winding thermometer; logger cuts out at <= 50 °C; solid-core M08 limited to about 650 rpm continuous |
| Electrical: battery short circuit | Li-ion / LiPo packs | 3 A fast fuse at the supply; prefer a current-limited bench supply; never leave a pack charging unattended; use a fire-safe bag |
| ESC failure | Shorted windings | Check the coil insulation before every first run; current limit on the supply |
| Burns | Soldering iron, hot glue, motors | Normal workshop care |
| Cuts | Steel tube, strip, drilling | Deburr all edges, clamp work, gloves when handling the strip |
| Entanglement | Spinning shaft | No loose sleeves, hair tied back, guard closed |

## Rig protections (summary)

* Guard lid interlock switch (normally closed): opening the lid sets throttle = off and latches a FAULT.
* 2-pole E-stop: one pole cuts ESC power, the other tells the Arduino.
* Firmware limits on speed, current and winding temperature (all latch a FAULT); a 2-minute timeout on any command;
  throttle ramp limited to 100 us/s; maximum throttle 1800 us.
* Supply current limit 2 A (bench supply) or a 3 A fuse (battery).
