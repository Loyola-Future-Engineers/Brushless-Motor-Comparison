"""M04-delta - Delta connection

Same coils, connected in delta instead of star: Kv rises by sqrt(3), line resistance falls to 1/3, the motor constant Km is unchanged.

Variable changed from the baseline: winding connection star -> delta
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M04` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 4


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'connection': 'delta'}
