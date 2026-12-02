"""M06-12N16P - 12N16P (12 slots)

More slots and poles in the same ratio (same winding factor 0.866): more coils and magnets in the same diameter give a higher torque constant and smoother cogging, but more copper loss and core loss.

Variable changed from the baseline: slots 9 -> 12 (poles 12 -> 16, same slot/pole ratio)
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M06` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 6


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'slots': 12, 'poles': 16}
