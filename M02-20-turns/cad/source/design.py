"""M02-20-turns - 20 turns per tooth

Halve the turns with the same wire: Kv should double and resistance roughly halve, showing Kv ~ 1/N.

Variable changed from the baseline: turns 40 -> 20
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M02` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 2


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'turns': 20}
