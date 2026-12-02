"""M09-inrunner - 9N12P inrunner

Radial-flux inrunner: magnets on a steel hub inside the stator, retained by a glass-fibre wrap. Smaller rotor (lower inertia, better cooling path to the frame) but a larger effective gap (wrap + flat-magnet corners) and a smaller air-gap radius, so lower torque per amp.

Variable changed from the baseline: architecture outrunner -> inrunner
All other parameters are the shared baseline in motorlib/catalog.py (BASE).
Run `python build_all.py M09` to regenerate this folder.
"""
from motorlib.catalog import BASE, SPECS
from motorlib.design import MotorDesign

ID = 9


def design():
    kw = dict(BASE)
    kw.update(SPECS[ID - 1])
    return MotorDesign(**kw)


# parameters that differ from BASE for this motor (for reference):
CHANGES = {'arch': 'inrunner', 'r_face': 0.029, 'gap': 0.00163, 'r_yoke': 0.04285, 'core_len': 0.01385, 'coil_len': 0.008, 'yoke_wall': 0.0016, 'k_leak': 0.8}
