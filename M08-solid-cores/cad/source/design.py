"""M08-solid-cores - Solid steel cores

Same motor with solid M5 low-carbon steel bolts as cores: the classic 'experimental electromagnet' core. Eddy currents in the solid steel dominate the losses above a few hundred rpm.

Variable changed from the baseline: cores 0.5 mm iron-wire bundle -> solid M5 bolt
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M08` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 8


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'core_type': 'bolt'}
