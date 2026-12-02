"""M01-baseline-outrunner - Baseline 9N12P outrunner

Reference design: radial-flux outrunner, 9 slots / 12 poles, 40 turns of 28 AWG per tooth, star, 0.5 mm iron-wire (laminated) cores, 1.0 mm air gap. Every other motor changes one thing from this.

Variable changed from the baseline: (baseline)
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M01` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 1


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {}
