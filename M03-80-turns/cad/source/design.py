"""M03-80-turns - 80 turns per tooth

Double the turns: Kv halves, torque per amp doubles, resistance more than doubles (longer mean turn).

Variable changed from the baseline: turns 40 -> 80
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M03` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 3


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'turns': 80}
