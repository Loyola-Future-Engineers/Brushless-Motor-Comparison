"""M05-9N8P - 9N8P (8 poles)

Fewer poles with the same 9 teeth and magnets: higher winding factor (0.945) but a smaller magnet arc fraction and lower electrical frequency (less core loss), so lower torque constant and higher Kv.

Variable changed from the baseline: poles 12 -> 8
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M05` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 5


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'poles': 8}
