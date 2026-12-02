"""M07-2mm-gap - 2 mm air gap

Double the air gap (teeth shortened by 1 mm, rotor unchanged): gap flux drops, so Kt falls and Kv rises; cogging and sensitivity to rotor wobble drop.

Variable changed from the baseline: air gap 1.0 -> 2.0 mm
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M07` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 7


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'gap': 0.002, 'r_face': 0.0325, 'core_len': 0.018, 'coil_len': 0.011}
