"""The ten motor designs: a baseline plus nine controlled variations.

Each variation changes ONE thing relative to M01 (the two architecture changes,
M09 inrunner and M10 axial flux, necessarily change the geometry around the
air gap, but keep the same wire, turns, magnets, cores and slot/pole pair).
"""
from .design import MotorDesign

BASE = dict(arch="outrunner", slots=9, poles=12, turns=40, connection="star", core_type="wire", gap=1.0e-3,
            stack=15e-3, r_face=33.5e-3, r_yoke=17e-3, core_len=19.0e-3, coil_len=11e-3, yoke_wall=2.5e-3, k_leak=0.85)

SPECS = [
    dict(id=1, slug="M01-baseline-outrunner", title="Baseline 9N12P outrunner",
         purpose="Reference design: radial-flux outrunner, 9 slots / 12 poles, 40 turns of 28 AWG per tooth, star, "
                 "0.5 mm iron-wire (laminated) cores, 1.0 mm air gap. Every other motor changes one thing from this.",
         changed="(baseline)"),
    dict(id=2, slug="M02-20-turns", title="20 turns per tooth", turns=20,
         purpose="Halve the turns with the same wire: Kv should double and resistance roughly halve, showing Kv ~ 1/N.",
         changed="turns 40 -> 20"),
    dict(id=3, slug="M03-80-turns", title="80 turns per tooth", turns=80,
         purpose="Double the turns: Kv halves, torque per amp doubles, resistance more than doubles (longer mean turn).",
         changed="turns 40 -> 80"),
    dict(id=4, slug="M04-delta", title="Delta connection", connection="delta",
         purpose="Same coils, connected in delta instead of star: Kv rises by sqrt(3), line resistance falls to 1/3, "
                 "the motor constant Km is unchanged.",
         changed="winding connection star -> delta"),
    dict(id=5, slug="M05-9N8P", title="9N8P (8 poles)", poles=8,
         purpose="Fewer poles with the same 9 teeth and magnets: higher winding factor (0.945) but a smaller magnet arc "
                 "fraction and lower electrical frequency (less core loss), so lower torque constant and higher Kv.",
         changed="poles 12 -> 8"),
    dict(id=6, slug="M06-12N16P", title="12N16P (12 slots)", slots=12, poles=16,
         purpose="More slots and poles in the same ratio (same winding factor 0.866): more coils and magnets in the same "
                 "diameter give a higher torque constant and smoother cogging, but more copper loss and core loss.",
         changed="slots 9 -> 12 (poles 12 -> 16, same slot/pole ratio)"),
    dict(id=7, slug="M07-2mm-gap", title="2 mm air gap", gap=2.0e-3, r_face=32.5e-3, core_len=18.0e-3, coil_len=11e-3,
         purpose="Double the air gap (teeth shortened by 1 mm, rotor unchanged): gap flux drops, so Kt falls and Kv rises; "
                 "cogging and sensitivity to rotor wobble drop.",
         changed="air gap 1.0 -> 2.0 mm"),
    dict(id=8, slug="M08-solid-cores", title="Solid steel cores", core_type="bolt",
         purpose="Same motor with solid M5 low-carbon steel bolts as cores: the classic 'experimental electromagnet' core. "
                 "Eddy currents in the solid steel dominate the losses above a few hundred rpm.",
         changed="cores 0.5 mm iron-wire bundle -> solid M5 bolt"),
    dict(id=9, slug="M09-inrunner", title="9N12P inrunner", arch="inrunner", r_face=29.0e-3, gap=1.63e-3, r_yoke=42.85e-3,
         core_len=13.85e-3, coil_len=8.0e-3, yoke_wall=1.6e-3, k_leak=0.80,
         purpose="Radial-flux inrunner: magnets on a steel hub inside the stator, retained by a glass-fibre wrap. Smaller "
                 "rotor (lower inertia, better cooling path to the frame) but a larger effective gap (wrap + flat-magnet "
                 "corners) and a smaller air-gap radius, so lower torque per amp.",
         changed="architecture outrunner -> inrunner"),
    dict(id=10, slug="M10-axial-flux", title="9N12P axial-flux (YASA)", arch="axial", r_face=31e-3, core_len=18e-3,
         coil_len=11e-3, k_leak=0.80,
         purpose="Axial-flux, yokeless-and-segmented-armature (YASA) layout: nine axial cores between two magnet discs. "
                 "Two air gaps and two magnets per tooth, no stator yoke (less iron loss), pancake shape.",
         changed="architecture radial -> axial (dual rotor)"),
]


def designs():
    out = []
    for s in SPECS:
        kw = dict(BASE)
        kw.update(s)
        out.append(MotorDesign(**kw))
    return out
