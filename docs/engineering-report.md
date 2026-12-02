# Comparative engineering report: ten custom brushless DC motors

> **Status: design study.** Every figure here comes from the analytical models in [`motorlib`](../motorlib/): a
> magnetic circuit, lumped losses and a lumped thermal network. **No motor has been built or tested, no FEA of the
> magnetic field was performed, and none of these motors is certified for high-speed operation.** Predictions should
> be checked with the [testing guide](testing-guide.md) before they are relied on.

## 1. Aim and experimental design

The study asks how geometry, electromagnetic configuration, winding and supply voltage change the speed, torque,
efficiency and heating of small hand-built brushless motors. To keep the comparisons clean, **one baseline (M01) is
varied one parameter at a time**:

| Motor | Variable changed | Purpose |
|---|---|---|
| M01 Baseline 9N12P outrunner | (baseline) | Reference design: radial-flux outrunner, 9 slots / 12 poles, 40 turns of 28 AWG per tooth, star, 0.5 mm iron-wire (laminated) cores, 1.0 mm air gap. Every other motor changes one thing from this. |
| M02 20 turns per tooth | turns 40 -> 20 | Halve the turns with the same wire: Kv should double and resistance roughly halve, showing Kv ~ 1/N. |
| M03 80 turns per tooth | turns 40 -> 80 | Double the turns: Kv halves, torque per amp doubles, resistance more than doubles (longer mean turn). |
| M04 Delta connection | winding connection star -> delta | Same coils, connected in delta instead of star: Kv rises by sqrt(3), line resistance falls to 1/3, the motor constant Km is unchanged. |
| M05 9N8P (8 poles) | poles 12 -> 8 | Fewer poles with the same 9 teeth and magnets: higher winding factor (0.945) but a smaller magnet arc fraction and lower electrical frequency (less core loss), so lower torque constant and higher Kv. |
| M06 12N16P (12 slots) | slots 9 -> 12 (poles 12 -> 16, same slot/pole ratio) | More slots and poles in the same ratio (same winding factor 0.866): more coils and magnets in the same diameter give a higher torque constant and smoother cogging, but more copper loss and core loss. |
| M07 2 mm air gap | air gap 1.0 -> 2.0 mm | Double the air gap (teeth shortened by 1 mm, rotor unchanged): gap flux drops, so Kt falls and Kv rises; cogging and sensitivity to rotor wobble drop. |
| M08 Solid steel cores | cores 0.5 mm iron-wire bundle -> solid M5 bolt | Same motor with solid M5 low-carbon steel bolts as cores: the classic 'experimental electromagnet' core. Eddy currents in the solid steel dominate the losses above a few hundred rpm. |
| M09 9N12P inrunner | architecture outrunner -> inrunner | Radial-flux inrunner: magnets on a steel hub inside the stator, retained by a glass-fibre wrap. Smaller rotor (lower inertia, better cooling path to the frame) but a larger effective gap (wrap + flat-magnet corners) and a smaller air-gap radius, so lower torque per amp. |
| M10 9N12P axial-flux (YASA) | architecture radial -> axial (dual rotor) | Axial-flux, yokeless-and-segmented-armature (YASA) layout: nine axial cores between two magnet discs. Two air gaps and two magnets per tooth, no stator yoke (less iron loss), pancake shape. |

The two architecture changes (M09 inrunner, M10 axial flux) unavoidably change the geometry around the air gap. They
keep the same wire, turns, magnets, cores and slot/pole pair. M09 also needs a larger effective gap (1.63 mm), because
the glass-fibre retention wrap must pass over the corners of the flat magnets; that is part of the architecture's cost.

**Shared parts** (the same as the earlier Brushless-Motor project): BNTECHGO 28 AWG magnet wire (0.31 mm), N42
12 x 15 x 3 mm magnets, 6000-2RS bearings, a 10 mm steel shaft, M5 bolt or 0.5 mm iron-wire cores, and PLA for
the structure.

**Comparison conditions:**

| Condition | Value |
|---|---|
| Supply | 7.4 V (2S) and 11.1 V (3S nominal); sweeps 6.0-12.6 V (ESC range) |
| Reference load | 5 mN m |
| Ambient / winding limit | 25 C / 50 C (PLA bobbins and hub) |
| Supply current limit | 3 A |
| Speed limit | min(rotor retention at SF 3, bearing limit, 6000 rpm guard rating, speed where iron + bearing loss alone fill the thermal budget) |

## 2. Models

**Magnetic circuit.** The air-gap flux density is Bg = k_leak Br t_m / (t_m + mu_rec g). Leakage factor k_leak is 0.85
for the outrunners and 0.80 for the inrunner and axial motors. The tooth flux is Bg times the bolt-head (shoe) area,
limited by core saturation through a smooth knee: Phi = Phi_sat tanh(Phi_0 / Phi_sat), with B_sat = 1.6 T. A hard cap
would hide the effect of the gap once the core saturates.

**Waveforms.** Each tooth's flux follows the magnet pattern (arc fraction) seen through the shoe window, computed as a
Fourier series. The phase flux linkage is the sum over that phase's coils at their own electrical positions, using the
star-of-slots winding, so the distribution factor of every slot/pole pair comes out automatically. Winding factors
match the textbook values (tested): 9N12P 0.866, 9N8P 0.945, 12N16P 0.866.

**Constants.** For six-step drive, Ke(star) = (3 sqrt3 / pi) lambda_1 and Ke(delta) = Ke(star) / sqrt3, with
Kt = Ke and Kv = 60 / (2 pi Ke). Resistance is computed from the coil geometry, with the outer layers having longer turns,
plus temperature correction and 50 mOhm for the leads and ESC.

**Losses.**
* Copper: I^2 R.
* Iron: classical eddy loss (pi f B d)^2 / (16 rho) for round sections, cut by 3 (2 delta / d) when the section is
  thicker than two skin depths, plus Steinmetz-type hysteresis. Both are applied to the teeth and to the solid steel
  stator yoke.
* Mechanical: bearing seal drag + viscous drag + windage.

**Operating point and thermal limit.** The operating point is iterated from V = E + IR + V_ESC with T_shaft = Kt I minus
the loss torque. Thermal behaviour is a single lumped node with h = 10 + 6 v^0.6 W/m^2K over the coil surfaces and the
heat capacity of copper + cores. The continuous current is the current that holds the winding at 50 C.

**Rotor retention.**
* Outrunner: PLA bell hoop stress with the steel band and magnets pressing outward.
* Inrunner: glass-fibre wrap stress (300 MPa).
* Axial: PLA pocket-wall shear.

All use a safety factor of 3 and are capped by the bearing limit.

## 3. Results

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


Charts: [comparison metrics](../charts/comparison_metrics.png), [voltage vs speed](../charts/voltage_vs_rpm_all.png),
[efficiency vs load](../charts/efficiency_vs_load_all.png), [turns vs Kv](../charts/turns_vs_kv.png),
[solid vs laminated cores](../charts/solid_vs_laminated_cores.png), and each motor's own eight charts.

![metrics](../charts/comparison_metrics.png)

### 3.1 Winding turns (M02, M01, M03)

![turns](../charts/turns_vs_kv.png)

* **Kv halves when the turns double:** 683 -> 342 -> 171 rpm/V. Kt doubles.
* **Resistance grows slightly faster than the turns** (0.84 -> 1.49 ->
  2.87 ohm), because the outer layers have longer turns.
* So the motor constant Km = Kt / sqrt(R) rises with turns (15.3 -> 22.9
  -> 33.0 mN m/sqrt(W)), and so does the continuous low-speed torque (19
  -> 33 -> 51 mN m at 500 rpm).
* **Fewer turns buy speed at the cost of no-load current.** The 20-turn M02 would exceed its iron-loss speed limit
  (5771 rpm) at about 9.4 V unloaded. **More volts do not
  simply mean more speed under load:** once current rises, I R drop and heating cap the useful speed.

### 3.2 Winding arrangement (M04 delta)

Re-connecting the same coils in delta raises Kv by exactly sqrt3 (342 -> 592 rpm/V) and cuts the line
resistance to a third. Km is essentially unchanged (22.9 vs 22.2). Delta
is a cheap way to make one stator into a "faster" motor.

### 3.3 Pole and slot count (M05 9N8P, M06 12N16P)

* **9N8P (M05):** the higher winding factor (0.945) is outweighed by the smaller magnet arc fraction and fewer pole
  pairs. Kv rises to 683 rpm/V, Kt falls, and low-speed torque is the lowest of the practical designs
  (15 mN m). The cogging frequency doubles (LCM 72 vs 36), so it runs smoother.
* **12N16P (M06):** more coils and magnets in the same diameter give the **highest torque constant**
  (52.5 mN m/A) and the **highest continuous low-speed torque** (64
  mN m at 500 rpm), at the price of more copper (12 coils), a higher electrical frequency and therefore more iron loss
  (3.0 W at 3000 rpm), which limits it to 5349 rpm.

### 3.4 Air gap (M07)

Doubling the gap to 2 mm changes less than expected: Kv rises only from 342 to 360 rpm/V. **The 5 mm
cores are already saturated**: the magnets could drive about twice the flux the cores can carry, so losing gap flux
mostly reduces the over-drive. A bigger magnet, or a smaller gap, would therefore not help either. The limiting part is
the core cross-section.

### 3.5 Solid vs laminated cores (M01 vs M08)

![cores](../charts/solid_vs_laminated_cores.png)

This is the most important practical result. **The solid M5 bolts are fine as a static electromagnet but very poor as
motor teeth.**

* **Eddy current loss.** At 3000 rpm (300 Hz) the eddy currents in the solid steel dissipate 28 W,
  against 1.7 W for the varnished 0.5 mm iron-wire bundle.
* **Heating.** The motor can shed only a few watts at 50 C. Spinning with no load at 1500 rpm, M08 overheats from iron
  loss alone, so its usable speed is limited to about **647 rpm**. Its peak efficiency is
  16 %, against 62 % for M01.
* **Uncertainty.** The solid-core estimate is a first-order one: skin effect also pushes flux out of the core, which
  lowers both the loss and the EMF, so the real loss may be 2-3 x lower. It would still be several times the thermal budget.
* **The yoke is the next limit.** With laminated teeth, the solid stator yoke tube becomes the dominant iron loss, which
  is why 0.35 mm silicon-steel teeth barely beat iron wire in this model. **A laminated (or wire-wound) yoke is the next
  improvement.**

### 3.6 Architecture (M09 inrunner, M10 axial flux)

* **Inrunner (M09).** A smaller gap radius, larger effective gap and thinner yoke wall give a similar Kv
  (339 rpm/V) but lower efficiency (58 %). Its thin 1.6 mm tube yoke
  saturates, raising iron loss, and the speed limit drops to 3160 rpm. Its strengths are mechanical:
  magnets held by glass fibre (retention limit far above the bearings' 15 000 rpm), a small, low-inertia rotor, and a
  stator that can be cooled through the frame.
* **Axial flux (M10).** The YASA layout has no stator yoke at all, so it has the **lowest iron loss**
  (0.86 W at 3000 rpm) and the **highest peak efficiency (67 %)**,
  in a pancake shape. Two magnets per tooth do not raise Kt here, because the cores are saturated. Assembly is the hard
  part: the discs pull together with tens of newtons.

### 3.7 Voltage, load and heat

* **Speed and voltage.** No-load speed rises almost linearly with voltage, but every chart stops at the motor's
  operating limit; beyond it the line is dotted and marked "not to be run". Loaded speed falls further below no-load
  speed as voltage rises, because the load current and the iron loss both grow.
* **Efficiency.** Peak efficiency is reached at 20-46 mN m. At light loads the fixed losses dominate, and at heavy loads
  I^2 R does.
* **Heating.** The temperature-vs-time charts show that every motor reaches the 50 C PLA limit within minutes at 3 A.
  Continuous ratings are 0.3-2.4 A.

## 4. Which motor for which purpose

![suitability](../charts/suitability_ranking.png)

| Purpose | Best (theoretical) | Why |
|---|---|---|
| **Low-speed torque** | M06 12N16P (12 slots) | Most coils x turns x flux per amp; highest continuous torque at 500 rpm. The 80-turn M03 is second, with a single winding change |
| **High efficiency** | M10 9N12P axial-flux (YASA) | No stator yoke means the least iron loss; laminated (wire) cores |
| **Ease of manufacturing** | M08 Solid steel cores | Solid bolts screw straight into the yoke, with no wire bundles. But it is only usable below about 647 rpm; the easiest **practical** motor is M02 (20 turns, fewest windings) |
| **Educational experimentation** | M01 Baseline 9N12P outrunner | The reference platform. With M02 / M03 (turns), M04 (re-connection) and M08 (core swap) it gives a set of clean one-variable experiments |

## 5. Limitations

* **No magnetic FEA.** Leakage, fringing and saturation use lumped factors; Kv / Kt are expected within about +-20 %
  of measurement and iron losses within a factor of about 2. Solid-core losses are the most uncertain.
* **Idealised drive.** Six-step drive with ideal commutation. Sensorless ESCs may fail to start motors with strong
  cogging or a low back-EMF at low speed (M03, M06, M08); a sensored ESC or a higher startup power setting may be needed.
* **One-node thermal model.** Hot spots inside the coils are not modelled, so the 50 C limit carries a margin to the PLA's
  55-60 C softening point.
* **Mechanical checks** are hand calculations (hoop stress, pocket shear) with a safety factor of 3, not FEA.

## 6. Recommendations

1. **Build M01 first** and measure Kv, R, no-load current and heating (testing guide), then calibrate `k_leak` and the iron-loss factors.
2. **Use iron-wire (or laminated) cores.** Treat solid bolts only as a demonstration of eddy-current loss.
3. **Next design step:** a laminated or wire-wound yoke, and cores of 6-7 mm (they saturate at 5 mm).
4. **For torque, use 12N16P or more turns**, not more voltage. **For speed, use fewer turns or delta**, within the stated limits.

## 7. Totals

* All ten motors: about **$228 CAD** in parts, 101 m of wire (0.6 spools) and
  132 magnets.
* Shared test rig: about **$176**.
* CAD: 111 individual part STLs and 121 STEP files, plus 4 assembled / sub-assembly / exploded models per motor.
