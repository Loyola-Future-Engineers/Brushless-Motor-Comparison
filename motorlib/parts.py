"""Bought parts and materials, with the values the models use.

The wire, bearings and magnets are the same parts as the earlier Brushless-Motor
project (values marked (seller) come from those product listings; the rest are
typical handbook values).  Prices are Canadian retail ESTIMATES (late 2026),
not quotes.
"""
from dataclasses import dataclass

import numpy as np

MU0 = 4e-7 * np.pi


@dataclass(frozen=True)
class MagnetWire:
    name: str = "BNTECHGO 28 AWG enamelled copper magnet wire, 113 g spool"
    d_bare: float = 0.31e-3          # m (seller)
    d_over: float = 0.335e-3         # m over the enamel (typical single build)
    spool_mass: float = 0.1134       # kg (seller)
    rho_cu: float = 1.72e-8          # ohm m at 20 degC
    alpha_cu: float = 0.00393        # 1/K
    density_cu: float = 8960.0
    c_cu: float = 385.0              # J/(kg K)
    t_rating_c: float = 155.0        # enamel class (typical; check the spool label)

    @property
    def area(self):
        return np.pi * self.d_bare ** 2 / 4

    def r_per_m(self, T_c=20.0):
        return self.rho_cu * (1 + self.alpha_cu * (T_c - 20)) / self.area

    @property
    def mass_per_m(self):
        return self.area * self.density_cu * 1.03

    @property
    def spool_length(self):
        return self.spool_mass / self.mass_per_m


@dataclass(frozen=True)
class Bearing:
    name: str = "EATAKWARD 6000-2RS sealed deep-groove ball bearing 10 x 26 x 8 mm"
    d: float = 10e-3
    D: float = 26e-3
    B: float = 8e-3
    mass: float = 0.019
    n_limit_2rs: float = 15000.0     # rpm, contact seals
    seal_torque: float = 1.5e-3      # N m per bearing (estimate, new + greased)
    visc_coeff: float = 1.0e-7       # N m s/rad per bearing (estimate)

    def friction_torque(self, omega):
        return self.seal_torque + self.visc_coeff * omega


@dataclass(frozen=True)
class PLA:
    name: str = "PLA (3-D printed)"
    density: float = 1240.0
    uts_xy: float = 50e6
    uts_z: float = 25e6
    shear: float = 20e6
    t_glass_c: float = 60.0
    t_limit_c: float = 50.0          # design limit for any PLA part touching a winding or carrying load
    c: float = 1800.0


@dataclass(frozen=True)
class Steel:
    name: str = "Low-carbon steel (bolts, tube, strip, rod)"
    mu_r: float = 800.0
    B_sat: float = 1.6
    resistivity: float = 2.0e-7
    density: float = 7850.0
    c: float = 490.0
    k_h: float = 300.0               # J/m^3 per cycle at 1 T (Steinmetz-type, mild steel, approx.)


@dataclass(frozen=True)
class NdFeB:
    name: str = "N42 neodymium block magnet 12 x 15 x 3 mm"
    Br: float = 1.30
    mu_rec: float = 1.05
    t_max_c: float = 80.0
    density: float = 7500.0
    w: float = 12e-3
    l: float = 15e-3
    t: float = 3e-3


WIRE = MagnetWire()
BEARING = Bearing()
PLA_ = PLA()
STEEL = Steel()
MAGNET = NdFeB()

# Core options compared in the study (eddy-current path size d, iron fill fraction of the core section)
CORES = {
    "bolt": dict(name="Solid M5 low-carbon steel bolt (grade 4.8)", d=5.0e-3, fill=1.0, lam=None),
    "wire": dict(name="Bundle of 0.5 mm annealed soft-iron wire (lamination equivalent)", d=5.0e-3, fill=0.78, lam=0.5e-3),
    "lamination": dict(name="Reference only: 0.35 mm silicon-steel strips (not built)", d=5.0e-3, fill=0.92, lam=0.35e-3),
}

# price list: key -> (unit, CAD per unit, pack description, supplier)
PRICES = {
    "wire":     ("spool", 14.00, "28 AWG magnet wire 113 g (~163 m)", "Amazon.ca (BNTECHGO)"),
    "magnet":   ("each", 16.00 / 50, "N42 12x15x3 mm block magnets, 50-pack ~$16", "Amazon.ca / K&J-type suppliers"),
    "bearing":  ("each", 12.00 / 10, "6000-2RS 10x26x8 mm, 10-pack ~$12", "Amazon.ca (EATAKWARD)"),
    "bolt_m5":  ("each", 5.00 / 25, "M5 x 20 zinc steel bolts (grade 4.8), 25-pack", "Home Depot / Canadian Tire"),
    "nut_m5":   ("each", 3.00 / 50, "M5 hex nuts", "Home Depot"),
    "iron_wire": ("m", 5.00 / 30, "0.5 mm annealed black iron (tie) wire, 30 m", "Home Depot / craft store"),
    "rod_10":   ("mm", 12.00 / 300, "10 mm low-carbon / drill rod 300 mm", "Princess Auto / Metal Supermarkets"),
    "tube_yoke": ("mm", 15.00 / 300, "1 in Sch 40 steel pipe (33.4 x 3.4 mm), 300 mm", "Home Depot / plumbing"),
    "tube_3in": ("mm", 20.00 / 300, "3 in x 1.6 mm steel exhaust tube, 300 mm", "Canadian Tire / Princess Auto"),
    "tube_40":  ("mm", 12.00 / 300, "40 x 2 mm steel tube, 300 mm", "Metal Supermarkets"),
    "strip":    ("mm", 10.00 / 1000, "0.8 x 25 mm mild steel strip, 1 m", "Home Depot (hobby metal)"),
    "sheet":    ("each", 15.00 / 9, "1.5 mm mild steel sheet 300x300 (9 x 80 mm discs)", "Home Depot (hobby metal)"),
    "epoxy":    ("motor", 1.00, "5-min epoxy, share of an $8 tube", "Canadian Tire"),
    "ca":       ("motor", 0.40, "CA glue, share of a $5 tube", "Dollarama"),
    "kapton":   ("motor", 0.50, "Polyimide (Kapton) tape for core insulation", "Amazon.ca"),
    "fibre":    ("motor", 1.00, "Glass-fibre filament tape for magnet retention (inrunner)", "Home Depot"),
    "m3":       ("motor", 0.80, "M3 screws / nuts, assorted", "Home Depot"),
    "pla":      ("g", 25.0 / 1000, "PLA filament 1 kg ~$25", "Amazon.ca"),
    "solder":   ("motor", 0.30, "Solder + heat-shrink", "-"),
}
