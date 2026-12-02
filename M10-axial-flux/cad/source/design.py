"""M10-axial-flux - 9N12P axial-flux (YASA)

Axial-flux, yokeless-and-segmented-armature (YASA) layout: nine axial cores between two magnet discs. Two air gaps and two magnets per tooth, no stator yoke (less iron loss), pancake shape.

Variable changed from the baseline: architecture radial -> axial (dual rotor)
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M10` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 10


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'arch': 'axial', 'r_face': 0.031, 'core_len': 0.018, 'coil_len': 0.011, 'k_leak': 0.8}
