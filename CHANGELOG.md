# Changelog

## [1.0.0] - 2026-12-02
### Added
- Ten custom brushless motor designs: a 9N12P outrunner baseline and nine one-variable variations (turns 20 / 80,
  delta, 9N8P, 12N16P, 2 mm gap, solid steel cores, inrunner, axial-flux YASA), each with parametric source, part
  STL + STEP for every part, assembled / stator / rotor / exploded models, viewer, GA drawing with section,
  printed-parts sheet, renders, cross-sections, spin animation, winding table, BOM and eight performance charts.
- `motorlib`: magnetic-circuit + loss + thermal model (generalised from the Brushless-Motor project), winding layout by
  star of slots, operating limits, CAD builders, BOM, renders, drawings, comparison.
- Guarded test rig CAD, wiring diagram and BOM; Arduino Uno `motor_logger` firmware (ESC control, Hall rpm, INA219,
  DS18B20, HX711 torque, CSV, interlocks); measured-vs-predicted plotting tool.
- Comparative engineering report, build / testing / safety guides; pytest suite.
