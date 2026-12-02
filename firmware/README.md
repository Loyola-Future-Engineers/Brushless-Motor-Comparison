# Firmware: `motor_logger`

An Arduino Uno controls a commercial sensorless brushless ESC through a standard servo signal and logs measurements
as CSV over USB serial. Wiring: [test-rig/wiring_diagram.png](../test-rig/wiring_diagram.png).

| Measurement | Sensor | Pin |
|---|---|---|
| Speed | A3144 Hall switch + one 3 mm magnet on the rotor (1 pulse/rev, `ppr` to change) | D2 (interrupt) |
| Bus voltage, current | INA219 (0.1 ohm high-side shunt) | A4 SDA / A5 SCL |
| Winding and ambient temperature | 2 x DS18B20 (one epoxied to a coil) | D4 (OneWire) |
| Torque | 1 kg bar load cell + HX711 under a prony-brake arm | D5 DOUT, D6 SCK |
| ESC throttle | servo pulse 1000-2000 us | D9 |
| E-stop (pole 1, NC) | | D3 (interrupt) |
| Guard lid switch (NC) | | D7 |

CSV columns (10 Hz): `t_ms, throttle_us, rpm, V, I_A, P_in_W, torque_mNm, P_out_W, eff, T_wind_C, T_amb_C, flags`
(flags bit 0 fault, 1 lid open, 2 E-stop, 3 sweeping).

## Libraries

```bash
arduino-cli core install arduino:avr
arduino-cli lib install "Adafruit INA219" "OneWire" "DallasTemperature" "HX711" "Servo"
```

`HX711` here is Rob Tillaart's library (begin / get_units / set_scale / tare). The sketch compiles without warnings in
its own files: 20 kB of flash (62 %), 836 bytes of RAM (40 %). `tests/test_firmware.py` checks this.

## Upload

```bash
arduino-cli compile -b arduino:avr:uno firmware/motor_logger
arduino-cli upload  -b arduino:avr:uno -p /dev/ttyACM0 firmware/motor_logger
arduino-cli monitor -p /dev/ttyACM0 -c baudrate=115200 > run.csv
```

## Commands

`arm`, `t <us>`, `step <us> <ms>`, `sweep <from> <to> <inc> <dwell_ms>`, `stop`, `limits <rpm> <A> <C>`, `ppr <n>`,
`arm_mm <mm>`, `tare`, `cal <grams>`, `reset`, `?`. Details are in the header of
[`motor_logger.ino`](motor_logger/motor_logger.ino).

## Protections (all latch a FAULT and force the throttle to 1000 us)

Guard lid opened, E-stop, speed above the limit, current above the limit, winding temperature above the limit (which
can never be set above 50 C), and any running command left for more than 2 minutes. The throttle rises at most
100 us/s and never above 1800 us.

## Calibration

1. Load cell: `tare` (motor stopped, arm resting on the cell), then hang a known mass on the arm point and send
   `cal <grams>`.
2. Torque arm length: measure from the shaft centre to the cell contact point and send `arm_mm <mm>`.
3. Hall sensor: spin by hand and watch the rpm column; adjust the gap to 1-2 mm.
4. INA219: compare with a multimeter at about 1 A; the factory calibration is usually within 1-2 %.
