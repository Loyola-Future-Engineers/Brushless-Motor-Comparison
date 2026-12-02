"""Analytical model of a discrete-tooth brushless motor (all ten designs).

Generalises the magnetic-circuit model of the earlier Brushless-Motor project to
outrunner / inrunner / axial-flux (YASA) layouts, any concentrated-winding
slot/pole pair, star or delta connection, and solid or laminated cores.

Magnetic model (magnetic-circuit level, not FEA)
  gap flux density   Bg = k_ret k_leak Br tm / (tm + mu_rec g)            (per air gap, per magnet)
  tooth flux         Phi = min(Bg A_shoe, B_sat A_core)                    (shoe = bolt head)
  tooth flux shape   magnet pattern (arc fraction) seen through the shoe window, Fourier series
  phase flux linkage sum over the phase's coils at their own electrical positions (this gives the
                     distribution factor of any slot/pole pair automatically)
  six-step drive     Ke_star = (3 sqrt3 / pi) lambda_1,  Ke_delta = Ke_star / sqrt3;  Kt = Ke (SI)
Losses: copper I^2 R (temperature-corrected), core eddy + hysteresis in the teeth and the stator yoke
(skin-depth limited for solid steel), bearing seal drag + windage.
Thermal: one lumped node, h = 10 + 6 v^0.6 W/m^2K on the coils, capacity of copper + cores.
Limits: PLA bobbins and hub at 50 C; magnet retention / rotor stress with a safety factor of 3.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

from .parts import BEARING, CORES, MAGNET, MU0, PLA_, STEEL, WIRE


# ----------------------------------------------------------------- winding layout

def winding_layout(Q, P):
    """Concentrated (one coil per tooth) double-layer winding by the star of slots.
    Returns list of (tooth index, phase 'A'/'B'/'C', sign +1/-1, electrical angle) and the
    fundamental winding factor."""
    p = P // 2
    if Q % 3 or P % 2:
        raise ValueError("need Q divisible by 3 and an even number of poles")
    ang = [(k * p * 360.0 / Q) % 360.0 for k in range(Q)]
    # phase belts of 60 deg: A+ (-30..30), C- (30..90), B+ (90..150), A- (150..210), C+ (210..270), B- (270..330)
    belts = [("A", 1), ("C", -1), ("B", 1), ("A", -1), ("C", 1), ("B", -1)]
    out = []
    for k, a in enumerate(ang):
        b = int(((a + 30.0) % 360.0) // 60.0)
        ph, sg = belts[b]
        out.append((k, ph, sg, a))
    counts = {ph: sum(1 for t in out if t[1] == ph) for ph in "ABC"}
    if len(set(counts.values())) != 1:
        raise ValueError(f"unbalanced winding for {Q}N{P}P: {counts}")
    sA = sum(sg * np.exp(1j * math.radians(a)) for (_, ph, sg, a) in out if ph == "A")
    k_d = abs(sA) / counts["A"]
    k_p = abs(math.sin(p * math.pi / Q))
    return out, k_d * k_p


def cogging_periods(Q, P):
    """Cogging cycles per mechanical revolution = LCM(Q, P): larger means smaller, smoother cogging."""
    return Q * P // math.gcd(Q, P)


# ----------------------------------------------------------------- coil

@dataclass
class Coil:
    r_core: float = 2.5e-3
    r_bobbin: float = 3.1e-3
    length: float = 11e-3
    turns: int = 40
    fill: float = 0.80

    @property
    def per_layer(self):
        return int(self.length / WIRE.d_over * 0.97)

    @property
    def layers(self):
        return int(math.ceil(self.turns / self.per_layer))

    @property
    def build(self):
        return self.layers * WIRE.d_over / self.fill

    @property
    def r_out(self):
        return self.r_bobbin + self.build

    @property
    def mean_turn(self):
        return 2 * math.pi * (self.r_bobbin + self.build / 2)

    @property
    def wire_length(self):
        return self.turns * self.mean_turn + 0.15      # + 2 x 75 mm leads

    def resistance(self, T_c=20.0):
        return self.wire_length * WIRE.r_per_m(T_c)

    @property
    def copper_mass(self):
        return self.wire_length * WIRE.mass_per_m


# ----------------------------------------------------------------- motor

@dataclass
class MotorDesign:
    id: int = 1
    slug: str = "M01-baseline-outrunner"
    title: str = "Baseline outrunner"
    arch: str = "outrunner"          # outrunner | inrunner | axial
    slots: int = 9
    poles: int = 12
    turns: int = 40                  # per tooth
    connection: str = "star"         # star | delta
    core_type: str = "bolt"          # bolt (solid) | wire (laminated bundle)
    gap: float = 1.0e-3              # air gap per side, m
    stack: float = 15e-3             # magnet length along the tooth face (axial for radial machines, radial for axial)
    r_face: float = 33.5e-3          # radius of the tooth faces (radial) / mean radius of the cores (axial)
    r_yoke: float = 17e-3            # yoke surface where the teeth start (radial machines)
    core_len: float = 16.5e-3        # steel length of each tooth
    coil_len: float = 11e-3
    shoe_d: float = 8.5e-3           # M5 bolt head
    core_d: float = 5e-3
    magnet_t: float = 3e-3
    magnet_w: float = 12e-3          # tangential width
    k_leak: float = 0.85
    back_iron: bool = True
    yoke_wall: float = 3.4e-3        # stator yoke tube wall (radial machines)
    esc_drop: float = 0.3            # V
    T_amb: float = 25.0
    purpose: str = ""                # what this variation demonstrates
    changed: str = ""                # which variable differs from the baseline
    notes: list = field(default_factory=list)

    # ------------------------------------------------------------- geometry helpers
    @property
    def p(self):
        return self.poles // 2

    @property
    def n_gaps(self):
        return 2 if self.arch == "axial" else 1

    @property
    def r_mag(self):
        """Radius of the magnet face that sweeps the tooth faces."""
        if self.arch == "outrunner":
            return self.r_face + self.gap
        if self.arch == "inrunner":
            return self.r_face - self.gap
        return self.r_face

    @property
    def coil(self):
        return Coil(r_core=self.core_d / 2, r_bobbin=self.core_d / 2 + 0.6e-3, length=self.coil_len, turns=self.turns)

    @property
    def core(self):
        return CORES[self.core_type]

    def coil_fits(self):
        """Coil outer diameter vs the space between neighbouring teeth at the narrowest radius."""
        if self.arch == "axial":
            r_min = self.r_face
        elif self.arch == "outrunner":
            r_min = self.r_yoke + 1.0e-3
        else:
            r_min = self.r_face + 1.0e-3
        pitch = 2 * r_min * math.sin(math.pi / self.slots)
        return pitch - 2 * self.coil.r_out, pitch

    # ------------------------------------------------------------- magnetic circuit
    def Bg(self):
        k_ret = 1.0 if self.back_iron else 0.55
        return k_ret * self.k_leak * MAGNET.Br * self.magnet_t / (self.magnet_t + MAGNET.mu_rec * self.gap)

    def tooth_flux_peak(self):
        """(flux actually carried by the core, flux the magnets would drive into an unsaturated core).
        Saturation uses a smooth knee: phi = phi_sat tanh(phi_0 / phi_sat), so an air-gap or magnet change
        still matters a little once the 5 mm core is saturated (a hard cap would hide it)."""
        A_shoe = min(math.pi * self.shoe_d ** 2 / 4, self.shoe_d * self.stack)
        phi0 = self.Bg() * A_shoe
        A_core = math.pi * self.core_d ** 2 / 4 * self.core["fill"]
        phi_sat = STEEL.B_sat * A_core
        return phi_sat * math.tanh(phi0 / phi_sat), phi0

    def overlap(self, theta_e):
        pitch = 2 * math.pi * self.r_mag / self.poles
        alpha = min(self.magnet_w / pitch, 0.98)
        shoe = self.shoe_d / pitch * math.pi
        th = np.asarray(theta_e, float)
        out = np.zeros_like(th)
        K = 81
        for k in range(1, K, 2):
            ak = 4 / (k * math.pi) * math.sin(k * alpha * math.pi / 2)
            win = np.sinc(k * shoe / (2 * math.pi))
            out += ak * win * np.sinc(k / K) * np.cos(k * th)
        return out

    def phase_flux(self, theta_e, phase="A"):
        phi_pk, _ = self.tooth_flux_peak()
        grid = np.linspace(0, 2 * math.pi, 721)
        fmax = np.max(np.abs(self.overlap(grid)))
        lay, _ = winding_layout(self.slots, self.poles)
        lam = np.zeros_like(np.asarray(theta_e, float))
        for (k, ph, sg, a) in lay:
            if ph != phase:
                continue
            lam = lam + sg * self.overlap(np.asarray(theta_e) - math.radians(a)) / fmax
        return self.turns * phi_pk * lam

    def lambda_1(self):
        """Fundamental phase flux linkage x pole pairs (V s per mechanical rad)."""
        th = np.linspace(0, 2 * math.pi, 721)[:-1]
        lam = self.phase_flux(th)
        a1 = 2 * np.mean(lam * np.cos(th))
        b1 = 2 * np.mean(lam * np.sin(th))
        return math.hypot(a1, b1) * self.p

    def Ke(self):
        ke = 3 * math.sqrt(3) / math.pi * self.lambda_1()
        return ke if self.connection == "star" else ke / math.sqrt(3)

    def Kt(self):
        return self.Ke()

    def Kv(self):
        return 60 / (2 * math.pi) / self.Ke()

    def R_phase(self, T_c=None):
        T_c = self.T_amb if T_c is None else T_c
        return (self.slots // 3) * self.coil.resistance(T_c)

    def R_line(self, T_c=None):
        Rp = self.R_phase(T_c)
        return (2 * Rp if self.connection == "star" else 2 * Rp / 3) + 0.05

    def L_line(self):
        c = self.coil
        A = math.pi * c.r_core ** 2 * 4.0
        L_ph = (self.slots // 3) * self.turns ** 2 * MU0 * 12 * A / 14e-3
        return 2 * L_ph if self.connection == "star" else 2 * L_ph / 3

    # ------------------------------------------------------------- losses
    @staticmethod
    def _eddy(f, B, d):
        p = (math.pi * f * B * d) ** 2 / (16 * STEEL.resistivity)
        delta = math.sqrt(STEEL.resistivity / (math.pi * max(f, 1e-6) * STEEL.mu_r * MU0))
        if d > 2 * delta:
            p *= 3 * (2 * delta / d)
        return p

    def core_volume(self):
        A = math.pi * self.core_d ** 2 / 4 * self.core["fill"]
        return A * self.core_len * self.slots

    def yoke_volume(self):
        if self.arch == "axial":
            return 0.0
        r = self.r_yoke - self.yoke_wall / 2 if self.arch == "outrunner" else self.r_yoke + self.yoke_wall / 2
        return 2 * math.pi * r * self.yoke_wall * self.stack

    def core_loss(self, rpm, core_type=None):
        ct = CORES[core_type or self.core_type]
        f = rpm / 60 * self.p
        phi_pk, _ = self.tooth_flux_peak()
        A = math.pi * self.core_d ** 2 / 4 * ct["fill"]
        B = phi_pk / A
        d = ct["lam"] or ct["d"]
        V = A * self.core_len * self.slots
        teeth = (self._eddy(f, B, d) + STEEL.k_h * f * B ** 1.8) * V
        # stator yoke: solid tube; flux density ~ half a tooth's flux over the wall section
        Vy = self.yoke_volume()
        if Vy:
            By = 0.5 * phi_pk / (self.yoke_wall * self.stack)
            yoke = (self._eddy(f, By, self.yoke_wall) + STEEL.k_h * f * By ** 1.8) * Vy
        else:
            yoke = 0.0
        return teeth + yoke

    def friction_torque(self, rpm):
        w = rpm * 2 * math.pi / 60
        r_out = self.r_rotor_out
        windage = 2e-11 * w ** 2 * (r_out / 0.04) ** 5
        return 2 * BEARING.friction_torque(w) + windage

    # ------------------------------------------------------------- operating point
    def operating_point(self, V, T_load=0.0, T_c=None, iters=80):
        Ke, Kt = self.Ke(), self.Kt()
        R = self.R_line(T_c)
        rpm = max((V - self.esc_drop) / Ke * 60 / (2 * math.pi), 0.0)
        I = 0.0
        for _ in range(iters):
            w = rpm * 2 * math.pi / 60
            T_loss = self.friction_torque(rpm) + self.core_loss(rpm) / max(w, 1e-3)
            I = (T_load + T_loss) / Kt
            w_new = max((V - self.esc_drop - I * R) / Ke, 0.0)
            rpm_new = w_new * 60 / (2 * math.pi)
            if abs(rpm_new - rpm) < 1e-4:
                rpm = rpm_new
                break
            rpm = 0.5 * rpm + 0.5 * rpm_new
        w = rpm * 2 * math.pi / 60
        P_in = V * I
        P_out = T_load * w
        return dict(V=V, T_load=T_load, rpm=rpm, I=I, P_in=P_in, P_out=P_out, P_cu=I ** 2 * R,
                    P_core=self.core_loss(rpm), eff=P_out / P_in if P_in > 0 else 0.0)

    def stall_current(self, V, T_c=None):
        return (V - self.esc_drop) / self.R_line(T_c)

    # ------------------------------------------------------------- thermal
    def coil_area(self):
        c = self.coil
        return self.slots * 2 * math.pi * c.r_out * c.length * 2.5

    def thermal_resistance(self, rpm):
        v = rpm * 2 * math.pi / 60 * self.r_face
        h = 10 + 6 * v ** 0.6
        return 1 / (h * self.coil_area())

    def heat_capacity(self):
        m_cu = self.slots * self.coil.copper_mass
        m_fe = self.core_volume() * STEEL.density
        return m_cu * WIRE.c_cu + m_fe * STEEL.c

    def temperature(self, t, I, rpm):
        """Winding temperature (C) after t seconds at line current I and speed rpm (lumped model,
        copper resistance updated with temperature)."""
        Rth = self.thermal_resistance(rpm)
        C = self.heat_capacity()
        T = np.full_like(np.asarray(t, float), self.T_amb)
        dt = np.diff(np.r_[0.0, t])
        Tc = self.T_amb
        out = []
        for d in dt:
            P = I ** 2 * self.R_line(Tc) + self.core_loss(rpm)
            Tc += d * (P - (Tc - self.T_amb) / Rth) / C
            out.append(Tc)
        return np.array(out)

    def continuous_current(self, rpm, T_limit=None):
        T_limit = PLA_.t_limit_c if T_limit is None else T_limit
        Rth = self.thermal_resistance(rpm)
        P_avail = (T_limit - self.T_amb) / Rth - self.core_loss(rpm)
        return math.sqrt(max(P_avail, 0) / self.R_line(T_limit))

    # ------------------------------------------------------------- mechanical limits
    @property
    def r_rotor_out(self):
        if self.arch == "outrunner":
            return self.r_mag + self.magnet_t + (0.8e-3 if self.back_iron else 0) + 2.5e-3
        if self.arch == "inrunner":
            return self.r_mag
        return self.r_face + self.stack / 2 + 4e-3

    def rotor_stress(self, rpm):
        """Peak stress (MPa) in the part that keeps the magnets on the rotor."""
        w = rpm * 2 * math.pi / 60
        m_mag = MAGNET.density * self.magnet_w * self.magnet_t * self.stack
        if self.arch == "outrunner":       # magnets press outward on the steel band + PLA cup
            t = 2.0e-3
            r = self.r_rotor_out - t / 2
            own = PLA_.density * w ** 2 * r ** 2
            r_m = self.r_mag + self.magnet_t / 2
            F = m_mag * w ** 2 * r_m * self.poles
            p_ = F / (2 * math.pi * r * self.stack)
            bi = STEEL.density * w ** 2 * r ** 2 * 0.8e-3 / t if self.back_iron else 0.0
            return (own + p_ * r / t + bi) / 1e6
        if self.arch == "inrunner":        # magnets fly outward against a glass-fibre wrap
            t = 0.4e-3
            r_m = self.r_mag - self.magnet_t / 2
            F = m_mag * w ** 2 * r_m * self.poles
            p_ = F / (2 * math.pi * self.r_mag * self.stack)
            return p_ * self.r_mag / t / 1e6
        # axial: each magnet sits in a PLA pocket; the outer pocket wall (2 mm x magnet height) takes the
        # radial centrifugal force in shear (magnet is also glued to the steel disc)
        r_m = self.r_face
        F = m_mag * w ** 2 * r_m
        A = 2 * 2.0e-3 * self.magnet_t
        return F / A / 1e6

    def rotor_strength(self):
        return {"outrunner": PLA_.uts_z, "inrunner": 300e6, "axial": PLA_.shear}[self.arch] / 1e6

    def max_safe_rpm(self, sf=3.0):
        lim = self.rotor_strength() / sf
        rpms = np.linspace(100, 40000, 800)
        ok = [r for r in rpms if self.rotor_stress(r) < lim]
        return min(max(ok) if ok else 0.0, BEARING.n_limit_2rs)

    # ------------------------------------------------------------- materials
    def wire_length_total(self):
        return self.slots * self.coil.wire_length

    def masses(self):
        m = dict(copper=self.slots * self.coil.copper_mass,
                 cores=self.core_volume() * STEEL.density,
                 yoke=self.yoke_volume() * STEEL.density,
                 magnets=MAGNET.density * self.magnet_w * self.magnet_t * self.stack * self.poles * (2 if self.arch == "axial" else 1),
                 bearings=2 * BEARING.mass)
        return m

    def variant(self, **kw):
        return replace(self, **kw)
