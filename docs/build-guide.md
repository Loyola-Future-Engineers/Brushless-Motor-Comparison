# Build guide (techniques shared by all ten motors)

Each motor's README has its own numbered manufacturing steps, its winding table and its BOM. This page explains the
techniques they share.

## 1. What is printed and what is not

| Printed in PLA | Metal / magnet / copper / bought (never printed) |
|---|---|
| Stator hub, rotor bell, end bells, rotor spiders, axial stator ring, magnet carriers, bobbins, base plates, test-rig base / brake / brackets | Steel cores (M5 bolts or iron wire), stator yoke tube, back-iron strip / pipe / discs, 10 mm shaft, 6000-2RS bearings, N42 magnets, magnet wire, glass-fibre tape, screws, nuts |

PLA is **never** used for anything hot or anything that holds the magnets in against centrifugal force:

* **Outrunner:** the magnets bear outward on a steel band; the PLA bell only locates it.
* **Inrunner:** a glass-fibre wrap holds the magnets.
* **Axial:** the magnets are glued to steel discs and located by PLA pockets, and the speed limit is set from the
  pocket-wall shear with a safety factor of 3.

## 2. Tools

Drill press or a careful hand drill, a 4.2 mm drill and M5 tap, a 5.2 mm drill, a hacksaw and files, a soldering iron,
a multimeter (ohms to 0.01 Ohm helps; otherwise use a 1 A current and measure the voltage), a winding jig (a printed
bobbin on a bolt in a hand drill, turned slowly), 5-min epoxy, thin CA, Kapton tape, and safety glasses.

## 3. Cores

* **Solid M5 bolt (M08 only):** grade 4.8 zinc-plated bolts are low-carbon steel. The head is the pole shoe. This is the
  easiest core to make and the worst for losses (see the report): fine for slow demonstrations, not for running.
* **Iron-wire bundle (all other motors):** cut about 78 pieces of 0.5 mm annealed black iron (tie) wire per core,
  4 mm longer than the core.
  1. Wipe each wire with thin epoxy or dip it in varnish. **The insulation between the wires is what stops the eddy
     currents.** Bare wires pressed together behave almost like a solid core.
  2. Push the bundle into a 5 mm hole drilled in a scrap block and let it set.
  3. Push it out, file the ends flat, and epoxy an 8.5 mm steel shoe disc on the face end.
* Wrap every core in one layer of Kapton tape before the bobbin goes on, so the enamel can never rub through onto the steel.

## 4. Winding a coil

1. Mount the bobbin on a 5 mm bolt in a hand drill or on a winding jig. Tape the wire start to the flange with a 75 mm lead.
2. Wind **side to side in neat layers** under light tension (finger and thumb on the wire), counting turns. Use a tally
   counter or mark every 10 with a pen.
3. Wind **every coil in the same physical direction**. The direction column in the winding table says how each coil is
   *connected* (+ = start to the phase input, - = reversed). That is easier than winding some coils the other way.
4. Lock the last turn with a drop of CA, leave a 75 mm lead, and label the start (S) and end (E).
5. Measure every coil (the value is in the README). A coil more than 10 % high has a broken strand or the wrong turn
   count; a short to the core reads below 1 MOhm on the meter's highest range.

## 5. Connecting the phases

* Scrape or burn off the enamel on the last 8 mm of each lead (fine sandpaper, or a hot solder blob with flux), and tin it.
* Join the coils of each phase in series: E of one coil to S of the next, or E to E for a "-" coil.
* **Star:** join the three phase ends into one neutral (insulate it); the three starts go to the ESC.
  **Delta:** A-end to B-start, B-end to C-start, C-end to A-start; the three junctions go to the ESC.
* Check the line-to-line resistance between each pair of ESC leads. All three readings must match within 5 %.

## 6. Magnets

N42 magnets 12 x 15 x 3 mm are strong. **Handle one at a time, slide them apart (never pull), and keep them away from
phones, cards and pacemakers.** Two magnets jumping together can pinch skin hard and chip; wear glasses.

* Mark the N face of every magnet with a pen (use a compass, or a reference magnet marked once).
* Use a printed spacer strip or carrier to hold them at the right spacing, and glue with 5-min epoxy, alternating
  N / S. Leave each magnet in place until its epoxy has gripped before fitting the next. The neighbours try to flip it.
* **Axial motor:** the magnet facing a given core on the other disc must show the opposite face, so the flux goes
  straight through.

## 7. Assembling rotor and stator

* Bearings: press in by hand into the printed pockets; a drop of CA on the outer ring if they are loose.
* Shaft: a 10 mm rod cut square, deburred and chamfered. Press it into the rotor boss with epoxy.
* Bring the rotor onto the stator **slowly and coaxially**. The magnets pull the rotor toward the steel. For the axial
  motor, use printed 1 mm shims in both gaps until the hubs are glued.
* Turn by hand. You should feel cogging (the rotor "clicks" between positions) but no rubbing. Check the gap all
  round with a 0.8 mm feeler gauge or a strip of business card.

## 8. Before the first run

* Line-to-line resistances equal; no coil shorted to a core.
* Rotor spins freely by hand; nothing touches.
* Winding thermometer (DS18B20) epoxied on a coil; the rotor magnet for the Hall sensor fitted.
* Motor bolted to the rig base inside the guard; lid closed; E-stop works.
