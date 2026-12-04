# Testing guide

**None of these motors has been built or tested.** All the figures in the READMEs are model predictions. This guide
explains how to test each one safely and how to record data that can be compared directly with the predictions in
each motor's `data/` folder.

Tests run only in the **guarded rig** ([test-rig](../test-rig/README.md)) with the **logger firmware**
([firmware](../firmware/README.md)).

## 0. Before switching on

1. **Static checks:** coil and line resistances (match the README to within 10 %), insulation to the cores (> 1 MOhm),
   free rotation, and the gap checked all round.
2. **Supply:** bench supply at **7.4 V with the current limit at 1.0 A** for the first run. Later runs: 11.1 V and 2 A.
3. Logger connected; send `limits <rpm limit from README> 2.0 45`, `ppr 1`, `arm_mm 50`.
4. Lid closed; E-stop released; `arm`.

## 1. Spin-up and Kv (no load)

1. Without the brake arm, send `sweep 1050 1500 25 3000`: the throttle steps up every 3 s while the logger records.
2. Stop at the first sign of trouble: rubbing noise, a sensorless ESC that will not start (it chatters), or vibration.
3. **Kv:** at each step the ESC's average output voltage is roughly throttle fraction x supply voltage, but that is
   imprecise. The clean way is to measure the **back-EMF** directly. Spin the unpowered motor with a drill on the shaft
   extension, measure the AC line-to-line voltage and the rpm (logger Hall), and use:
   `Kv = rpm / (V_LL,rms x 1.35)`. The factor converts AC rms to the DC-equivalent six-step value.
4. Compare with the README's Kv. Within ±20 % is good agreement for this magnetic-circuit model.

## 2. No-load current and iron loss

At full throttle (or the highest throttle that stays below the README speed limit), record the current at several
speeds. `P_in - I^2 R` is the iron + bearing loss. Compare with `data/voltage_sweep.csv`. M08 (solid cores) should
draw several times more no-load current than M01. That is the eddy-current comparison.

## 3. Load tests (prony brake)

1. Fit the brake drum and arm. The felt collar presses on the drum when you tighten the band screw a little.
2. `tare` with the motor stopped, then calibrate once with a known mass: `cal 100` with 100 g hung at the arm point.
3. Run at a fixed throttle and tighten the brake in small steps. The logger records torque, rpm, current and voltage,
   which gives torque vs rpm, current vs torque and efficiency vs load, the same quantities as the charts.
4. Keep each load step under 30 s and watch the winding temperature.

## 4. Thermal test

At the README's continuous current (load set with the brake), run until the winding temperature stops rising or
reaches **45 °C**, whichever comes first. The logger cuts out at the limit you set (never above 50 °C). Compare with
`data/thermal_1500rpm.csv`.

## 5. Recording

Save the serial output: Arduino IDE serial monitor, `arduino-cli monitor -p /dev/ttyACM0 -c baudrate=115200 > run.csv`,
or any terminal program. Lines starting with `#` are comments. Plot measured against predicted with:

```bash
python tools/plot_measurements.py M01-baseline-outrunner run.csv
```

Store raw runs in `<motor>/data/measured/` and label them as **measured** wherever they are quoted.

## 6. Controlled comparisons

Change only what each motor is meant to change, and keep the rest identical between runs: same supply, same ESC
settings (timing "medium", same startup power), same brake drum, same ambient temperature (record it), and the same
magnets moved between motors where possible. This keeps the experiment as clean as the design study:

* **Kv vs turns:** M02 / M01 / M03.
* **Star vs delta:** M01 / M04 (the same coils re-connected).
* **Core material:** M01 / M08 (swap the cores, keep the coils).
* **Air gap:** M01 / M07.
